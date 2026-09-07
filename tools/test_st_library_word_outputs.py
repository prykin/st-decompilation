import copy
from collections import defaultdict
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import st_library_word_outputs as outputs
from st_library_views import Facts
from st_source_tree import code_mask
from test_st_x86_memory_effects import code


class WordOutputTests(unittest.TestCase):
    def fixture(self):
        f = Facts.__new__(Facts)
        f.tokens, f.ops, f.slots = (defaultdict(list) for _ in range(3))
        f.defs = {}
        leaf = code(["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]",
                     "MOV dword ptr [EAX],0x123", "XOR EAX,EAX", "POP EBP", "RET 0x4"])
        caller = code(["PUSH EBP", "MOV EBP,ESP", "SUB ESP,0x4", "LEA ECX,[EBP + -0x4]",
                       "PUSH ECX", "CALL 0x00001000", "MOV ESP,EBP", "POP EBP", "RET"])
        for r in caller:
            r["address"] = f"{int(r['address'],16)+0x1000:08X}"
            if r["fallthrough"]:
                r["fallthrough"] = f"{int(r['fallthrough'],16)+0x1000:08X}"
        caller[5].update(targets="00001000", flow="UNCONDITIONAL_CALL")
        f.ins = {(fn,r["address"]):r for fn,rows in (("00001000",leaf),("00002000",caller)) for r in rows}
        f.slots["00001000"] = [dict(kind="parameter", ordinal="0", name="out", storage="Stack[0x4]:4", type="/undefined4 *"),
                                  dict(kind="return", ordinal="-1", storage="EAX:4", type="/int")]
        f.slots["00002000"] = [dict(kind="local", name="local", storage="Stack[-0x8]:4", source="DEFAULT")]
        f.functions = {"00001000":dict(custom_storage="false",varargs="false",convention="__stdcall")}
        f.tokens["00002000",2] = [dict(kind="ClangFuncNameToken",text="callee",opcode="CALL",anchor="00002005"),
                                  dict(kind="ClangVariableToken",text="local",opcode="PTRSUB",anchor="00002003")]
        origin = dict(opcode="PTRSUB",anchor="00002003",args=["register:10:4","const:fffffff8:4"])
        f.defs["00002000","unique:1:4@00002003:1"] = origin
        f.ops["00002000","00002005"] = [dict(opcode="CALL",args=["ram:1000:8","unique:1:4@00002003:1"],
                                                              output="register:0:4@00002005:1")]
        return f, "  int *local;\n  result = Ns::callee(&local);\n"

    def proof(self, f, body):
        return outputs.generate(f,"00002000",body,code_mask(body),outputs.contracts(f))

    def test_exact_call_rewrites_only_the_complete_rhs(self):
        f,b = self.fixture()
        p = self.proof(f,b)[0]
        self.assertEqual(p["status"],"apply")
        self.assertEqual(p["original"],"Ns::callee(&local)")
        self.assertEqual(p["replacement"],"STLibraryWordOutput<undefined4>(&local, [&](undefined4 *st_output_word_00002005) { return Ns::callee(st_output_word_00002005); })")
        self.assertIn("unchanged ABI/local type",p["reason"])

    def test_nonterminal_store_or_duplicate_argument_cannot_qualify(self):
        f,b = self.fixture()
        f.ins["00001000","00001004"].update(instruction="MOV EAX,dword ptr [ECX]",mnemonic="MOV")
        self.assertEqual(self.proof(f,b),[])
        f,b = self.fixture()
        self.assertEqual(self.proof(f,b.replace("&local)","&local,&local)")),[])

    def test_machine_high_markup_and_local_must_all_match(self):
        f,b = self.fixture()
        variants = []
        g=copy.deepcopy(f); g.tokens["00002000",2][1]["anchor"]="00002004"; variants.append(g)
        g=copy.deepcopy(f); g.defs["00002000","unique:1:4@00002003:1"]["args"][1]="const:fffffff4:4"; variants.append(g)
        g=copy.deepcopy(f); g.slots["00002000"][0]["source"]="USER_DEFINED"; variants.append(g)
        g=copy.deepcopy(f); g.ins["00002000","00002003"]["instruction"]="LEA ECX,[EBP + -0x8]"; variants.append(g)
        for g in variants:
            self.assertEqual(self.proof(g,b)[0]["status"],"review")

    def test_void_x87_narrow_and_custom_call_representations_refuse(self):
        for slot in (dict(type="/void",storage="<VOID>"),dict(type="/float",storage="ST0:4"),dict(type="/byte",storage="AL:1")):
            f,b=self.fixture(); f.slots["00001000"][1].update(slot)
            self.assertEqual(self.proof(f,b)[0]["status"],"review")
        for flag in ("custom_storage","varargs"):
            f,b=self.fixture(); f.functions["00001000"][flag]="true"
            self.assertEqual(self.proof(f,b)[0]["status"],"review")

    def test_nested_expression_member_address_and_annotation_not_erased(self):
        for change in ("Ns::callee(&local) + 1", "Ns::callee(&local[1])", "Ns::callee(next())"):
            f,b=self.fixture(); self.assertEqual(self.proof(f,b.replace("Ns::callee(&local)",change)),[])
        f,b=self.fixture()
        self.assertFalse(any(p["status"] == "apply" for p in self.proof(f,b.replace("&local","/* evidence */ &local"))))
        self.assertEqual(self.proof(f,b.replace("int *local","volatile int *local"))[0]["status"],"review")

    def test_unique_scratch_name_does_not_shadow_existing_storage(self):
        f,b=self.fixture(); b += "int st_output_word_00002005;\n"
        self.assertIn("*st_output_word_00002005_",self.proof(f,b)[0]["replacement"])

    def test_real_ilp32_success_failure_null_alias_and_negative_controls(self):
        compiler=shutil.which("clang++") or shutil.which("g++")
        if not compiler:
            self.skipTest("C++ compiler absent; Docker ILP32 execution still required")
        with tempfile.TemporaryDirectory(prefix="st-word-output-") as temp:
            binary=Path(temp)/"probe"
            flags=[compiler,"-m32","-std=c++17","-Wall","-Wextra","-Werror"]
            ready=subprocess.run([*flags,"-x","c++","-","-o",str(binary)],input="#include <cstdint>\nint main(){}",text=True,capture_output=True,timeout=30)
            if ready.returncode:
                self.skipTest("ILP32 headers absent; Docker execution still required")
            source=str(Path(__file__).parent/"fixtures/library_word_output_probe.cpp")
            subprocess.run([*flags,source,"-o",str(binary)],capture_output=True,check=True,timeout=30)
            subprocess.run([str(binary)],capture_output=True,check=True,timeout=30)
            for macro in ("ST_NEGATIVE_SCALAR_OUTPUT","ST_NEGATIVE_NARROW_WORD","ST_NEGATIVE_FLOAT_RETURN"):
                self.assertNotEqual(subprocess.run([*flags,"-D"+macro,source,"-o",str(binary)],capture_output=True,timeout=30).returncode,0)


if __name__ == "__main__":
    unittest.main()
