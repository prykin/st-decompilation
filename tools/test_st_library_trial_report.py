from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import st_library_trial_report as report
import st_link_surface as link
import st_library_reference as reference


class TrialReportTests(unittest.TestCase):
    def test_failed_proof_does_not_publish_an_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.object(report.machine, "verify_applied", side_effect=link.InventoryError("stale")):
                with self.assertRaises(link.InventoryError):
                    report.render(root, root, root, root, root / "output")
            self.assertFalse((root / "output").exists())

    def test_report_is_deterministic_and_not_an_acceptance_receipt(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            stage, clone, scope = root / "random-stage", root / "random-clone", root / "scope"
            gate = dict(compiler="fixture", translation_units=1, before_errors=1, after_errors=1,
                        before_warnings=0, after_warnings=0, source_manifests={"before": "a", "after": "b"})
            for path, value in ((stage / "compiler-gate/gate.json", gate),
                (root / "recovery/ST.exe/export_receipt.json", dict(program_semantic_sha256="accepted")),
                (root / "decomp/ST.exe/manifest.json", {}), (root / "src/ST.exe/source_manifest.json", {}),
                (scope / "boundary_audit/manifest.json", {})):
                path.parent.mkdir(parents=True, exist_ok=True)
                link.write_json(path, value)
            for path in ([stage / "compiler-gate" / name for name in report.compiler.REPORTS] +
                         [stage / "plan" / name for name in ("proposals.tsv", "review.tsv", "binding.tsv")] +
                         [stage / "trial/abi-gate/abi_regression_report.tsv", stage / "trial/before/abi.tsv", clone / "applied/manifest.tsv"]):
                path.parent.mkdir(parents=True, exist_ok=True)
                link.write_tsv(path, ["function"], [dict(function="00001000")])
            link.write_tsv(stage / "trial/manifest.tsv", ["key", "value"],
                           [dict(key="candidate_semantic_sha256", value="candidate")])
            with patch.object(report.machine, "verify_applied"), patch.object(report.compiler, "promotion"):
                report.render(root, scope, stage, clone, root / "a")
                report.render(root, scope, stage, clone, root / "b")
            self.assertEqual(reference.file_hashes(root / "a"), reference.file_hashes(root / "b"))
            summary = link.read_json(root / "a/summary.json")
            self.assertFalse(summary["library_abi_accepted"])
            self.assertFalse(summary["accepted_program_changed"])
            self.assertIn("not_acceptance", summary["result_kind"])
            for path in (root / "a").iterdir():
                self.assertNotIn(str(root), path.read_text())


if __name__ == "__main__":
    unittest.main()
