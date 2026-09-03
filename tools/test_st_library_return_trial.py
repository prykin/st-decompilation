from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
import st_library_return_trial as trial
import st_link_surface as link
import test_st_x86_forwarding as fixtures


class ReturnTrialTests(unittest.TestCase):
    def fixture(self):
        row = fixtures.row
        instructions = [dict(function="00001000", **r) for r in fixtures.ForwardingTests().wrapper()]
        instructions += [dict(function="00002000", **row("00002000", "XOR EAX,EAX", "00002001")),
                         dict(function="00002000", **row("00002001", "RET", flow="TERMINATOR")),
                         dict(function="00003000", **row("00003000", "CALL 0x1000", "00003001", "00001000", "UNCONDITIONAL_CALL")),
                         dict(function="00003000", **row("00003001", "TEST EAX,EAX", "00003002"))]
        function = dict(address="00001000", name="f", prototype="undefined f()", signature_source="ANALYSIS",
                        convention="__thiscall", custom_storage="false", varargs="false", thunk="false")
        slot = dict(function="00001000", kind="return", source="DEFAULT", type="/undefined", storage="<UNASSIGNED>")
        refs = [dict(function="00003000", to="00001000", **{"from": "00003000"}, kind="UNCONDITIONAL_CALL")]
        return [function], [slot], instructions, refs, {"00001000": {"00003000"}}, {"00001000"}

    def test_return_does_not_use_old_nominal_callee_type(self):
        proposals, _ = trial.infer(*self.fixture())
        self.assertEqual(len(proposals), 1)
        self.assertEqual(proposals[0]["proposed_return_type"], "/uint")

    def test_protected_flag_is_not_evidence_or_permission_to_replace(self):
        f = self.fixture()
        f[1][0]["source"] = "USER_DEFINED"
        proposals, review = trial.infer(*f)
        self.assertEqual(proposals, [])
        self.assertIn("protected baseline", review[0]["reason"])

    def test_missing_caller_partial_test_and_address_taken_fail_closed(self):
        for case in range(3):
            f = self.fixture()
            if case == 0:
                f[4]["00001000"].add("00004000")
            elif case == 1:
                f[2][-1]["instruction"] = "TEST AL,AL"
            else:
                f[3].append(dict(function="00003000", to="00001000", **{"from": "00003002"}, kind="DATA"))
            self.assertEqual(trial.infer(*f)[0], [])

    def test_arbitrary_existing_concrete_type_is_not_retyped(self):
        f = self.fixture()
        f[1][0]["type"] = "/double"
        self.assertEqual(trial.infer(*f)[0], [])

    def abi(self):
        old = dict(function="00001000", parameters="stack input", locals="scalar local", convention="__thiscall",
                   return_type="/undefined", return_source="DEFAULT", return_storage="<UNASSIGNED>", prototype="undefined f()")
        new = dict(old, return_type="/uint", return_source="ANALYSIS", return_storage="EAX:4", prototype="uint f()")
        return [old], [new], [dict(function="00001000")]

    def test_exact_return_only_gate(self):
        self.assertEqual(trial.gate(*self.abi())["status"], "passed")
        for key, value in (("parameters", "other"), ("locals", "pointer local"), ("convention", "__cdecl"),
                           ("return_type", "/float"), ("return_storage", "AL:1"), ("return_source", "USER_DEFINED")):
            old, new, plan = self.abi()
            new[0][key] = value
            with self.assertRaises(link.InventoryError):
                trial.gate(old, new, plan)

    def test_no_unproposed_abi_changes_or_missing_functions(self):
        old, new, plan = self.abi()
        for after, proposals in ((new, []), ([], plan), (new + deepcopy(new), plan),
                                 (new, plan + plan), (new, [dict(function="00004000")])):
            with self.assertRaises(link.InventoryError):
                trial.gate(old, after, proposals)

    def test_trial_plan_keeps_raw_file_hash_distinct_from_producer_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            tools = repo / "tools"
            tools.mkdir()
            entry = tools / "entry.py"
            helper = tools / "helper.py"
            entry.write_text("from helper import value\n")
            helper.write_text("value = 1\n")
            first = trial.tool_bindings(repo, ("tools/entry.py",))
            self.assertEqual(first["tools/entry.py"], link.digest(entry))
            helper.write_text("value = 2\n")
            second = trial.tool_bindings(repo, ("tools/entry.py",))
            self.assertEqual(first["tools/entry.py"], second["tools/entry.py"])
            self.assertNotEqual(first["producer:tools/entry.py"],
                                second["producer:tools/entry.py"])


if __name__ == "__main__":
    unittest.main()
