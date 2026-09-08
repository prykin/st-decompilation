from pathlib import Path
import tempfile
import unittest

import st_library_parameter_live as live
import st_library_parameter_epoch as epoch


class LiveParameterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name).resolve()
        self.project = self.repo / "proj"; self.project.mkdir(); (self.project / "st.gpr").write_text("fixture\n")

    def test_project_target_is_exact_and_requires_the_existing_project(self):
        self.assertEqual(live.live_target(self.repo, self.project, "st"), self.project)
        for root, name in ((self.repo, "st"), (self.project / "parameter-trials/clone", "st"),
                           (self.project, "absent"), (self.project, "../st")):
            with self.subTest(root=root, name=name), self.assertRaises(live.link.InventoryError):
                live.live_target(self.repo, root, name)

    def pairs(self, path, values):
        path.parent.mkdir(parents=True, exist_ok=True)
        live.link.write_tsv(path, ["key", "value"], [dict(key=k, value=v) for k, v in values.items()])

    def test_missing_changed_and_duplicate_promoted_files_refuse(self):
        output = self.repo / ".st-local/promotion"; output.mkdir(parents=True)
        tool = self.repo / "tool.py"; tool.write_text("exact\n")
        row = dict(path="tool.py", sha256=live.file_digest(tool))
        def seal(rows):
            live.link.write_tsv(output / "files.tsv", ["path", "sha256"], rows)
            self.pairs(output / "promotion.tsv", dict(schema=live.SCHEMA, status="passed_exact_live_candidate",
                                                     files_sha256=live.file_digest(output / "files.tsv")))
        seal([row]); self.assertEqual(live.verify_files(self.repo, output)["schema"], live.SCHEMA)
        seal([row, row])
        with self.assertRaises(live.link.InventoryError): live.verify_files(self.repo, output)
        seal([row]); tool.write_text("changed\n")
        with self.assertRaises(live.link.InventoryError): live.verify_files(self.repo, output)

    def test_publication_can_move_only_the_three_exact_acceptance_payloads(self):
        self.assertEqual(epoch.ACCEPTED, {"recovery/ST.exe/export_receipt.json", "src/ST.exe/source_manifest.json",
                                         "ghidra/ST.exe.snapshot.tsv"})
        promotion = self.repo / ".st-local/promotion"; promotion.mkdir(parents=True)
        rows = [dict(path="tools/proof.py", sha256="unchanged")]
        live.link.write_tsv(promotion / "files.tsv", ["path", "sha256"], rows)
        self.pairs(promotion / "promotion.tsv", dict(schema=live.SCHEMA, status="passed_exact_live_candidate",
                                                    files_sha256=live.file_digest(promotion / "files.tsv")))
        (self.repo / "tools").mkdir(); (self.repo / "tools/proof.py").write_text("changed\n")
        with self.assertRaisesRegex(live.link.InventoryError, "changed application tool/control"):
            epoch.applied_candidate(self.repo, promotion, self.repo, self.repo, dict(files={}))
        rows = [dict(path="ghidra/ST.exe.snapshot.tsv", sha256="not the predecessor")]
        live.link.write_tsv(promotion / "files.tsv", ["path", "sha256"], rows)
        self.pairs(promotion / "promotion.tsv", dict(schema=live.SCHEMA, status="passed_exact_live_candidate",
                                                    files_sha256=live.file_digest(promotion / "files.tsv")))
        with self.assertRaisesRegex(live.link.InventoryError, "exact predecessor binding"):
            epoch.applied_candidate(self.repo, promotion, self.repo, self.repo, dict(files={}))


if __name__ == "__main__":
    unittest.main()
