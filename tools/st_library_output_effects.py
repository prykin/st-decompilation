#!/usr/bin/env python3
"""Replayable Q-066 outgoing memory-effect and exact wrapper-flow audit.

Instruction effects are independent of declarations. This first layer keeps
full caller/alias/lifetime obligations explicit and grants no mutation from a
matching storage width or a protected type name.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import tempfile

import st_library_boundary as boundary
import st_library_reference as reference
import st_link_surface as link
import st_x86_forwarding as forwarding
import st_x86_memory_effects as memory
import st_x86_call_arguments as arguments
import st_x86_return_roles as return_roles
import st_x86_result_uses as result_uses
import st_x86_parameter_uses as parameter_uses
import st_x86_frame_contracts as frame_contracts
import st_x86_entry_registers as entry_registers
import st_x86_output_buffers as output_buffers
import st_x86_output_consumers as output_consumers
import st_x86_terminal_outputs as terminal_outputs
from st_x86_pointer_calls import PointerCalls
from sttool.producers import producer_digest
from sttool.snapshot import VerificationContext, file_digest

SCHEMA = "st-library-output-effects-v1"
TABLES = {
    "functions.tsv": ("function", "status", "reason", "reachable_instructions", "return_sites"),
    "stores.tsv": ("function", "stack_offset", "store", "width", "source", "domain", "pointer_uses", "reload_role_witnesses", "write_guarantee", "return_sites", "reason"),
    "forwarding.tsv": ("function", "callsite", "target", "target_stack_offset", "incoming_origin", "store_function", "store", "domain", "reason"),
    "caller_arguments.tsv": ("caller", "callsite", "target", "stack_offset", "kind", "offset", "anchor", "expression", "reason"),
    "caller_coverage.tsv": ("function", "stack_offsets", "recorded_callers", "exact_inspected_callers", "missing_callers", "status", "reason"),
    "return_roles.tsv": ("function", "status", "return_sites", "domains", "pointer_anchors", "recursive_calls", "cleanup", "reason"),
    "return_paths.tsv": ("function", "return_site", "domains", "witnesses"),
    "forwarded_return_roles.tsv": ("function", "callsite", "target", "root", "caller_cleanup", "callee_cleanup", "callee_return_sites", "status", "reason"),
    "return_consumers.tsv": ("function", "callsite", "target", "status", "dereferences", "null_tests", "equality_tests", "forwarded_calls", "scalar_uses", "frontiers", "return_forwards", "cycles", "reason"),
    "return_accesses.tsv": ("function", "callsite", "target", "anchor", "offset", "width", "access", "register"),
    "return_flows.tsv": ("function", "callsite", "target", "anchor", "kind", "consumer", "storage", "push"),
    "return_frontiers.tsv": ("function", "callsite", "target", "anchor", "kind", "reason"),
    "return_coverage.tsv": ("function", "root", "recorded_callers", "inspected_callers", "missing_callers", "noncall_references", "callsites", "status", "reason"),
    "consumer_parameters.tsv": ("function", "storage", "status", "load", "register", "dereferences", "scalar_uses", "frontiers", "cycles", "cleanup", "return_sites", "reason"),
    "consumer_parameter_accesses.tsv": ("function", "incoming_storage", "load", "anchor", "offset", "width", "access", "register"),
    "consumer_parameter_frontiers.tsv": ("function", "incoming_storage", "load", "anchor", "kind", "reason"),
    "consumer_parameter_edges.tsv": ("function", "callsite", "target", "anchor", "consumer", "storage", "push", "load", "status", "reason"),
    "consumer_parameter_coverage.tsv": ("function", "storage", "recorded_callers", "inspected_callers", "missing_callers", "noncall_references", "callsites", "status", "reason"),
    "review.tsv": ("id", "function", "category", "callees", "proved_store_effects", "status", "reason", "origin", "proof_id"),
    "frame_contracts.tsv": ("function", "status", "preserved", "cleanup", "returns", "recursive_calls", "entry_reads", "stack_restores", "reason"),
    "call_frame_boundaries.tsv": ("function", "callsite", "target", "anchor", "consumer", "frame_status", "preserved", "cleanup", "no_implicit_inputs", "status", "reason"),
    "entry_register_contracts.tsv": ("function", "register", "status", "checked", "terminals", "saved_pushes", "calls", "reason"),
    "composed_parameters.tsv": ("function", "storage", "status", "load", "register", "dereferences", "scalar_uses", "frontiers", "cycles", "reason"),
    "composed_return_consumers.tsv": ("function", "callsite", "target", "status", "dereferences", "null_tests", "equality_tests", "forwarded_calls", "scalar_uses", "frontiers", "return_forwards", "cycles", "reason"),
    "composed_return_frontiers.tsv": ("function", "callsite", "target", "anchor", "kind", "reason"),
    "composed_call_crossings.tsv": ("function", "callsite", "target", "anchor", "consumer", "retained", "consumed_words", "evidence"),
    "volatile_entry_kills.tsv": ("function", "register", "kill", "checked", "status", "reason"),
    "word_outputs.tsv": ("function", "stack_offset", "status", "offset", "width", "loads", "stores", "returns", "write_guarantee", "stored_domains", "nonnull_write_returns", "return_write_cases", "conditional_reason", "reason"),
    "forwarded_word_outputs.tsv": ("function", "stack_offset", "root", "root_stack_offset", "callsite", "target", "width", "write_guarantee", "nonnull_write_returns", "reason"),
    "word_output_arguments.tsv": ("caller", "callsite", "target", "stack_offset", "kind", "offset", "anchor", "expression", "reason"),
    "output_consumers.tsv": ("function", "callsite", "target", "incoming_storage", "status", "stack_offset", "guard", "success", "reloads", "pointer_reads", "scalar_reads", "frontier_count", "reason"),
    "output_reloads.tsv": ("function", "callsite", "target", "incoming_storage", "output_guard", "stack_offset", "load", "register", "status", "dereferences", "scalar_uses", "equality_tests", "null_tests", "frontiers", "cycles", "reason"),
    "output_consumer_accesses.tsv": ("function", "callsite", "target", "anchor", "offset", "width", "access", "register", "output_callsite", "load", "stack_offset"),
    "output_consumer_flows.tsv": ("function", "callsite", "target", "anchor", "kind", "consumer", "storage", "push", "output_callsite", "load", "stack_offset"),
    "output_consumer_frontiers.tsv": ("function", "callsite", "target", "incoming_storage", "anchor", "kind", "reason"),
    "terminal_outputs.tsv": ("function", "stack_offset", "status", "store", "width", "suffix", "returns", "commit_return", "reason"),
    "forwarded_terminal_outputs.tsv": ("function", "stack_offset", "root", "root_stack_offset", "callsite", "target", "width", "write_guarantee", "nonnull_write_returns", "reason"),
}


def infer(instructions, queue, recorded=None, references=None):
    for row in queue:
        if row.get("origin") not in {"compiler_diagnostic", "source_representation"}:
            raise link.InventoryError("boundary review lacks an explicit supported origin")
        if (row["origin"] == "source_representation") != bool(row.get("proof_id")):
            raise link.InventoryError("boundary review origin disagrees with its proof identity")
    by_function = defaultdict(list)
    for row in instructions:
        by_function[row["function"]].append(row)
    # Include the diagnostic owners and exact inspected callees/producers only.
    targets = {r["function"] for r in queue}
    for row in queue:
        for key in ("direct_callees", "producer_callees", "forwarded_callees", "forwarding_callers"):
            targets.update(filter(None, row.get(key, "").split("|")))
    functions, stores, wrappers = [], [], []
    results = {}
    for address in sorted(targets):
        result = memory.analyze(address, by_function[address])
        results[address] = result
        functions.append({k: result.get(k, "") for k in TABLES["functions.tsv"]})
        stores.extend(result["effects"])
    effects_by_owner = {a: list(r["effects"]) for a, r in results.items() if r["effects"]}
    contracts = {a: w for a in sorted(by_function)
                 if (w := forwarding.linear_wrapper(a, by_function[a], by_function)) is not None}
    pending = dict(contracts)
    # Inspect forwarding callers too, not only wrappers already named by a
    # compiler error. Each closed wrapper is processed once after its callee;
    # cycles without an independent leaf effect never become evidence.
    while True:
        ready = [a for a, w in pending.items() if w["target"] in effects_by_owner]
        if not ready:
            break
        for address in ready:
            wrapper = pending.pop(address)
            forwarded_arguments = wrapper["arguments"].split("|")
            inherited = []
            for effect in effects_by_owner[wrapper["target"]]:
                index = effect["stack_offset"] // 4 - 1
                if not 0 <= index < len(forwarded_arguments):
                    continue
                origin = forwarded_arguments[index]
                wrappers.append(dict(function=address, callsite=wrapper["callsite"], target=wrapper["target"],
                    target_stack_offset=effect["stack_offset"], incoming_origin=origin,
                    store_function=effect["function"], store=effect["store"], domain=effect["domain"],
                    reason="exact stack argument forwarding; no new semantic type or all-path output-write guarantee"))
                if origin.startswith("stack:"):
                    inherited.append(dict(effect, stack_offset=int(origin.split(":")[1])))
            effects_by_owner[address] = inherited
    wrappers.sort(key=lambda r: (r["function"], r["target_stack_offset"], r["store_function"], r["store"]))
    required_slots = defaultdict(set)
    for effect in stores:
        required_slots[effect["function"]].add(effect["stack_offset"])
    for effect in wrappers:
        if effect["incoming_origin"].startswith("stack:"):
            required_slots[effect["function"]].add(int(effect["incoming_origin"].split(":")[1]))
    caller_arguments = []
    exact_callers = defaultdict(set)
    for ins in sorted(instructions, key=lambda r: (r["function"], r["address"])):
        target = ins["targets"]
        if ins["mnemonic"] != "CALL" or target not in required_slots:
            continue
        exact_callers[target].add(ins["function"])
        for offset in sorted(required_slots[target]):
            fact = arguments.argument(by_function[ins["function"]], ins["address"], target, offset)
            caller_arguments.append(dict(caller=ins["function"], callsite=ins["address"], target=target, stack_offset=offset, **fact))
    coverage = []
    for function, slots in sorted(required_slots.items()):
        known = recorded.get(function, set()) if recorded is not None else set()
        missing = known - exact_callers[function]
        coverage.append(dict(function=function, stack_offsets="|".join(map(str, sorted(slots))),
            recorded_callers="|".join(sorted(known)), exact_inspected_callers="|".join(sorted(exact_callers[function])),
            missing_callers="|".join(sorted(missing)),
            status="unavailable" if recorded is None else "missing" if missing else "recorded_covered",
            reason="recorded direct edges only; address-taken/dynamic coverage, alias and post-call consumption remain separate obligations"))
    roles = [return_roles.analyze(a, by_function[a]) for a in sorted(targets)]
    paths = [r for role in roles for r in role["returns"]]
    roots = {r["function"]: r["function"] for r in roles if r["status"] == "proved_pointer_role"}
    forwarded_roles, pending = [], dict(contracts)
    while True:
        ready = [a for a, w in pending.items() if w["target"] in roots]
        if not ready:
            break
        for a in ready:
            w = pending.pop(a)
            roots[a] = roots[w["target"]]
            forwarded_roles.append(dict(function=a, callsite=w["callsite"], target=w["target"], root=roots[a],
                caller_cleanup=w["caller_cleanup"], callee_cleanup=w["callee_cleanup"],
                callee_return_sites=w["callee_return_sites"], status="proved_forwarding_role",
                reason="unchanged full EAX from independent pointer-role root; exact stack cleanup; caller consumption, pointee and protected ABI transition still required"))
    forwarded_roles.sort(key=lambda r: r["function"])
    consumers, return_coverage = [], []
    for target, root in sorted(roots.items()):
        calls = [r for r in instructions if r["mnemonic"] == "CALL" and r["targets"] == target]
        inspected = {r["function"] for r in calls if result_uses.direct_call(r, target)}
        known = recorded.get(target, set()) if recorded is not None else set()
        incoming = [r for r in references or [] if r["to"] == target and "CALL" not in r["kind"]]
        missing = known - inspected
        return_coverage.append(dict(function=target, root=root, recorded_callers="|".join(sorted(known)),
            inspected_callers="|".join(sorted(inspected)), missing_callers="|".join(sorted(missing)),
            noncall_references="|".join(sorted({r["from"] + ":" + r["kind"] for r in incoming})),
            callsites=len(calls), status="unavailable" if recorded is None or references is None else
            "review" if missing or incoming else "recorded_covered",
            reason="direct machine sites only; source-symbol/table/dynamic targets and downstream callee contracts are independent obligations"))
        consumers.extend(result_uses.analyze(r["function"], by_function[r["function"]], r["address"], target)
                         for r in sorted(calls, key=lambda r: (r["function"], r["address"])))
    reviews = []
    # Follow only exact outgoing PUSH identities from the returned-word slices.
    # The receiver is deliberately not inferred from a calling-convention name;
    # computed targets and unproved pushes remain in return_frontiers.tsv.
    outgoing = [r for c in consumers for r in c["flows"]
                if r["kind"] == "argument" and r["consumer"] and r["storage"].startswith("stack:")]
    entry_uses, parameter_coverage = {}, []
    for function, storage in sorted({(r["consumer"], r["storage"]) for r in outgoing}):
        entry = parameter_uses.analyze(function, by_function[function], int(storage.split(":")[1]))
        cleanup = forwarding.return_cleanup(function, by_function[function])
        entry.update(cleanup=cleanup["cleanup"] if cleanup else "",
                     return_sites=cleanup["return_sites"] if cleanup else "")
        entry_uses[function, storage] = entry
        calls = [r for r in instructions if result_uses.direct_call(r, function)]
        inspected = {r["function"] for r in calls}
        known = recorded.get(function, set()) if recorded is not None else set()
        incoming = [r for r in references or [] if r["to"] == function and "CALL" not in r["kind"]]
        missing = known - inspected
        parameter_coverage.append(dict(function=function, storage=storage,
            recorded_callers="|".join(sorted(known)), inspected_callers="|".join(sorted(inspected)),
            missing_callers="|".join(sorted(missing)),
            noncall_references="|".join(sorted({r["from"] + ":" + r["kind"] for r in incoming})),
            callsites=len(calls), status="unavailable" if recorded is None or references is None else
            "review" if missing or incoming else "recorded_covered",
            reason="instruction inspection only; other callers' transported value domains and address-taken/dynamic coverage still require proof"))
    parameter_edges = []
    for row in outgoing:
        entry = entry_uses[row["consumer"], row["storage"]]
        parameter_edges.append(dict(row, load=entry["load"], status=entry["status"],
            reason="exact returned-word PUSH to independently inspected incoming word; " +
                   "register restoration, escaped memory, full entry-use coverage and pointee remain separate; " + entry["reason"]))
    for row in queue:
        relevant = {row["function"]}
        for key in ("direct_callees", "producer_callees", "forwarded_callees", "forwarding_callers"):
            relevant.update(filter(None, row.get(key, "").split("|")))
        found = [e for e in stores if e["function"] in relevant]
        reviews.append(dict(id=row["id"], function=row["function"], category=row["category"],
            origin=row["origin"], proof_id=row.get("proof_id", ""),
            callees="|".join(sorted(relevant - {row["function"]})),
            proved_store_effects="|".join(e["function"] + ":" + e["store"] + ":" + e["domain"] for e in found),
            status="review", reason="; ".join(filter(None, [
                "exact callee stores available; require full caller consumption, alias and post-call lifetime proof" if found else
                "no complete call-free outgoing effect proof in the inspected boundary",
                "same-location reload is not the same SSA value" if any(e["reload_role_witnesses"] for e in found) else "",
                "pointer return role proved for " + "|".join(sorted(relevant & roots.keys())) +
                "; exact pointee/caller ABI and local lifetime remain unproved" if relevant & roots.keys() else "",
                "protected declarations require reviewed transitions; nominal types are not evidence"]))))
    data = dict(zip(TABLES, (functions, stores, wrappers, caller_arguments, coverage,
                            [{k: r[k] for k in TABLES["return_roles.tsv"]} for r in roles], paths, forwarded_roles,
                            [{k: r[k] for k in TABLES["return_consumers.tsv"]} for r in consumers],
                            [a for r in consumers for a in r["accesses"]],
                            [a for r in consumers for a in r["flows"]],
                            [a for r in consumers for a in r["issues"]], return_coverage,
                            [{k: r[k] for k in TABLES["consumer_parameters.tsv"]} for r in entry_uses.values()],
                            [a for r in entry_uses.values() for a in r["accesses"]],
                            [a for r in entry_uses.values() for a in r["issues"]], parameter_edges,
                            parameter_coverage, reviews)))
    # This is a separate obligation layer. A proved saved-register frame does
    # not silently erase the original callee/argument/effect frontier.
    contracts = frame_contracts.infer(by_function)
    no_use = entry_registers.infer(by_function, contracts)
    frontiers = [r for c in consumers for r in c["issues"] if r["kind"] == "call_boundary"]
    needed = set(roots) | {a for a, _ in entry_uses}
    boundaries = []
    for item in frontiers:
        ins = next((r for r in by_function[item["function"]] if r["address"] == item["anchor"]), {})
        target = ins.get("targets", "")
        exact = ins and result_uses.direct_call(ins, target)
        proof = contracts.get(target, {}) if exact else {}
        if exact:
            needed.add(target)
        boundaries.append(dict(function=item["function"], callsite=item["callsite"], target=item["target"],
            anchor=item["anchor"], consumer=target if exact else "", frame_status=proof.get("status", "review"),
            preserved=proof.get("preserved", ""), cleanup=proof.get("cleanup", ""), status="review",
            no_implicit_inputs="|".join(sorted(r["register"] for r in no_use if exact and r["function"] == target)),
            reason=("exact balanced-frame preservation proved; incoming argument domains, memory effects and post-call lifetime remain separate" if proof.get("status") == "proved_frame_contract" else
                    proof.get("reason", "computed or uninspected callee; no frame-preservation assumption"))))
    data["frame_contracts.tsv"] = [contracts[a] for a in sorted(needed) if a in contracts]
    data["call_frame_boundaries.tsv"] = sorted(boundaries, key=lambda r: (r["function"], r["callsite"], r["anchor"]))
    data["entry_register_contracts.tsv"] = [r for r in no_use if r["function"] in needed]
    # Retain the standalone reports as controls; composition is independently
    # replayed from this machine snapshot, not from their status strings.
    calls = PointerCalls(by_function)
    parameters = calls.infer_parameters({(a, int(s.split(":")[1])) for a, s in entry_uses})
    composed = [result_uses.analyze(r["function"], by_function[r["function"]], r["callsite"], r["target"],
                                  call_boundary=calls.cross) for r in consumers]
    data["composed_parameters.tsv"] = [{k: r[k] for k in TABLES["composed_parameters.tsv"]}
                                       for _, r in sorted(parameters.items())]
    data["composed_return_consumers.tsv"] = [{k: r[k] for k in TABLES["composed_return_consumers.tsv"]} for r in composed]
    data["composed_return_frontiers.tsv"] = [a for r in composed for a in r["issues"]]
    data["composed_call_crossings.tsv"] = sorted(
        [a for r in list(parameters.values()) + composed for a in r["call_crossings"]],
        key=lambda r: (r["function"], r["callsite"], r["anchor"], r["retained"], r["evidence"]))
    data["volatile_entry_kills.tsv"] = [r for _, r in sorted(calls.entry_kills.items())]
    # Exact output storage is a separate obligation from the output's value
    # domain. Preserve the prior generic effect/caller reports unchanged.
    cells = [output_buffers.prove(a, by_function[a], s) for a, s in
             sorted({(e["function"], e["stack_offset"]) for e in stores})]
    data["word_outputs.tsv"] = cells
    terminal = [terminal_outputs.prove(r["function"], by_function[r["function"]], r["stack_offset"])
                for r in cells if r["status"] == "proved_word_output_extent"]
    data["terminal_outputs.tsv"] = terminal
    proved = {(r["function"], r["stack_offset"]): dict(r, root=r["function"], root_stack_offset=r["stack_offset"])
              for r in cells if r["status"] == "proved_word_output_extent"}
    forwarded = []
    wrapper_contracts = {a: w for a in sorted(by_function)
                         if (w := forwarding.linear_wrapper(a, by_function[a], by_function)) is not None}
    while True:
        additions = {}
        for a, w in wrapper_contracts.items():
            origins = w["arguments"].split("|")
            for (target, s), cell in sorted(proved.items()):
                if target != w["target"] or s // 4 > len(origins):
                    continue
                incoming = origins[s // 4 - 1]
                if not incoming.startswith("stack:"):
                    continue
                key = a, int(incoming.split(":")[1])
                # Reusing one input for several outgoing parameters would
                # couple their effects and is not a single-cell wrapper proof.
                if origins.count(incoming) != 1 or key in proved:
                    continue
                candidate = dict(cell, function=a, stack_offset=key[1])
                if key in additions and additions[key] != candidate:
                    raise link.InventoryError("ambiguous output-cell forwarding")
                additions[key] = candidate
                forwarded.append(dict(function=a, stack_offset=key[1], root=cell["root"],
                    root_stack_offset=cell["root_stack_offset"], callsite=w["callsite"], target=target,
                    width=4, write_guarantee=cell["write_guarantee"],
                    nonnull_write_returns=cell["nonnull_write_returns"],
                    reason="exact one-to-one wrapper argument and cleanup; inherits only the fixed output extent, not its pointee or an unconditional write"))
        if not additions:
            break
        proved.update(additions)
    data["forwarded_word_outputs.tsv"] = sorted(forwarded, key=lambda r: (r["function"], r["stack_offset"]))
    terminal_roots = {(r["function"], r["stack_offset"]) for r in terminal if r["status"] == "proved_terminal_word_output"}
    data["forwarded_terminal_outputs.tsv"] = [dict(r, reason=
        "exact one-to-one stack forwarding and private epilogue; terminal-store root independently proved; caller adapter, alias/order control and public types remain separate")
        for r in data["forwarded_word_outputs.tsv"] if (r["root"], r["root_stack_offset"]) in terminal_roots]
    data["word_output_arguments.tsv"] = []
    guarded_consumers = []
    for ins in sorted(instructions, key=lambda r: (r["function"], r["address"])):
        target = ins["targets"]
        if not result_uses.direct_call(ins, target):
            continue
        for a, s in sorted(proved):
            if a == target:
                fact = arguments.argument(by_function[ins["function"]], ins["address"], target, s,
                                          disjoint_frame_writes=True)
                data["word_output_arguments.tsv"].append(dict(caller=ins["function"], callsite=ins["address"],
                    target=target, stack_offset=s, **fact))
                if fact["kind"] == "stack_address":
                    guarded_consumers.append(output_consumers.analyze(ins["function"], by_function[ins["function"]],
                                             ins["address"], target, proved[a, s]))
    data["output_consumers.tsv"] = [{k: r[k] for k in TABLES["output_consumers.tsv"]} for r in guarded_consumers]
    for table, key in (("output_reloads.tsv", "reads"), ("output_consumer_accesses.tsv", "accesses"),
                       ("output_consumer_flows.tsv", "flows"), ("output_consumer_frontiers.tsv", "frontiers")):
        data[table] = [a for r in guarded_consumers for a in r[key]]
    return data


def derive(repo, parent):
    boundary.verify(repo, parent)
    root = parent / "boundary_audit"
    recorded = {r["address"]: {str(c).split(" ", 1)[0] for c in r.get("callers", [])}
                for r in link.read_json(repo / "decomp/ST.exe/functions.json")}
    return infer(link.read_tsv(root / "machine/instructions.tsv"), link.read_tsv(root / "review_queue.tsv"), recorded,
                 link.read_tsv(root / "machine/references.tsv"))


def render(repo, parent, out):
    data = derive(repo, parent)
    out.mkdir(parents=True)
    for name, rows in data.items():
        link.write_tsv(out / name, TABLES[name], rows)
    summary = dict(schema=SCHEMA, status="passed", mode="machine_effect_audit", mutation_enabled=False,
                   inspected_targets=len(data["functions.tsv"]),
                   function_results=dict(sorted(Counter(r["status"] for r in data["functions.tsv"]).items())),
                   stores=len(data["stores.tsv"]), store_domains=dict(sorted(Counter(r["domain"] for r in data["stores.tsv"]).items())),
                   wrapper_effects=len(data["forwarding.tsv"]),
                   review_rows=len(data["review.tsv"]),
                   diagnostic_rows=sum(r["origin"] == "compiler_diagnostic" for r in data["review.tsv"]),
                   representation_obligations=sum(r["origin"] == "source_representation" for r in data["review.tsv"]), automatic_apply=0)
    summary["caller_argument_kinds"] = dict(sorted(Counter(r["kind"] for r in data["caller_arguments.tsv"]).items()))
    summary["caller_arguments"] = len(data["caller_arguments.tsv"])
    summary["caller_coverage"] = dict(sorted(Counter(r["status"] for r in data["caller_coverage.tsv"]).items()))
    summary["missing_callers"] = len({a for r in data["caller_coverage.tsv"] for a in r["missing_callers"].split("|") if a})
    summary["return_roles"] = dict(sorted(Counter(r["status"] for r in data["return_roles.tsv"]).items()))
    summary["forwarded_pointer_returns"] = len(data["forwarded_return_roles.tsv"])
    summary["return_consumers"] = dict(sorted(Counter(r["status"] for r in data["return_consumers.tsv"]).items()))
    summary["return_accesses"] = len(data["return_accesses.tsv"])
    summary["return_flows"] = len(data["return_flows.tsv"])
    summary["return_frontiers"] = dict(sorted(Counter(r["kind"] for r in data["return_frontiers.tsv"]).items()))
    summary["consumer_parameters"] = dict(sorted(Counter(r["status"] for r in data["consumer_parameters.tsv"]).items()))
    summary["consumer_parameter_edges"] = len(data["consumer_parameter_edges.tsv"])
    summary["consumer_parameter_accesses"] = len(data["consumer_parameter_accesses.tsv"])
    summary["frame_contracts"] = dict(sorted(Counter(r["status"] for r in data["frame_contracts.tsv"]).items()))
    summary["call_frame_boundaries"] = dict(sorted(Counter(r["frame_status"] for r in data["call_frame_boundaries.tsv"]).items()))
    summary["entry_register_contracts"] = len(data["entry_register_contracts.tsv"])
    summary["composed_pointer_parameters"] = len(data["composed_parameters.tsv"])
    summary["composed_return_consumers"] = dict(sorted(Counter(r["status"] for r in data["composed_return_consumers.tsv"]).items()))
    summary["composed_call_crossings"] = len(data["composed_call_crossings.tsv"])
    summary["composed_return_frontiers"] = dict(sorted(Counter(r["kind"] for r in data["composed_return_frontiers.tsv"]).items()))
    summary["volatile_entry_kills"] = len(data["volatile_entry_kills.tsv"])
    summary["word_outputs"] = dict(sorted(Counter(r["status"] for r in data["word_outputs.tsv"]).items()))
    summary["forwarded_word_outputs"] = len(data["forwarded_word_outputs.tsv"])
    summary["word_output_argument_kinds"] = dict(sorted(Counter(r["kind"] for r in data["word_output_arguments.tsv"]).items()))
    summary["output_consumers"] = dict(sorted(Counter(r["status"] for r in data["output_consumers.tsv"]).items()))
    summary["output_reloads"] = len(data["output_reloads.tsv"])
    summary["output_consumer_frontiers"] = dict(sorted(Counter(r["kind"] for r in data["output_consumer_frontiers.tsv"]).items()))
    summary["terminal_outputs"] = dict(sorted(Counter(r["status"] for r in data["terminal_outputs.tsv"]).items()))
    summary["forwarded_terminal_outputs"] = len(data["forwarded_terminal_outputs.tsv"])
    link.write_json(out / "summary.json", summary)
    # These files are newly produced output, not input artifacts. Do not seal
    # the incomplete directory before its manifest has been written.
    payload = {p.relative_to(out).as_posix(): file_digest(p) for p in sorted(out.rglob("*")) if p.is_file()}
    link.write_json(out / "manifest.json", dict(schema=SCHEMA,
        boundary_manifest_sha256=link.sha(parent / "boundary_audit/manifest.json"),
        producer_sha256=producer_digest(Path(__file__)), files=payload))
    return summary


def run(repo, parent, mode):
    target = parent / "output_effect_audit"
    boundary.scope.require_safe_output(repo, target)
    # Publication uses rename; staging must share the bind-mounted filesystem.
    with tempfile.TemporaryDirectory(prefix=".output-effects-stage-", dir=parent) as temp:
        expected = Path(temp) / "tree"
        # Seal every input and replay artifact while the temporary tree still
        # exists. Publication is a write, not a memoized read-only verifier.
        with VerificationContext(repo):
            summary = render(repo, parent, expected)
            if mode == "verify":
                reference.check_files(target, reference.file_hashes(expected))
        if mode == "publish":
            reference.promote(expected, target, "manifest.json")
        return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("publish", "verify"))
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--scope", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(run(args.repo, args.scope, args.mode))
    except (OSError, ValueError, KeyError, link.InventoryError) as exc:
        parser.exit(1, f"Library outgoing-effect audit rejected: {exc}\n")


if __name__ == "__main__":
    main()
