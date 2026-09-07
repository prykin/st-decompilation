import unittest

import st_x86_output_consumers as consumers
from test_st_x86_memory_effects import code


class OutputConsumerTests(unittest.TestCase):
    def extent(self):
        return dict(function="00002000", stack_offset=4, status="proved_word_output_extent",
                    offset=0, width=4, nonnull_write_returns="0x00000000")

    def fixture(self, after=()):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "SUB ESP,0x10", "LEA EAX,[EBP + -0x4]",
                     "PUSH EAX", "CALL 0x2000", "TEST EAX,EAX", "JNZ 0x1010", *after,
                     "MOV EDX,dword ptr [EBP + -0x4]", "MOV ECX,dword ptr [EDX]",
                     "MOV EDX,0x0", "MOV ESP,EBP", "POP EBP", "RET"])
        rows[5].update(targets="00002000", flow="UNCONDITIONAL_CALL")
        # A separate error return; no pointer/type claim on the skipped path.
        error = code(["RET"])[0]
        error.update(address="00001030")
        rows[7].update(instruction="JNZ 0x1030", targets="00001030", flow="CONDITIONAL_JUMP")
        return rows + [error]

    def analyze(self, rows, extent=None):
        return consumers.analyze("00001000", rows, "00001005", "00002000", extent or self.extent())

    def test_exact_guarded_reload_is_not_a_whole_lifetime_type(self):
        rows = self.fixture()
        p = self.analyze(rows)
        self.assertEqual((p["status"], p["stack_offset"], p["reloads"], p["pointer_reads"]),
                         ("guarded_reload_witnesses", -4, 1, 1))
        self.assertEqual(p["reads"][0]["load"], "00001008")
        self.assertIn("outside-guard", p["reason"])
        self.assertEqual(p, self.analyze(list(reversed(rows))))

    def test_return_guard_width_and_target_must_match(self):
        for instruction in ("TEST AL,AL", "CMP EAX,0x1", "MOV EAX,0x0"):
            rows = self.fixture()
            rows[6].update(instruction=instruction, mnemonic=instruction.split()[0])
            self.assertEqual(self.analyze(rows)["status"], "review")
        rows = self.fixture()
        rows[7]["instruction"] = "JNZ 0x1040"
        self.assertEqual(self.analyze(rows)["status"], "review")
        self.assertEqual(self.analyze(self.fixture(), dict(self.extent(), nonnull_write_returns=""))["status"], "review")

    def test_calls_alias_writes_partial_reads_and_addresses_stop_memory_provenance(self):
        for instruction in ("CALL EDX", "MOV dword ptr [ECX],0x0", "MOV word ptr [EBP + -0x4],0x0",
                            "MOV AX,word ptr [EBP + -0x4]", "LEA ECX,[EBP + -0x3]"):
            p = self.analyze(self.fixture([instruction]))
            self.assertEqual(p["reloads"], 0, instruction)
            self.assertTrue(p["frontiers"], instruction)

    def test_disjoint_stack_write_and_unrelated_read_preserve_only_this_path_witness(self):
        p = self.analyze(self.fixture(["MOV dword ptr [EBP + -0x8],0x0", "MOV EAX,dword ptr [ECX + 0x8]"]))
        self.assertEqual(p["reloads"], 1)
        self.assertIn("other aliases", p["reads"][0]["reason"])
        p = self.analyze(self.fixture(["MOV dword ptr [EBP + -0x4],0x0"]))
        self.assertEqual(p["reloads"], 0)

    def test_pointer_read_keeps_its_indirect_call_frontier(self):
        rows = self.fixture()
        rows[10].update(instruction="CALL ECX", mnemonic="CALL", flow="COMPUTED_CALL")
        p = self.analyze(rows)
        self.assertEqual(p["pointer_reads"], 1)
        self.assertTrue(any(r["kind"] == "call_boundary" for r in p["frontiers"]))


if __name__ == "__main__":
    unittest.main()
