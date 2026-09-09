from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

import st_library_boundary as boundary


class BoundaryTests(unittest.TestCase):
    def test_retired_epoch_view_keeps_callers_without_any_compiler_diagnostic(self):
        facts = SimpleNamespace(ins={}, tokens=defaultdict(list), defs={})
        facts.ins["00001000", "00001010"] = self.instruction("00001010", "CALL", "0x2000", "UNCONDITIONAL_CALL", targets="00002000")
        facts.tokens["00001000", 1] = [dict(anchor="00001010", opcode="CALL", node="word", type="/void *")]
        epoch = dict(compiler_control_word_alias_transitions=[dict(address="00001000", anchor="00001010",
                     kind="word_alias_argument", proof_id="retained", status="resolved_in_projection_only")])
        def read(path):
            if path.name in {"diagnostics.tsv", "storage_views.tsv"}:
                return []
            if path.name == "inspect_functions.tsv":
                return [dict(address=a) for a in ("00001000", "00002000")]
            if path.name == "instructions.tsv":
                return [dict(function=a) for a in ("00001000", "00002000")]
            raise AssertionError(path)
        functions = [dict(address="00001000", callers=[]), dict(address="00002000", callers=["00003000"])]
        with patch.object(boundary.bp, "verify_debt"), patch.object(boundary.views, "Facts", return_value=facts), \
                patch.object(boundary.views, "boundary_review", return_value=[]), \
                patch.object(boundary, "validated_epoch", return_value=epoch), \
                patch.object(boundary.link, "read_tsv", side_effect=read), \
                patch.object(boundary.link, "read_json", return_value=functions), \
                patch.object(boundary.forwarding, "linear_wrapper", return_value=None):
            row, = boundary.discovery(Path("repo"), Path("scope"))
        self.assertEqual(row["recorded_required_callers"], "00003000")
        self.assertEqual(row["missing_machine_callers"], "00003000")
        self.assertEqual((row["status"], row["automatic_apply"]), ("review", 0))

    def test_signed_word_views_keep_separate_assignment_and_callee_review_roots(self):
        facts = SimpleNamespace(ins={}, tokens=defaultdict(list))
        facts.ins["00001000", "00001010"] = self.instruction("00001010", "LEA", "EAX,[EDI + 0x30]", "FALL_THROUGH")
        facts.tokens["00001000", 1] = [dict(anchor="00001010", opcode="PTRSUB")]
        proof = dict(address="00001000", anchor="00001010", line="1", kind="word_alias_assignment",
                     id="recipe", width="4", offset="48", storage="/Owner::cell", status="apply")
        row, = boundary.representation_obligations(facts, [proof])
        self.assertEqual((row["direct_callees"], row["status"], row["automatic_apply"]), ("", "review", 0))
        self.assertEqual(boundary.classify(row)[0], "corresponding_word_view")
        with self.assertRaises(boundary.link.InventoryError):
            boundary.representation_obligations(facts, [proof, proof])

    def test_neutral_argument_obligation_is_per_physical_slot_not_per_line(self):
        facts = SimpleNamespace(ins={}, tokens=defaultdict(list))
        facts.ins["00001000", "00001010"] = self.instruction("00001010", "CALL", "0x2000", "UNCONDITIONAL_CALL", targets="00002000")
        facts.tokens["00001000", 1] = [dict(anchor="00001010", opcode="CALL")]
        proof = dict(address="00001000", anchor="00001010", line="1", kind="stack_address_word_argument",
                     id="recipe", width="4", offset="4", status="apply")
        rows = boundary.representation_obligations(facts, [proof, dict(proof, id="other", offset="8")])
        self.assertEqual(len({r["id"] for r in rows}), 2)
        self.assertTrue(all(boundary.classify(r)[0] == "array_argument_domain" for r in rows))
        self.assertTrue(all(r["status"] == "review" and r["automatic_apply"] == 0 for r in rows))

    def test_compiler_free_transport_keeps_address_stable_review_obligation(self):
        facts = SimpleNamespace(ins={}, tokens=defaultdict(list))
        facts.ins["00001000", "00001010"] = self.instruction(
            "00001010", "CALL", "0x2000", "UNCONDITIONAL_CALL", targets="00002000")
        token = dict(anchor="00001010", opcode="CALL", node="register:0:4", type="/int")
        facts.tokens["00001000", 1] = [token]
        proof = dict(address="00001000", anchor="00001010", line="1", kind="terminal_word_output",
                     id="recipe", width="4", status="apply")
        row, = boundary.representation_obligations(facts, [proof])
        self.assertEqual(row["direct_callees"], "00002000")
        self.assertEqual(row["origin"], "source_representation")
        self.assertEqual(row["diagnostic_id"], "")
        self.assertEqual((row["status"], row["automatic_apply"]), ("review", 0))
        facts.tokens["00001000", 2] = [token]
        moved, = boundary.representation_obligations(facts, [dict(proof, id="new-recipe", line="2")])
        self.assertEqual(moved["id"], row["id"])
        for change in (dict(width="2"), dict(anchor="00001011"), dict(line="3")):
            with self.assertRaises(boundary.link.InventoryError):
                boundary.representation_obligations(facts, [dict(proof, **change)])
        with self.assertRaises(boundary.link.InventoryError):
            boundary.representation_obligations(facts, [proof, proof])
        facts.ins["00001000", "00001010"]["instruction"] = "CALL EAX"
        with self.assertRaises(boundary.link.InventoryError):
            boundary.representation_obligations(facts, [proof])
        self.assertEqual(boundary.representation_obligations(facts, [dict(proof, status="review")]), [])

    def test_pointer_word_store_review_survives_without_inventing_a_callee(self):
        facts = SimpleNamespace(ins={}, tokens=defaultdict(list))
        facts.ins["00001000", "00001010"] = self.instruction("00001010", "MOV", "dword ptr [ECX],EAX")
        facts.tokens["00001000", 1] = [dict(anchor="00001010", opcode="STORE", node="register:0:4")]
        proof = dict(address="00001000", anchor="00001010", line="1", kind="pointer_word_store",
                     id="recipe", width="4", status="apply")
        row, = boundary.representation_obligations(facts, [proof])
        self.assertEqual(row["direct_callees"], "")
        self.assertEqual(boundary.classify(row)[0], "owner_field_pointer_role")
        self.assertEqual(row["observed_domains"], "")

    def test_discovery_revisits_newly_inspected_sibling_and_its_callers(self):
        parent = Path("scope")
        initial, expanded = parent / "machine", Path("iteration/machine")
        graph = {"wrapper": "leaf", "sibling": "leaf"}
        functions = [dict(address="wrapper", callers=["caller1"]),
                     dict(address="leaf", callers=["wrapper", "sibling"]),
                     dict(address="sibling", callers=["caller2"])]
        def read(path):
            if path == parent / "breakpoint_debt/diagnostics.tsv":
                return [dict(address="owner", line="1", severity="error", kind="type", message="debt")]
            if path == parent / "inspect_functions.tsv":
                return [dict(address=a) for a in ("owner", "wrapper", "leaf")]
            if path == parent / "breakpoint_view/storage_views.tsv":
                return []
            if path.name == "instructions.tsv":
                return [dict(function=a) for a in (("wrapper", "leaf") if path.parent == initial
                                                   else ("wrapper", "leaf", "sibling", "caller1"))]
            raise AssertionError(path)
        row = dict(id="debt", address="owner", line="1", direct_callees="wrapper")
        facts = SimpleNamespace(tokens=defaultdict(list), defs={})
        with patch.object(boundary.bp, "verify_debt"), patch.object(boundary.views, "Facts", return_value=facts), \
                patch.object(boundary.views, "boundary_review", side_effect=lambda *args: [dict(row)]), \
                patch.object(boundary.link, "read_tsv", side_effect=read), \
                patch.object(boundary.link, "read_json", return_value=functions), \
                patch.object(boundary.forwarding, "linear_wrapper",
                             side_effect=lambda a, _, machine=None: dict(target=graph[a]) if a in graph else None):
            first = boundary.discovery(Path("repo"), parent)[0]
            final = boundary.discovery(Path("repo"), parent, expanded)[0]
            self.assertNotIn("caller2", first["recorded_required_callers"].split("|"))
            self.assertIn("caller2", final["recorded_required_callers"].split("|"))
            self.assertEqual(final["forwarding_callers"], "sibling|wrapper")
            self.assertEqual(final, boundary.discovery(Path("repo"), parent, expanded)[0])

    def test_extension_requires_every_plan_payload_to_be_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan, output = Path(tmp) / "plan", Path(tmp) / "next"
            plan.mkdir()
            output.mkdir()
            names = (*boundary.scope.PLAN_FILES, "caller_reasons.tsv", "discovery.tsv")
            for name in names:
                (plan / name).write_text("fixed\n")
                (output / name).write_text("fixed\n")
            with patch.object(boundary, "validate_iteration") as checked, patch.object(boundary, "expanded_plan"):
                self.assertTrue(boundary.extend_plan(Path(tmp), Path(tmp), plan, Path(tmp), output))
                checked.assert_called_once()
                (output / "discovery.tsv").write_text("new wrapper\n")
                self.assertFalse(boundary.extend_plan(Path(tmp), Path(tmp), plan, Path(tmp), output))

    def test_forwarding_inspection_includes_sibling_without_diagnostic(self):
        graph = {"A": "leaf", "B": "leaf", "C": "B", "D": "unrelated"}
        with patch.object(boundary.forwarding, "linear_wrapper",
                          side_effect=lambda at, _, machine=None: {"target": graph[at]} if at in graph else None):
            machine = {at: [] for at in (*graph, "leaf", "unrelated")}
            self.assertEqual(boundary.forwarding_closure({"A"}, machine),
                             (["B", "leaf"], ["A", "B", "C"]))
            self.assertEqual(boundary.forwarding_closure({"A"}, dict(reversed(list(machine.items())))),
                             boundary.forwarding_closure({"A"}, machine))

    def test_unrooted_wrapper_cycle_and_ordinary_call_do_not_expand(self):
        graph = {"A": "leaf", "cycle1": "cycle2", "cycle2": "cycle1"}
        with patch.object(boundary.forwarding, "linear_wrapper",
                          side_effect=lambda at, _, machine=None: {"target": graph[at]} if at in graph else None):
            self.assertEqual(boundary.forwarding_closure({"A"}, {at: [] for at in (*graph, "ordinary")}),
                             (["leaf"], ["A"]))

    def instruction(self, at, mnemonic, operands, flow="FALL_THROUGH", fallthrough="", targets=""):
        return dict(address=at, mnemonic=mnemonic, instruction=mnemonic + (" " + operands if operands else ""),
                    flow=flow, fallthrough=fallthrough, targets=targets, length="1")

    def test_parameter_access_width_is_not_a_parameter_type(self):
        rows = boundary.parameter_accesses("00001000", [
            self.instruction("00001010", "MOV", "EAX,dword ptr [EBP + 0xc]"),
            self.instruction("00001020", "MOV", "word ptr [EBP + 0xc],AX"),
            self.instruction("00001030", "LEA", "ECX,[EBP + 0xc]")])
        self.assertEqual([r["width"] for r in rows], [4, 2, 0])
        self.assertEqual([r["operation"] for r in rows], ["read", "write_or_read_modify_write", "address"])
        self.assertTrue(all(r["entry_type_proved"] == 0 for r in rows))

    def test_reject_indexed_frame_and_negative_local_as_incoming_parameter(self):
        rows = boundary.parameter_accesses("00001000", [
            self.instruction("00001010", "MOV", "EAX,dword ptr [EBP + EDX*0x4 + 0xc]"),
            self.instruction("00001020", "MOV", "EAX,dword ptr [EBP + -0x4]"),
            self.instruction("00001030", "MOV", "EAX,EBP")])
        self.assertEqual(rows, [])

    def test_indirect_branch_does_not_overwrite_its_parameter(self):
        rows = boundary.parameter_accesses("00001000", [self.instruction("00001010", "JMP", "dword ptr [EBP + 0x8]")])
        self.assertEqual(rows[0]["operation"], "read")

    def test_only_independently_proved_breakpoint_continuations_close_cfg(self):
        ins = [self.instruction("00001000", "INT3", "", "TERMINATOR"),
               self.instruction("00001001", "RET", "0x4", "TERMINATOR")]
        self.assertFalse(boundary.machine_cfg("00001000", ins, {})["complete"])
        result = boundary.machine_cfg("00001000", ins, {("00001000", "00001000"): "00001001"})
        self.assertTrue(result["complete"])
        self.assertEqual(result["cleanup_bytes"], 4)
        self.assertEqual(ins[0]["fallthrough"], "")

    def test_computed_frontier_is_not_closed_by_inspection_coverage(self):
        ins = [self.instruction("00001000", "JMP", "EAX", "COMPUTED_JUMP", targets="00001001"),
               self.instruction("00001001", "RET", "", "TERMINATOR")]
        self.assertFalse(boundary.machine_cfg("00001000", ins, {})["complete"])

    def test_computed_call_reference_is_not_an_exact_direct_call(self):
        direct = self.instruction("00001000", "CALL", "0x2000", "UNCONDITIONAL_CALL", targets="00002000")
        self.assertTrue(boundary.exact_direct_call(direct, "00002000"))
        direct.update(instruction="CALL EAX", flow="COMPUTED_CALL")
        self.assertFalse(boundary.exact_direct_call(direct, "00002000"))
        direct.update(flow="UNCONDITIONAL_CALL", targets="00002000|00003000")
        self.assertFalse(boundary.exact_direct_call(direct, "00002000"))

    def facts(self):
        return SimpleNamespace(defs={}, ins={})

    def test_ssa_producer_is_found_across_copy_not_statement_proximity(self):
        f = self.facts()
        f.defs["00001000", "unique:1:4"] = dict(opcode="CAST", anchor="00001030", args=["register:0:4@00001020:1"])
        f.defs["00001000", "register:0:4@00001020:1"] = dict(opcode="CALL", anchor="00001020", args=["ram:2000:4"])
        f.ins["00001000", "00001020"] = self.instruction("00001020", "CALL", "0x2000", targets="00002000")
        calls, stops = boundary.producer_boundaries(f, "00001000", ["unique:1:4"])
        self.assertEqual(calls, [("00001020", "00002000")])
        self.assertEqual(stops, [])

    def test_no_producer_through_load_arithmetic_or_partial_view(self):
        for opcode, node in (("LOAD", "unique:1:4"), ("INT_ADD", "unique:1:4"), ("CAST", "unique:1:2")):
            f = self.facts()
            f.defs["00001000", node] = dict(opcode=opcode, anchor="00001020", args=["register:0:4"])
            calls, stops = boundary.producer_boundaries(f, "00001000", [node])
            self.assertEqual(calls, [])
            self.assertTrue(stops)

    def test_phi_does_not_select_one_convenient_producer(self):
        f = self.facts()
        f.defs["00001000", "unique:1:4"] = dict(opcode="MULTIEQUAL", anchor="00001030", args=["unique:2:4", "unique:3:4"])
        for node, at, target in (("unique:2:4", "00001010", "00002000"), ("unique:3:4", "00001020", "00003000")):
            f.defs["00001000", node] = dict(opcode="CALL", anchor=at, args=[])
            f.ins["00001000", at] = self.instruction(at, "CALL", target, targets=target)
        self.assertEqual(len(boundary.producer_boundaries(f, "00001000", ["unique:1:4"])[0]), 2)

    def test_diagnostics_classify_obligations_not_apply_types(self):
        category, reason = boundary.classify(dict(kind="call_argument_type", message="cannot pass undefined4 ** to undefined4 *"))
        self.assertEqual(category, "output_buffer_indirection")
        self.assertIn("every caller", reason)
        category, _ = boundary.classify(dict(kind="assignment_type", message="assigning to STMessage * from incompatible type 'void *'"))
        self.assertEqual(category, "heterogeneous_payload_view")

    def test_runner_uses_current_script_and_read_only_project(self):
        repo = Path(__file__).resolve().parents[1]
        self.assertIn('st_command_contract', (repo / "docker/run.sh").read_text())
        self.assertIn("library-boundary\t1\t1\tread", (repo / "docker/commands.tsv").read_text())
        wrapper = (repo / "docker/st-command.sh").read_text()
        self.assertIn("with_project_read_lock run_logged library-boundary", wrapper)
        command = wrapper.split("library_boundary() {", 1)[1].split("\n}\n", 1)[0]
        self.assertIn("-noanalysis -readOnly", command)
        self.assertIn('[[ "$before" == "$after" ]]', command)
        self.assertIn('iteration<8', command)
        self.assertIn('st_library_boundary.py" extend', command)
        self.assertIn('(( status == 3 ))', command)
        self.assertIn('(( settled == 1 ))', command)


if __name__ == "__main__":
    unittest.main()
