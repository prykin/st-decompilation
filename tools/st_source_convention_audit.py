#!/usr/bin/env python3
"""Address-stable source ABI transport gate, not machine ABI recovery.

Every known Listing convention must survive in declarations and definitions.
The optional delta control permits only missing metadata-bound conventions and
producer metadata, retaining the ordinary byte-equivalence gate unchanged.
"""
from __future__ import annotations
import argparse
import csv
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re

from sttool.equivalence import IDENTITY_FILES, _manifest
from sttool.errors import InventoryError
from sttool.producers import producer_digest
from sttool.snapshot import file_digest
from sttool.source.common import GenerationError, code_mask
from sttool.source.conventions import CONVENTIONS, declaration_convention, restore_convention

BODY_MARKER = re.compile(r'(?m)^(#line \d+ "[^"\n]*/functions/([0-9A-Fa-f]{8})/decomp\.c"\n)')
HEADER_MARKER = re.compile(r'(?m)^(// ([0-9A-F]{8})[ :][^\n]*\n)')


def chunks(text, header=False):
    matches = list((HEADER_MARKER if header else BODY_MARKER).finditer(text))
    for index, match in enumerate(matches):
        stop = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        yield match[2].upper(), match.end(), stop, text[match.end():stop]


def restore_payload(name, text, functions):
    header = name == 'include/st/recovered_functions.hpp'
    if not (header or name.endswith('.cpp')):
        return text
    edits = []
    for address, start, end, piece in chunks(text, header):
        if address not in functions:
            raise InventoryError('source has no exact function metadata: ' + address)
        symbol = ('fn_' if header else 'st::fn_') + address
        if header and unsized_boundary(piece, address, functions[address]):
            continue
        replacement = restore_convention(piece, symbol, functions[address].get('calling_convention'))
        if replacement != piece:
            edits.append((start, end, replacement))
    for start, end, replacement in reversed(edits):
        text = text[:start] + replacement + text[end:]
    return text


def unsized_boundary(piece, address, function):
    """The existing explicitly unresolved source fallback, not an ABI waiver."""
    return (not function.get('body_exported') and
            function.get('calling_convention') in {'__stdcall', '__thiscall', '__fastcall'} and
            re.match(r'\s*undefined\s', function.get('signature', '')) is not None and not function.get('parameter_count') and
            re.match(r'\s*undefined4 fn_' + address + r'\(\.\.\.\);', code_mask(piece)) is not None)


def compare_delta(baseline, candidate, functions, expected_producer):
    old, new = _manifest(baseline), _manifest(candidate)
    if new['generator_sha256'] != expected_producer:
        raise InventoryError('stale candidate producer')
    names = {r['path'] for r in old['files']}
    if names != {r['path'] for r in new['files']}:
        raise InventoryError('convention-only delta changed source file set')
    changed = []
    for name in sorted(names | IDENTITY_FILES):
        left, right = (baseline / name).read_text(), (candidate / name).read_text()
        if name in IDENTITY_FILES:
            a, b = json.loads(left), json.loads(right)
            if a.pop('generator_sha256') != old['generator_sha256'] or b.pop('generator_sha256') != new['generator_sha256']:
                raise InventoryError('inconsistent producer metadata: ' + name)
            if a != b:
                raise InventoryError('convention-only delta changed audit/metadata: ' + name)
        elif restore_payload(name, left, functions) != right:
            raise InventoryError('source delta beyond convention restoration: ' + name)
        if left != right:
            changed.append(name)
    a, b = deepcopy(old), deepcopy(new)
    for manifest in (a, b):
        manifest.pop('generator_sha256')
        for row in manifest['files']:
            if row['path'] in changed:
                row.pop('sha256'); row.pop('size')
    if a != b:
        raise InventoryError('source manifest changed beyond proved calling conventions')
    return dict(status='passed', changed_files=changed,
                baseline_manifest_sha256=file_digest(baseline / 'source_manifest.json'))


