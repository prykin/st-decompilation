import unittest

import st_x86_terminal_outputs as terminal
from test_st_x86_memory_effects import code


class TerminalOutputTests(unittest.TestCase):
    def fixture(self, before=(), after=()):
        return code(["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]",
                     *before, "MOV EDX,dword ptr [ECX]", "MOV dword ptr [EAX],EDX",
                     *after, "XOR EAX,EAX", "POP EBP", "RET 0x4"])

    def test_exact_terminal_write_does_not_infer_a_public_pointee(self):
        rows = self.fixture()
        proof = terminal.prove("00001000", rows, 4)
        self.assertEqual(proof["status"], "proved_terminal_word_output")
        self.assertEqual((proof["store"], proof["commit_return"]), ("00001004", "0x00000000"))
        self.assertIn("not a caller adapter", proof["reason"])
        self.assertEqual(proof, terminal.prove("00001000", list(reversed(rows)), 4))

    def test_post_write_reads_stores_calls_and_flags_refuse_delayed_commit(self):
        for after in (("MOV ECX,dword ptr [EDX]",), ("MOV dword ptr [ECX],0x0",),
                      ("CALL ECX",), ("CMP ECX,0x0",)):
            self.assertEqual(terminal.prove("00001000", self.fixture(after=after), 4)["status"], "review")

    def test_identity_comparison_cannot_be_replaced_by_a_scratch_address(self):
        rows = self.fixture(before=["CMP EAX,ECX", "JZ 0x1005"])
        rows[4].update(targets="00001005", flow="CONDITIONAL_JUMP")
        p = terminal.prove("00001000", rows, 4)
        self.assertEqual(p["status"], "review")
        self.assertIn("identity-sensitive", p["reason"])

    def test_nonzero_write_return_and_multiple_writes_refuse(self):
        rows = self.fixture()
        rows[5].update(instruction="MOV EAX,0x7", mnemonic="MOV")
        self.assertEqual(terminal.prove("00001000", rows, 4)["status"], "review")
        rows = self.fixture(before=["MOV dword ptr [EAX],0x0"])
        self.assertEqual(terminal.prove("00001000", rows, 4)["status"], "review")


if __name__ == "__main__":
    unittest.main()
