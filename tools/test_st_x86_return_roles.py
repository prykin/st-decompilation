import unittest

import st_x86_return_roles as roles
from test_st_x86_memory_effects import code


class ReturnRoleTests(unittest.TestCase):
    def recursive(self):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "MOV ECX,dword ptr [EBP + 0x8]",
                     "XOR EAX,EAX", "TEST ECX,ECX", "JZ 0x1010",
                     "MOV EDX,dword ptr [ECX + 0x4]", "TEST EDX,EDX", "JZ 0x100f",
                     "PUSH EDX", "CALL 0x1000", "TEST EAX,EAX", "JNZ 0x1010",
                     "XOR EAX,EAX", "JMP 0x1010", "MOV EAX,ECX", "POP EBP", "RET 0x4"])
        for i, target in ((5, "00001010"), (8, "0000100F"), (12, "00001010"), (14, "00001010")):
            rows[i].update(targets=target, flow="UNCONDITIONAL_JUMP" if i == 14 else "CONDITIONAL_JUMP")
            if i == 14:
                rows[i]["fallthrough"] = ""
        rows[10].update(targets="00001000", flow="UNCONDITIONAL_CALL")
        return rows

    def test_induction_has_an_independent_memory_root_and_zero(self):
        result = roles.analyze("00001000", self.recursive())
        self.assertEqual(result["status"], "proved_pointer_role")
        self.assertEqual(result["domains"], "pointer|recursive|zero")
        self.assertEqual(result["recursive_calls"], "0000100A")
        self.assertIn("pointee", result["reason"])
        self.assertEqual(result, roles.analyze("00001000", list(reversed(self.recursive()))))

    def test_self_call_without_independent_pointer_root_does_not_bootstrap(self):
        rows = self.recursive()
        rows[6].update(instruction="MOV EDX,ECX")
        self.assertEqual(roles.analyze("00001000", rows)["status"], "review")

    def test_dereferencing_recursive_result_alone_is_not_a_producer(self):
        rows = code(["PUSH ECX", "CALL 0x1000", "MOV ECX,dword ptr [EAX]", "RET 0x4"])
        rows[1].update(targets="00001000", flow="UNCONDITIONAL_CALL")
        result = roles.analyze("00001000", rows)
        self.assertEqual(result["status"], "review")
        self.assertEqual(result["domains"], "recursive")

    def test_memory_write_does_not_define_base_and_copy_preserves_identity(self):
        rows = code(["MOV EAX,ECX", "MOV dword ptr [ECX + 0x4],EDX", "RET"])
        self.assertEqual(roles.analyze("00001000", rows)["status"], "proved_pointer_role")

    def test_memory_operand_does_not_prove_arithmetic_destination_pointer(self):
        rows = code(["ADD EAX,dword ptr [ECX]", "MOV EDX,dword ptr [EAX]", "RET"])
        result = roles.analyze("00001000", rows)
        self.assertEqual(result["status"], "proved_pointer_role")
        self.assertEqual(result["pointer_anchors"], "00001001")
        self.assertIn("def@00001000", result["returns"][0]["witnesses"])

    def test_reload_of_same_location_is_not_same_pointer(self):
        rows = code(["MOV EAX,dword ptr [EBP + 0x8]", "MOV ECX,EAX", "MOV EDX,dword ptr [EAX]",
                     "MOV EAX,dword ptr [EBP + 0x8]", "RET"])
        self.assertEqual(roles.analyze("00001000", rows)["status"], "review")

    def test_return_must_be_proved_on_every_path(self):
        for text in ("MOV EAX,0x5", "MOV AL,0x0", "ADD EAX,0x4"):
            rows = self.recursive()
            rows[13].update(instruction=text, mnemonic=text.split()[0])
            self.assertEqual(roles.analyze("00001000", rows)["status"], "review")

    def test_calls_do_not_implicitly_preserve_register_pointer_evidence(self):
        rows = self.recursive()
        # Replace zero path with a return of ECX after recursion: unproved
        # register preservation must not reuse the earlier dereference witness.
        rows[13].update(instruction="MOV EAX,ECX", mnemonic="MOV")
        self.assertEqual(roles.analyze("00001000", rows)["status"], "review")

    def test_nonself_x87_implicit_or_missing_argument_contract_refuses(self):
        for index, text in ((10, "CALL 0x2000"), (6, "FLD1"), (6, "CDQ"), (9, "MOV EAX,EDX")):
            rows = self.recursive()
            rows[index].update(instruction=text, mnemonic=text.split()[0])
            self.assertEqual(roles.analyze("00001000", rows)["status"], "review")


if __name__ == "__main__":
    unittest.main()
