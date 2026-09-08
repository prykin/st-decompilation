from contextlib import ExitStack
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import st_library_parameter_promotion as promotion


class ParameterPromotionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name).resolve()
        self.stage = self.repo / ".st-local/control"
        self.scope = self.repo / "scope"
        self.output = self.repo / ".st-local/clone/promotion"
        self.clone = self.repo / "proj/parameter-trials/clone"
        for name in promotion.ROOTS:
            root = self.stage / name; root.mkdir(parents=True)
            (root / "payload.txt").write_text("exact phase fixture\n")
        for name in promotion.FILES:
            (self.stage / name).write_text("{}\n")
        self.write_pairs(self.stage / "plan/binding.tsv", dict(program_semantic_sha256="before"))
        self.write_pairs(self.stage / "trial/manifest.tsv", dict(schema="st-library-parameter-trial-v1",
            rollback_verified="true", persistent_application="false", datatype_definitions_unchanged="true",
            candidate_semantic_sha256="after"))
        (self.stage / "affected-library-compiler-gate/gate.json").write_text("{}\n")
        for name in (promotion.APPLIER, "tools/st_library_parameter_promotion.py"):
            path = self.repo / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_text("fixture\n")
        self.mocks = ExitStack(); self.addCleanup(self.mocks.close)
        self.proof = self.mocks.enter_context(patch.object(promotion.control, "verify", return_value={"status": "verified"}))
        def dependencies(path):
            target = self.repo / (promotion.APPLIER if Path(path).suffix == ".java" else "tools/st_library_parameter_promotion.py")
            return (target,), self.repo
        self.mocks.enter_context(patch.object(promotion, "dependency_files", side_effect=dependencies))

    @staticmethod
    def write_pairs(path, values):
        promotion.link.write_tsv(path, ["key", "value"], [dict(key=k, value=v) for k, v in values.items()])

    def create(self):
        return promotion.promote(self.repo, self.scope, self.stage, self.clone, self.output)

    def test_complete_promotion_replays_and_binds_raw_java_hashes(self):
        expected = self.create()
        self.assertEqual(promotion.verify_promotion(self.repo, self.scope, self.output), expected)
        files = {r["path"]: r["sha256"] for r in promotion.link.read_tsv(self.output / "files.tsv")}
        self.assertEqual(files[promotion.APPLIER], promotion.file_digest(self.repo / promotion.APPLIER))
        self.assertEqual(expected["status"], "passed_clone_only")
        self.assertGreaterEqual(self.proof.call_count, 2)

    def test_live_project_and_broad_clone_root_are_never_targets(self):
        for root in (self.repo / "proj", self.repo / "proj/parameter-trials", self.repo / "elsewhere"):
            with self.subTest(root=root), self.assertRaises(promotion.link.InventoryError):
                promotion.clone_target(self.repo, root)

    def test_failed_control_cannot_write_a_promotion(self):
        self.proof.side_effect = promotion.link.InventoryError("failed full control")
        with self.assertRaises(promotion.link.InventoryError):
            self.create()
        self.assertFalse(self.output.exists())

    def test_changed_compiler_payload_or_tool_refuses_existing_promotion(self):
        self.create()
        path = self.stage / "game-after-compiler/payload.txt"
        path.write_text("changed diagnostic control\n")
        with self.assertRaises(promotion.link.InventoryError):
            promotion.verify_promotion(self.repo, self.scope, self.output)

    def test_relabelled_application_mode_and_incomplete_file_set_refuse(self):
        self.create()
        values = promotion.pairs(self.output / "promotion.tsv")
        values["status"] = "passed_live_program"
        self.write_pairs(self.output / "promotion.tsv", values)
        with self.assertRaises(promotion.link.InventoryError):
            promotion.verify_promotion(self.repo, self.scope, self.output)

    def test_duplicate_binding_and_existing_output_refuse(self):
        self.create()
        with self.assertRaises(promotion.link.InventoryError):
            self.create()
        path = self.output / "promotion.tsv"
        path.write_text(path.read_text() + '"status"\t"passed_clone_only"\n')
        with self.assertRaises(promotion.link.InventoryError):
            promotion.verify_promotion(self.repo, self.scope, self.output)


if __name__ == "__main__":
    unittest.main()
