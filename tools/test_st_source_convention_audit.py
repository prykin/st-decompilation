import json
from pathlib import Path
import tempfile
import unittest

import st_source_convention_audit as gate
from sttool.snapshot import file_digest


class ConventionAuditTests(unittest.TestCase):
    def fixture(self, root, convention='', listing='__stdcall'):
        source, corpus = root / 'source', root / 'corpus'
        source.mkdir(); corpus.mkdir()
        functions = [dict(address='00001000', calling_convention=listing, body_exported=True)]
        (corpus / 'functions.json').write_text(json.dumps(functions))
        (corpus / 'manifest.json').write_text('{}')
        receipt = dict(status='passed', current_manifest_sha256=file_digest(corpus / 'manifest.json'),
                       program_semantic_sha256='accepted')
        (root / 'receipt.json').write_text(json.dumps(receipt))
        payloads = {'include/st/recovered_functions.hpp': '// 00001000 test\nint ' + convention + 'fn_00001000(int x);\n',
                    'source/fixture.cpp': '#line 1 "decomp/ST.exe/functions/00001000/decomp.c"\nint ' + convention + 'st::fn_00001000(int x) { return x; }\n',
                    'audit/summary.json': json.dumps(dict(generator_sha256='before', values='unchanged'))}
        for name, text in payloads.items():
            path = source / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_text(text)
        manifest = dict(generator_sha256='before', input_manifest_sha256=receipt['current_manifest_sha256'],
                        program_semantic_sha256='accepted', input_files={'functions.json': file_digest(corpus / 'functions.json')},
                        files=[dict(path=name, sha256=file_digest(source / name), size=(source / name).stat().st_size) for name in sorted(payloads)])
        (source / 'source_manifest.json').write_text(json.dumps(manifest))
        (source / '.st-generated-source-tree.json').write_text(json.dumps(dict(generator_sha256='before')))
        return source, corpus, root / 'receipt.json', {f['address']: f for f in functions}

    def test_missing_convention_is_conflict_even_with_matching_header_and_body(self):
        with tempfile.TemporaryDirectory() as directory:
            source, corpus, receipt, _ = self.fixture(Path(directory))
            report = gate.audit(source, corpus, receipt)
            self.assertEqual(report['counts'], {'conflict': 2})
            self.assertEqual(report['status'], 'failed')

    def test_unknown_not_silently_promoted(self):
        with tempfile.TemporaryDirectory() as directory:
            source, corpus, receipt, _ = self.fixture(Path(directory), '__fastcall ', 'unknown')
            report = gate.audit(source, corpus, receipt)
            self.assertEqual(report['counts'], {'review': 2})
            self.assertFalse(report['abi_inference'])

    def test_unsized_callee_cleanup_remains_review_not_fake_varargs_abi(self):
        f = dict(body_exported=False, calling_convention='__stdcall', signature='undefined __stdcall thunk(void)', parameter_count=0)
        piece = 'undefined4 fn_00001000(...);'
        self.assertTrue(gate.unsized_boundary(piece, '00001000', f))
        self.assertEqual(gate.restore_payload('include/st/recovered_functions.hpp', '// 00001000 test\n' + piece,
                                             {'00001000': f}), '// 00001000 test\n' + piece)
        self.assertFalse(gate.unsized_boundary(piece, '00001000', dict(f, signature='int __stdcall thunk(void)')))

    def test_stale_input_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            source, corpus, receipt, _ = self.fixture(Path(directory), '__stdcall ')
            (corpus / 'functions.json').write_text('[]')
            with self.assertRaises(gate.InventoryError):
                gate.audit(source, corpus, receipt)

    def test_delta_rejects_body_cast_or_type_change(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, corpus, receipt, functions = self.fixture(root)
            candidate = root / 'candidate'; candidate.mkdir()
            old = gate._manifest(source)
            for row in old['files']:
                path = candidate / row['path']; path.parent.mkdir(parents=True, exist_ok=True)
                text = gate.restore_payload(row['path'], (source / row['path']).read_text(), functions)
                if row['path'] == 'audit/summary.json':
                    data = json.loads(text); data['generator_sha256'] = 'after'; text = json.dumps(data)
                path.write_text(text)
            (candidate / '.st-generated-source-tree.json').write_text(json.dumps(dict(generator_sha256='after')))
            def reseal():
                new = dict(old, generator_sha256='after', files=[dict(path=r['path'], sha256=file_digest(candidate / r['path']),
                    size=(candidate / r['path']).stat().st_size) for r in old['files']])
                (candidate / 'source_manifest.json').write_text(json.dumps(new))
            reseal()
            self.assertEqual(gate.compare_delta(source, candidate, functions, 'after')['status'], 'passed')
            self.assertEqual(gate.audit(candidate, corpus, receipt)['counts'], {'passed': 2})
            path = candidate / 'source/fixture.cpp'
            path.write_text(path.read_text().replace('return x', 'return (short)x')); reseal()
            with self.assertRaisesRegex(gate.InventoryError, 'beyond convention'):
                gate.compare_delta(source, candidate, functions, 'after')


if __name__ == '__main__':
    unittest.main()
