#!/usr/bin/env python3
"""Read-only, diagnostic-rooted library caller coverage and machine evidence.

The expanded inspection never expands the selected export/mutation scope.
Current declarations and compiler complaints are not independent ABI proofs.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
from pathlib import Path
import re
import shutil
import tempfile

import st_library_breakpoints as bp
import st_library_reference as reference
import st_library_scope as scope
import st_library_views as views
import st_link_surface as link
import st_x86_forwarding as forwarding
from st_library_epoch_chain import validated_epoch, epoch_binding
from st_library_epoch_obligations import retained_word_views
from st_x86_result_uses import direct_call as proved_direct_call
from sttool.snapshot import verified

SCHEMA = "st-library-boundary-v1"
TOOLS = ("tools/st_library_boundary.py", "tools/st_library_scope.py", "tools/st_library_views.py", "tools/st_x86_forwarding.py",
         "tools/st_library_reference.py", "tools/st_library_breakpoints.py", "tools/st_link_surface.py",
         "tools/st_library_epoch_chain.py", "tools/st_library_epoch_obligations.py",
         "scripts/STLibraryEvidenceAnalyzer.java", "scripts/STLibraryScope.java")


def producer_boundaries(facts, function, nodes):
    """Find exact call definitions, not nearby calls or inferred producer types.

    Only whole-width COPY/CAST/PHI edges carry a value to an earlier definition.
    A LOAD, arithmetic, INDIRECT or unresolved definition is an explicit stop.
    Reaching CALL licenses caller inspection, never trust in its return type.
    """
    pending, seen, found, stops = list(nodes), set(), set(), set()
    while pending:
        node = pending.pop()
        if node in seen:
            continue
        seen.add(node)
        if len(seen) > 256:
            stops.add("producer traversal limit")
            break
        definition = facts.defs.get((function, node))
        if definition is None:
            stops.add("entry/storage root:" + node)
            continue
        if definition["opcode"] == "CALL":
            ins = facts.ins.get((function, definition["anchor"]), {})
            targets = ins.get("targets", "").split("|")
            if ins.get("mnemonic") == "CALL" and len(targets) == 1 and re.fullmatch(r"[0-9A-F]{8}", targets[0]):
                found.add((definition["anchor"], targets[0]))
            else:
                stops.add("unresolved machine producer:" + definition["anchor"])
        elif definition["opcode"] in {"COPY", "CAST", "MULTIEQUAL"}:
            width = views.split_node(node)
            if width and definition["args"] and all(views.split_node(n) and views.split_node(n)[2] == width[2] for n in definition["args"]):
                pending.extend(definition["args"])
            else:
                stops.add("partial-width producer:" + definition["anchor"])
        else:
            stops.add(definition["opcode"] + ":" + definition["anchor"])
    return sorted(found), sorted(stops)


def forwarding_closure(roots, machine):
    """Close only exact, already inspected wrapper edges in both directions.

    A sibling wrapper need not itself have a compiler diagnostic. Its recorded
    callers still consume the same leaf contract and must be inspected before
    that contract changes. Unrelated ordinary calls and unrooted cycles cannot
    expand this inspection; no export or mutation membership is conferred.
    """
    contracts = {at: value for at in sorted(machine)
                 if (value := forwarding.linear_wrapper(at, machine[at], machine)) is not None}
    predecessors = defaultdict(set)
    for at, value in contracts.items():
        predecessors[value["target"]].add(at)
    reached, pending, callees, callers = set(roots), list(sorted(roots)), set(), set()
    while pending:
        at = pending.pop()
        neighbors = set(predecessors[at])
        callers.update(neighbors)
        if at in contracts:
            target = contracts[at]["target"]
            callees.add(target)
            neighbors.add(target)
        for target in sorted(neighbors - reached):
            reached.add(target)
            pending.append(target)
    return sorted(callees), sorted(callers)


def representation_obligations(facts, proofs):
    """Retain verified transport views after their compiler errors disappear.

    The caller first verifies/replays the complete breakpoint projection.
    These are review roots, not new diagnostics or permission to mutate an ABI.
    """
    rows, seen = [], set()
    for proof in sorted(proofs, key=lambda r: (r["address"], r["anchor"], r["kind"], r["id"])):
        if proof["status"] != "apply" or proof["kind"] not in {"terminal_word_output", "pointer_word_store", "stack_address_word_argument", "word_alias_argument", "word_alias_assignment"}:
            continue
        address, anchor, line = proof["address"], proof["anchor"], int(proof["line"])
        key = (address, anchor, proof["kind"])
        if proof["kind"] == "stack_address_word_argument":
            key += (str(proof["offset"]),)
        if proof["kind"].startswith("word_alias_"):
            key += (proof["storage"], str(proof["offset"]))
        if key in seen or int(proof["width"]) != 4:
            raise link.InventoryError("duplicate or non-word transport obligation")
        seen.add(key)
        ins = facts.ins.get((address, anchor), {})
        tokens = facts.tokens[address, line]
        opcode = "STORE" if proof["kind"] == "pointer_word_store" else "PTRSUB" if proof["kind"] == "word_alias_assignment" else "CALL"
        if not ins or not any(t.get("anchor") == anchor and t.get("opcode") == opcode for t in tokens):
            raise link.InventoryError("transport obligation lost its exact machine/markup anchor")
        target = ins.get("targets", "") if opcode == "CALL" else ""
        if (target and not proved_direct_call(ins, target)) or (opcode == "CALL" and not target):
            raise link.InventoryError("transport obligation lost its exact direct target")
        rows.append(dict(id="view:" + ":".join(key), diagnostic_id="", address=address,
            line=line, kind=proof["kind"], message="representation repaired; public ABI/pointee and complete lifetime remain review",
            machine_anchors=anchor, direct_callees=target, machine_covered_callees=target,
            recorded_required_callers="", missing_machine_callers="",
            coverage="recorded edges only; representation repair is not semantic/ABI acceptance",
            consumed_storage="|".join(sorted({t["node"] for t in tokens if t.get("node")})),
            observed_domains="|".join(sorted({t["type"] for t in tokens if t.get("type")})),
            cfg_complete="review", status="review", automatic_apply=0,
            reason="retained independently verified transport recipe; never discard its boundary because compilation now succeeds",
            origin="source_representation", proof_id=proof["id"]))
    return rows


def discovery(repo, parent, known_machine=None):
    bp.verify_debt(repo, parent)
    projected = parent / "breakpoint_view/machine"
    facts = views.Facts(parent, projected)
    diagnostics = link.read_tsv(parent / "breakpoint_debt/diagnostics.tsv")
    for d in diagnostics:
        anchors = sorted({t["anchor"] for t in facts.tokens[d["address"], int(d["line"])] if t["anchor"]})
        d["id"] = hashlib.sha256((d["address"] + "|" + "|".join(anchors) + "|" + d["kind"] + "|" + d["message"]).encode()).hexdigest()[:20]
    rows = views.boundary_review(facts, diagnostics, parent, repo)
    errors = [d for d in diagnostics if d["severity"] == "error"]
    if len(rows) != len(errors):
        raise link.InventoryError("new diagnostic layer needs an explicit boundary discovery rule")
    for row in rows:
        row.update(origin="compiler_diagnostic", proof_id="")
    current_views = representation_obligations(facts, link.read_tsv(parent / "breakpoint_view/storage_views.tsv"))
    rows.extend(current_views)
    rows.extend(retained_word_views(facts, validated_epoch(repo, parent), current_views))
    functions = {f["address"]: f for f in link.read_json(repo / "decomp/ST.exe/functions.json")}
    inspected = {r["address"] for r in link.read_tsv(parent / "inspect_functions.tsv")}
    machine = defaultdict(list)
    # The previous iteration is a complete superset, never an unchecked file
    # overlay. New sibling wrappers often exist only in this expanded scope.
    for ins in link.read_tsv((known_machine or parent / "machine") / "instructions.tsv"):
        machine[ins["function"]].append(ins)
    for row in rows:
        nodes = {t["node"] for t in facts.tokens[row["address"], int(row["line"])] if t["node"]}
        producers, stops = producer_boundaries(facts, row["address"], nodes)
        if row["id"].startswith("epoch-view:") and not int(row["line"]):
            stops.append("no unique current markup for retained epoch anchor")
        row["producer_callees"] = "|".join(sorted({target for _, target in producers}))
        row["producer_anchors"] = "|".join(at + ":" + target for at, target in producers)
        row["producer_frontiers"] = "|".join(stops)
        targets = {row["address"], *filter(None, row["direct_callees"].split("|")), *(target for _, target in producers)}
        forwarded, wrappers = forwarding_closure(targets, machine)
        row["forwarded_callees"] = "|".join(forwarded)
        row["forwarding_callers"] = "|".join(wrappers)
        targets.update(forwarded)
        targets.update(wrappers)
        required = {str(c).split(" ", 1)[0] for target in targets for c in functions.get(target, {}).get("callers", [])}
        row["recorded_required_callers"] = "|".join(sorted(required))
        row["missing_machine_callers"] = "|".join(sorted(required - inspected))
    return rows


def expanded_plan(repo, parent, output, known_machine=None):
    scope.require_safe_output(repo, output)
    rows = discovery(repo, parent, known_machine)
    data = scope.verify_plan(repo, repo / "recovery/ST.exe/link_surface", parent)
    original = set(data["inspected"])
    for row in rows:
        for address in filter(None, (row["producer_callees"] + "|" + row["forwarded_callees"] + "|" + row["forwarding_callers"]).split("|")):
            key = "fn:" + address
            if key not in data["nodes"]:
                raise link.InventoryError("machine producer lacks accepted identity: " + address)
            data["inspected"].setdefault(key, "diagnostic_producer_read_only")
    required = {a for r in rows for a in r["recorded_required_callers"].split("|") if a}
    for address in sorted(required):
        key = "fn:" + address
        if key not in data["nodes"]:
            raise link.InventoryError("recorded caller lacks accepted identity: " + address)
        data["inspected"].setdefault(key, "diagnostic_caller_read_only")
    data["binding"].update(parent_scope_sha256=link.sha(parent / "manifest.json"),
                           diagnostic_manifest_sha256=link.sha(parent / "breakpoint_debt/manifest.json"),
                           representation_manifest_sha256=link.sha(parent / "breakpoint_view/manifest.json"),
                           accepted_epoch_sha256=epoch_binding(parent),
                           boundary_generator_sha256=link.sha(Path(__file__)))
    data["binding"]["forwarding_analyzer_sha256"] = link.sha(repo / "tools/st_x86_forwarding.py")
    scope.write_plan(data, output)
    reasons = []
    for row in rows:
        for address in filter(None, row["recorded_required_callers"].split("|")):
            reasons.append(dict(caller=address, diagnostic=row["id"], function=row["address"],
                direct_callees=row["direct_callees"], producer_callees=row["producer_callees"], added=int("fn:" + address not in original),
                reason="recorded incoming edge required for the diagnostic owner/callee; inspection only, not full runtime closure"))
    link.write_tsv(output / "caller_reasons.tsv", ["caller", "diagnostic", "function", "direct_callees", "producer_callees", "added", "reason"], reasons)
    link.write_tsv(output / "discovery.tsv", list(rows[0]) if rows else ["id", "address", "reason"], rows)
    return rows


@verified
def verify_plan(repo, parent, plan, machine):
    validate_iteration(repo, parent, plan, machine)
    with tempfile.TemporaryDirectory(prefix="st-boundary-plan-") as temp:
        expected = Path(temp)
        rows = expanded_plan(repo, parent, expected, machine)
        for name in (*scope.PLAN_FILES, "caller_reasons.tsv", "discovery.tsv"):
            if link.sha(expected / name) != link.sha(plan / name):
                raise link.InventoryError("boundary inspection differs from exact discovery: " + name)
    return rows


def validate_iteration(repo, parent, plan, machine):
    """Bind inspected facts before using them to discover the next scope."""
    binding = {r["key"]: r["value"] for r in link.read_tsv(plan / "binding.tsv")}
    parent_binding = {r["key"]: r["value"] for r in link.read_tsv(parent / "binding.tsv")}
    if (binding.get("program_semantic_sha256") != parent_binding["program_semantic_sha256"] or
            binding.get("parent_scope_sha256") != link.sha(parent / "manifest.json") or
            binding.get("diagnostic_manifest_sha256") != link.sha(parent / "breakpoint_debt/manifest.json") or
            binding.get("representation_manifest_sha256") != link.sha(parent / "breakpoint_view/manifest.json") or
            binding.get("accepted_epoch_sha256") != epoch_binding(parent) or
            binding.get("boundary_generator_sha256") != link.sha(Path(__file__)) or
            binding.get("forwarding_analyzer_sha256") != link.sha(repo / "tools/st_x86_forwarding.py")):
        raise link.InventoryError("stale boundary iteration inputs")
    scope.verify_machine(repo, plan, machine)


def extend_plan(repo, parent, plan, machine, output):
    validate_iteration(repo, parent, plan, machine)
    expanded_plan(repo, parent, output, machine)
    return all(link.sha(plan / name) == link.sha(output / name)
               for name in (*scope.PLAN_FILES, "caller_reasons.tsv", "discovery.tsv"))


def machine_cfg(function, instructions, continuations):
    # Do not extend the INT3 assumption to unproved boundary functions.
    normalized = []
    for original in instructions:
        row = dict(original)
        next_at = continuations.get((function, row["address"]))
        if next_at:
            if row["mnemonic"] != "INT3" or row["length"] != "1":
                raise link.InventoryError("changed proved breakpoint instruction")
            row.update(fallthrough=next_at, flow="FALL_THROUGH", targets="")
        normalized.append(row)
    return scope.cfg_facts(function, normalized)


def parameter_accesses(function, instructions):
    """Exact EBP-relative operand facts; deliberately not incoming ABI inference.

    An incoming slot can be overwritten or address-passed. These rows retain
    every access and never mistake a later view for its entry semantic type.
    """
    rows = []
    for ins in instructions:
        for operand, text in enumerate(ins["instruction"].split(" ", 1)[-1].split(",")):
            match = re.fullmatch(r"(?:(byte|word|dword|qword|float|double) ptr )?\[EBP(?: \+ (-?0x[0-9a-fA-F]+|-?\d+))?\]", text.strip())
            if not match:
                continue
            offset = int(match[2], 0) if match[2] else 0
            if offset < 8:
                continue
            width = {"byte": 1, "word": 2, "dword": 4, "qword": 8, "float": 4, "double": 8}.get(match[1], 0)
            writes = {"MOV", "ADD", "ADC", "SUB", "SBB", "AND", "OR", "XOR", "INC", "DEC", "POP",
                      "NEG", "NOT", "SHL", "SHR", "SAR", "SAL", "ROL", "ROR", "FST", "FSTP", "FIST", "FISTP", "FISTTP"}
            reads = {"MOV", "MOVSX", "MOVZX", "CMP", "TEST", "PUSH", "CALL", "JMP", "FLD", "FILD"}
            kind = ("address" if ins["mnemonic"] == "LEA" else
                    "write_or_read_modify_write" if operand == 0 and (ins["mnemonic"] in writes or ins["mnemonic"].startswith("SET")) else
                    "read" if ins["mnemonic"] in reads or operand > 0 else "operand_access")
            rows.append(dict(function=function, address=ins["address"], ebp_offset=f"0x{offset:X}", width=width,
                             operation=kind, instruction=ins["instruction"], entry_type_proved=0,
                             reason="exact operand only; frame origin, pre-write lifetime, address escapes and all-path effects still require proof"))
    return rows


def classify(row):
    if row["kind"] in {"word_alias_argument", "word_alias_assignment"}:
        return "corresponding_word_view", "exact corresponding signed/unsigned single-cell access only; retain shared parameter, recursive-node and return ABI obligations"
    if row["kind"] == "stack_address_word_argument":
        return "array_argument_domain", "retain public parameter and downstream computed-call domains; exact pointer bits in a neutral stack word are not pointee/ABI recovery"
    if row["kind"] == "terminal_word_output":
        return "output_buffer_indirection", "retain the exact output extent, alias and full caller/lifetime obligations; a guarded representation adapter does not prove a public pointee"
    if row["kind"] == "pointer_word_store":
        return "owner_field_pointer_role", "retain producer return and exact owner-field consumer obligations; the representation store is not a semantic pointer field"
    message = row["message"]
    if row["kind"] == "non_callable_value" or "void *" in message and "indirection" in message:
        return "callable_member", "prove every stored target/slot ABI and receiver/argument consumption; current void declaration is not a callable ABI"
    if row["kind"] == "call_argument_type":
        if "**" in message:
            return "output_buffer_indirection", "prove callee pointee stores and every caller output lifetime; word width alone does not establish pointer depth"
        if "[" in message:
            return "array_argument_domain", "prove incoming slot is an output-buffer address before any overwrite; array decay and current scalar declaration do not decide ABI"
        return "call_boundary_domain", "close exact caller/callee storage and full def-use domains; do not repair an argument with a compiler-directed cast"
    if "assigning to 'undefined4'" in message and "DArrayTy *" in message:
        return "owner_field_pointer_role", "prove producer return domain and all uses of the exact owner member; neither protected class layout nor DArray declaration is an independent pointer proof"
    if re.search(r"from (?:incompatible type )?'void \*'", message):
        return "heterogeneous_payload_view", "retain neutral producer/container storage; prove the exact consumer payload lifetime without globally retyping DArray data"
    return "local_value_domain", "separate machine definitions, consumers and reuse before whole-local retyping; inspect exact boundary ABI and partial views"


def exact_direct_call(instruction, target):
    return (instruction.get("mnemonic") == "CALL" and
            "COMPUTED" not in instruction.get("flow", "") and
            instruction.get("targets") == target and re.fullmatch(r"[0-9A-F]{8}", target) is not None)


def evidence(repo, parent, plan, machine, discovery_rows):
    functions = scope.verify_machine(repo, plan, machine)
    by_function = {r["address"]: r for r in functions}
    instructions = defaultdict(list)
    raw_pcode = defaultdict(list)
    for r in link.read_tsv(machine / "instructions.tsv"):
        instructions[r["function"]].append(r)
    instruction_at = {(r["function"], r["address"]): r for rows in instructions.values() for r in rows}
    for r in link.read_tsv(machine / "pcode.tsv"):
        raw_pcode[r["function"], r["address"]].append(r["pcode"])
    continuations = {(r["function"], r["address"]): r["continuation"]
                     for r in link.read_tsv(parent / "breakpoint_view/continuations.tsv")}
    cfg = {a: machine_cfg(a, instructions[a], continuations) for a in by_function if not a.startswith("EXTERNAL:")}
    refs = link.read_tsv(machine / "references.tsv")
    inv_edges = link.read_tsv(repo / "recovery/ST.exe/link_surface/edges.tsv")
    recorded = {r["address"]: {str(c).split(" ", 1)[0] for c in r.get("callers", [])}
                for r in link.read_json(repo / "decomp/ST.exe/functions.json")}
    calls, coverage, queue, accesses = [], [], [], []
    relevant = {r["address"] for r in discovery_rows} | {a for r in discovery_rows for key in ("direct_callees", "producer_callees", "forwarded_callees", "forwarding_callers") for a in r[key].split("|") if a}
    for target in sorted(relevant):
        required = recorded.get(target, set())
        missing = sorted(required - set(by_function))
        if missing:
            raise link.InventoryError("caller inspection incomplete: " + target)
        referenced = [(r["function"], r["from"]) for r in refs if r["to"] == target and "CALL" in r["kind"]]
        addresses = [key for key in referenced if exact_direct_call(instruction_at[key], target)]
        for caller, anchor in sorted(set(addresses)):
            ins = next(r for r in instructions[caller] if r["address"] == anchor)
            calls.append(dict(target=target, caller=caller, callsite=anchor, instruction=ins["instruction"],
                              caller_cfg_complete=cfg[caller]["complete"], source="exact instruction reference",
                              return_consumption="review; full reachable EAX/AL/AX/x87 consumer proof not supplied by a call edge"))
        non_calls = Counter(e["kind"] for e in inv_edges if e["target"] == "fn:" + target and e["kind"] not in
                            {"call_relation", "call_thunk_chain", "thunk", "listing:UNCONDITIONAL_CALL", "listing:UNCONDITIONAL_CALL_TERMINATOR"})
        coverage.append(dict(target=target, inspected_recorded_callers=len(required), missing_recorded_callers=0,
            exact_direct_sites=len(set(addresses)), other_incoming_edge_kinds="|".join(f"{k}:{n}" for k, n in sorted(non_calls.items())),
            non_direct_call_references="|".join(a + ":" + at for a, at in sorted(set(referenced) - set(addresses))),
            recorded_without_exact_direct_site="|".join(sorted(required - {a for a, _ in addresses})),
            cfg_complete=cfg.get(target, {}).get("complete", False),
            unresolved_exits=cfg.get(target, {}).get("unresolved_exits", "external boundary"),
            runtime_coverage="open; recorded caller coverage is not complete dynamic/address-taken target proof"))
        accesses.extend(parameter_accesses(target, instructions[target]))
    for r in discovery_rows:
        a = r["address"]
        anchors = list(filter(None, r["machine_anchors"].split("|")))
        anchored = [ins for ins in instructions[a] if ins["address"] in anchors]
        if len(anchored) != len(set(anchors)) or not anchors:
            raise link.InventoryError("diagnostic lacks exact machine anchors: " + r["id"])
        category, reason = classify(r)
        if r["id"].startswith("epoch-view:"):
            reason += "; " + r["reason"]
        boundaries = sorted({a, *filter(None, (r["direct_callees"] + "|" + r["producer_callees"] + "|" + r["forwarded_callees"] + "|" + r["forwarding_callers"]).split("|"))})
        protected = [b for b in boundaries if by_function.get(b, {}).get("signature_source") in scope.PROTECTED]
        queue.append(dict(id=r["id"], function=a, category=category, machine_anchors="|".join(anchors),
            instructions=" | ".join(i["address"] + ": " + i["instruction"] for i in anchored),
            raw_pcode=" | ".join(at + ": " + "; ".join(raw_pcode[a, at]) for at in anchors),
            high_storage=r["consumed_storage"], observed_domains=r["observed_domains"],
            direct_callees=r["direct_callees"], producer_callees=r["producer_callees"], producer_anchors=r["producer_anchors"],
            forwarded_callees=r["forwarded_callees"],
            forwarding_callers=r["forwarding_callers"],
            producer_frontiers=r["producer_frontiers"], recorded_callers=r["recorded_required_callers"], missing_machine_callers="",
            protected_boundaries="|".join(protected), cfg_complete=cfg[a]["complete"],
            unresolved_exits=cfg[a]["unresolved_exits"], status="review", automatic_apply=0,
            reason=reason, diagnostic=r["message"] if r["origin"] == "compiler_diagnostic" else "",
            origin=r["origin"], proof_id=r["proof_id"]))
    wrappers, constants, return_review = [], {}, []
    high = {r["address"]: r for r in link.read_tsv(parent / "breakpoint_view/machine/functions.tsv")}
    for a in sorted(relevant):
        contract = forwarding.linear_wrapper(a, instructions[a], instructions)
        if contract is None:
            continue
        wrappers.append(contract)
        target = contract["target"]
        result = forwarding.constant_eax_returns(target, instructions[target])
        if result is None:
            continue
        constants[target] = result
        observed = [c for c in calls if c["target"] == a]
        consumers = []
        for site in observed:
            by_at = {i["address"]: i for i in instructions[site["caller"]]}
            following = by_at.get(by_at[site["callsite"]]["fallthrough"], {})
            if re.fullmatch(r"(?:TEST EAX,EAX|CMP EAX,(?:-?0x[0-9a-fA-F]+|-?\d+))", following.get("instruction", "")):
                consumers.append(site["caller"] + ":" + following["address"])
        complete = bool(observed) and len(consumers) == len(observed) and {c["caller"] for c in observed} == recorded.get(a, set())
        source_void = high.get(a, {}).get("decompiler_signature", "").lstrip().startswith("void ")
        return_review.append(dict(function=a, target=target, values=result["eax_values"],
            caller_test_anchors="|".join(consumers), recorded_direct_test_coverage_complete=complete,
            rendered_void=source_void, automatic_apply=0, status="conflict" if complete and source_void else "review",
            reason="call-free/x87-free callee defines full EAX constants on every RET; wrapper preserves EAX; exact caller tests consume all 32 bits; source signedness not inferred" if complete else
                   "full EAX forwarding/constant facts exist; remaining caller consumers or rendering still need review"))
    return dict(functions=functions, cfg=cfg, calls=calls, coverage=coverage, queue=queue, accesses=accesses,
                wrappers=wrappers, constants=list(constants.values()), return_review=return_review)


REPORTS = (("callsite_coverage.tsv", "calls", ["target", "caller", "callsite"]),
           ("coverage.tsv", "coverage", ["target", "runtime_coverage"]),
           ("review_queue.tsv", "queue", ["id", "status", "reason"]),
           ("parameter_accesses.tsv", "accesses", ["function", "address", "reason"]),
           ("wrapper_forwarding.tsv", "wrappers", ["function", "target"]),
           ("constant_returns.tsv", "constants", ["function", "eax_values"]),
           ("return_review.tsv", "return_review", ["function", "status", "reason"]))


def summarize(parent, plan, machine, data):
    prior = {r["address"] for r in link.read_tsv(parent / "inspect_functions.tsv")}
    return dict(schema=SCHEMA, mode="audit_only", abi_accepted=False, mutation_enabled=False,
        selected_functions=len(link.read_tsv(plan / "selection.tsv")),
        inspected_functions=len(data["functions"]),
        added_callers=sum(f["address"] not in prior and f["role"] == "diagnostic_caller_read_only" for f in data["functions"]),
        instructions=len(link.read_tsv(machine / "instructions.tsv")),
        diagnostic_rows=sum(r["origin"] == "compiler_diagnostic" for r in data["queue"]),
        representation_obligations=sum(r["origin"] == "source_representation" for r in data["queue"]),
        retained_epoch_obligations=sum(r["id"].startswith("epoch-view:") for r in data["queue"]),
        missing_recorded_callers=0, automatic_apply=0,
        categories=dict(sorted(Counter(r["category"] for r in data["queue"]).items())),
        relevant_targets=len(data["coverage"]), exact_direct_callsites=len(data["calls"]),
        parameter_operand_facts=len(data["accesses"]), transparent_wrappers=len(data["wrappers"]),
        constant_return_callees=len(data["constants"]),
        hidden_return_conflicts=sum(r["status"] == "conflict" for r in data["return_review"]),
        reason="inspection coverage closed, not dynamic ABI/type/lifetime proof; all unresolved obligations remain explicit")


def publish(repo, parent, plan, machine):
    rows = verify_plan(repo, parent, plan, machine)
    data = evidence(repo, parent, plan, machine, rows)
    output = parent / "boundary_audit"
    with tempfile.TemporaryDirectory(prefix=".boundary-stage-", dir=parent) as tmp:
        stage = Path(tmp) / "tree"
        stage.mkdir()
        for source, target, names in ((plan, stage / "plan", (*scope.PLAN_FILES, "caller_reasons.tsv", "discovery.tsv")),
                                      (machine, stage / "machine", (*scope.MACHINE_FILES, "manifest.tsv"))):
            target.mkdir()
            for name in names:
                shutil.copyfile(source / name, target / name)
        for name, key, fallback in REPORTS:
            items = data[key]
            link.write_tsv(stage / name, list(items[0]) if items else fallback, items)
        facts = [dict(function=a, **r) for a, r in sorted(data["cfg"].items())]
        link.write_tsv(stage / "machine_facts.tsv", list(facts[0]), facts)
        summary = summarize(parent, plan, machine, data)
        link.write_json(stage / "summary.json", summary)
        link.write_json(stage / "manifest.json", dict(schema=SCHEMA, parent_scope_sha256=link.sha(parent / "manifest.json"),
            breakpoint_debt_sha256=link.sha(parent / "breakpoint_debt/manifest.json"),
            tools={p: link.sha(repo / p) for p in TOOLS}, files=reference.file_hashes(stage)))
        reference.promote(stage, output, "manifest.json")
    return summary


@verified
def verify(repo, parent):
    output = parent / "boundary_audit"
    manifest = link.read_json(output / "manifest.json")
    if (manifest.get("schema") != SCHEMA or manifest.get("parent_scope_sha256") != link.sha(parent / "manifest.json") or
        manifest.get("breakpoint_debt_sha256") != link.sha(parent / "breakpoint_debt/manifest.json") or
        manifest.get("tools") != {p: link.sha(repo / p) for p in TOOLS}):
        raise link.InventoryError("stale boundary audit binding")
    reference.check_files(output, manifest["files"], ("manifest.json",))
    rows = verify_plan(repo, parent, output / "plan", output / "machine")
    data = evidence(repo, parent, output / "plan", output / "machine", rows)
    for name, key, _ in REPORTS:
        if link.read_tsv(output / name) != [{k: str(v) for k, v in r.items()} for r in data[key]]:
            raise link.InventoryError("boundary evidence does not replay: " + name)
    facts = [dict(function=a, **r) for a, r in sorted(data["cfg"].items())]
    if link.read_tsv(output / "machine_facts.tsv") != [{k: str(v) for k, v in r.items()} for r in facts]:
        raise link.InventoryError("boundary CFG facts do not replay")
    summary = summarize(parent, output / "plan", output / "machine", data)
    if link.read_json(output / "summary.json") != summary:
        raise link.InventoryError("boundary summary does not replay")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("plan", "extend", "publish", "verify"))
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--machine", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        if args.mode == "plan":
            if args.plan is None:
                raise ValueError("plan requires --plan staging")
            expanded_plan(args.repo, args.scope, args.plan)
        elif args.mode == "extend":
            if args.plan is None or args.machine is None or args.output is None:
                raise ValueError("extend requires plan, machine and output staging")
            if not extend_plan(args.repo, args.scope, args.plan, args.machine, args.output):
                parser.exit(3)
        elif args.mode == "publish":
            if args.plan is None or args.machine is None:
                raise ValueError("publish requires plan and machine staging")
            print(publish(args.repo, args.scope, args.plan, args.machine))
        else:
            verify(args.repo, args.scope)
    except (link.InventoryError, OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"Library boundary audit rejected: {exc}\n")


if __name__ == "__main__":
    main()
