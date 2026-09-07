import copy
import unittest

from st_x86_virtual_tails import virtual_tail


def code():
    return [dict(address="00001000", length="2", mnemonic="MOV", instruction="MOV EAX,dword ptr [ECX]",
                 flow="FALL_THROUGH", fallthrough="00001002", targets=""),
            dict(address="00001002", length="3", mnemonic="JMP", instruction="JMP dword ptr [EAX + 0x4]",
                 flow="COMPUTED_JUMP", fallthrough="", targets="")]


class VirtualTailTests(unittest.TestCase):
    def test_exact_transfer_does_not_invent_a_return_or_prototype(self):
        proof = virtual_tail("00001000", code())
        self.assertEqual(proof["slot_offset"], 4)
        self.assertEqual(proof["receiver"], "ECX:4")
        self.assertFalse(proof["abi_accepted"])
        self.assertNotIn("return_type", proof)
        self.assertNotIn("calling_convention", proof)

    def test_other_volatile_register_and_zero_slot(self):
        rows = code()
        rows[0]["instruction"] = "MOV EDX,dword ptr [ECX]"
        rows[1]["instruction"] = "JMP dword ptr [EDX]"
        proof = virtual_tail("00001000", rows)
        self.assertEqual(proof["slot_offset"], 0)
        self.assertEqual(proof["clobbers"], "EDX:4")

    def test_receiver_adjustment_partial_width_or_preserved_register_refused(self):
        for spelling in ("MOV ECX,dword ptr [ECX]", "MOV EBX,dword ptr [ECX]",
                         "MOV EAX,dword ptr [ECX + 0x4]", "MOV AX,word ptr [ECX]",
                         "MOV EAX,ECX", "MOV EAX,dword ptr [EDX]"):
            rows = code(); rows[0]["instruction"] = spelling
            self.assertIsNone(virtual_tail("00001000", rows), spelling)

    def test_nonterminal_and_foreign_target_refused(self):
        for spelling in ("JMP dword ptr [EDX + 0x4]", "JMP dword ptr [EAX + 0x2]",
                         "JMP dword ptr [EAX + -0x4]", "JMP word ptr [EAX + 0x4]",
                         "JMP 0x00002000", "JMP dword ptr [EAX + 0x80000000]"):
            rows = code(); rows[1]["instruction"] = spelling
            self.assertIsNone(virtual_tail("00001000", rows), spelling)

    def test_exact_cfg_and_complete_body_required(self):
        for index, key, value in ((0, "targets", "00002000"), (0, "fallthrough", "00001003"),
                                  (0, "length", "3"), (1, "fallthrough", "00001005"),
                                  (1, "targets", "00002000"), (1, "flow", "UNCONDITIONAL_JUMP")):
            rows = code(); rows[index][key] = value
            self.assertIsNone(virtual_tail("00001000", rows))
        self.assertIsNone(virtual_tail("00001000", code() + [copy.deepcopy(code()[1])]))
        self.assertIsNone(virtual_tail("00001001", code()))


if __name__ == "__main__":
    unittest.main()
