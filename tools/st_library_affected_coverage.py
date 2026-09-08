"""Exact game/library partition for sealed shared-boundary compiler controls.

This module selects no mutations and emits no source. Its caller must first
verify both genuine trial exports and the complete machine inspection plan.
"""
import re

import st_link_surface as link


def addresses(rows, key):
    values = [r.get(key, "") for r in rows]
    if (not values or len(set(values)) != len(values) or
            any(not re.fullmatch(r"[0-9A-F]{8}", a) for a in values)):
        raise link.InventoryError("empty, duplicate or invalid affected-function coverage")
    return set(values)


def ownership(function):
    tags = function.get("tags", [])
    families = sorted(t for t in tags if t.startswith("LIBRARY_"))
    if function.get("library") is True:
        if len(families) != 1:
            raise link.InventoryError("ambiguous affected library ownership: " + function["address"])
        return "library", families[0]
    if function.get("library") is not False or families:
        raise link.InventoryError("inconsistent affected game/library classification: " + function["address"])
    return "game", ""


def partition(before, after, inspection, selection):
    """Retain all inspected callers, including libraries outside the selection."""
    covered = addresses(inspection, "address")
    selected = addresses(selection, "address")
    if not selected <= covered:
        raise link.InventoryError("library selection is not completely inspected")
    indexes = []
    for functions in (before, after):
        addresses(functions, "address")
        index = {f["address"]: f for f in functions}
        if not covered <= index.keys():
            raise link.InventoryError("affected function missing from trial corpus")
        indexes.append(index)
    if indexes[0].keys() != indexes[1].keys():
        raise link.InventoryError("whole-Program function identity changed in trial")
    rows = []
    for address in sorted(covered):
        old, new = (ownership(index[address]) for index in indexes)
        if old != new:
            raise link.InventoryError("trial changed library ownership: " + address)
        kind, family = old
        if address in selected and kind != "library":
            raise link.InventoryError("selected library body is classified as game")
        rows.append(dict(address=address, kind=kind, family=family,
            selected=int(address in selected),
            reason=("original receipt-bound library selection" if address in selected else
                    "recorded shared-boundary caller; inspection only, not mutation or startup membership")))
    return rows


def publish(parent, plan, trial):
    stage = trial.parent
    roots = {phase: stage / "full-source" / phase / "decomp/ST.exe" for phase in ("before", "after")}
    rows = partition(*(link.read_json(roots[p] / "functions.json") for p in ("before", "after")),
                     link.read_tsv(plan / "functions.tsv"), link.read_tsv(parent / "selection.tsv"))
    path = stage / "affected_compiler_coverage.tsv"
    link.write_tsv(path, ["address", "kind", "family", "selected", "reason"], rows)
    result = dict(schema="st-library-affected-compiler-coverage-v1", status="partitioned_not_compiled",
        functions=len(rows), game_functions=sum(r["kind"] == "game" for r in rows),
        library_functions=sum(r["kind"] == "library" for r in rows),
        library_compiler_checked=False, abi_accepted=False, persistent_application=False,
        coverage_sha256=link.sha(path), inspection_sha256=link.sha(plan / "functions.tsv"),
        selection_sha256=link.sha(parent / "selection.tsv"), trial_sha256=link.sha(trial / "manifest.tsv"),
        corpus_manifests={p: link.sha(roots[p] / "manifest.json") for p in roots})
    link.write_json(stage / "affected_compiler_coverage.json", result)
    return result
