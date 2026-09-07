import unittest

import st_x86_output_buffers as outputs
from test_st_x86_memory_effects import code


class OutputBufferTests(unittest.TestCase):
    def fixture(self, middle=()):
        return code(["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]",
                     *middle, "MOV EDX,dword ptr [ECX]", "MOV dword ptr [EAX],EDX",
                     "XOR EAX,EAX", "POP EBP", "RET 0x4"])

    def test_complete_cell_extent_does_not_claim_the_stored_word_is_a_pointer(self):
        rows = self.fixture()
        p = outputs.prove("00001000", rows, 4)
        self.assertEqual((p["status"], p["width"], p["stored_domains"]),
                         ("proved_word_output_extent", 4, "opaque_word"))
        self.assertIn("no output value type", p["reason"])
        self.assertEqual(outputs.prove("00001000", list(reversed(rows)), 4), p)

    def test_optional_write_does_not_kill_every_old_caller_lifetime(self):
        rows = self.fixture(["TEST EAX,EAX", "JZ 0x1007"])
        rows[4].update(targets="00001007", flow="CONDITIONAL_JUMP")
        p = outputs.prove("00001000", rows, 4)
        self.assertEqual(p["status"], "proved_word_output_extent")
        self.assertEqual(p["write_guarantee"], "conditional_or_path_dependent")
        self.assertEqual(p["nonnull_write_returns"], "0x00000000")

    def test_conditional_status_proof_keeps_unwritten_error_and_unknown_paths(self):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]",
                     "CMP ECX,0x7", "JZ 0x100a", "MOV dword ptr [EAX],EDX",
                     "XOR EAX,EAX", "POP EBP", "RET 0x4", "NOP",
                     "MOV EAX,0xffffffff", "POP EBP", "RET 0x4"])
        rows[4].update(targets="0000100A", flow="CONDITIONAL_JUMP")
        p = outputs.prove("00001000", rows, 4)
        self.assertEqual(p["nonnull_write_returns"], "0x00000000")
        self.assertIn("0xffffffff:written=0", p["return_write_cases"])
        for instruction in ("MOV EAX,ECX", "XOR EAX,EAX"):
            changed = [dict(r) for r in rows]
            changed[10].update(instruction=instruction, mnemonic=instruction.split()[0])
            checked = outputs.prove("00001000", changed, 4)
            self.assertEqual(checked["status"], "proved_word_output_extent")
            self.assertEqual(checked["nonnull_write_returns"], "")

    def test_read_adjustment_partial_or_escaping_output_refuses(self):
        for middle in (("MOV EDX,dword ptr [EAX]",), ("ADD EAX,0x4",),
                       ("MOV EDX,EAX", "MOV dword ptr [ECX],EDX"), ("PUSH EAX",)):
            self.assertEqual(outputs.prove("00001000", self.fixture(middle), 4)["status"], "review")
        rows = self.fixture()
        for instruction in ("MOV word ptr [EAX],DX", "MOV dword ptr [EAX + 0x4],EDX"):
            changed = [dict(r) for r in rows]
            changed[4]["instruction"] = instruction
            self.assertEqual(outputs.prove("00001000", changed, 4)["status"], "review")

    def test_heap_reload_alias_is_retained_as_opaque(self):
        rows = self.fixture(["MOV EDX,dword ptr [ECX]", "MOV EDX,dword ptr [EDX]",
                             "MOV dword ptr [EBX],0x7"])
        p = outputs.prove("00001000", rows, 4)
        self.assertEqual(p["status"], "proved_word_output_extent")
        self.assertEqual(p["stored_domains"], "opaque_word")

    def test_incoming_slot_reuse_unknown_call_and_changed_cfg_refuse(self):
        for middle in (("MOV dword ptr [EBP + 0x8],ECX",), ("CALL EDX",), ("MUL ECX",)):
            self.assertEqual(outputs.prove("00001000", self.fixture(middle), 4)["status"], "review")
        rows = self.fixture()
        rows[3]["fallthrough"] = "00002000"
        self.assertEqual(outputs.prove("00001000", rows, 4)["status"], "review")
        self.assertEqual(outputs.prove("00001000", rows + [rows[0]], 4)["status"], "review")


if __name__ == "__main__":
    unittest.main()
