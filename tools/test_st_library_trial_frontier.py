from pathlib import Path
import unittest
import tempfile

import st_library_trial_frontier as frontier


def issue(address, count, policy="nonincreasing"):
    return dict(function_address=address, kind="raw_pointer_offset", occurrences=count, regression_policy=policy)


class TrialFrontierTests(unittest.TestCase):
    def test_external_manager_identity_is_not_an_image_function(self):
        self.assertEqual(frontier.function_key("EXTERNAL:0000007E"), "external:EXTERNAL:0000007E")
        self.assertEqual(frontier.function_key("00100000"), "fn:00100000")

    def test_regressions_are_address_stable_not_globally_compensated(self):
        functions = [dict(address="A"), dict(address="B")]
        required, rows = frontier.discovery(functions, [issue("A", 4)], [issue("B", 1)])
        self.assertEqual(set(required), {"B"})
        self.assertEqual(rows[0]["delta"], 1)

    def test_nominal_types_are_only_read_only_discovery_not_evidence(self):
        functions = [dict(address="A", callees=["B helper", "C nominal"]),
            dict(address="B", parameters=[dict(type="short *")], callers=["A root", "D sibling"]),
            dict(address="C", parameters=[dict(type="SomeClass *")]), dict(address="D")]
        required, rows = frontier.discovery(functions, [], [issue("A", 1)])
        self.assertEqual(set(required), {"A", "B", "D"})
        self.assertTrue(all(role.endswith("_read_only") for role in required.values()))
        self.assertIn("not a pointee proof", next(r for r in rows if r["role"] == "adjacent_parameter")["reason"])

    def test_thunks_do_not_use_ordinary_hops_but_further_calls_remain_frontiers(self):
        functions = [dict(address="A", callees=["B helper"]),
            dict(address="B", parameters=[dict(type="short *")], callees=["T thunk"]),
            dict(address="T", thunk=True, thunk_target="C"), dict(address="C", callees=["D next"]),
            dict(address="D", callees=["E frontier"]), dict(address="E")]
        required, rows = frontier.discovery(functions, [], [issue("A", 1)])
        self.assertEqual(set(required), {"A", "B", "T", "C", "D"})
        self.assertTrue(any(r["function"] == "E" and r["role"] == "outgoing_frontier" for r in rows))

    def test_missing_identity_is_not_an_address_based_invention(self):
        with self.assertRaises(frontier.link.InventoryError):
            frontier.discovery([], [], [issue("A", 1)])
        with self.assertRaises(frontier.link.InventoryError):
            frontier.discovery([dict(address="A"), dict(address="A")], [], [issue("A", 1)])

    def test_non_regression_metrics_do_not_expand_scope(self):
        required, rows = frontier.discovery([dict(address="A")], [], [issue("A", 30, "stage_transition")])
        self.assertFalse(required)
        self.assertFalse(rows)

    def test_forwarder_audit_is_deterministic_and_never_an_apply_receipt(self):
        from test_st_x86_opaque_forwarders import OpaqueForwarderTests
        from test_st_x86_forwarding import row
        machine = OpaqueForwarderTests().fixture()
        machine["00004000"] = [row("00004000", "PUSH 0x0", "00004001", "", "FALL_THROUGH"),
            row("00004001", "CALL 0x00001000", "00004002", "00001000", "UNCONDITIONAL_CALL"),
            row("00004002", "RET", "", "", "TERMINATOR")]
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            root = repo / ".st-local/control"
            facts, plan = root / "machine", root / "plan"
            facts.mkdir(parents=True); plan.mkdir()
            (repo / "decomp/ST.exe").mkdir(parents=True)
            frontier.link.write_json(repo / "decomp/ST.exe/functions.json",
                [dict(address="00001000", callers=["00004000 caller"])])
            instructions = [dict(r, function=a) for a, rs in machine.items() for r in rs]
            frontier.link.write_tsv(facts / "instructions.tsv", list(instructions[0]), instructions)
            reference = dict(function="00004000", **{"from": "00004001", "to": "00001000", "kind": "CALL"})
            frontier.link.write_tsv(facts / "references.tsv", list(reference), [reference])
            frontier.link.write_tsv(plan / "discovery.tsv", ["function", "role"],
                [dict(function="00001000", role="adjacent_parameter")])
            (facts / "manifest.tsv").write_text("machine-binding\n")
            (plan / "binding.tsv").write_text("plan-binding\n")
            rows = frontier.forwarder_audit(repo, plan, facts)
            self.assertEqual(rows[0]["complete_recorded_coverage"], 1)
            self.assertEqual(rows[0]["apply"], 0)
            self.assertEqual(rows[0]["status"], "review")
            output = root / "word-forwarders"
            first = {p.name: p.read_bytes() for p in output.iterdir()}
            frontier.forwarder_audit(repo, plan, facts)
            self.assertEqual(first, {p.name: p.read_bytes() for p in output.iterdir()})
            reference["kind"] = "DATA"
            frontier.link.write_tsv(facts / "references.tsv", list(reference), [reference])
            self.assertEqual(frontier.forwarder_audit(repo, plan, facts)[0]["complete_recorded_coverage"], 0)


if __name__ == "__main__":
    unittest.main()
