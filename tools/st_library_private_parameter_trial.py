#!/usr/bin/env python3
"""Rollback-only coupled entry-domain/private-lifetime experiment.

The complete rejected opaque control is mandatory input. Neither a successful
local attachment nor this structural gate is a compiler or persistence receipt.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import csv
import io
from pathlib import Path
import re
import tempfile

import st_library_private_lifetimes as private
import st_library_parameter_trial as parameters
import st_library_return_trial as trials
import st_library_scope as scope
import st_link_surface as link
from sttool.snapshot import verified

SCHEMA = "st-library-private-parameter-trial-v1"
TOOLS = parameters.TOOLS + ("tools/st_library_private_parameter_trial.py",
    "tools/st_library_private_lifetimes.py", "scripts/STLibraryPrivateParameterTrial.java")
FILES = ("proposals.tsv", "review.tsv", "functions.tsv", "proofs.json", "transports.tsv", "private_locals.tsv", "binding.tsv")


def local_stage(repo, path):
    path = path.resolve()
    if not path.is_relative_to((repo / ".st-local").resolve()):
        raise link.InventoryError("private trial/control must remain in ignored local staging")
    return path


def plan(repo, parent, output, neutral_control):
    scope.require_safe_output(repo, output)
    neutral_control = local_stage(repo, neutral_control)
    locals_ = private.control_candidates(repo, parent, neutral_control)
    if not locals_:
        raise link.InventoryError("no closed private lifetime candidates")
    proposals = parameters.plan(repo, parent, output)
    selected = {r["address"] for r in link.read_tsv(output / "functions.tsv")}
    affected = {r["function"] for r in proposals} | {c.split(":")[0] for r in proposals for c in r["consumers"].split("|")}
    if any(r["function"] not in selected & affected for r in locals_):
        raise link.InventoryError("private lifetime expands the proved shared boundary")
    link.write_tsv(output / "private_locals.tsv", list(locals_[0]), locals_)
    binding = {r["key"]: r["value"] for r in link.read_tsv(output / "binding.tsv")}
    binding.update(schema=SCHEMA, neutral_control=neutral_control.relative_to(repo).as_posix(),
                   neutral_control_sha256=link.sha(neutral_control / "trial/manifest.tsv"))
    binding.update(trials.tool_bindings(repo, TOOLS))
    binding["private_locals.tsv"] = link.sha(output / "private_locals.tsv")
    link.write_tsv(output / "binding.tsv", ["key", "value"], [dict(key=k, value=v) for k, v in sorted(binding.items())])
    return proposals, locals_


@verified
def verify_plan(repo, parent, output):
    binding = {r["key"]: r["value"] for r in link.read_tsv(output / "binding.tsv")}
    control = local_stage(repo, repo / binding["neutral_control"])
    with tempfile.TemporaryDirectory(prefix="st-private-parameter-plan-") as temp:
        expected = Path(temp)
        proposals, locals_ = plan(repo, parent, expected, control)
        for name in FILES:
            if link.sha(expected / name) != link.sha(output / name):
                raise link.InventoryError("private parameter plan does not replay: " + name)
    return proposals, locals_


def encode_variables(rows):
    result = []
    for row in rows:
        text = io.StringIO()
        csv.writer(text, delimiter="\t", quoting=csv.QUOTE_ALL, lineterminator="").writerow(row)
        result.append(text.getvalue())
    return "|".join(result)


def local_delta(before, after, locals_):
    """Only new independently anchored locals; no replacement of old storage."""
    by_function = defaultdict(list)
    for row in locals_:
        by_function[row["function"]].append(row)
    before_map = {r["function"]: r for r in before}
    changed = []
    normalized = []
    for row in after:
        address = row["function"]
        if address not in before_map:
            raise link.InventoryError("new function in private trial")
        prior = before_map[address]
        if address not in by_function:
            normalized.append(dict(row))
            continue
        old = parameters.parameter_rows(prior["locals"])
        new = parameters.parameter_rows(row["locals"])
        if any(len(r) != 5 for r in old + new):
            raise link.InventoryError("malformed private local declaration")
        proposed = {r["new_name"]: r for r in by_function[address]}
        if len(proposed) != len(by_function[address]) or any(r[0] in proposed for r in old):
            raise link.InventoryError("private name collides with an existing local")
        additions = [r for r in new if r[0] in proposed]
        if len(additions) != len(proposed) or {r[0] for r in additions} != set(proposed):
            raise link.InventoryError("missing/duplicate private local attachment")
        retained = [r for r in new if r[0] not in proposed]
        if Counter(map(tuple, old)) != Counter(map(tuple, retained)):
            raise link.InventoryError("private trial changed/deleted an existing Listing local: " + address)
        for local in additions:
            p = proposed[local[0]]
            permitted_pc = set(p["first_use_anchors"].split("|")) if p["kind"] == "private_byte_cursor" else {p["binding_anchor"]}
            storage_matches = (local[2] == p["storage"] and re.fullmatch(r"E(?:AX|BX|CX|DX|SI|DI):4", local[2])) if p["kind"] == "private_byte_cursor" else re.fullmatch(r"HASH:[0-9a-fA-F]+:4", local[2])
            # A machine-local value starts at an independently matched full
            # register definition, not at a late decompiler naming hash.
            if (local[1] != p["proposed_type"] or local[3] != "ANALYSIS" or
                    not storage_matches or
                    f"{int(local[4]) + int(address, 16):08X}" not in permitted_pc):
                raise link.InventoryError("private local is not the exact machine-anchor view: " + address + ":" + local[0])
            changed.append(dict(function=address, name=local[0], type=local[1], storage=local[2], anchor=p["binding_anchor"]))
        normalized.append(dict(row, locals=prior["locals"]))
    if set(by_function) - {r["function"] for r in after}:
        raise link.InventoryError("missing private-local function coverage")
    return normalized, changed


class Contract:
    SCHEMA = SCHEMA
    machine_scope = staticmethod(parameters.machine_scope)

    def verify_plan(self, repo, parent, output):
        proposals, self.locals = verify_plan(repo, parent, output)
        return proposals

    def gate(self, before, after, proposals):
        normalized, changed = local_delta(before, after, self.locals)
        result = parameters.gate(before, normalized, proposals)
        return dict(result, private_locals=changed, policy="exact opaque entry domains plus new machine-defined private local anchors; every prior Listing local, return and physical type retained")


def verify_trial(repo, parent, plan_root, candidate):
    contract = Contract()
    rejected = None
    try:
        result = trials.verify_trial(repo, parent, plan_root, candidate, contract=contract)
    except trials.TrialReadabilityError as failure:
        # Complete the private evidence checks even when a different shared
        # caller has already rejected the coupled readability candidate.
        rejected, result = failure, failure.abi
    # A dynamic Listing hash alone is not an attachment proof. Verify the fresh
    # rendered High variables and exact machine definitions from the sealed dump.
    tokens = link.read_tsv(candidate / "after/tokens.tsv")
    machine, operations, roots = defaultdict(dict), defaultdict(list), defaultdict(set)
    for row in link.read_tsv(parent / "boundary_audit/machine/instructions.tsv"):
        machine[row["function"]][row["address"]] = row
    for row in link.read_tsv(candidate / "after/high_ops.tsv"):
        operations[row["function"]].append(row)
    for row in link.read_json(plan_root / "proofs.json"):
        if row["status"] == "proved_opaque_pointer_domain":
            roots[row["function"]].add(int(row["storage"].split(":")[1]))
    for p in contract.locals:
        uses = [r for r in tokens if r["function"] == p["function"] and r["variable"] == p["new_name"] and r["node"]]
        if (not uses or {r["type"] for r in uses} != {p["proposed_type"]} or
                not any("@" + (p["anchor"] if p["kind"] == "private_byte_cursor" else p["binding_anchor"]) + ":" in r["node"] for r in uses)):
            raise link.InventoryError("private local lacks fresh exact-anchor/type attachment: " + p["function"] + ":" + p["new_name"])
        graph = private.Graph(operations[p["function"]])
        nodes = {r["node"] for r in uses}
        if p["kind"] == "private_word_cell":
            if not nodes <= private.cell_graph(graph, machine[p["function"]], roots[p["function"]]):
                raise link.InventoryError("fresh private cell gained an unproved value domain")
        else:
            families = [private.cursor_graph(graph, machine[p["function"]], {op["output"]})
                        for op in graph.by_anchor[p["binding_anchor"]]
                        if op["opcode"] in {"LOAD", "INT_ADD", "PTRADD", "PTRSUB"} and private.word(op["output"])]
            if not any(nodes <= family and (found := private.physical_anchor(graph, machine[p["function"]], nodes,
                p["kind"], family)) is not None and found[:2] == (p["binding_anchor"], p["storage"].split(":")[0])
                for family in families if family):
                raise link.InventoryError("fresh byte cursor lost its exact machine source/destination role")
    if rejected is not None:
        raise rejected
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("plan", "verify"))
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--neutral-control", type=Path)
    parser.add_argument("--trial", type=Path)
    args = parser.parse_args()
    try:
        repo, parent, output = args.repo.resolve(), args.scope.resolve(), args.plan.resolve()
        local_stage(repo, output)
        if args.mode == "plan":
            if args.neutral_control is None:
                raise ValueError("plan requires --neutral-control")
            proposals, locals_ = plan(repo, parent, output, args.neutral_control.resolve())
            print(f"Rollback-only coupled candidates: {len(proposals)} parameters, {len(locals_)} private locals")
        else:
            if args.trial is None:
                raise ValueError("verify requires --trial")
            candidate = local_stage(repo, args.trial)
            try:
                result = verify_trial(repo, parent, output, candidate)
            except trials.TrialReadabilityError as failure:
                link.write_json(candidate.parent / "private_gate.json", dict(status="rejected_readability",
                    abi_accepted=False, persistent_application=False, compiler_checked=False,
                    plan_sha256=link.sha(output / "binding.tsv"), trial_sha256=link.sha(candidate / "manifest.tsv"),
                    structural_checks=failure.abi, private_attachments_checked=True, regressions=failure.findings))
                raise
            link.write_json(candidate.parent / "private_gate.json", dict(status="structural_checks_passed",
                abi_accepted=False, persistent_application=False, compiler_checked=False,
                plan_sha256=link.sha(output / "binding.tsv"), trial_sha256=link.sha(candidate / "manifest.tsv"),
                structural_checks=result, private_attachments_checked=True, regressions=[]))
            print(result)
    except (ValueError, OSError, KeyError, link.InventoryError) as exc:
        parser.exit(1, f"Private parameter trial rejected: {exc}\n")


if __name__ == "__main__":
    main()
