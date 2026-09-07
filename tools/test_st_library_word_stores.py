import copy
from collections import defaultdict
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from st_library_word_stores import generate, result_store
from st_source_tree import code_mask
import test_st_library_views as fixtures
from test_st_x86_forwarding import row


class WordStoreTests(unittest.TestCase):
    def fixture(self):
        helper = fixtures.LibraryViewTests()
        f, body = helper.facts(), "  owner->field_0004 = result;"
        f.types = {"/Owner": dict(length="12", kind="StructureDB"),
            "/Owner *": dict(length="4", kind="PointerDataType"),
            "/Whatever *": dict(length="4", kind="PointerDB")}
        f.components = defaultdict(list, {"/Owner": [dict(offset="4", length="4", name="field_0004", type="/undefined4")]})
        root, value = "register:4:4@00001008:1", "register:0:4@00001000:0"
        f.tokens["00001000", 1] = [
            dict(kind="ClangVariableToken", text="owner", anchor="00001010", node=root, type="/Owner *", length="4"),
            dict(kind="ClangFieldToken", text="field_0004", anchor="00001010", field_offset="4"),
            dict(kind="ClangVariableToken", text="result", anchor="00001010", node=value, type="/Whatever *", length="4")]
        helper.op(f, "CALL", value, ["ram:2000:8"], anchor="00001000")
        helper.op(f, "PTRSUB", "unique:10:4", [root, "const:4:4"])
        helper.op(f, "STORE", "", ["const:1a1:4", "unique:10:4", value])
        instructions = [row("00001000", "CALL 0x00002000", "00001008", "00002000", "UNCONDITIONAL_CALL"),
                        row("00001008", "MOV ECX,EDI", "00001010"),
                        row("00001010", "MOV dword ptr [ECX + 0x4],EAX", "00001013")]
        f.ins = {("00001000", r["address"]): r for r in instructions}
        f.raw_ops["00001000", "00001010"] = [" ---  STORE (const, 0x1a1, 4), (unique, 0x1, 4), (register, 0x0, 4)"]
        return f, body

    def proof(self, f, body):
        return generate(f, "00001000", body, code_mask(body))

    def test_exact_neutral_field_store_does_not_publish_nominal_type(self):
        f, b = self.fixture()
        p = self.proof(f, b)[0]
        self.assertEqual(p["status"], "apply")
        self.assertEqual(p["replacement"], "  STLibraryStoreWord<0x4>(*owner,result);")
        self.assertNotIn("Whatever", p["replacement"])
        self.assertIn("return ABI remain unaccepted", p["reason"])

    def test_retyping_or_overlapping_destination_is_not_a_storage_adapter(self):
        for typ in ("/int", "/void *", "/SomeEnum", "/undefined2"):
            f, b = self.fixture()
            f.components["/Owner"][0]["type"] = typ
            self.assertEqual(self.proof(f, b), [])
        f, b = self.fixture()
        f.components["/Owner"].append(dict(offset="5", length="1", name="overlap", type="/char"))
        self.assertEqual(self.proof(f, b)[0]["status"], "review")

    def test_raw_width_high_value_root_and_offset_must_all_agree(self):
        f, b = self.fixture()
        variants = []
        g = copy.deepcopy(f); g.raw_ops.clear(); variants.append(g)
        g = copy.deepcopy(f); g.defs["00001000", "unique:10:4"]["args"][0] = "register:8:4"; variants.append(g)
        g = copy.deepcopy(f); g.defs["00001000", "unique:10:4"]["args"][1] = "const:8:4"; variants.append(g)
        g = copy.deepcopy(f); g.ops["00001000", "00001010"][-1]["args"][2] = "register:0:4@00001008:3"; variants.append(g)
        for g in variants:
            self.assertEqual(self.proof(g, b)[0]["status"], "review")

    def test_phi_and_unresolved_call_cannot_supply_the_transport(self):
        for opcode in ("MULTIEQUAL", "CALLIND", "LOAD"):
            f, b = self.fixture()
            f.defs["00001000", "register:0:4@00001000:0"]["opcode"] = opcode
            self.assertEqual(self.proof(f, b)[0]["status"], "review")

    def test_machine_clobbers_joins_and_indirect_calls_refused(self):
        for text, flow, target in (("MOV AL,0", "FALL_THROUGH", ""),
                                   ("XOR EAX,EAX", "FALL_THROUGH", ""),
                                   ("CALL 0x00003000", "UNCONDITIONAL_CALL", "00003000"),
                                   ("JNZ 0x00001010", "CONDITIONAL_JUMP", "00001010")):
            f, b = self.fixture()
            f.ins["00001000", "00001008"] = row("00001008", text, "00001010", target, flow)
            self.assertEqual(self.proof(f, b)[0]["status"], "review")
        f, b = self.fixture()
        f.ins["00001000", "00001007"] = row("00001007", "NOP", "00001010")
        self.assertEqual(self.proof(f, b)[0]["status"], "review")

    def test_width_and_pointer_representation_not_guessed_from_name(self):
        for physical in (dict(kind="IntegerDataType", length="4"), dict(kind="PointerDB", length="8")):
            f, b = self.fixture()
            f.types["/Whatever *"] = physical
            self.assertEqual(self.proof(f, b), [])

    def test_compound_expressions_comments_and_other_assignment_forms_ignored(self):
        for b in ("/* owner->field_0004 = result; */", "owner->field_0004 += result;",
                  "owner->field_0004 = result + 1;", "owner->field_0004 = result[0];",
                  "other.owner->field_0004 = result;", "owner->field_0004 = (int)result;"):
            f, _ = self.fixture()
            self.assertEqual(self.proof(f, b), [])
        f, _ = self.fixture()
        self.assertEqual(self.proof(f, "owner->field_0004 = /* evidence */ result;")[0]["status"], "review")

    def test_full_register_copy_supported_but_memory_base_is_not_destination(self):
        f, b = self.fixture()
        code = list(f.ins.values())
        code[1] = row("00001008", "MOV EDX,EAX", "00001010")
        code[2] = row("00001010", "MOV dword ptr [ECX + 0x4],EDX", "00001013")
        self.assertTrue(result_store(code, "00001000", "00001010"))
        code[1] = row("00001008", "MOV dword ptr [EAX + 0x8],ECX", "00001010")
        code[2] = row("00001010", "MOV dword ptr [ECX + 0x4],EAX", "00001013")
        self.assertTrue(result_store(code, "00001000", "00001010"))

    def test_native_x86_bit_copy_and_negative_scalar_and_extent_controls(self):
        compiler = shutil.which("clang++") or shutil.which("g++")
        if not compiler:
            self.skipTest("C++ compiler unavailable; actual ILP32 control remains required")
        repo = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory(prefix="st-word-store-") as temp:
            binary = Path(temp) / "probe"
            base = [compiler, "-m32", "-std=c++17", "-Wall", "-Wextra", "-Werror"]
            # CI without multilib may run the pure proof tests; Docker's actual
            # ILP32 replay must execute this control, not count a skip as proof.
            available = subprocess.run([*base, "-x", "c++", "-", "-o", str(binary)],
                input="#include <cstdint>\nint main(){static_assert(sizeof(void*)==4);}", text=True,
                capture_output=True, timeout=30)
            if available.returncode:
                self.skipTest("ILP32 compiler/headers unavailable; Docker execution control remains required")
            source = str(repo / "tools/fixtures/library_views_probe.cpp")
            subprocess.run([*base, source, "-o", str(binary)], check=True, capture_output=True, timeout=30)
            subprocess.run([str(binary)], check=True, capture_output=True, timeout=30)
            for flag in ("ST_NEGATIVE_WORD_STORE_TEST", "ST_NEGATIVE_WORD_STORE_SCALAR"):
                result = subprocess.run([*base, "-D" + flag, source, "-o", str(binary)], capture_output=True, timeout=30)
                self.assertNotEqual(result.returncode, 0, flag)
            wide = subprocess.run([compiler, "-m64", "-std=c++17", "-DST_NEGATIVE_WORD_STORE_WIDTH", source,
                                   "-o", str(binary)], capture_output=True, timeout=30)
            self.assertNotEqual(wide.returncode, 0, "64-bit pointer must not enter a four-byte view")


if __name__ == "__main__":
    unittest.main()
