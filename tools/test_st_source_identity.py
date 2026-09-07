from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from sttool.producers import producer_digest
from sttool.source_identity import source_dependency_files, source_producer_digest


FACADE = '''from sttool.source.common import *
from sttool.source.generator import SourceTreeGenerator
def __getattr__(name):
    if name == "LibraryReferenceGenerator":
        from sttool.source.library import LibraryReferenceGenerator
        return LibraryReferenceGenerator
    raise AttributeError(name)
def main(arguments):
    try:
        if arguments.library_reference:
            from sttool.source.library import LibraryReferenceGenerator
            return LibraryReferenceGenerator()
        return SourceTreeGenerator()
    except ValueError:
        raise
'''


class SourceIdentityTests(unittest.TestCase):
    def fixture(self, base):
        root = base / "tools"
        (root / "sttool/source").mkdir(parents=True)
        files = {
            "st_source_tree.py": FACADE,
            "sttool/__init__.py": "",
            "sttool/source/__init__.py": "",
            "sttool/source/common.py": "import shared_helper\n",
            "sttool/source/generator.py": "from .common import *\nclass SourceTreeGenerator: pass\n",
            "sttool/source/library.py": "from .generator import SourceTreeGenerator\nimport library_leaf\nclass LibraryReferenceGenerator: pass\n",
            "shared_helper.py": "VALUE = 1\n",
            "library_leaf.py": "VALUE = 2\n",
        }
        for name, text in files.items():
            (root / name).write_text(text)
        return root / "st_source_tree.py"

    def test_inactive_leaf_does_not_invalidate_game_but_library_keeps_full_closure(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self.fixture(Path(tmp))
            game, library = (source_producer_digest(source, m) for m in ("game", "library"))
            self.assertEqual(library, producer_digest(source))
            (source.parent / "library_leaf.py").write_text("VALUE = 3\n")
            self.assertEqual(game, source_producer_digest(source))
            self.assertNotEqual(library, source_producer_digest(source, "library"))
            files, _ = source_dependency_files(source)
            self.assertNotIn("library_leaf.py", {p.name for p in files})

    def test_shared_and_facade_changes_invalidate_both_profiles(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self.fixture(Path(tmp))
            for changed in (source.parent / "shared_helper.py", source):
                before = [source_producer_digest(source, m) for m in ("game", "library")]
                changed.write_text(changed.read_text() + "\n# changed implementation\n")
                after = [source_producer_digest(source, m) for m in ("game", "library")]
                self.assertTrue(all(a != b for a, b in zip(before, after)))

    def test_a_shared_import_of_library_code_is_never_filtered(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self.fixture(Path(tmp))
            common = source.parent / "sttool/source/common.py"
            common.write_text(common.read_text() + "from .library import LibraryReferenceGenerator\n")
            before = source_producer_digest(source)
            (source.parent / "library_leaf.py").write_text("VALUE = 4\n")
            self.assertNotEqual(before, source_producer_digest(source))
            self.assertIn("library_leaf.py", {p.name for p in source_dependency_files(source)[0]})

    def test_missing_or_changed_lazy_guards_fail_closed(self):
        variants = [FACADE + "\nfrom sttool.source.library import LibraryReferenceGenerator\n",
                    FACADE + "\nimport sttool.source.library\n",
                    FACADE.replace("arguments.library_reference", "arguments.other"),
                    FACADE.replace('name == "LibraryReferenceGenerator"', 'name != "LibraryReferenceGenerator"'),
                    FACADE.replace("def main(", "def unrelated("),
                    FACADE.replace("import LibraryReferenceGenerator", "import LibraryReferenceGenerator as Alias")]
        with tempfile.TemporaryDirectory() as tmp:
            source = self.fixture(Path(tmp))
            for code in variants:
                source.write_text(code)
                with self.subTest(code=code), self.assertRaises(ValueError):
                    source_producer_digest(source)
            with self.assertRaises(ValueError):
                source_producer_digest(source, "guessed-mode")

    def test_new_shared_import_resolution_and_relocation_are_content_bound(self):
        with tempfile.TemporaryDirectory() as tmp:
            left, right = (self.fixture(Path(tmp) / name) for name in ("a", "b"))
            self.assertEqual(source_producer_digest(left), source_producer_digest(right))
            common = left.parent / "sttool/source/common.py"
            common.write_text(common.read_text() + "import new_shared\n")
            before = source_producer_digest(left)
            (left.parent / "new_shared.py").write_text("VALUE = 1\n")
            self.assertNotEqual(before, source_producer_digest(left))

    def test_actual_facade_is_lazy_and_named_and_star_compatibility_imports_survive(self):
        repo = Path(__file__).resolve().parents[1]
        code = '''import sys
import st_source_tree as source
assert "sttool.source.library" not in sys.modules
assert "LibraryReferenceGenerator" in dir(source)
assert source.parse_args(["--output", "candidate"]).library_reference is None
from st_source_tree import LibraryReferenceGenerator
from sttool.source.library import LibraryReferenceGenerator as Actual
assert LibraryReferenceGenerator is Actual
namespace = {}
exec("from st_source_tree import *", namespace)
assert namespace["LibraryReferenceGenerator"] is Actual
assert namespace["parse_args"] is source.parse_args
assert namespace["discover_repo"] is source.discover_repo
assert namespace["main"] is source.main
assert source.SourceTreeGenerator.PRODUCER_MODE == "game"
assert Actual.PRODUCER_MODE == "library"
'''
        subprocess.run([sys.executable, "-c", code], cwd=repo / "tools", capture_output=True, check=True, timeout=30)
        files, _ = source_dependency_files(repo / "tools/st_source_tree.py")
        self.assertFalse(any(p.name.startswith("st_library_") or p.name == "library.py" for p in files))


if __name__ == "__main__":
    unittest.main()
