"""Fail-closed payload equivalence for a producer-only source refactor.

Only three exact generator-identity fields and their derived manifest entry
may differ. No blanket manifest exclusion, address exceptions or count gate.
"""
from copy import deepcopy
import json
from pathlib import Path
from .snapshot import file_digest
from .errors import InventoryError

IDENTITY_FILES = frozenset({'.st-generated-source-tree.json', 'audit/summary.json'})


def _manifest(root):
    root = Path(root)
    manifest = json.loads((root / 'source_manifest.json').read_text())
    entries = manifest['files']
    names = [r['path'] for r in entries]
    if len(set(names)) != len(names):
        raise InventoryError('duplicate source manifest path')
    for row in entries:
        path = root / row['path']
        if not path.resolve().is_relative_to(root.resolve()) or path.is_symlink():
            raise InventoryError('foreign source manifest path')
        if not path.is_file() or file_digest(path) != row['sha256'] or path.stat().st_size != row['size']:
            raise InventoryError('source manifest payload mismatch: ' + row['path'])
    return manifest


def compare_source(baseline, candidate, expected_producer):
    baseline, candidate = Path(baseline), Path(candidate)
    old, new = _manifest(baseline), _manifest(candidate)
    if old.get('mode') != new.get('mode'):
        raise InventoryError('source projection mode changed')
    # Library audit summaries contain no producer field. They remain strict
    # byte payloads; only their marker/manifest carry the implementation ID.
    identity_files = (IDENTITY_FILES - {'audit/summary.json'}
                      if old.get('mode') in {'reference_only', 'shared_boundary_control'} else IDENTITY_FILES)
    if new.get('generator_sha256') != expected_producer:
        raise InventoryError('candidate producer identity is stale')
    old_names, new_names = {r['path'] for r in old['files']}, {r['path'] for r in new['files']}
    if old_names != new_names:
        raise InventoryError('source manifest file set changed')
    changes = []
    for name in sorted(old_names | identity_files):
        left, right = (baseline / name).read_bytes(), (candidate / name).read_bytes()
        if name in identity_files:
            a, b = json.loads(left), json.loads(right)
            if a.pop('generator_sha256', None) != old['generator_sha256'] or b.pop('generator_sha256', None) != new['generator_sha256']:
                raise InventoryError('inconsistent source producer identity: ' + name)
            if a != b:
                raise InventoryError('source metadata changed beyond producer identity: ' + name)
        elif left != right:
            raise InventoryError('source payload changed: ' + name)
        if left != right:
            changes.append(name + ':generator_sha256')
    a, b = deepcopy(old), deepcopy(new)
    for manifest in (a, b):
        manifest.pop('generator_sha256')
        # This exact file was independently compared above. Its hash and size
        # follow its one permitted producer field; all other entries stay exact.
        for row in manifest['files']:
            if row['path'] in identity_files:
                row.pop('sha256'); row.pop('size')
    if a != b:
        raise InventoryError('source manifest changed beyond producer identity')
    if old != new:
        changes.append('source_manifest.json:generator_sha256+derived_identity_file_entries')
    return dict(schema='st-tooling-source-equivalence-v1', status='passed',
                files=len(old_names), translation_units=sum(n.endswith('.cpp') for n in old_names),
                baseline_manifest_sha256=file_digest(baseline/'source_manifest.json'),
                candidate_manifest_sha256=file_digest(candidate/'source_manifest.json'),
                metadata_only_changes=changes)
