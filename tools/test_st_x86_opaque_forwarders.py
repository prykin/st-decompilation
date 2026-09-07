import unittest
from copy import deepcopy

from st_x86_opaque_forwarders import nullable_word_forwarder
from test_st_x86_forwarding import row


class OpaqueForwarderTests(unittest.TestCase):
    def fixture(self):
        texts = ["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]", "TEST EAX,EAX",
                 "JZ 0x00001008", "PUSH EAX", "CALL 0x00002000", "ADD ESP,0x4", "POP EBP", "RET 0x4"]
        code = [row(f"{0x1000 + i:08X}", text, f"{0x1001 + i:08X}" if i < 9 else "", "",
                    "FALL_THROUGH" if i < 9 else "TERMINATOR") for i, text in enumerate(texts)]
        code[4].update(flow="CONDITIONAL_JUMP", targets="00001008")
        code[6].update(flow="UNCONDITIONAL_CALL", targets="00002000")
        return {"00001000": code,
                "00002000": [row("00002000", "JMP 0x00003000", "", "00003000", "UNCONDITIONAL_JUMP")],
                "00003000": [row("00003000", "PUSH EBP", "00003001", "", "FALL_THROUGH"),
                             row("00003001", "POP EBP", "00003002", "", "FALL_THROUGH"),
                             row("00003002", "RET", "", "", "TERMINATOR")]}

    def test_exact_word_only_not_pointer_or_return_inference(self):
        proof = nullable_word_forwarder("00001000", self.fixture())
        self.assertEqual(proof["target"], "00003000")
        self.assertEqual(proof["thunk_chain"], ["00002000"])
        self.assertEqual(proof["status"], "proved_nullable_word_forwarding_only")
        self.assertNotIn("proposed_type", proof)

    def test_partial_reused_or_adjusted_incoming_is_refused(self):
        for index, text in ((2, "MOV AX,word ptr [EBP + 0x8]"), (2, "MOV EAX,dword ptr [EBP + 0xc]"),
                            (3, "ADD EAX,0x4"), (5, "PUSH ECX"), (7, "ADD ESP,0x8")):
            code = self.fixture()
            code["00001000"][index].update(instruction=text, mnemonic=text.split()[0])
            self.assertIsNone(nullable_word_forwarder("00001000", code))

    def test_missing_and_competing_machine_edges_refused(self):
        for index, field, value in ((4, "targets", "00001009"), (4, "instruction", "JZ 0x00001009"),
                                    (0, "targets", "00001008"), (5, "fallthrough", "00001007"),
                                    (6, "flow", "COMPUTED_CALL")):
            code = self.fixture()
            code["00001000"][index][field] = value
            self.assertIsNone(nullable_word_forwarder("00001000", code))

    def test_open_or_cyclic_thunk_and_double_cleanup_refused(self):
        code = self.fixture()
        for destination in ("00004000", "00002000", "00001000"):
            changed = deepcopy(code)
            changed["00002000"][0].update(targets=destination, instruction="JMP 0x" + destination.lower())
            self.assertIsNone(nullable_word_forwarder("00001000", changed))
        code["00003000"][-1]["instruction"] = "RET 0x4"
        self.assertIsNone(nullable_word_forwarder("00001000", code))


if __name__ == "__main__":
    unittest.main()
