#!/usr/bin/env python3
"""Compare one library-renderer refactor using current verified input readers.

The baseline tools tree must differ in the renderer module only throughout
the complete source-producer closure. Old input validators must not masquerade
as readers for a newly accepted receipt. Neither source tree is published.
"""
import argparse
import importlib.util
from pathlib import Path
import sys

import st_link_surface as link
from st_source_tree import LibraryReferenceGenerator
from sttool.equivalence import compare_source
from sttool.producers import dependency_files, producer_digest
from sttool.snapshot import file_digest

RENDERER = "sttool/source/library.py"


def identities(baseline, current):
    if baseline.name != "tools" or current.name != "tools":
        raise link.InventoryError("producer controls require complete trees rooted at tools/")
    maps, identities_ = [], []
    for root in (baseline, current):
        files, _ = dependency_files(root / "st_source_tree.py")
        maps.append({p.relative_to(root).as_posix(): file_digest(p) for p in files})
        identities_.append(producer_digest(root / "st_source_tree.py"))
    if maps[0].keys() != maps[1].keys():
        raise link.InventoryError("renderer proof changed the shared dependency closure")
    changes = sorted(p for p in maps[0] if maps[0][p] != maps[1][p])
    if changes != [RENDERER]:
        raise link.InventoryError("renderer proof permits exactly one changed renderer module: " + str(changes))
    return identities_


def run(repo, scope, baseline, output):
    repo, baseline, output = repo.resolve(), baseline.resolve(), output.resolve()
    local = repo / ".st-local"
    if not baseline.is_relative_to(local) or not output.is_relative_to(local) or output.exists():
        raise link.InventoryError("renderer controls require a retained local baseline and fresh ignored output")
    old_id, new_id = identities(baseline, repo / "tools")
    # All shared code and input readers are byte-identical and remain loaded
    # from the current package. Only this exact retained renderer is swapped.
    name = "sttool.source._equivalence_baseline"
    spec = importlib.util.spec_from_file_location(name, baseline / RENDERER)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
        old = module.LibraryReferenceGenerator(repo, scope, breakpoints=True)
        old.output = output / "before"
        # This is the independently hashed old renderer + identical shared
        # closure actually executing here, not an accepted corpus rebind.
        old.generator_sha256 = old_id
        old.generate()
        new = LibraryReferenceGenerator(repo, scope, breakpoints=True)
        new.output = output / "after"
        new.generate()
        result = compare_source(old.output, new.output, new_id)
        result.update(changed_module=RENDERER,
            baseline_renderer_sha256=file_digest(baseline / RENDERER),
            candidate_renderer_sha256=file_digest(repo / "tools" / RENDERER),
            input_contract="current verified readers; identical shared producer closure",
            published=False)
        # Catch a changed implementation while the controls were running.
        if identities(baseline, repo / "tools") != [old_id, new_id]:
            raise link.InventoryError("renderer implementations changed during the proof")
        link.write_json(output / "equivalence.json", result)
        return result
    finally:
        sys.modules.pop(name, None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--baseline-tools", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = run(args.repo, args.scope.resolve(), args.baseline_tools, args.output)
        print(f"Renderer equivalence: {result['files']} exact payloads / {result['translation_units']} TUs")
    except (link.InventoryError, ValueError, OSError, RuntimeError) as exc:
        parser.exit(1, f"Renderer equivalence rejected: {exc}\n")


if __name__ == "__main__":
    main()
