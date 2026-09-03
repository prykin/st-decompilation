import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from sttool.equivalence import compare_source
from sttool.errors import InventoryError


class EquivalenceTests(unittest.TestCase):
    def tree(self, root, producer, body='int value;\n'):
        root.mkdir()
        (root/'audit').mkdir()
        for name in ('.st-generated-source-tree.json', 'audit/summary.json'):
            (root/name).write_text(json.dumps(dict(generator_sha256=producer, facts=1)))
        (root/'body.cpp').write_text(body)
        files=[]
        for name in ('body.cpp', 'audit/summary.json'):
            raw=(root/name).read_bytes()
            files.append(dict(path=name, size=len(raw), sha256=hashlib.sha256(raw).hexdigest()))
        (root/'source_manifest.json').write_text(json.dumps(dict(generator_sha256=producer,files=files,functions=['00123456'])))

    def test_only_explicit_producer_metadata_can_change(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary); old=root/'old'; new=root/'new'
            self.tree(old,'a');self.tree(new,'b')
            self.assertEqual(compare_source(old,new,'b')['translation_units'],1)
            with self.assertRaises(InventoryError):compare_source(old,new,'stale')
            (new/'body.cpp').write_text('int wrong;\n')
            with self.assertRaises(InventoryError):compare_source(old,new,'b')

    def test_self_consistent_but_changed_body_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);self.tree(root/'old','a');self.tree(root/'new','b','int *wrong;\n')
            with self.assertRaises(InventoryError):compare_source(root/'old',root/'new','b')
