#!/usr/bin/env python3
"""Read-only discovery from a rejected whole-corpus library experiment.

Diagnostics select inspection, never a type or mutation. Retain the original
library selection and expose adjacent scalar-pointer declarations, their
recorded callers and a bounded outgoing/thunk frontier for machine proof.
"""
from __future__ import annotations
import argparse
from collections import Counter, deque
from pathlib import Path
import re
import tempfile

import st_library_boundary as boundary
import st_library_scope as scope
import st_library_private_parameter_trial as private
import st_link_surface as link


FILES = (*scope.PLAN_FILES, "discovery.tsv")


def function_key(address):
    return ("external:" if address.startswith("EXTERNAL:") else "fn:") + address


def quality_counts(rows):
    result = Counter()
    for row in rows:
        if row.get("regression_policy") == "nonincreasing":
            result[row["function_address"], row["kind"]] += int(row["occurrences"])
    return result


def discovery(functions, before, after):
    growth = quality_counts(after) - quality_counts(before)
    records = {f["address"]: f for f in functions}
    if len(records) != len(functions):
        raise link.InventoryError("duplicate Program function identity")
    rows, required = [], {}
    for (address, kind), count in sorted(growth.items()):
        if address not in records:
            raise link.InventoryError("diagnostic has no accepted Program function")
        required[address] = "trial_regression_root_read_only"
        rows.append(dict(root=address, function=address, role="root", kind=kind, delta=count,
            reason="rejected export discovery only; no type/ABI evidence"))
        candidates = []
        for spelling in records[address].get("callees", ()):
            target = str(spelling).split(" ", 1)[0]
            callee = records.get(target, {})
            if callee.get("external") or not any(re.fullmatch(
                r"(?:u?char|u?short|u?int|u?long|byte|word|dword|undefined[1248]?)\s*\*",
                str(p.get("type", "")).strip()) for p in callee.get("parameters", ())):
                continue
            candidates.append(target)
        for target in sorted(set(candidates)):
            required.setdefault(target, "trial_adjacent_parameter_read_only")
            rows.append(dict(root=address, function=target, role="adjacent_parameter", kind=kind, delta=count,
                reason="current scalar-pointer declaration is a discovery lead, not a pointee proof"))
            for spelling in records[target].get("callers", ()):
                caller = str(spelling).split(" ", 1)[0]
                if caller not in records:
                    raise link.InventoryError("recorded caller lacks Program identity")
                required.setdefault(caller, "trial_adjacent_caller_read_only")
                rows.append(dict(root=address, function=caller, role="recorded_caller", kind=kind, delta=count,
                    reason="recorded caller coverage for adjacent declaration; not runtime closure"))
            pending, seen = deque([(target, 0)]), set()
            while pending:
                at, depth = pending.popleft()
                if at in seen:
                    continue
                seen.add(at)
                function = records[at]
                # A thunk does not consume an ordinary-call inspection hop.
                edges = [function.get("thunk_target")] if function.get("thunk") else [
                    str(s).split(" ", 1)[0] for s in function.get("callees", ())]
                for child in sorted(set(filter(None, edges))):
                    next_depth = depth + int(not function.get("thunk"))
                    if child not in records or records[child].get("external") or next_depth > 2:
                        rows.append(dict(root=address, function=child, role="outgoing_frontier", kind=kind, delta=count,
                            reason="outside two ordinary call hops; no claim of complete callee proof"))
                        continue
                    required.setdefault(child, "trial_adjacent_callee_read_only")
                    rows.append(dict(root=address, function=child, role="outgoing_inspection", kind=kind, delta=count,
                        reason="bounded recorded outgoing/thunk inspection; no return/domain propagation"))
                    pending.append((child, next_depth))
    return required, sorted(rows, key=lambda r: tuple(str(r[k]) for k in ("root", "kind", "role", "function", "reason")))


def plan(repo, parent, rejected, output):
    private.local_stage(repo, rejected)
    scope.require_safe_output(repo, output)
    baseline = repo / "decomp/ST.exe"
    control = rejected / "full-source"
    before, after = (control / p / "decomp/ST.exe" for p in ("before", "after"))
    receipt = link.read_json(control / "after/recovery/ST.exe/export_receipt.json")
    if (receipt.get("status") != "failed" or not receipt.get("hard_regression_count") or
            receipt.get("current_manifest_sha256") != link.sha(after / "manifest.json") or
            link.sha(before / "manifest.json") != link.sha(baseline / "manifest.json") or
            link.sha(before / "decomp_quality_issues.jsonl") != link.sha(baseline / "decomp_quality_issues.jsonl")):
        raise link.InventoryError("no rejected export discovery against this accepted corpus")
    boundary.verify(repo, parent)
    data = scope.verify_plan(repo, repo / "recovery/ST.exe/link_surface", parent)
    for r in link.read_tsv(parent / "boundary_audit/plan/inspect_functions.tsv"):
        key = function_key(r["address"])
        if key not in data["nodes"]:
            raise link.InventoryError("prior inspection lacks accepted linker identity: " + r["address"])
        data["inspected"].setdefault(key, r["role"])
    required, rows = discovery(link.read_json(baseline / "functions.json"),
        link.read_jsonl(before / "decomp_quality_issues.jsonl"), link.read_jsonl(after / "decomp_quality_issues.jsonl"))
    if not rows:
        raise link.InventoryError("no increased nonincreasing diagnostic families")
    for address, role in sorted(required.items()):
        key = function_key(address)
        if key not in data["nodes"]:
            raise link.InventoryError("inspection member lacks accepted linker identity: " + address)
        data["inspected"].setdefault(key, role)
    data["binding"].update(trial_frontier_generator_sha256=link.sha(Path(__file__)),
        rejected_manifest_sha256=link.sha(after / "manifest.json"),
        rejected_quality_sha256=link.sha(after / "decomp_quality_issues.jsonl"),
        rejected_receipt_sha256=link.sha(control / "after/recovery/ST.exe/export_receipt.json"),
        parent_boundary_sha256=link.sha(parent / "boundary_audit/manifest.json"))
    scope.write_plan(data, output)
    link.write_tsv(output / "discovery.tsv", ["root", "function", "role", "kind", "delta", "reason"], rows)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("plan", "verify"))
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--rejected", type=Path, required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--machine", type=Path)
    args = parser.parse_args()
    try:
        repo, parent, rejected, output = (p.resolve() for p in (args.repo, args.scope, args.rejected, args.plan))
        private.local_stage(repo, output)
        if args.mode == "plan":
            rows = plan(repo, parent, rejected, output)
        else:
            if args.machine is None:
                raise ValueError("verify requires --machine")
            with tempfile.TemporaryDirectory(prefix="st-trial-frontier-") as temporary:
                expected = Path(temporary)
                rows = plan(repo, parent, rejected, expected)
                for name in FILES:
                    if link.sha(output / name) != link.sha(expected / name):
                        raise link.InventoryError("frontier plan no longer replays: " + name)
            scope.verify_machine(repo, output, args.machine.resolve())
        print(f"Rejected-trial frontier: roots={len({r['root'] for r in rows})}, inspection={len(link.read_tsv(output / 'inspect_functions.tsv'))}; read-only, no mutation or ABI acceptance")
    except (link.InventoryError, OSError, KeyError, ValueError) as error:
        parser.exit(1, f"Trial frontier rejected: {error}\n")


if __name__ == "__main__":
    main()
