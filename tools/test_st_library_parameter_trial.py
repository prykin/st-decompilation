from copy import deepcopy
import csv
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import st_library_parameter_trial as trial
import st_link_surface as link
import st_library_breakpoints as breakpoints
from test_st_x86_memory_effects import code
from test_st_x86_forwarding import row


def variables(values):
    items = []
    for value in values:
        out = io.StringIO()
        csv.writer(out, delimiter="\t", quoting=csv.QUOTE_ALL, lineterminator="").writerow(value)
        items.append(out.getvalue())
    return "|".join(items)


class ParameterTrialTests(unittest.TestCase):
    def cell_fixture(self):
        f = self.fixture()
        f[1][0]["type"] = "/uint *"
        f[1].append(dict(f[1][0], ordinal="1", storage="Stack[0x8]:4", name="param_2", type="/int *"))
        f[2][:] = [r for r in f[2] if r["function"] != "00001000"]
        f[2].extend(dict(function="00001000", **r) for r in code([
            "PUSH EBP", "MOV EBP,ESP", "MOV ECX,dword ptr [EBP + 0x8]",
            "MOV EDX,dword ptr [ECX]", "MOV EDX,dword ptr [EDX]",
            "MOV EAX,dword ptr [EBP + 0xc]", "MOV EDX,dword ptr [EAX]",
            "MOV dword ptr [ECX],EDX", "XOR EAX,EAX", "POP EBP", "RET 0x8"]))
        return f

    def test_cell_domain_uses_independent_accesses_and_keeps_other_domains_visible(self):
        _, review, proofs, transports = trial.infer(*self.cell_fixture())
        before = deepcopy((review, proofs, transports))
        self.assertEqual([r["status"] for r in review], ["proposed", "proposed"])
        chosen = trial.select_domain(review, proofs, "pointer-cells")
        self.assertEqual([r["status"] for r in chosen], ["proposed", "deferred_domain"])
        self.assertEqual(chosen[1]["consumers"], review[1]["consumers"])
        self.assertIn("coupled follow-up", chosen[1]["reason"])
        self.assertEqual((review, proofs, transports), before)
        self.assertEqual(trial.select_domain(review, proofs, "all"), review)

    def test_cell_selection_cannot_promote_protected_or_unproved_rows(self):
        _, review, proofs, _ = trial.infer(*self.cell_fixture())
        review[0].update(status="review", reason="protected")
        self.assertEqual(trial.select_domain(review, proofs, "pointer-cells")[0]["status"], "review")
        for field, value in (("domain", "opaque_address"), ("status", "review"),
                             ("pointer_cell_evidence", ""), ("storage", "ECX:4"),
                             ("accesses", [])):
            _, rows, facts, _ = trial.infer(*self.cell_fixture())
            facts[0][field] = value
            self.assertEqual(trial.select_domain(rows, facts, "pointer-cells")[0]["status"], "deferred_domain")
        for field, value in (("offset", 4), ("width", 2)):
            _, rows, facts, _ = trial.infer(*self.cell_fixture())
            next(a for a in facts[0]["accesses"] if a["level"] == 1)[field] = value
            self.assertEqual(trial.select_domain(rows, facts, "pointer-cells")[0]["status"], "deferred_domain")
        with self.assertRaises(link.InventoryError):
            trial.select_domain(review, proofs, "00001000")

    def test_domain_plan_replays_and_preserves_all_deferred_caller_inspection(self):
        complete, review, proofs, transports = trial.infer(*self.cell_fixture())
        complete[1]["function"] = review[1]["function"] = "00003000"
        complete[1]["consumers"] = review[1]["consumers"] = "00004000:00004010"
        proofs[1]["function"] = "00003000"
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp); parent = repo / "recovery/ST.exe/libraries/SAPP"; output = repo / "plan"
            (parent / "boundary_audit").mkdir(parents=True)
            (repo / "decomp/ST.exe").mkdir(parents=True)
            link.write_json(parent / "boundary_audit/manifest.json", {})
            link.write_json(repo / "recovery/ST.exe/export_receipt.json", {"program_semantic_sha256": "fixture"})
            link.write_json(repo / "decomp/ST.exe/memory_map.json", [])
            link.write_tsv(parent / "selection.tsv", ["address"], [dict(address="00005000")])
            with patch.object(trial, "derive", return_value=(complete, review, proofs, transports)), \
                 patch.object(trial.trial, "tool_bindings", return_value={}):
                selected = trial.plan(repo, parent, output, "pointer-cells")
                self.assertEqual(len(selected), 1)
                self.assertEqual({r["address"] for r in link.read_tsv(output / "functions.tsv")},
                                 {"00001000", "00002000", "00003000", "00004000", "00005000"})
                self.assertEqual(trial.verify_plan(repo, parent, output), selected)
                binding = link.read_tsv(output / "binding.tsv")
                next(r for r in binding if r["key"] == "parameter_domain")["value"] = "all"
                link.write_tsv(output / "binding.tsv", ["key", "value"], binding)
                with self.assertRaises(link.InventoryError):
                    trial.verify_plan(repo, parent, output)

    def fixture(self):
        f = dict(address="00001000", name="helper", prototype="void helper(int param_1)", signature_source="ANALYSIS",
                 convention="__stdcall", custom_storage="false", varargs="false", thunk="false")
        slot = dict(function="00001000", kind="parameter", ordinal="0", name="param_1", storage="Stack[0x4]:4",
                    type="/int", length="4", source="DEFAULT")
        ins = [dict(function="00001000", **r) for r in code(["PUSH EBP", "MOV EBP,ESP",
            "MOV EDX,dword ptr [EBP + 0x8]", "MOV dword ptr [EDX],0x0", "POP EBP", "RET 0x4"])]
        ins += [dict(function="00002000", **row("00002000", "CALL 0x1000", "00002001", "00001000", "UNCONDITIONAL_CALL"))]
        refs = [dict(function="00002000", **{"from": "00002000"}, to="00001000", kind="UNCONDITIONAL_CALL")]
        return [f], [slot], ins, refs, {"00001000": {"00002000"}}, {"00001000"}

    def test_proposal_uses_machine_domain_not_nominal_type(self):
        proposals, review, proofs, transports = trial.infer(*self.fixture())
        self.assertEqual(len(proposals), 1)
        self.assertEqual(proposals[0]["proposed_parameter_type"], "/void *")
        self.assertEqual(transports[0]["kind"], "unknown")
        self.assertIn("rollback candidate only", review[0]["reason"])

    def test_protected_concrete_thunk_or_wrong_cleanup_refused(self):
        for field, value in (("source", "USER_DEFINED"), ("type", "/GameClass *"), ("type", "/uint *")):
            f = self.fixture()
            f[1][0][field] = value
            self.assertEqual(trial.infer(*f)[0], [])
        for field, value in (("signature_source", "IMPORTED"), ("thunk", "true"), ("convention", "__cdecl")):
            f = self.fixture()
            f[0][0][field] = value
            self.assertEqual(trial.infer(*f)[0], [])

    def test_missing_or_unrecorded_or_address_taken_callers_refused(self):
        for i in range(3):
            f = self.fixture()
            if i == 0:
                f[4]["00001000"].add("00003000")
            elif i == 1:
                f[3].clear()
            else:
                f[3].append(dict(function="", **{"from": "00009000"}, to="00001000", kind="DATA"))
            self.assertEqual(trial.infer(*f)[0], [])

    def abi(self):
        proposal = trial.infer(*self.fixture())[0][0]
        old = dict(function="00001000", parameters=variables([["param_1", "/int", "Stack[0x4]:4", "DEFAULT", "0"]]),
                   locals="", return_type="/void", return_source="ANALYSIS", return_storage="<VOID>",
                   signature_source="ANALYSIS", convention="__stdcall", prototype="void helper(int param_1)")
        new = dict(old, parameters=variables([["param_1", "/void *", "Stack[0x4]:4", "DEFAULT", "0"]]),
                   prototype="void helper(void * param_1)")
        return [old], [new], [proposal]

    def test_exact_parameter_delta_keeps_returns_and_other_state(self):
        self.assertEqual(trial.gate(*self.abi())["changed_parameters"], 1)
        for field, value in (("return_type", "/uint"), ("return_storage", "EAX:4"), ("locals", "changed"),
                             ("convention", "__cdecl"), ("signature_source", "USER_DEFINED")):
            old, new, proposal = self.abi()
            new[0][field] = value
            with self.assertRaises(link.InventoryError):
                trial.gate(old, new, proposal)

    def test_parameter_name_storage_source_and_other_parameters_preserved(self):
        for i, value in enumerate(("renamed", "/float *", "ECX:4", "USER_DEFINED", "4")):
            old, new, proposal = self.abi()
            rows = trial.parameter_rows(new[0]["parameters"])
            rows[0][i] = value
            new[0]["parameters"] = variables(rows)
            with self.assertRaises(link.InventoryError):
                trial.gate(old, new, proposal)
        old, new, proposal = self.abi()
        for after, proposals in (([], proposal), (new, proposal + deepcopy(proposal)), (new, [])):
            with self.assertRaises(link.InventoryError):
                trial.gate(old, after, proposals)

    def test_pointer_cells_follow_exact_independent_load_store_chain(self):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "MOV ECX,dword ptr [EBP + 0x8]",
                     "MOV EDX,dword ptr [ECX]", "MOV EAX,dword ptr [EDX]",
                     "MOV ESI,dword ptr [EBP + 0xc]", "MOV EAX,dword ptr [ESI]",
                     "MOV dword ptr [ECX],EAX", "MOV EAX,0x0", "RET 0x8"])
        cells = trial.pointer_cells("00001000", rows)
        self.assertEqual(set(cells), {4, 8})
        self.assertIn("dereferenced_load", cells[4])
        self.assertIn("exact_load_to_pointer_slot", cells[8])

    def test_transport_geometry_without_independent_pointer_use_is_not_a_cell(self):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "MOV ECX,dword ptr [EBP + 0x8]",
                     "MOV ESI,dword ptr [EBP + 0xc]", "MOV EAX,dword ptr [ESI]",
                     "MOV dword ptr [ECX],EAX", "MOV EAX,0x0", "RET 0x8"])
        self.assertEqual(trial.pointer_cells("00001000", rows), {})

    def test_pointer_cell_evidence_does_not_publish_pointer_array_type(self):
        f = self.fixture()
        f[1][0]["type"] = "/uint *"
        f[2][:] = [r for r in f[2] if r["function"] != "00001000"]
        f[2].extend(dict(function="00001000", **r) for r in code([
            "PUSH EBP", "MOV EBP,ESP", "MOV ECX,dword ptr [EBP + 0x8]",
            "MOV EDX,dword ptr [ECX]", "MOV EAX,dword ptr [EDX]",
            "POP EBP", "RET 0x4"]))
        proposals = trial.infer(*f)[0]
        self.assertEqual(len(proposals), 1)
        self.assertTrue(proposals[0]["pointer_cell_evidence"])
        self.assertEqual(proposals[0]["proposed_parameter_type"], "/void *")

    def test_stale_pointer_depth_proposal_refused(self):
        old, new, proposals = self.abi()
        proposals[0]["proposed_parameter_type"] = "/void * *"
        new[0]["parameters"] = variables([["param_1", "/void * *", "Stack[0x4]:4", "DEFAULT", "0"]])
        with self.assertRaises(link.InventoryError):
            trial.gate(old, new, proposals)

    def test_conflicting_store_cancels_the_pointer_cell_family(self):
        for store in ("MOV dword ptr [ECX],0x1", "MOV word ptr [ECX],0x0", "MOV dword ptr [ECX],EDI"):
            rows = code(["PUSH EBP", "MOV EBP,ESP", "MOV ECX,dword ptr [EBP + 0x8]",
                         "MOV EDX,dword ptr [ECX]", "MOV EAX,dword ptr [EDX]", store, "MOV EAX,0x0", "RET 0x4"])
            self.assertEqual(trial.pointer_cells("00001000", rows), {}, store)

    def test_image_constant_needs_complete_access_permissions_and_bounds(self):
        blocks = [dict(start="00003000", end="00003003", read=True, write=True, execute=False)]
        access = [dict(level=1, offset=0, width=4, access="write")]
        self.assertTrue(trial.image_argument(0x3000, access, blocks))
        for value in (0, 0x2fff, 0x3001, 0x100003000):
            self.assertFalse(trial.image_argument(value, access, blocks))
        for field, value in (("read", False), ("write", False), ("execute", True)):
            changed = [dict(blocks[0], **{field: value})]
            self.assertFalse(trial.image_argument(0x3000, access, changed))
        self.assertFalse(trial.image_argument(0x3000, access, blocks + blocks))
        self.assertFalse(trial.image_argument(0x3000, [], blocks))

    def test_rejected_pointer_propagation_is_a_structured_failure_not_acceptance(self):
        before = "void caller() {\n  int *cursor;\n}\n"
        after = "void caller() {\n  undefined4 *cursor;\n}\n"
        old, new = breakpoints.readability_metrics(before), breakpoints.readability_metrics(after)
        self.assertEqual((old, new), ((0, 0), (1, 1)))
        findings = [dict(function="00001000", before_declarations=old[0], after_declarations=new[0],
                         before_generic_depth=old[1], after_generic_depth=new[1])]
        failure = trial.trial.TrialReadabilityError(findings, dict(status="passed"))
        self.assertIsInstance(failure, link.InventoryError)
        self.assertEqual(failure.findings, findings)
        self.assertIn("00001000", str(failure))


if __name__ == "__main__":
    unittest.main()
