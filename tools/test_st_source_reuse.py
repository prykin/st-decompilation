import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import st_source_reuse as reuse


class SourceReuseTests(unittest.TestCase):
    def fixture(self):
        temporary = tempfile.TemporaryDirectory()
        root = Path(temporary.name)
        repo, corpus, recovery, output = (
            root / "repo", root / "corpus", root / "recovery", root / "output"
        )
        for path in (repo / "tools", corpus, recovery, output / "source", output / "libraries"):
            path.mkdir(parents=True, exist_ok=True)
        (repo / "tools/st_source_tree.py").write_text("# producer\n")
        functions = [{"body_exported": True}, {"body_exported": False}]
        for name in reuse.INPUTS:
            payload = json.dumps(functions) if name == "functions.json" else name
            (corpus / name).write_text(payload)
        (recovery / "local_lifetime_proposals.tsv").write_text("header\n")
        receipt = {
            "status": "passed",
            "current_manifest_sha256": reuse.sha256_file(corpus / "manifest.json"),
            "program_semantic_sha256": "program",
            "function_count": 2,
            "body_function_count": 1,
        }
        receipt_path = recovery / "export_receipt.json"
        receipt_path.write_text(json.dumps(receipt))
        payload = output / "source/unit.cpp"
        payload.write_text("int value;\n")
        binding, marker = reuse.expected_binding(repo, corpus, receipt_path)
        manifest = dict(binding)
        manifest["files"] = [{
            "path": "source/unit.cpp",
            "size": payload.stat().st_size,
            "sha256": reuse.sha256_file(payload),
        }]
        (output / reuse.MANIFEST).write_text(json.dumps(manifest))
        (output / reuse.MARKER).write_text(json.dumps(marker))
        (output / "libraries/reference.txt").write_text("independent\n")
        return temporary, repo, corpus, receipt_path, output

    def test_exact_tree_is_reusable_and_independent_libraries_are_ignored(self):
        fixture = self.fixture()
        with fixture[0]:
            (fixture[4] / "libraries/reference-link.txt").symlink_to("reference.txt")
            self.assertTrue(reuse.verify(*fixture[1:]).reusable)

    def test_changed_payload_forces_rebuild(self):
        fixture = self.fixture()
        with fixture[0]:
            (fixture[4] / "source/unit.cpp").write_text("int changed;\n")
            decision = reuse.verify(*fixture[1:])
            self.assertFalse(decision.reusable)
            self.assertIn("size mismatch", decision.reason)

    def test_changed_input_or_producer_forces_rebuild(self):
        fixture = self.fixture()
        with fixture[0]:
            (fixture[2] / "types.jsonl").write_text("changed")
            self.assertFalse(reuse.verify(*fixture[1:]).reusable)
        fixture = self.fixture()
        with fixture[0]:
            with patch("st_source_reuse.source_producer_digest", return_value="new-producer"):
                decision = reuse.verify(*fixture[1:])
            self.assertFalse(decision.reusable)
            self.assertEqual(decision.reason, "binding mismatch: generator_sha256")

    def test_extra_file_or_symlink_forces_rebuild(self):
        fixture = self.fixture()
        with fixture[0]:
            (fixture[4] / "source/extra.cpp").write_text("extra\n")
            self.assertFalse(reuse.verify(*fixture[1:]).reusable)
        fixture = self.fixture()
        with fixture[0]:
            (fixture[4] / "source/link.cpp").symlink_to("unit.cpp")
            decision = reuse.verify(*fixture[1:])
            self.assertFalse(decision.reusable)
            self.assertIn("symlink", decision.reason)
