#!/usr/bin/env python3
"""Closed machine entry-domain candidates with rollback-only ABI trials.

The inspection boundary is the current diagnostic producer/callee queue, not
an address allow-list. Caller transport witnesses and unresolved provenance are
retained. This module intentionally supplies no promotion or persistent apply:
shared game callers still require a complete source/ABI acceptance control.
"""
from __future__ import annotations
import argparse
from collections import defaultdict
import csv
import io
from pathlib import Path
import re
import sys
import tempfile

import st_library_boundary as boundary
import st_library_return_trial as trial
import st_library_scope as scope
import st_link_surface as link
import st_x86_call_arguments as arguments
import st_x86_forwarding as forwarding
import st_x86_parameter_domains as domains
import st_x86_memory_effects as memory
from st_x86_result_uses import direct_call
from sttool.snapshot import verified

SCHEMA = "st-library-parameter-trial-v1"
DOMAINS = ("all", "pointer-cells")
TOOLS = trial.TOOLS + ("tools/st_library_parameter_trial.py", "tools/st_x86_parameter_domains.py",
                       "tools/st_x86_memory_effects.py", "tools/st_x86_result_uses.py",
                       "tools/st_x86_call_arguments.py", "scripts/STLibraryParameterTrial.java")


def pointer_cells(function, rows):
    """Exact load/store constraints, not a geometry- or name-based merge.

    A word is pointer storage only after a load from that exact incoming root
    is itself dereferenced, or after it stores an independently dereferenced
    full word. Reverse transport can then classify a source word copied to
    that already proved pointer slot. No scalar signedness is inferred.
    """
    effects = memory.analyze(function, rows)
    if effects["status"] != "analyzed":
        return {}
    cells = {}
    loads = {r["anchor"]: r for r in effects["load_origins"]}
    for load in loads.values():
        if load["pointer_uses"] and re.fullmatch(r"parameter:\d+", load["origin"]):
            cells.setdefault(int(load["origin"].split(":")[1]), set()).add("dereferenced_load:" + load["anchor"] + ":" + load["pointer_uses"])
    for effect in effects["effects"]:
        if effect["domain"] == "pointer_word" and effect["width"] == 4:
            cells.setdefault(effect["stack_offset"], set()).add("pointer_store:" + effect["store"] + ":" + effect["pointer_uses"])
    while True:
        prior = set(cells)
        for effect in effects["effects"]:
            source = loads.get(effect["source"].removeprefix("load:")) if effect["source"].startswith("load:") else None
            if (effect["width"] == 4 and effect["stack_offset"] in prior and source and
                    re.fullmatch(r"parameter:\d+", source["origin"])):
                cells.setdefault(int(source["origin"].split(":")[1]), set()).add(
                    "exact_load_to_pointer_slot:" + source["anchor"] + ":" + effect["store"])
        if set(cells) == prior:
            break
    for effect in effects["effects"]:
        if effect["stack_offset"] not in cells:
            continue
        source = loads.get(effect["source"].removeprefix("load:")) if effect["source"].startswith("load:") else None
        copied_cell = source and re.fullmatch(r"parameter:\d+", source["origin"]) and int(source["origin"].split(":")[1]) in cells
        if effect["width"] != 4 or not (effect["domain"] in {"pointer_word", "zero_word"} or copied_cell):
            # Reject the coupled family, including inferred predecessors, if
            # any store has a competing partial/scalar/unknown value domain.
            return {}
    return {k: "|".join(sorted(v)) for k, v in sorted(cells.items())}


def image_argument(value, accesses, blocks):
    """Constant plus callee address-role proof, never a constant alone."""
    for access in accesses:
        if access["level"] != 1:
            continue
        start = value + access["offset"]
        matching = [b for b in blocks if b.get("read") is True and b.get("execute") is False and
                    (access["access"] == "read" or b.get("write") is True) and
                    int(b["start"], 16) <= start <= start + access["width"] - 1 <= int(b["end"], 16)]
        if len(matching) != 1:
            return False
    return any(a["level"] == 1 for a in accesses)


