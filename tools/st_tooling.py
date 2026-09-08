#!/usr/bin/env python3
"""Tooling engineering checks; never applies recovery or edits generated source."""
import argparse
import json
from pathlib import Path
from sttool.equivalence import compare_source
from sttool.producers import producer_digest
from sttool.source_identity import source_producer_digest
from sttool.process import run, supervised


@supervised
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['check', 'source-equivalence'])
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--baseline', type=Path)
    parser.add_argument('--candidate', type=Path)
    args = parser.parse_args()
    if args.command == 'check':
        run(['python3', '-m', 'unittest', 'discover', '-s', 'tools', '-p', 'test_st*.py'],
            cwd=args.repo, check=True)
        for path in sorted((args.repo/'docker').glob('*.sh')):
            run(['bash', '-n', str(path)], check=True)
    else:
        if not args.baseline or not args.candidate:
            parser.error('source-equivalence requires --baseline and --candidate')
        manifest = json.loads((args.candidate / 'source_manifest.json').read_text())
        mode = 'library' if manifest.get('mode') in {'reference_only', 'shared_boundary_control'} else 'game'
        result = compare_source(args.baseline, args.candidate,
                                source_producer_digest(args.repo/'tools/st_source_tree.py', mode))
        print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
