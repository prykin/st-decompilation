import unittest

import st_x86_call_arguments as calls
from test_st_x86_memory_effects import code


class CallArgumentsTests(unittest.TestCase):
    def fixture(self):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "LEA EAX,[EBP + -0xc]", "PUSH EAX",
                     "PUSH 0x0", "CALL 0x2000", "ADD ESP,0x8", "POP EBP", "RET"])
        rows[5].update(targets="00002000", flow="UNCONDITIONAL_CALL")
        return rows

    def test_right_to_left_push_order_and_stable_address(self):
        rows = self.fixture()
        self.assertEqual(calls.argument(rows, "00001005", "00002000", 4)["kind"], "null")
        result = calls.argument(rows, "00001005", "00002000", 8)
        self.assertEqual((result["kind"], result["offset"], result["anchor"]), ("stack_address", "-12", "00001002"))

    def test_unknown_frame_and_partial_register_do_not_prove_an_address(self):
        rows = self.fixture()
        rows[2].update(instruction="MOV AX,0xff", mnemonic="MOV")
        self.assertEqual(calls.argument(rows, "00001005", "00002000", 8)["kind"], "unknown")
        rows = self.fixture()
        rows[1]["instruction"] = "MOV EBP,EAX"
        self.assertEqual(calls.argument(rows, "00001005", "00002000", 8)["kind"], "unknown")

    def test_stack_word_is_not_assumed_incoming_parameter(self):
        rows = self.fixture()
        rows[2].update(instruction="MOV EAX,dword ptr [EBP + 0x8]", mnemonic="MOV")
        result = calls.argument(rows, "00001005", "00002000", 8)
        self.assertEqual(result["kind"], "stack_value")
        self.assertIn("overwritten", result["reason"])

    def test_cfg_join_nested_call_and_wrong_target_are_rejected(self):
        rows = self.fixture()
        rows[0]["targets"] = "00001003"
        self.assertEqual(calls.argument(rows, "00001005", "00002000", 8)["kind"], "unknown")
        rows = self.fixture()
        rows[2].update(instruction="CALL 0x3000", mnemonic="CALL", flow="UNCONDITIONAL_CALL", targets="00003000")
        self.assertEqual(calls.argument(rows, "00001005", "00002000", 8)["kind"], "unknown")
        self.assertEqual(calls.argument(self.fixture(), "00001005", "00003000", 8)["kind"], "unknown")

    def test_implicit_eax_clobber_is_not_skipped(self):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "LEA EAX,[EBP + -0xc]", "MUL ECX",
                     "PUSH EAX", "CALL 0x2000", "POP EBP", "RET"])
        rows[5].update(targets="00002000", flow="UNCONDITIONAL_CALL")
        self.assertEqual(calls.argument(rows, "00001005", "00002000", 4)["kind"], "unknown")

    def test_partial_push_and_duplicate_instruction_do_not_count_as_argument_words(self):
        rows = self.fixture()
        rows[4]["instruction"] = "PUSH AX"
        self.assertEqual(calls.argument(rows, "00001005", "00002000", 8)["kind"], "unknown")
        rows = self.fixture()
        self.assertEqual(calls.argument(rows + [rows[2]], "00001005", "00002000", 8)["kind"], "unknown")

    def test_write_after_push_cannot_be_skipped(self):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "PUSH 0x0", "MOV dword ptr [ESP],EAX",
                     "CALL 0x2000", "POP EBP", "RET"])
        rows[4].update(targets="00002000", flow="UNCONDITIONAL_CALL")
        self.assertEqual(calls.argument(rows, "00001004", "00002000", 4)["kind"], "unknown")

    def test_fixed_frame_write_may_cross_only_independently_disjoint_outgoing_word(self):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "SUB ESP,0x20", "LEA EAX,[EBP + -0x4]",
                     "PUSH EAX", "MOV dword ptr [EBP + -0x4],0x0", "CALL 0x2000",
                     "ADD ESP,0x4", "MOV ESP,EBP", "POP EBP", "RET"])
        rows[6].update(targets="00002000", flow="UNCONDITIONAL_CALL")
        self.assertEqual(calls.argument(rows, "00001006", "00002000", 4)["kind"], "unknown")
        checked = calls.argument(rows, "00001006", "00002000", 4, disjoint_frame_writes=True)
        self.assertEqual((checked["kind"], checked["offset"]), ("stack_address", "-4"))
        self.assertIn("00001005:-8/4:argument=-40/4", checked["reason"])
        for instruction in ("MOV dword ptr [ESP],0x0", "MOV byte ptr [ESP + 0x3],0x0",
                            "MOV dword ptr [EBP + -0x24],0x0", "MOV dword ptr [EBP + 0xffffffdc],0x0",
                            "MOV dword ptr [ECX],0x0"):
            changed = [dict(r) for r in rows]
            changed[5]["instruction"] = instruction
            self.assertEqual(calls.argument(changed, "00001006", "00002000", 4,
                                           disjoint_frame_writes=True)["kind"], "unknown", instruction)
        changed = [dict(r) for r in rows]
        changed[2]["instruction"] = "SUB ESP,ECX"
        self.assertEqual(calls.argument(changed, "00001006", "00002000", 4,
                                       disjoint_frame_writes=True)["kind"], "unknown")


if __name__ == "__main__":
    unittest.main()