def infer(functions, slots, instructions, references, recorded, targets, image_blocks=()):
    by_function = {r["address"]: r for r in functions}
    ins, incoming = defaultdict(list), defaultdict(list)
    for r in instructions:
        ins[r["function"]].append(r)
    for r in references:
        incoming[r["to"]].append(r)
    review, proofs, transports = [], [], []
    cells = {a: pointer_cells(a, ins[a]) for a in sorted(targets)}
    for s in sorted(slots, key=lambda s: (s["function"], s["kind"], s["ordinal"])):
        a = s["function"]
        match = re.fullmatch(r"Stack\[0x([0-9a-fA-F]+)\]:4", s["storage"])
        if a not in targets or s["kind"] != "parameter" or not match:
            continue
        offset = int(match[1], 16)
        proof = domains.analyze(a, ins[a], offset)
        proof["pointer_cell_evidence"] = cells[a].get(offset, "")
        proofs.append(proof)
        if proof["status"] != "proved_opaque_pointer_domain":
            continue
        f = by_function[a]
        cleanup = forwarding.return_cleanup(a, ins[a])
        failures = []
        if f["signature_source"] in scope.PROTECTED or s["source"] in scope.PROTECTED:
            failures.append("protected declaration requires a reviewed exact transition")
        if (f["custom_storage"] != "false" or f["varargs"] != "false" or f["thunk"] != "false" or
                not cleanup or cleanup["cleanup"] < offset or f["convention"] != "__stdcall"):
            failures.append("not one independently closed callee-cleaned ordinary stack ABI")
        # A dword load alone does not invalidate a concrete scalar pointee.
        # An exact load subsequently used as a memory base is stronger: the
        # transported word is an address, not an asserted integer field.
        eligible = {"/undefined4", "/int", "/uint"}
        if proof["pointer_cell_evidence"]:
            eligible |= {"/undefined4 *", "/int *", "/uint *"}
        if s["type"] not in eligible:
            failures.append("retain concrete pointee or already neutral domain")
        sites = {(r["function"], r["from"]) for r in incoming[a] if "CALL" in r["kind"]}
        actual = {(r["function"], r["address"]) for r in instructions if direct_call(r, a)}
        if (not sites or sites != actual or {c for c, _ in sites} != recorded.get(a, set()) or
                any("CALL" not in r["kind"] for r in incoming[a])):
            failures.append("incomplete/foreign recorded direct-call or non-call coverage")
        for caller, at in sorted(actual):
            transport = arguments.argument(ins[caller], at, a, offset)
            if transport["kind"] == "constant" and image_argument(int(transport["expression"], 16), proof["accesses"], image_blocks):
                transport = dict(transport, kind="image_address", reason="exact immediate transport; all first-level callee accesses fit one readable non-executable image block, with write permission for stores")
            transports.append(dict(function=a, stack_offset=offset, caller=caller, callsite=at, **transport))
            if transport["kind"] == "constant":
                failures.append("nonzero immediate caller word needs an independent address proof")
        review.append(dict(function=a, ordinal=s["ordinal"], stack_offset=offset,
            status="review" if failures else "proposed", domain=proof["domain"],
            expected_name=f["name"], expected_prototype=f["prototype"], expected_source=f["signature_source"],
            expected_parameter_name=s["name"], expected_parameter_type=s["type"],
            expected_parameter_source=s["source"], expected_parameter_storage=s["storage"],
            # A pointer-bearing first word is a private access contract, not
            # an array-of-pointers contract for the incoming object. Keeping
            # the public boundary opaque avoids propagating this one cell
            # over heterogeneous count/payload words in callers.
            proposed_parameter_type="/void *",
            pointer_cell_evidence=proof["pointer_cell_evidence"],
            consumers="|".join(c + ":" + at for c, at in sorted(actual)),
            reason="; ".join(failures) if failures else
            "closed callee address-domain proof; exact recorded call boundaries inspected; rollback candidate only, unresolved caller provenance is not a persistent ABI receipt"))
    return [r for r in review if r["status"] == "proposed"], review, proofs, transports


def machine_scope(parent):
    return parent / "boundary_audit"