def audit(source, corpus, receipt_path, baseline=None):
    manifest = _manifest(source)
    receipt = json.loads(receipt_path.read_text())
    if (receipt.get('status') != 'passed' or
            receipt.get('current_manifest_sha256') != file_digest(corpus / 'manifest.json') or
            manifest['input_manifest_sha256'] != receipt['current_manifest_sha256'] or
            manifest['program_semantic_sha256'] != receipt['program_semantic_sha256'] or
            manifest['input_files']['functions.json'] != file_digest(corpus / 'functions.json')):
        raise InventoryError('source convention audit input binding mismatch')
    functions = {r['address'].upper(): r for r in json.loads((corpus / 'functions.json').read_text())}
    rows, seen = [], set()
    for item in manifest['files']:
        name = item['path']
        header = name == 'include/st/recovered_functions.hpp'
        if not (header or name.endswith('.cpp')):
            continue
        parts = list(chunks((source / name).read_text(), header))
        if not parts:
            raise InventoryError('source has no address mapping: ' + name)
        for address, _, _, piece in parts:
            key = ('declaration' if header else 'definition', address)
            if key in seen or address not in functions:
                raise InventoryError('duplicate or unmapped source convention: ' + str(key))
            seen.add(key)
            expected = functions[address].get('calling_convention')
            actual, _ = declaration_convention(piece, ('fn_' if header else 'st::fn_') + address)
            known = expected in CONVENTIONS
            unsized = header and unsized_boundary(piece, address, functions[address])
            rows.append(dict(address=address, role=key[0], path=name, listing=expected,
                             source=actual, status='review' if unsized else ('passed' if actual == expected else 'conflict') if known else 'review',
                             reason='unsized variadic fallback cannot represent callee cleanup; requires machine arity proof, not an ignored attribute' if unsized else
                             'exact exported Listing convention; transport only, not ABI inference' if known else
                             'unknown/custom Listing convention; source spelling retained without ABI acceptance'))
    required = {('declaration', a) for a in functions}
    required.update(('definition', a) for a, f in functions.items() if f.get('body_exported'))
    if seen != required:
        raise InventoryError('source convention coverage mismatch')
    report = dict(schema='st-source-convention-audit-v1', status='failed' if any(r['status'] == 'conflict' for r in rows) else 'passed',
                  abi_inference=False, source_manifest_sha256=file_digest(source / 'source_manifest.json'),
                  corpus_manifest_sha256=file_digest(corpus / 'manifest.json'),
                  receipt_sha256=file_digest(receipt_path), program_semantic_sha256=receipt['program_semantic_sha256'],
                  producer_sha256=producer_digest(Path(__file__)), counts=dict(sorted(Counter(r['status'] for r in rows).items())),
                  rows=sorted(rows, key=lambda r: (r['address'], r['role'])))
    if baseline:
        from sttool.source_identity import source_producer_digest
        report['delta'] = compare_delta(baseline, source, functions, source_producer_digest(Path(__file__).with_name('st_source_tree.py')))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--baseline', type=Path)
    parser.add_argument('--report', type=Path, required=True, help='JSON summary; complete address rows use the matching .tsv path')
    args = parser.parse_args()
    try:
        report = audit(args.source, args.repo / 'decomp/ST.exe', args.repo / 'recovery/ST.exe/export_receipt.json', args.baseline)
        args.report.parent.mkdir(parents=True, exist_ok=True)
        rows = report.pop('rows')
        rows_path = args.report.with_suffix('.tsv')
        if rows_path == args.report:
            raise InventoryError('report summary must not use the .tsv suffix')
        with rows_path.open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=['address', 'role', 'path', 'listing', 'source', 'status', 'reason'], delimiter='\t', lineterminator='\n')
            writer.writeheader(); writer.writerows(rows)
        report['rows'] = dict(path=rows_path.name, sha256=file_digest(rows_path), count=len(rows))
        args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
        print('Source convention audit:', report['status'], report['counts'])
        return 0 if report['status'] == 'passed' else 1
    except (GenerationError, InventoryError, OSError, ValueError) as exc:
        parser.exit(1, str(exc) + '\n')


if __name__ == '__main__':
    raise SystemExit(main())
