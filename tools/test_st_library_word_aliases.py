import copy
from collections import defaultdict
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import st_library_word_aliases as aliases
from st_library_views import Facts
from st_source_tree import code_mask
from test_st_x86_memory_effects import code


class WordAliasTests(unittest.TestCase):
    def fixture(self):
        f = Facts.__new__(Facts)
        f.tokens, f.ops, f.slots, f.raw_ops, f.components = (defaultdict(list) for _ in range(5))
        f.types = {p: dict(kind=k, length="4") for p, (k, _) in aliases.KINDS.items()}
        f.types.update({p + " *": dict(kind="PointerDB", length="4") for p in aliases.KINDS})
        f.types["/Owner"] = dict(kind="StructureDB", length="64")
        f.components["/Owner"] = [dict(offset="48", length="4", name="cell", type="/undefined4")]
        leaf = code(["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]",
                     "MOV ECX,dword ptr [EAX]", "MOV dword ptr [EAX],0", "XOR EAX,EAX", "POP EBP", "RET 0x4"])
        f.ins = {("00001000", r["address"]): r for r in leaf}
        f.slots["00001000"] = [dict(kind="parameter", ordinal="0", name="head", storage="Stack[0x4]:4", type="/int *")]
        f.functions = {"00001000": dict(custom_storage="false", varargs="false", convention="__stdcall")}
        f.ins["00002000", "00002001"] = dict(instruction="LEA EAX,[EDI + 0x30]", mnemonic="LEA")
        f.ins["00002000", "00002002"] = dict(instruction="CALL 0x00001000", targets="00001000")
        f.raw_ops["00002000", "00002001"] = ["(register, 0x0, 4) INT_ADD (register, 0x1c, 4), (const, 0x30, 4)"]
        ptr = "unique:1:4@00002001:1"
        op = dict(opcode="PTRSUB", anchor="00002001", output=ptr, args=["register:1c:4", "const:30:4"])
        f.ops["00002000", "00002001"] = [op]
        f.defs = {("00002000", ptr): op}
        f.ops["00002000", "00002002"] = [dict(opcode="CALL", args=["ram:1000:8", ptr])]
        f.tokens["00002000", 1] = [
            dict(kind="ClangFuncNameToken", text="callee", anchor="00002002", opcode="CALL"),
            dict(kind="ClangVariableToken", text="owner", anchor="00002001", node="register:1c:4", type="/Owner *"),
            dict(kind="ClangFieldToken", text="cell", anchor="00002001", field_offset="48")]
        return f, "  callee(&owner->cell);\n"

    def proof(self, f, body):
        return aliases.generate(f, "00002000", body, code_mask(body))

    def test_exact_single_cell_only(self):
        f, b = self.fixture()
        p = self.proof(f, b)[0]
        self.assertEqual(p["replacement"], "STLibraryWordAlias<int>(&owner->cell)")
        self.assertEqual(p["kind"], "word_alias_argument")
        self.assertIn("unchanged public types and lifetimes", p["reason"])
        f.slots["00001000"][0]["type"] = "/undefined4 *"
        self.assertEqual(self.proof(f, b), [])

    def test_geometry_typedef_overlap_or_high_disagreement_are_not_evidence(self):
        f, b = self.fixture()
        variants = []
        g = copy.deepcopy(f); g.raw_ops.clear(); variants.append(g)
        g = copy.deepcopy(f); g.components["/Owner"].append(dict(offset="49", length="1", name="overlap", type="/byte")); variants.append(g)
        g = copy.deepcopy(f); g.types["/undefined4"]["kind"] = "TypedefDB"; variants.append(g)
        g = copy.deepcopy(f); g.ins["00002000", "00002001"]["instruction"] = "ADD EAX,0x34"; variants.append(g)
        g = copy.deepcopy(f); g.ops["00002000", "00002002"][0]["args"][1] = "register:18:4"; variants.append(g)
        g = copy.deepcopy(f); g.types["/Owner"]["length"] = "49"; variants.append(g)
        for g in variants:
            self.assertEqual(self.proof(g, b), [])

    def test_array_walk_partial_width_escape_unknown_call_and_abi_mismatch_refuse(self):
        f, b = self.fixture()
        for instruction, mnemonic in (("MOV ECX,dword ptr [EAX + 0x4]", "MOV"),
                ("MOV CX,word ptr [EAX]", "MOV"), ("PUSH EAX", "PUSH"),
                ("CALL 0x00003000", "CALL"), ("ADD EAX,0x4", "ADD")):
            g = copy.deepcopy(f)
            g.ins["00001000", "00001003"].update(instruction=instruction, mnemonic=mnemonic)
            self.assertEqual(self.proof(g, b), [])
        g = copy.deepcopy(f); g.ins["00001000", "00001007"]["instruction"] = "RET 0x8"
        self.assertEqual(self.proof(g, b), [])
        for expr in ("&owner->cell + 1", "(int *)&owner->cell", "&owner->cell[1]"):
            self.assertEqual(self.proof(f, b.replace("&owner->cell", expr)), [])

    def test_complete_local_family_not_a_whole_local_retype(self):
        f, _ = self.fixture()
        b = "  int *link;\n  link = &owner->cell;\n  callee(link);\n"
        member_tokens = f.tokens.pop(("00002000", 1))
        f.tokens["00002000", 2] = member_tokens[1:] + [dict(kind="ClangVariableToken", text="link", type="/int *", node="unique:1:4@00002001:1")]
        f.tokens["00002000", 3] = member_tokens[:1] + [dict(kind="ClangVariableToken", text="link", type="/int *", node="unique:1:4@00002001:1", anchor="00002002")]
        self.assertEqual([p["kind"] for p in self.proof(f, b)], ["word_alias_assignment"])
        for extra in ("  ++link;\n", "  escape(&link);\n", "  result = *link;\n", "  link = other;\n"):
            self.assertEqual(self.proof(f, b + extra), [])

    def test_real_ilp32_alias_identity_bits_and_invalid_types(self):
        compiler = shutil.which("clang++") or shutil.which("g++")
        if not compiler:
            self.skipTest("C++ compiler absent; Docker execution required")
        with tempfile.TemporaryDirectory(prefix="st-word-alias-") as tmp:
            binary = Path(tmp) / "probe"
            flags = [compiler, "-m32", "-O2", "-fstrict-aliasing", "-std=c++17", "-Wall", "-Wextra", "-Werror"]
            ready = subprocess.run([*flags, "-x", "c++", "-", "-o", str(binary)], input="#include <cstdint>\nint main(){}", text=True, capture_output=True, timeout=30)
            if ready.returncode:
                self.skipTest("ILP32 headers absent; Docker execution required")
            source = str(Path(__file__).parent / "fixtures/library_word_alias_probe.cpp")
            subprocess.run([*flags, source, "-o", str(binary)], capture_output=True, check=True, timeout=30)
            subprocess.run([str(binary)], capture_output=True, check=True, timeout=30)
            for macro in ("ST_NEGATIVE_FLOAT", "ST_NEGATIVE_POINTER", "ST_NEGATIVE_VOLATILE", "ST_NEGATIVE_CONST", "ST_NEGATIVE_WIDTH", "ST_NEGATIVE_SAME_SIGN"):
                self.assertNotEqual(subprocess.run([*flags, "-D" + macro, source, "-o", str(binary)], capture_output=True, timeout=30).returncode, 0)


if __name__ == "__main__":
    unittest.main()