def derive(repo, parent):
    boundary.verify(repo, parent)
    root = machine_scope(parent)
    recorded = {r["address"]: {str(c).split(" ", 1)[0] for c in r.get("callers", [])}
                for r in link.read_json(repo / "decomp/ST.exe/functions.json")}
    queue = link.read_tsv(root / "review_queue.tsv")
    targets = {r["function"] for r in queue}
    for r in queue:
        for key in ("direct_callees", "producer_callees", "forwarded_callees", "forwarding_callers"):
            targets.update(filter(None, r.get(key, "").split("|")))
    return infer(*(link.read_tsv(root / "machine" / (n + ".tsv")) for n in
                   ("functions", "slots", "instructions", "references")), recorded, targets,
                 link.read_json(repo / "decomp/ST.exe/memory_map.json"))


def select_domain(review, proofs, domain):
    """Bound a rollback experiment by a proved role, never an address/type name.

    Selection cannot turn review into permission. Keep deferred proposals and
    their complete proof/caller inventory visible for the subsequent coupled
    work; this mode is not a declaration that the omitted domains are correct.
    """
    if domain not in DOMAINS:
        raise link.InventoryError("unknown parameter domain: " + str(domain))
    if domain == "all":
        return review
    cells = set()
    for proof in proofs:
        root = [a for a in proof.get("accesses", ()) if a["level"] == 1]
        if (proof.get("status") == "proved_opaque_pointer_domain" and
                proof.get("domain") == "address_of_pointer_storage" and
                proof.get("pointer_cell_evidence") and root and
                all(a["offset"] == 0 and a["width"] == 4 for a in root)):
            storage = re.fullmatch(r"stack:([0-9]+)", proof.get("storage", ""))
            if storage:
                cells.add((proof["function"], int(storage[1])))
    return [dict(row, status="deferred_domain", reason=row["reason"] +
                 "; outside this exact pointer-cell experiment; retained for coupled follow-up")
            if row["status"] == "proposed" and (row["function"], int(row["stack_offset"])) not in cells
            else dict(row) for row in review]


def plan_domain(output):
    binding = {r["key"]: r["value"] for r in link.read_tsv(output / "binding.tsv")}
    domain = binding.get("parameter_domain", "all")
    if domain not in DOMAINS:
        raise link.InventoryError("unknown sealed parameter domain")
    return domain


def plan(repo, parent, output, domain="all"):
    scope.require_safe_output(repo, output)
    complete, review, proofs, transports = derive(repo, parent)
    review = select_domain(review, proofs, domain)
    proposals = [r for r in review if r["status"] == "proposed"]
    output.mkdir(parents=True, exist_ok=True)
    link.write_tsv(output / "proposals.tsv", list(review[0]) if review else ["function", "status"], proposals)
    link.write_tsv(output / "review.tsv", list(review[0]) if review else ["function", "status"], review)
    link.write_json(output / "proofs.json", proofs)
    link.write_tsv(output / "transports.tsv", list(transports[0]) if transports else ["function", "caller"], transports)
    inspected = {r["function"] for r in complete} | {r["address"] for r in link.read_tsv(parent / "selection.tsv")}
    inspected.update(c.split(":")[0] for r in complete for c in r["consumers"].split("|") if c)
    link.write_tsv(output / "functions.tsv", ["address"], [dict(address=a) for a in sorted(inspected)])
    bindings = dict(schema=SCHEMA, mode="rollback_only", parameter_domain=domain,
        boundary_sha256=link.sha(parent / "boundary_audit/manifest.json"),
        program_semantic_sha256=link.read_json(repo / "recovery/ST.exe/export_receipt.json")["program_semantic_sha256"])
    bindings.update({n: link.sha(output / n) for n in ("proposals.tsv", "review.tsv", "functions.tsv", "proofs.json", "transports.tsv")})
    bindings.update(trial.tool_bindings(repo, TOOLS))
    bindings["decomp/ST.exe/memory_map.json"] = link.sha(repo / "decomp/ST.exe/memory_map.json")
    # The machine proof binds exact input files for the Java preflight too.
    for path in (parent / "boundary_audit").rglob("*"):
        if path.is_file():
            bindings[path.relative_to(repo).as_posix()] = link.sha(path)
    link.write_tsv(output / "binding.tsv", ["key", "value"], [dict(key=k, value=v) for k, v in sorted(bindings.items())])
    return proposals


@verified
def verify_plan(repo, parent, output):
    with tempfile.TemporaryDirectory(prefix="st-parameter-plan-") as temp:
        expected = Path(temp)
        proposals = plan(repo, parent, expected, plan_domain(output))
        for name in ("proposals.tsv", "review.tsv", "functions.tsv", "proofs.json", "transports.tsv", "binding.tsv"):
            if link.sha(expected / name) != link.sha(output / name):
                raise link.InventoryError("parameter plan does not replay: " + name)
    return proposals


