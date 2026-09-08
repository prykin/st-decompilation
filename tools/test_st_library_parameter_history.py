from pathlib import Path
import io
import json
import tarfile
import tempfile
import unittest
from unittest.mock import patch

import st_library_parameter_history as history


class ParameterHistoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        (self.repo / "tools").mkdir()
        (self.repo / "tools/proof.py").write_text("# exact fixture\n")
        self.manifest = dict(schema=history.SCHEMA, status="retained_not_promoted",
            files={"tools/proof.py": history.file_digest(self.repo / "tools/proof.py")}, directories=["tools"])

    def archive(self, name="proof.tar.gz"):
        path = self.root / name
        history.write_archive(self.repo, path, self.manifest)
        return path

    def test_deterministic_archive_relocates_exact_payload(self):
        first, second = self.archive(), self.archive("again.tar.gz")
        self.assertEqual(first.read_bytes(), second.read_bytes())
        result = history.unpack(first, self.root / "relocated")
        self.assertEqual(result, self.manifest)
        self.assertEqual((self.root / "relocated/tools/proof.py").read_bytes(),
                         (self.repo / "tools/proof.py").read_bytes())

    def test_changed_input_cannot_be_relabelled(self):
        (self.repo / "tools/proof.py").write_text("changed\n")
        with self.assertRaises(history.link.InventoryError):
            self.archive()

    def test_existing_output_is_preserved(self):
        path = self.archive()
        prior = path.read_bytes()
        with self.assertRaises(history.link.InventoryError):
            self.archive()
        self.assertEqual(path.read_bytes(), prior)

    def test_paths_cannot_escape_or_capture_private_runtime(self):
        for name in ("../escape", "/absolute", "tools/../bad", "a//b", ".git/config", "bin/ST.exe", "proj/a", ".env"):
            with self.subTest(name=name), self.assertRaises(history.link.InventoryError):
                history.safe_name(name)

    def malformed(self, member_name, content=b"bad", kind=tarfile.REGTYPE, omit=False):
        archive = self.root / "malformed.tar.gz"
        with tarfile.open(archive, "w:gz") as output:
            blob = json.dumps(self.manifest).encode()
            info = tarfile.TarInfo("manifest.json"); info.size = len(blob)
            output.addfile(info, io.BytesIO(blob))
            if not omit:
                info = tarfile.TarInfo(member_name); info.size = len(content) if kind == tarfile.REGTYPE else 0
                info.type = kind; info.linkname = "/etc/passwd" if kind == tarfile.SYMTYPE else ""
                output.addfile(info, io.BytesIO(content) if info.size else None)
        return archive

    def test_extra_missing_link_and_changed_payload_refuse(self):
        for index, options in enumerate((dict(member_name="repository/../escape"),
                dict(member_name="repository/tools/proof.py", kind=tarfile.SYMTYPE),
                dict(member_name="repository/tools/proof.py"),
                dict(member_name="unused", omit=True))):
            with self.subTest(options=options), self.assertRaises(history.link.InventoryError):
                history.unpack(self.malformed(**options), self.root / ("bad" + str(index)))

    def test_replay_requires_exact_whole_inventory_before_executing_proofs(self):
        (self.repo / "extra.py").write_text("extra\n")
        with self.assertRaisesRegex(history.link.InventoryError, "not exact"):
            history.verify_tree(self.repo, self.manifest)

    def test_raw_epoch_digest_inputs_are_retained_without_cache_observation(self):
        scope = self.repo / "recovery/ST.exe/libraries/fixture"
        promoted = self.repo / ".st-local/promotion"
        promoted.mkdir(parents=True)
        paths = ("recovery/ST.exe/export_receipt.json", "src/ST.exe/source_manifest.json",
                 "ghidra/ST.exe.snapshot.tsv", "recovery/ST.exe/libraries/fixture/accepted_return_epoch.json")
        for name in paths:
            path = self.repo / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_text("fixture\n")
        with patch.object(history.promotion, "verify_applied", return_value={"status": "passed"}), \
                patch.object(history, "validated_epoch", return_value={"candidate_program": "before"}), \
                patch.object(history.promotion, "pairs", return_value={"before_semantic_sha256": "before", "candidate_semantic_sha256": "after"}), \
                patch.object(history, "inventory", return_value=(dict(self.manifest["files"]), ["tools"])):
            result = history.capture(self.repo, scope, promoted, promoted, promoted,
                                     self.repo / ".st-local/proof.tar.gz")
        for name in paths:
            self.assertEqual(result["files"][name], history.file_digest(self.repo / name))

    def test_direct_reads_are_observed_without_cache_or_manual_file_list(self):
        path = self.repo / "tools/proof.py"
        output = self.repo / "not_an_input.txt"
        with history.ReadInputs(self.repo) as reads:
            path.read_text()
            path.read_bytes()
            output.write_text("output\n")
            self.assertEqual(reads.files, {path.resolve(): history.file_digest(path)})
        other = self.repo / "later.txt"; other.write_text("not observed\n"); other.read_text()
        self.assertNotIn(other, reads.files)

    def test_raw_read_hook_rejects_symlinks_and_stays_disabled_after_exit(self):
        alias = self.repo / "alias.py"
        alias.symlink_to(self.repo / "tools/proof.py")
        with history.ReadInputs(self.repo) as reads:
            with self.assertRaises(history.link.InventoryError):
                alias.read_text()
        self.assertFalse(reads.active)
        self.assertEqual(alias.read_text(), "# exact fixture\n")


if __name__ == "__main__":
    unittest.main()
