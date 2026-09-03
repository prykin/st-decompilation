import copy
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace
import unittest

import st_library_breakpoints as bp
import st_link_surface as link


class BreakpointTests(unittest.TestCase):
    def fixture(self):
        a, at, next_at = "00001000", "00001020", "00001021"
        site = dict(function=a, address=at, continuation=next_at, mode="session_only", original_pcode="raw INT3")
        facts = SimpleNamespace(ins={(a, at): dict(mnemonic="INT3", length="1"), (a, next_at): dict(mnemonic="PUSH")},
                                raw_ops=defaultdict(list), ops=defaultdict(list))
        facts.raw_ops[a, at] = ["raw INT3"]
        facts.ops[a, at] = [dict(opcode="CALLOTHER", output="", args=["const:660:4"])]
        blocks = [dict(function=a, index="2", start=at, stop=at, successors="3"),
                  dict(function=a, index="3", start=next_at, stop="00001030", successors="")]
        tokens = [dict(function=a, anchor=at, text="STLibraryBreakpoint", opcode="CALLOTHER", line="5")]
        return site, facts, blocks, tokens

    def test_exact_fallthrough_with_output_free_userop(self):
        self.assertEqual(bp.continuation_proof(*self.fixture())["continuation"], "00001021")

    def test_no_arbitrary_skip_or_missing_continuation(self):
        for change in (lambda s, f, b, t: s.update(continuation="00001022"),
                       lambda s, f, b, t: f.ins.pop(("00001000", "00001021")),
                       lambda s, f, b, t: b[1].update(start="00001022"),
                       lambda s, f, b, t: b[0].update(successors=""),
                       lambda s, f, b, t: b[0].update(stop="00001021")):
            args = self.fixture()
            change(*args)
            with self.assertRaises(link.InventoryError):
                bp.continuation_proof(*args)

    def test_no_fake_return_or_accumulator_result(self):
        for op in (dict(opcode="CALLOTHER", output="register:0:4", args=["const:660:4"]),
                   dict(opcode="CALLIND", output="", args=["const:660:4"]),
                   dict(opcode="RETURN", output="", args=["const:0:1"]),
                   dict(opcode="CALLOTHER", output="", args=["register:0:4"])):
            args = self.fixture()
            args[1].ops["00001000", "00001020"] = [op]
            with self.assertRaises(link.InventoryError):
                bp.continuation_proof(*args)

    def test_changed_raw_contract_or_duplicate_token_rejected(self):
        for change in (lambda s, f, b, t: s.update(original_pcode="other"),
                       lambda s, f, b, t: t.append(dict(t[0])),
                       lambda s, f, b, t: s.update(mode="saved"),
                       lambda s, f, b, t: f.ins["00001000", "00001020"].update(length="2")):
            args = self.fixture()
            change(*args)
            with self.assertRaises(link.InventoryError):
                bp.continuation_proof(*args)

    def test_no_compiler_regression_tradeoffs_or_signature_retypes(self):
        before = [dict(address=a, errors=1, warnings=1, listing_signature="int f()", decompiler_signature="int f()", signature_source="USER_DEFINED")
                  for a in ("00001000", "00002000")]
        after = copy.deepcopy(before)
        after[0]["errors"] = 0
        self.assertEqual(bp.regression_gate(before, after, [], [])["status"], "passed")
        for key, value in (("errors", 2), ("warnings", 2), ("listing_signature", "void f()"),
                           ("decompiler_signature", "float f()"), ("signature_source", "ANALYSIS")):
            broken = copy.deepcopy(after)
            broken[1][key] = value
            with self.assertRaises(link.InventoryError):
                bp.regression_gate(before, broken, [], [])

    def test_equal_count_cannot_hide_new_diagnostic(self):
        row = dict(address="00001000", errors=1, warnings=0, listing_signature="int f()", decompiler_signature="int f()", signature_source="ANALYSIS")
        old = dict(address=row["address"], severity="error", kind="intrinsic", message="swi")
        new = dict(old, kind="assignment_type", message="pointer/scalar")
        with self.assertRaises(link.InventoryError):
            bp.regression_gate([row], [row], [old], [new])

    def test_missing_and_duplicate_translation_units(self):
        row = dict(address="00001000", errors=1, warnings=0, listing_signature="int f()", decompiler_signature="int f()", signature_source="ANALYSIS")
        for after in ([], [row, row]):
            with self.assertRaises(link.InventoryError):
                bp.regression_gate([row], after, [], [])

    def test_helper_is_real_resumable_instruction_not_stub(self):
        text = (Path(__file__).resolve().parents[1] / "config/library-breakpoint.hpp").read_text()
        self.assertIn('__asm__ __volatile__("int3" ::: "memory")', text)
        self.assertIn("__debugbreak();", text)
        for forbidden in ("std::abort(", "__builtin_trap(", "__builtin_unreachable(", "[[noreturn]]"):
            self.assertNotIn(forbidden, text)

    def test_readability_counts_declarations_not_comments_or_ordinary_casts(self):
        self.assertEqual(bp.readability_metrics("undefined4 ******p;\n undefined1 v;\nx=(undefined4*)x;"), (2, 6))
        self.assertEqual(bp.readability_metrics("/* undefined4 ******p; */\nunsigned int x;"), (0, 0))

    def test_runner_dispatches_projection_to_current_workspace_wrapper(self):
        repo = Path(__file__).resolve().parents[1]
        runner = (repo / "docker/run.sh").read_text()
        self.assertIn('st_command_contract', runner)
        self.assertIn("library-breakpoints\t1\t1\tread", (repo / "docker/commands.tsv").read_text())
        wrapper = (repo / "docker/st-command.sh").read_text()
        self.assertIn("with_project_read_lock run_logged library-breakpoints", wrapper)
        command = wrapper.split("library_breakpoints() {", 1)[1].split("\n}\n", 1)[0]
        self.assertIn("-noanalysis -readOnly", command)
        self.assertIn('[[ "$before" == "$after" ]]', command)


if __name__ == "__main__":
    unittest.main()