def parameter_rows(text):
    return [next(csv.reader(io.StringIO(r), delimiter="\t")) for r in text.split("|")] if text else []


def gate(before, after, proposals):
    old, new = ({r["function"]: r for r in rows} for rows in (before, after))
    if len(old) != len(before) or len(new) != len(after) or old.keys() != new.keys():
        raise link.InventoryError("ABI/function coverage changed")
    changes = defaultdict(dict)
    for p in proposals:
        ordinal = int(p["ordinal"])
        if p["function"] not in old or ordinal in changes[p["function"]]:
            raise link.InventoryError("duplicate/absent parameter proposal")
        changes[p["function"]][ordinal] = p
    for a, prior in old.items():
        current = new[a]
        permitted = {"parameters", "prototype"} if a in changes else set()
        if prior.keys() != current.keys() or any(current[k] != prior[k] for k in prior if k not in permitted):
            raise link.InventoryError("unproposed ABI/name/local/return/storage/protection change: " + a)
        if a not in changes:
            continue
        ps, ns = parameter_rows(prior["parameters"]), parameter_rows(current["parameters"])
        if len(ps) != len(ns) or any(i < 0 or i >= len(ps) for i in changes[a]):
            raise link.InventoryError("parameter count/ordinal changed: " + a)
        for i, (p, n) in enumerate(zip(ps, ns)):
            expected = list(p)
            if i in changes[a]:
                proposal = changes[a][i]
                if (len(p) != 5 or p[:4] != [proposal["expected_parameter_name"], proposal["expected_parameter_type"],
                        proposal["expected_parameter_storage"], proposal["expected_parameter_source"]] or p[3] in scope.PROTECTED):
                    raise link.InventoryError("stale/protected parameter baseline: " + a)
                if proposal["proposed_parameter_type"] != "/void *":
                    raise link.InventoryError("unproved parameter domain: " + a)
                # Parameter.getSource() is the symbol/name source; datatype
                # application updates the function signature source instead.
                expected[1] = proposal["proposed_parameter_type"]
            if n != expected:
                raise link.InventoryError("unproposed parameter change: " + a)
    return dict(status="passed", changed_parameters=len(proposals), persistent_application=False,
                policy="only exact proposed entry-word neutral-pointer domains; all returns, storage, locals and other declarations unchanged")


def verify_trial(repo, parent, output, candidate):
    return trial.verify_trial(repo, parent, output, candidate, contract=sys.modules[__name__])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("plan", "verify"))
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--trial", type=Path)
    parser.add_argument("--domain", choices=DOMAINS, default="all", help="rollback selection only; full caller inspection is retained")
    args = parser.parse_args()
    try:
        if args.mode == "plan":
            print("Rollback-only parameter candidates:", len(plan(args.repo, args.scope, args.plan, args.domain)))
        elif args.trial is None:
            raise ValueError("verify requires --trial")
        else:
            try:
                checked = verify_trial(args.repo, args.scope, args.plan, args.trial)
            except trial.TrialReadabilityError as exc:
                report = dict(status="rejected_readability", persistent_application=False, abi_accepted=False,
                    compiler_checked=False, plan_sha256=link.sha(args.plan / "binding.tsv"),
                    trial_sha256=link.sha(args.trial / "manifest.tsv"), structural_checks=exc.abi,
                    regressions=exc.findings, reason=str(exc))
                link.write_json(args.trial.parent / "parameter_gate.json", report)
                raise
            report = dict(status="structural_checks_passed", persistent_application=False, abi_accepted=False,
                compiler_checked=False, plan_sha256=link.sha(args.plan / "binding.tsv"),
                trial_sha256=link.sha(args.trial / "manifest.tsv"), structural_checks=checked,
                regressions=[], reason="complete shared game/library compiler controls and promotion remain required")
            link.write_json(args.trial.parent / "parameter_gate.json", report)
            print(report)
    except (ValueError, OSError, KeyError, link.InventoryError) as exc:
        parser.exit(1, f"Parameter trial rejected: {exc}\n")


if __name__ == "__main__":
    main()
