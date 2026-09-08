from contextlib import ExitStack
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import st_library_parameter_source_trial as trial


class ParameterSourceTests(unittest.TestCase):
    def test_both_facades_share_capture_and_runner_recognizes_the_new_failure(self):
        repo = Path(__file__).resolve().parents[1]
        for name in ("STLibraryParameterSourceTrial", "STLibraryPrivateSourceTrial"):
            text = (repo / "scripts" / (name + ".java")).read_text()
            self.assertIn("STLibrarySourceControl.run(", text)
            self.assertNotIn("captureFailureViews", text)
        helper = (repo / "scripts/STLibrarySourceControl.java").read_text()
        self.assertIn("captureFailureViews", helper)
        self.assertIn('runner.run("STEvidenceLedger.java"', helper)
        runner = (repo / "docker/st-command.sh").read_text()
        self.assertIn("Return|Parameter|ParameterSource|", runner)
        self.assertIn('elif [[ "$mode" == parameter-source ]]; then\n        python3 "$repo/tools/st_library_parameter_compile.py"', runner)

    def fixture(self, repo):
        control = repo / ".st-local/control"
        for path in (control / "plan", control / "trial", repo / "decomp/ST.exe",
                     repo / "src/ST.exe", repo / "recovery/ST.exe"):
            path.mkdir(parents=True, exist_ok=True)
        trial.link.write_tsv(control / "plan/binding.tsv", ["key", "value"],
            [dict(key="parameter_domain", value="pointer-cells")])
        trial.link.write_tsv(control / "plan/proposals.tsv", ["function", "ordinal"],
            [dict(function="00001000", ordinal="0")])
        trial.link.write_tsv(control / "trial/manifest.tsv", ["key", "value"],
            [dict(key="candidate_semantic_sha256", value="candidate")])
        for path in ("decomp/ST.exe/manifest.json", "src/ST.exe/source_manifest.json",
                     "recovery/ST.exe/export_receipt.json"):
            trial.link.write_json(repo / path, {})
        (repo / "recovery/ST.exe/local_lifetime_proposals.tsv").write_text("")
        return control

    def parameter_plan(self, control):
        def generate(repo, parent, output, domain):
            self.assertEqual(domain, "pointer-cells")
            output.mkdir(parents=True, exist_ok=True)
            for name in trial.FILES:
                if name.startswith("source_"):
                    continue
                src = control / "plan" / name
                if src.exists():
                    shutil.copyfile(src, output / name)
                else:
                    (output / name).write_text("fixture\n")
            return [dict(function="00001000", ordinal="0")]
        return generate

    def mocks(self, stack, control):
        preflight = stack.enter_context(patch.object(trial.parameters, "verify_trial", return_value={}))
        stack.enter_context(patch.object(trial.parameters, "plan", side_effect=self.parameter_plan(control)))
        stack.enter_context(patch.object(trial.source, "accepted_source"))
        stack.enter_context(patch.object(trial.source.trials, "tool_bindings", return_value={}))
        return preflight

    def test_exact_preflight_and_domain_are_sealed_without_private_locals(self):
        with tempfile.TemporaryDirectory() as tmp, ExitStack() as stack:
            repo = Path(tmp); control = self.fixture(repo); output = repo / ".st-local/new/plan"
            preflight = self.mocks(stack, control)
            resources = stack.enter_context(patch.object(trial.source, "require_space"))
            private_plan = stack.enter_context(patch.object(trial.private, "plan", side_effect=AssertionError("private mutation")))
            result = trial.plan(repo, repo / "scope", output, control)
            self.assertEqual(result, trial.verify_plan(repo, repo / "scope", output))
            self.assertGreaterEqual(preflight.call_count, 2)
            resources.assert_called_once_with(repo.resolve())
            private_plan.assert_not_called()
            binding = {r["key"]: r["value"] for r in trial.link.read_tsv(output / "source_binding.tsv")}
            self.assertEqual(binding["parameter_control"], ".st-local/control")
            self.assertEqual(binding["expected_candidate_semantic_sha256"], "candidate")
            self.assertFalse((output / "private_locals.tsv").exists())
            (output / "review.tsv").write_text("changed")
            with self.assertRaisesRegex(trial.link.InventoryError, "replays"):
                trial.verify_plan(repo, repo / "scope", output)

    def test_failed_preflight_or_changed_parameter_set_cannot_start_source_control(self):
        for change in ("preflight", "different", "empty"):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as tmp, ExitStack() as stack:
                repo = Path(tmp); control = self.fixture(repo); output = repo / ".st-local/new/plan"
                preflight = self.mocks(stack, control)
                if change == "preflight":
                    preflight.side_effect = trial.link.InventoryError("rejected ABI control")
                else:
                    base = self.parameter_plan(control)
                    def altered(*args):
                        rows = base(*args)
                        if change == "different":
                            (args[2] / "proposals.tsv").write_text("unproved second parameter\n")
                        return [] if change == "empty" else rows
                    stack.enter_context(patch.object(trial.parameters, "plan", side_effect=altered))
                with self.assertRaises(trial.link.InventoryError):
                    trial.plan(repo, repo / "scope", output, control)
                self.assertFalse((output / "source_binding.tsv").exists())

    def test_export_must_reproduce_preflight_candidate_not_merely_compile(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            trial.link.write_tsv(root / "source_binding.tsv", ["key", "value"],
                [dict(key="expected_candidate_semantic_sha256", value="exact")])
            with patch.object(trial, "verify_plan"), patch.object(trial.parameters, "verify_trial", return_value={}), \
                 patch.object(trial.source, "verify_phase_exports", return_value=dict(before="before", after="other")), \
                 patch.object(trial.source, "compile_game_controls") as compile_control:
                with self.assertRaisesRegex(trial.link.InventoryError, "exact passing preflight"):
                    trial.verify_exports(root, root, root, root)
                compile_control.assert_not_called()

    def test_preflight_outside_ignored_staging_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            with patch.object(trial.parameters, "verify_trial") as check:
                with self.assertRaises(trial.link.InventoryError):
                    trial.plan(repo, repo, repo / "plan", repo / "untrusted")
                check.assert_not_called()


if __name__ == "__main__":
    unittest.main()
