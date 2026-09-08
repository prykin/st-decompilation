from pathlib import Path
import tempfile
import unittest

import st_library_renderer_equivalence as proof


class RendererIdentityTests(unittest.TestCase):
    def fixture(self, root, renderer):
        (root / "sttool/source").mkdir(parents=True)
        (root / "st_source_tree.py").write_text("from sttool.source.library import Renderer\n")
        (root / proof.RENDERER).write_text("from sttool.shared import SHARED\nRenderer = " + repr(renderer) + "\n")
        (root / "sttool/shared.py").write_text("SHARED = 1\n")

    def test_only_renderer_difference_is_admissible(self):
        with tempfile.TemporaryDirectory() as tmp:
            old, new = Path(tmp)/"old/tools", Path(tmp)/"new/tools"
            self.fixture(old, "before"); self.fixture(new, "after")
            identities = proof.identities(old, new)
            self.assertNotEqual(*identities)
            (new/"sttool/shared.py").write_text("SHARED = 2\n")
            with self.assertRaisesRegex(proof.link.InventoryError, "exactly one"):
                proof.identities(old, new)

    def test_new_dependency_cannot_be_hidden_as_renderer_refactor(self):
        with tempfile.TemporaryDirectory() as tmp:
            old, new = Path(tmp)/"old/tools", Path(tmp)/"new/tools"
            self.fixture(old, "before"); self.fixture(new, "after")
            with (new/proof.RENDERER).open("a") as stream:
                stream.write("from sttool.extra import EXTRA\n")
            (new/"sttool/extra.py").write_text("EXTRA = 1\n")
            with self.assertRaisesRegex(proof.link.InventoryError, "closure"):
                proof.identities(old, new)


if __name__ == "__main__":
    unittest.main()
