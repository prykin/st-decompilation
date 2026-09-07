import copy
from collections import defaultdict
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import st_library_word_arguments as arguments
from st_library_views import Facts
from st_source_tree import code_mask
from test_st_x86_memory_effects import code


class WordArgumentTests(unittest.TestCase):
    def fixture(self):
        f = Facts.__new__(Facts)
        f.tokens, f.ops, f.slots, f.raw_ops = (defaultdict(list) for _ in range(4))
        f.defs = {}
        leaf = code(["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]", "POP EBP", "RET 0x4"])
        caller = code(["PUSH EBP", "MOV EBP,ESP", "SUB ESP,0x20", "LEA ECX,[EBP + -0x20]",
                       "PUSH ECX", "CALL 0x00001000", "MOV ESP,EBP", "POP EBP", "RET"])
        for r in caller:
            r["address"] = f"{int(r['address'], 16) + 0x1000:08X}"
            if r["fallthrough"]:
                r["fallthrough"] = f"{int(r['fallthrough'], 16) + 0x1000:08X}"
        caller[5].update(targets="00001000", flow="UNCONDITIONAL_CALL")
        f.ins = {(fn, r["address"]): r for fn, rs in (("00001000", leaf), ("00002000", caller)) for r in rs}
        f.raw_ops["00001000", "00001002"] = ["(register, 0x0, 4) LOAD (const, 0x1a1, 4), (unique, 0x1, 4)"]
        f.slots["00001000"] = [dict(kind="parameter", ordinal="0", name="value", storage="Stack[0x4]:4",
                                  type="/undefined4", source="DEFAULT")]
        f.functions = {"00001000": dict(custom_storage="false", varargs="false", convention="__stdcall")}
        f.tokens["00002000", 2] = [dict(kind="ClangFuncNameToken", text="callee", opcode="CALL", anchor="00002005"),
                                  dict(kind="ClangVariableToken", text="buffer", opcode="PTRSUB", anchor="00002003")]
        f.defs["00002000", "unique:1:4@00002003:1"] = dict(opcode="PTRSUB", anchor="00002003",
                                                             args=["register:10:4", "const:ffffffdc:4"])
        f.ops["00002000", "00002005"] = [dict(opcode="CALL", args=["ram:1000:8", "unique:1:4@00002003:1"])]
        spans = [dict(kind="stack_span_declaration", status="apply", storage="buffer", offset=-36, width=32, anchor="00002002")]
        return f, "  undefined4 buffer [4];\n  result = Ns::callee(buffer);\n", spans

    def proof(self, f, body, spans, continuations=()):
        return arguments.generate(f, "00002000", body, code_mask(body), spans, continuations)

    def test_only_exact_argument_gets_a_representation_view(self):
        f, b, s = self.fixture()
        p = self.proof(f, b, s)[0]
        self.assertEqual(p["status"], "apply")
        self.assertEqual(b[p["start"]:p["end"]], "buffer")
        self.assertEqual(p["replacement"], "STLibraryStackAddressWord<undefined4>(buffer)")
        self.assertIn("no public pointer/pointee ABI acceptance", p["reason"])

    def test_no_scalar_retyping_and_no_unproved_or_escaping_buffer_expression(self):
        f, b, s = self.fixture()
        for domain in ("/int", "/uint", "/float", "/void *", "/undefined2"):
            g = copy.deepcopy(f); g.slots["00001000"][0]["type"] = domain
            self.assertEqual(self.proof(g, b, s), [])
        self.assertEqual(self.proof(f, b, []), [])
        self.assertEqual(self.proof(f, b, [dict(s[0], status="review")]), [])
        for expr in ("buffer + 1", "&buffer[1]", "(int)buffer", "next()"):
            self.assertEqual(self.proof(f, b.replace("callee(buffer)", f"callee({expr})"), s), [])

    def test_independent_machine_high_markup_and_raw_width_required(self):
        f, b, s = self.fixture()
        variants = []
        g = copy.deepcopy(f); g.raw_ops.clear(); variants.append(g)
        g = copy.deepcopy(f); g.tokens["00002000", 2][1]["anchor"] = "00002004"; variants.append(g)
        g = copy.deepcopy(f); g.defs["00002000", "unique:1:4@00002003:1"]["args"][1] = "const:ffffffe0:4"; variants.append(g)
        g = copy.deepcopy(f); g.ins["00002000", "00002003"]["instruction"] = "MOV ECX,dword ptr [EBP + -0x20]"; variants.append(g)
        g = copy.deepcopy(f); g.ins["00001000", "00001004"]["instruction"] = "RET 0x8"; variants.append(g)
        for g in variants:
            self.assertEqual(self.proof(g, b, s)[0]["status"], "review")

    def test_protection_custom_variadic_and_frame_mismatch_refuse(self):
        f, b, s = self.fixture()
        for field in ("custom_storage", "varargs"):
            g = copy.deepcopy(f); g.functions["00001000"][field] = "true"
            self.assertEqual(self.proof(g, b, s)[0]["status"], "review")
        for source in ("USER_DEFINED", "IMPORTED"):
            g = copy.deepcopy(f); g.slots["00001000"][0]["source"] = source
            self.assertEqual(self.proof(g, b, s)[0]["status"], "review")
        g = copy.deepcopy(f); g.ins["00001000", "00001003"].update(instruction="ADD EBP,0x4", mnemonic="ADD")
        self.assertEqual(self.proof(g, b, s)[0]["status"], "review")

    def test_trap_needs_an_independently_replayed_exact_successor(self):
        f, b, s = self.fixture()
        trap = dict(address="00001010", instruction="INT3", mnemonic="INT3", length="1", flow="TERMINATOR", targets="", fallthrough="")
        f.ins["00001000", "00001002"]["fallthrough"] = "00001010"
        f.ins["00001000", "00001010"] = trap
        f.ins["00001000", "00001011"] = dict(address="00001011", instruction="JMP 0x00001003", mnemonic="JMP",
                                               flow="UNCONDITIONAL_JUMP", targets="00001003", fallthrough="")
        self.assertEqual(self.proof(f, b, s)[0]["status"], "review")
        p = dict(function="00001000", address="00001010", continuation="00001011", status="proved")
        self.assertEqual(self.proof(f, b, s, [p])[0]["status"], "apply")
        self.assertEqual(self.proof(f, b, s, [dict(p, continuation="00001003")])[0]["status"], "review")

    def test_real_ilp32_address_bits_and_invalid_domains(self):
        compiler = shutil.which("clang++") or shutil.which("g++")
        if not compiler:
            self.skipTest("C++ compiler absent; Docker execution required")
        with tempfile.TemporaryDirectory(prefix="st-word-argument-") as tmp:
            binary = Path(tmp) / "probe"
            flags = [compiler, "-m32", "-std=c++17", "-Wall", "-Wextra", "-Werror"]
            ready = subprocess.run([*flags, "-x", "c++", "-", "-o", str(binary)], input="#include <cstdint>\nint main(){}",
                                   text=True, capture_output=True, timeout=30)
            if ready.returncode:
                self.skipTest("ILP32 headers absent; Docker execution required")
            source = str(Path(__file__).parent / "fixtures/library_word_argument_probe.cpp")
            subprocess.run([*flags, source, "-o", str(binary)], capture_output=True, check=True, timeout=30)
            subprocess.run([str(binary)], capture_output=True, check=True, timeout=30)
            for macro in ("ST_NEGATIVE_SIGNED_WORD", "ST_NEGATIVE_POINTER_INPUT", "ST_NEGATIVE_VOLATILE", "ST_NEGATIVE_FLOAT"):
                self.assertNotEqual(subprocess.run([*flags, "-D" + macro, source, "-o", str(binary)], capture_output=True, timeout=30).returncode, 0)


if __name__ == "__main__":
    unittest.main()
