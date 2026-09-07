"""Negative controls for isolated full-game trial assembly."""
from pathlib import Path
import json
import shutil
import tempfile
import unittest
from unittest.mock import patch

import st_library_private_source_trial as trial


class SourceControlTests(unittest.TestCase):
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
