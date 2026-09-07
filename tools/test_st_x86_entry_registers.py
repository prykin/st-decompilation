import unittest

from st_x86_entry_registers import infer
from st_x86_frame_contracts import infer as frames
from test_st_x86_frame_contracts import program, LEAF, RECURSIVE


class EntryRegisterTests(unittest.TestCase):
    def proof(self, lines):
        machine = {"00001000": program(lines)}
        return {p["register"]: p for p in infer(machine, frames(machine))}

    def test_saved_nonvolatile_state_is_not_a_hidden_parameter(self):
        result = self.proof(LEAF)
        self.assertEqual(set(result), {"EAX", "EBX", "ESI", "EDI"})
        self.assertEqual(result["EBX"]["saved_pushes"], "00001002")

    def test_semantic_read_or_partial_upper_bits_prevent_eax_proof(self):
        for text in ("MOV DL,AL", "MOV AL,0x0", "TEST EAX,EAX", "MOV ECX,dword ptr [EAX]"):
            body = LEAF[:]; body[4] = text
            self.assertNotIn("EAX", self.proof(body), text)

    def test_recursive_prefix_definitions_are_independent_of_recursion(self):
        result = self.proof(RECURSIVE)
        self.assertIn("EAX", result)
        self.assertIn("ESI", result)
        # Untouched EBX/EDI reach self recursion before a definition. This
        # bounded bottom-up layer does not bootstrap that no-use claim.
        self.assertNotIn("EBX", result)

    def test_old_eax_return_and_private_saved_word_use_refused(self):
        self.assertNotIn("EAX", self.proof(["PUSH EBP", "MOV EBP,ESP", "POP EBP", "RET"]))
        for spelling in ("MOV EAX,dword ptr [EBP + -0x4]", "MOV CL,byte ptr [EBP + -0x3]",
                         "MOV AX,word ptr [EBP + -0x2]"):
            body = LEAF[:]; body[4] = spelling
            self.assertEqual(self.proof(body), {}, spelling)

    def test_both_branch_paths_must_kill_before_use(self):
        body = ["PUSH EBP", "MOV EBP,ESP", "TEST ECX,ECX", "JZ 0x00001005",
                "XOR EAX,EAX", "POP EBP", "RET"]
        self.assertNotIn("EAX", self.proof(body))

    def test_restoration_revives_original_incoming_value(self):
        body = ["PUSH EBP", "MOV EBP,ESP", "PUSH EBX", "XOR EBX,EBX",
                "POP EBX", "TEST EBX,EBX", "XOR EAX,EAX", "POP EBP", "RET"]
        self.assertNotIn("EBX", self.proof(body))
        body[5] = "NOP"
        self.assertIn("EBX", self.proof(body))


if __name__ == "__main__":
    unittest.main()
