from contextlib import ExitStack
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import st_library_parameter_compile as control


class AffectedCompilerTests(unittest.TestCase):
    def test_adapter_only_selects_inputs_and_preserves_each_library_owner(self):
        self.assertEqual({k for k, v in control.AffectedSourceInputs.__dict__.items() if callable(v)}, {"__init__"})
        with tempfile.TemporaryDirectory() as tmp, ExitStack() as mocks:
            repo = Path(tmp); stage = repo / ".st-local/control"; parent = repo / "scope"
            (stage / "trial/after").mkdir(parents=True)
            control.link.write_tsv(stage / "affected_compiler_coverage.tsv",
                ["address", "kind", "family", "selected"],
                [dict(address="00001000", kind="library", family="LIBRARY_A", selected=1),
                 dict(address="00002000", kind="library", family="LIBRARY_B", selected=0),
                 dict(address="00003000", kind="game", family="", selected=0)])
            for name in ("affected_compiler_coverage.json", "game_source_gate.json", "trial/manifest.tsv"):
                control.link.write_json(stage / name, {})
            control.link.write_json(stage / "trial/after/raw.json", {"fixture": "fresh after"})
            def initialize(self, *args, **kw):
                self.input_hashes = {}
                self.library_family = "LIBRARY_A"
                self.library_manifest = {"selected_addresses": ["00001000"]}
            mocks.enter_context(patch.object(control, "verify_game"))
            mocks.enter_context(patch.object(control.LibraryReferenceGenerator, "__init__", initialize))
            replay = mocks.enter_context(patch.object(control.bp, "replay", return_value=([], {"edits": []})))
            generator = control.AffectedSourceInputs(repo, parent, stage, "after")
            self.assertEqual(generator.library_membership, {"00001000": "LIBRARY_A", "00002000": "LIBRARY_B"})
            self.assertEqual(generator.library_manifest, {"selected_addresses": ["00001000"]})
            self.assertEqual(generator.corpus, stage / "full-source/after/decomp/ST.exe")
            self.assertEqual(generator.receipt_path, stage / "full-source/after/recovery/ST.exe/export_receipt.json")
            self.assertEqual(generator.library_family, "LIBRARY_A")
            replay.assert_called_once_with(parent, stage / "trial/after")
            self.assertEqual(control.reference.file_hashes(generator.library_body_root),
                             control.reference.file_hashes(stage / "trial/after"))

    def test_game_control_requires_bound_compiler_payloads_not_only_passed_text(self):
        with tempfile.TemporaryDirectory() as tmp, ExitStack() as mocks:
            repo = Path(tmp); stage = repo / ".st-local/control"
            (stage / "trial").mkdir(parents=True)
            control.link.write_json(stage / "trial/manifest.tsv", {})
            gate = dict(status="game_controls_passed", trial_sha256=control.link.sha(stage / "trial/manifest.tsv"),
                        source_manifests={}, compiler_files={})
            for phase in ("before", "after"):
                root = stage / ("game-" + phase + "-source")
                root.mkdir()
                control.link.write_json(root / "source_manifest.json", {})
                gate["source_manifests"][phase] = control.link.sha(root / "source_manifest.json")
                compiler = stage / ("game-" + phase + "-compiler")
                compiler.mkdir()
                stats = dict(errors=0, warnings=0, translation_units=1, passing_translation_units=1,
                             failing_translation_units=0)
                gate[phase] = stats
                control.link.write_json(compiler / "summary.json", dict(statistics=stats, compiler="fixture",
                    configuration=dict(warnings_included=True, error_limit_per_translation_unit=0),
                    source_manifest_sha256=gate["source_manifests"][phase], program_semantic_sha256=phase))
                (compiler / "issues.jsonl").write_text("")
                gate["compiler_files"][phase] = control.reference.file_hashes(compiler)
            control.link.write_json(stage / "game_source_gate.json", gate)
            mocks.enter_context(patch.object(control.full, "verify_exports", return_value=({}, dict(before="before", after="after"))))
            payload = mocks.enter_context(patch.object(control.game, "source_payload", return_value={"unit.cpp": "hash"}))
            self.assertEqual(control.verify_game(repo, repo / "scope", stage), gate)
            self.assertEqual(payload.call_count, 2)
            control.link.write_json(stage / "game-after-compiler/summary.json", {"errors": 1})
            with self.assertRaises(control.link.InventoryError):
                control.verify_game(repo, repo / "scope", stage)

    def test_unknown_phase_and_nonlocal_output_refuse_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            for stage, phase in ((repo / ".st-local/control", "maybe"), (repo / "tracked", "after")):
                with self.assertRaises((control.link.InventoryError, ValueError)):
                    control.AffectedSourceInputs(repo, repo / "scope", stage, phase)


if __name__ == "__main__":
    unittest.main()
