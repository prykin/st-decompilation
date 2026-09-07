"""Negative controls for isolated full-game trial assembly."""
from pathlib import Path
import json
import shutil
import tempfile
import unittest
from unittest.mock import patch

import st_library_private_source_trial as trial


class SourceControlTests(unittest.TestCase):
    def corpus(self, stage, phase, count=10, copies=()):
        root = stage / "full-source" / phase / "decomp/ST.exe"
        root.mkdir(parents=True, exist_ok=True)
        trial.link.write_json(root / "manifest.json", dict(phase=phase))
        trial.link.write_json(root / "decomp_quality_summary.json",
            dict(categories=[dict(kind="undefined_type", occurrences=count)]))
        (root / "pseudocode_idioms.jsonl").write_text("".join(json.dumps(dict(
            kind="bulk_byte_copy", status="normalized", function_address=a, occurrences=n)) + "\n" for a, n in copies))

    def test_early_presentation_control_preserves_per_address_copy_folds(self):
        for change in ("none", "undefined", "copy_loss", "compensated_loss"):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as directory:
                stage = Path(directory)
                self.corpus(stage, "before", copies=[("00001000", 2)])
                self.corpus(stage, "after", 11 if change == "undefined" else 10,
                    [("00001000", 2)] if change in {"none", "undefined"} else
                    [("00001000", 1), ("00002000", 4)] if change == "compensated_loss" else [])
                if change == "none":
                    self.assertEqual(trial.corpus_presentation_control(stage)["status"], "passed")
                else:
                    with self.assertRaises(trial.link.InventoryError):
                        trial.corpus_presentation_control(stage)
                    report = trial.link.read_json(stage / "corpus_presentation_gate.json")
                    self.assertEqual(report["status"], "rejected")
                    self.assertFalse(report["persistent_application"])

    def test_presentation_loss_stops_before_source_or_compiler(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            self.fixture(repo / "src/ST.exe")
            stage = repo / ".st-local/trial"
            for phase in ("before", "after"):
                self.corpus(stage, phase, 10 if phase == "before" else 11)
                receipt = stage / "full-source" / phase / "recovery/ST.exe/export_receipt.json"
                receipt.parent.mkdir(parents=True)
                trial.link.write_json(receipt, dict(status="passed", program_semantic_sha256=phase))
            with patch.object(trial, "SourceTreeGenerator") as writer, patch.object(trial.compile_trial, "TrialCompiler") as compiler:
                with self.assertRaisesRegex(trial.link.InventoryError, "undefined occurrences"):
                    trial.compile_game_controls(repo, stage, dict(before="before", after="after"))
                writer.assert_not_called()
                compiler.assert_not_called()

    def fixture(self, root):
        root.mkdir(parents=True, exist_ok=True)
        (root / "unit.cpp").write_text("int function() { return 1; }\n")
        rows = [dict(path="unit.cpp", sha256=trial.link.sha(root / "unit.cpp"))]
        trial.link.write_json(root / "source_manifest.json", dict(files=rows))
        return rows

    def test_game_inventory_excludes_only_independent_libraries(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            rows = self.fixture(root)
            (root / "libraries").mkdir()
            (root / "libraries/reference.cpp").write_text("unaccepted independent projection")
            self.assertEqual(trial.source_payload(root), {r["path"]: r["sha256"] for r in rows})
            (root / "extra.cpp").write_text("unlisted game body")
            with self.assertRaisesRegex(trial.link.InventoryError, "inventory"):
                trial.source_payload(root)

    def test_game_inventory_rejects_changed_missing_and_symlinked_files(self):
        for operation in ("change", "missing", "symlink"):
            with self.subTest(operation=operation), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.fixture(root)
                unit = root / "unit.cpp"
                if operation == "change":
                    unit.write_text("changed")
                else:
                    unit.unlink()
                    if operation == "symlink":
                        unit.symlink_to(root / "source_manifest.json")
                with self.assertRaises(trial.link.InventoryError):
                    trial.source_payload(root)

    def test_game_manifest_refuses_duplicate_unsafe_and_library_members(self):
        for paths in (("unit.cpp", "unit.cpp"), ("../escape.cpp",), ("/escape.cpp",),
                      ("libraries/reference.cpp",), ("source_manifest.json",), ()):
            with self.subTest(paths=paths), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.fixture(root)
                trial.link.write_json(root / "source_manifest.json",
                    dict(files=[dict(path=p, sha256="0" * 64) for p in paths]))
                with self.assertRaises(trial.link.InventoryError):
                    trial.source_payload(root)

    def test_diagnostic_inventory_retains_duplicate_warnings_and_unaddressed_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            warning = dict(address="00123456", severity="warning", kind="conversion", message="loss of bits")
            error = dict(address="", severity="error", kind="type", message="bad declaration")
            (root / "issues.jsonl").write_text("\n".join(json.dumps(r) for r in (warning, warning, error)))
            actual = trial.compiler_diagnostics(root)
            self.assertEqual(actual[("00123456", "warning", "conversion", "loss of bits")], 2)
            self.assertEqual(actual[("", "error", "type", "bad declaration")], 1)

    def test_compiler_driver_failure_is_never_a_valid_debt_row(self):
        with patch.object(trial.link, "read_jsonl", return_value=[dict(kind="compiler_driver_failure")]):
            with self.assertRaisesRegex(trial.link.InventoryError, "infrastructure"):
                trial.compiler_diagnostics(Path("unused"))

    def test_receipt_mismatch_stops_before_source_writer_or_compiler(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.fixture(root / "src/ST.exe")
            control = root / ".st-local/trial/full-source/before/recovery/ST.exe"
            control.mkdir(parents=True)
            trial.link.write_json(control / "export_receipt.json",
                dict(status="passed", program_semantic_sha256="wrong-phase"))
            with patch.object(trial, "SourceTreeGenerator") as writer:
                with self.assertRaisesRegex(trial.link.InventoryError, "exact trial Program"):
                    trial.compile_game_controls(root, root / ".st-local/trial", dict(before="accepted"))
                writer.assert_not_called()

    def test_export_inventory_and_phase_receipts_are_both_required(self):
        for corruption in ("unlisted", "hash", "phase"):
            with self.subTest(corruption=corruption), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                candidate, plan = root / "trial", root / "plan"
                candidate.mkdir()
                plan.mkdir()
                trial.link.write_tsv(plan / "binding.tsv", ["key", "value"],
                    [dict(key="program_semantic_sha256", value="old")])
                trial.link.write_tsv(candidate / "manifest.tsv", ["key", "value"],
                    [dict(key="candidate_semantic_sha256", value="new")])
                for phase, semantic in (("before", "old"), ("after", "new")):
                    corpus = root / "full-source" / phase / "decomp/ST.exe"
                    recovery = root / "full-source" / phase / "recovery/ST.exe"
                    corpus.mkdir(parents=True)
                    recovery.mkdir(parents=True)
                    trial.link.write_json(corpus / "manifest.json", dict(phase=phase))
                    trial.link.write_json(recovery / "export_receipt.json", dict(status="passed",
                        program_semantic_sha256=("old" if corruption == "phase" else semantic),
                        current_manifest_sha256=trial.link.sha(corpus / "manifest.json")))
                control = root / "full-source"
                hashes = trial.reference.file_hashes(control)
                trial.link.write_tsv(control / "files.tsv", ["path", "sha256"],
                    [dict(path=p, sha256=h) for p, h in sorted(hashes.items())])
                if corruption == "unlisted":
                    (control / "unexpected.cpp").write_text("unbound")
                elif corruption == "hash":
                    (control / "after/decomp/ST.exe/manifest.json").write_text("changed")
                with patch.object(trial, "verify_plan"), patch.object(trial.private, "verify_trial", return_value={}):
                    with self.assertRaises(trial.link.InventoryError):
                        trial.verify_exports(root, root / "scope", plan, candidate)

    def test_full_compiler_controls_refuse_errors_warning_growth_and_coverage_changes(self):
        for change in ("none", "errors", "warnings", "coverage", "compiler"):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as directory:
                repo = Path(directory)
                accepted = repo / "src/ST.exe"
                self.fixture(accepted)
                stage = repo / ".st-local/trial"
                for phase in ("before", "after"):
                    self.corpus(stage, phase)
                    recovery = stage / "full-source" / phase / "recovery/ST.exe"
                    recovery.mkdir(parents=True)
                    trial.link.write_json(recovery / "export_receipt.json",
                        dict(status="passed", program_semantic_sha256=phase))

                class Writer:
                    def __init__(self, _repo, _corpus, output, _receipt):
                        self.output = output

                    def generate(self):
                        shutil.copytree(accepted, self.output, dirs_exist_ok=True)

                class Compiler:
                    def __init__(self, source, report, compiler, jobs, limit, warnings):
                        self.report = report
                        self.after = source.name == "game-after-source"
                        self.assertions = (compiler, limit, warnings)

                    def run(self, baseline):
                        if self.assertions != ("clang++", 0, True):
                            raise AssertionError("control lost warning-inclusive unlimited diagnostics")
                        fail = self.after and change == "errors"
                        stats = dict(errors=int(fail), failing_translation_units=int(fail),
                            translation_units=2 if self.after and change == "coverage" else 1)
                        self.report.mkdir()
                        rows = ([dict(address="00123456", severity="warning", kind="conversion", message="new warning")]
                            if self.after and change == "warnings" else [])
                        (self.report / "issues.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
                        return (dict(statistics=stats, compiler="changed" if self.after and change == "compiler" else "pinned"),
                            {}, dict(status="passed"))

                with patch.object(trial, "SourceTreeGenerator", Writer), patch.object(trial.compile_trial, "TrialCompiler", Compiler):
                    if change == "none":
                        result = trial.compile_game_controls(repo, stage, dict(before="before", after="after"))
                        self.assertEqual(result["after"]["errors"], 0)
                    else:
                        with self.assertRaises(trial.link.InventoryError):
                            trial.compile_game_controls(repo, stage, dict(before="before", after="after"))


if __name__ == "__main__":
    unittest.main()
