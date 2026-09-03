from pathlib import Path
import tempfile
import unittest

from sttool import artifacts
from sttool.errors import InventoryError
from sttool.producers import producer_digest
from sttool.snapshot import VerificationContext, artifact_paths, verified


class SnapshotTests(unittest.TestCase):
    def test_parsing_and_completed_proofs_reused_but_values_are_isolated(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "data.tsv"
            artifacts.write_tsv(path, ["a", "b"], [{"a": "quoted \"é\"", "b": ""}])
            @verified
            def check(repo):
                return artifacts.read_tsv(repo / "data.tsv")
            with VerificationContext(root) as context:
                first = check(root)
                first[0]["a"] = "consumer mutation"
                self.assertEqual(check(root)[0]["a"], 'quoted "é"')
                self.assertEqual(context.stats["proof_runs"], 1)
                self.assertEqual(context.stats["proof_hits"], 1)
                self.assertEqual(context.stats["parses"], 1)
            self.assertFalse(context.parsed)

    def test_same_length_same_mtime_edit_is_rejected(self):
        import os
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "data.json"
            path.write_text('{"a":1}')
            stamp = path.stat()
            with self.assertRaises(InventoryError):
                with VerificationContext(root):
                    self.assertEqual(artifacts.read_json(path), {"a": 1})
                    path.write_text('{"a":2}')
                    os.utime(path, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))

    def test_directory_addition_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaises(InventoryError):
                with VerificationContext(root):
                    artifact_paths(root)
                    (root / "foreign").write_text("unexpected")

    def test_relative_directory_inventory_uses_one_canonical_root(self):
        import os
        with tempfile.TemporaryDirectory() as directory:
            previous = Path.cwd()
            try:
                os.chdir(directory)
                root = Path("artifacts")
                root.mkdir()
                (root / "data.tsv").write_text("a\n")
                with VerificationContext(Path(".")):
                    self.assertEqual(artifact_paths(root), [root / "data.tsv"])
            finally:
                os.chdir(previous)

    def test_failed_proof_is_never_cached(self):
        @verified
        def check(repo):
            raise InventoryError("failure")
        with tempfile.TemporaryDirectory() as directory:
            with VerificationContext(Path(directory)) as context:
                for _ in range(2):
                    with self.assertRaises(InventoryError): check(Path(directory))
                self.assertEqual(context.stats["proof_runs"], 2)

    def test_new_source_module_cannot_bypass_dependency_seal(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); sources=root/'tools'; sources.mkdir()
            entry=sources/'entry.py';entry.write_text('import optional_local\n')
            with self.assertRaises(InventoryError):
                with VerificationContext(root):
                    producer_digest(entry)
                    (sources/'optional_local.py').write_text('value=1\n')

    def test_separate_commands_revalidate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "data.json"
            @verified
            def check(repo): return artifacts.read_json(path)
            path.write_text("1")
            self.assertEqual(check(root), 1)
            path.write_text("2")
            self.assertEqual(check(root), 2)

    def test_quoted_codec_preserves_empty_cells_and_quotes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "t.tsv"
            artifacts.write_tsv(path, ["a", "b"], [{"a": 'é"x', "b": ""}])
            self.assertEqual(path.read_bytes(), '"a"\t"b"\n"é""x"\t""\n'.encode())
            self.assertEqual(artifacts.read_tsv(path), [{"a": 'é"x', "b": ""}])
            path.write_text('"a"\t"a"\n1\t2\n')
            with self.assertRaises(InventoryError): artifacts.read_tsv(path)

    def test_transitive_relative_import_and_cycle_change_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "tools"
            package = root / "pkg"
            package.mkdir(parents=True)
            (package / "__init__.py").write_text("")
            (root / "entry.py").write_text("from pkg.a import value\n")
            (package / "a.py").write_text("from . import b\nvalue=b.value\n")
            (package / "b.py").write_text("from . import a\nvalue=1\n")
            old = producer_digest(root / "entry.py")
            (package / "b.py").write_text("from . import a\nvalue=2\n")
            self.assertNotEqual(old, producer_digest(root / "entry.py"))


if __name__ == "__main__":
    unittest.main()
