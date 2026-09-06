from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import st_library_output_effects as output
from test_st_x86_memory_effects import code
from test_st_x86_forwarding import row


def wrapper(address, target):
    texts = ["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0xc]", "PUSH EAX",
             "MOV EAX,dword ptr [EBP + 0x8]", "PUSH EAX", f"CALL 0x{target:x}",
             "ADD ESP,0x8", "POP EBP", "RET 0x8"]
    rows = [dict(function=f"{address:08X}", **row(f"{address+i:08X}", text,
            f"{address+i+1:08X}" if i+1 < len(texts) else "")) for i, text in enumerate(texts)]
    rows[6].update(targets=f"{target:08X}", flow="UNCONDITIONAL_CALL")
    return rows


class LibraryOutputTests(unittest.TestCase):
    def fixture(self):
        rows = [dict(function="00001000", **r) for r in code([
            "PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]",
            "MOV ECX,dword ptr [EBP + 0xc]", "MOV dword ptr [ECX],0x0",
            "MOV dword ptr [EAX],ECX", "POP EBP", "RET 0x8"])]
        queue = [dict(id="diagnostic", function="00001000", direct_callees="", producer_callees="",
                      forwarded_callees="", category="output_buffer_indirection")]
        return rows, queue

    def test_diagnostic_is_discovery_not_mutation_or_type_evidence(self):
        rows, queue = self.fixture()
        result = output.infer(rows, queue)
        self.assertEqual(len(result["stores.tsv"]), 2)
        self.assertEqual(result["stores.tsv"][1]["domain"], "pointer_word")
        self.assertEqual(result["review.tsv"][0]["status"], "review")
        changed = deepcopy(queue)
        changed[0]["category"] = "arbitrary_nominal_compiler_type"
        self.assertEqual(output.infer(rows, changed)["stores.tsv"], result["stores.tsv"])

    def test_input_order_does_not_change_machine_effects(self):
        rows, queue = self.fixture()
        self.assertEqual(output.infer(rows, queue), output.infer(list(reversed(rows)), queue))

    def test_forwarding_closure_includes_wrappers_without_compiler_errors(self):
        rows, queue = self.fixture()
        rows += wrapper(0x2000, 0x1000) + wrapper(0x3000, 0x2000)
        result = output.infer(rows, queue, {"00001000": {"00002000"}, "00002000": {"00003000"},
                                            "00003000": {"00004000"}})
        self.assertEqual({r["function"] for r in result["forwarding.tsv"]}, {"00002000", "00003000"})
        self.assertEqual({r["store_function"] for r in result["forwarding.tsv"]}, {"00001000"})
        coverage = {r["function"]: r for r in result["caller_coverage.tsv"]}
        self.assertEqual(coverage["00001000"]["status"], "recorded_covered")
        self.assertEqual(coverage["00003000"]["missing_callers"], "00004000")
        self.assertEqual(coverage["00003000"]["status"], "missing")
        self.assertEqual(output.infer(list(reversed(rows)), queue, {"00003000": {"00004000"}}),
                         output.infer(rows, queue, {"00003000": {"00004000"}}))

    def test_wrapper_cycle_without_leaf_evidence_does_not_bootstrap_itself(self):
        rows, queue = self.fixture()
        rows += wrapper(0x2000, 0x3000) + wrapper(0x3000, 0x2000)
        result = output.infer(rows, queue)
        self.assertEqual(result["forwarding.tsv"], [])
        self.assertTrue(all(r["status"] == "unavailable" for r in result["caller_coverage.tsv"]))

    def test_publication_seals_before_move_and_verification_rejects_tampering(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            parent = repo / "recovery/ST.exe/libraries/FIXTURE"
            (parent / "boundary_audit").mkdir(parents=True)
            (parent / "boundary_audit/manifest.json").write_text("{}\n")
            facts = output.infer(*self.fixture())
            with patch.object(output, "derive", return_value=facts):
                first = output.run(repo, parent, "publish")
                self.assertEqual(output.run(repo, parent, "verify"), first)
                original = output.reference.file_hashes(parent / "output_effect_audit")
                output.run(repo, parent, "publish")
                self.assertEqual(output.reference.file_hashes(parent / "output_effect_audit"), original)
                (parent / "output_effect_audit/stores.tsv").write_text("tampered\n")
                with self.assertRaises(output.link.InventoryError):
                    output.run(repo, parent, "verify")


if __name__ == "__main__":
    unittest.main()
