from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import st_library_output_effects as output
from test_st_x86_memory_effects import code
from test_st_x86_forwarding import row
import test_st_x86_return_roles as return_fixtures


def wrapper(address, target):
    texts = ["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0xc]", "PUSH EAX",
             "MOV EAX,dword ptr [EBP + 0x8]", "PUSH EAX", f"CALL 0x{target:x}",
             "POP EBP", "RET 0x8"]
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
        queue = [dict(id="diagnostic", origin="compiler_diagnostic", function="00001000", direct_callees="", producer_callees="",
                      forwarded_callees="", category="output_buffer_indirection")]
        return rows, queue

    def test_review_counts_follow_explicit_origin_not_an_identifier_prefix(self):
        for identifier, origin, proof_id, counts in (
                ("epoch-view:retained", "source_representation", "old-proof", (0, 1)),
                ("view:not-a-representation", "compiler_diagnostic", "", (1, 0))):
            rows, queue = self.fixture()
            queue[0].update(id=identifier, origin=origin, proof_id=proof_id)
            facts = output.infer(rows, queue)
            self.assertEqual(facts["review.tsv"][0]["proof_id"], proof_id)
            with tempfile.TemporaryDirectory() as temp, patch.object(output, "derive", return_value=facts):
                (Path(temp) / "boundary_audit").mkdir()
                (Path(temp) / "boundary_audit/manifest.json").write_text("{}\n")
                summary = output.render(Path(temp), Path(temp), Path(temp) / "result")
            self.assertEqual((summary["diagnostic_rows"], summary["representation_obligations"]), counts)

    def test_unknown_origin_and_missing_or_invented_proof_refuse(self):
        for origin, proof in ((None, ""), ("invented", ""), ("source_representation", ""),
                              ("compiler_diagnostic", "not-a-diagnostic-proof")):
            rows, queue = self.fixture()
            queue[0].update(origin=origin, proof_id=proof)
            with self.assertRaises(output.link.InventoryError):
                output.infer(rows, queue)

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

    def test_output_extent_forwarding_retains_value_and_lifetime_obligations(self):
        _, queue = self.fixture()
        rows = [dict(function="00001000", **r) for r in code([
            "PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]",
            "MOV ECX,dword ptr [EBP + 0xc]", "MOV dword ptr [ECX],0x0",
            "MOV dword ptr [EAX],ECX", "XOR EAX,EAX", "POP EBP", "RET 0x8"])]
        rows += wrapper(0x2000, 0x1000) + wrapper(0x3000, 0x2000)
        result = output.infer(rows, queue)
        leaf = [r for r in result["word_outputs.tsv"] if r["status"] == "proved_word_output_extent"]
        self.assertEqual([(r["function"], r["stack_offset"], r["width"]) for r in leaf],
                         [("00001000", 4, 4)])
        self.assertEqual([(r["function"], r["root"], r["root_stack_offset"]) for r in
                          result["forwarded_word_outputs.tsv"]],
                         [("00002000", "00001000", 4), ("00003000", "00001000", 4)])
        self.assertTrue(all(r["status"] == "review" for r in result["review.tsv"]))
        self.assertEqual(result, output.infer(list(reversed(rows)), queue))
        # An output pointer reused as two callee arguments has coupled/aliasing
        # effects, even though the original wrapper transport itself is exact.
        changed = [dict(r) for r in rows]
        next(r for r in changed if r["address"] == "00002004")["instruction"] = "MOV EAX,dword ptr [EBP + 0xc]"
        self.assertEqual(output.infer(changed, queue)["forwarded_word_outputs.tsv"], [])

    def test_recursive_pointer_role_and_callee_cleaned_wrapper_are_audit_only(self):
        leaf = [dict(function="00001000", **r) for r in return_fixtures.ReturnRoleTests().recursive()]
        texts = ["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]", "PUSH EAX",
                 "CALL 0x1000", "POP EBP", "RET 0x4"]
        wrapper_rows = [dict(function="00002000", **row(f"{0x2000+i:08X}", text,
                        f"{0x2001+i:08X}" if i < 6 else "")) for i, text in enumerate(texts)]
        wrapper_rows[4].update(targets="00001000", flow="UNCONDITIONAL_CALL")
        queue = [dict(id="debt", origin="compiler_diagnostic", function="00002000", category="local_value_domain",
                      direct_callees="00001000")]
        result = output.infer(leaf + wrapper_rows, queue)
        self.assertEqual(result["forwarded_return_roles.tsv"][0]["root"], "00001000")
        self.assertEqual(result["forwarded_return_roles.tsv"][0]["callee_cleanup"], 4)
        review = result["review.tsv"][0]
        self.assertEqual(review["status"], "review")
        self.assertIn("pointee/caller ABI and local lifetime remain unproved", review["reason"])
        self.assertEqual(output.infer(list(reversed(leaf + wrapper_rows)), queue), result)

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

    def test_returned_pointer_argument_inspects_callee_without_copying_a_type(self):
        root = [dict(function="00001000", **r) for r in return_fixtures.ReturnRoleTests().recursive()]
        texts = ["CALL 0x1000", "PUSH EAX", "CALL 0x3000", "RET"]
        caller = [dict(function="00002000", **row(f"{0x2000+i:08X}", text,
                         f"{0x2001+i:08X}" if i < 3 else "")) for i, text in enumerate(texts)]
        caller[0].update(targets="00001000", flow="UNCONDITIONAL_CALL")
        caller[2].update(targets="00003000", flow="UNCONDITIONAL_CALL")
        texts = ["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]",
                 "MOV EAX,dword ptr [EAX + 0x8]", "POP EBP", "RET 0x4"]
        callee = [dict(function="00003000", **row(f"{0x3000+i:08X}", text,
                         f"{0x3001+i:08X}" if i < 5 else "")) for i, text in enumerate(texts)]
        queue = [dict(id="debt", origin="compiler_diagnostic", function="00001000", category="local_value_domain")]
        result = output.infer(root + caller + callee, queue,
                              {"00003000": {"00002000", "00004000"}}, [])
        entry = result["consumer_parameters.tsv"][0]
        self.assertEqual((entry["function"], entry["storage"], entry["load"]),
                         ("00003000", "stack:4", "00003002"))
        self.assertEqual(entry["status"], "pointer_use_in_closed_slice")
        self.assertEqual(entry["cleanup"], 4)
        edge = result["consumer_parameter_edges.tsv"][0]
        self.assertEqual((edge["anchor"], edge["push"], edge["load"]),
                         ("00002002", "00002001", "00003002"))
        self.assertEqual(result["consumer_parameter_coverage.tsv"][0]["missing_callers"], "00004000")
        self.assertEqual(result["review.tsv"][0]["status"], "review")
        frame = next(r for r in result["frame_contracts.tsv"] if r["function"] == "00003000")
        self.assertEqual(frame["status"], "proved_frame_contract")
        frontier = next(r for r in result["call_frame_boundaries.tsv"] if r["consumer"] == "00003000")
        self.assertEqual(frontier["frame_status"], "proved_frame_contract")
        self.assertEqual(frontier["status"], "review")
        self.assertEqual(frontier["no_implicit_inputs"], "EAX|EBX|EDI|ESI")
        self.assertEqual({r["register"] for r in result["entry_register_contracts.tsv"]
                          if r["function"] == "00003000"}, {"EAX", "EBX", "ESI", "EDI"})
        self.assertTrue(any(r["anchor"] == "00002002" for r in result["return_frontiers.tsv"]))
        self.assertEqual(result, output.infer(list(reversed(root + caller + callee)), queue,
                                             {"00003000": {"00002000", "00004000"}}, []))


if __name__ == "__main__":
    unittest.main()
