#!/usr/bin/env python3
"""Prove helper-private storage views in a sealed, rejected parameter control.

No public record, array contract or ABI is inferred here. Results are inputs
for a subsequent rollback-only local-attachment trial, not an apply list.
"""
from __future__ import annotations
import argparse
from collections import defaultdict
import hashlib
from pathlib import Path
import re

import st_library_parameter_trial as parameters
import st_library_return_trial as trials
import st_library_views as views
import st_link_surface as link
from st_x86_forwarding import operands, REGS
from st_x86_memory_effects import MEMORY
from st_x86_result_uses import access_width
from sttool.producers import producer_digest


class Graph:
    def __init__(self, rows):
        self.rows = []
        self.defs, self.uses = {}, defaultdict(list)
        self.by_anchor = defaultdict(list)
        for row in rows:
            op = dict(row, args=row["inputs"].split("|") if row["inputs"] else [])
            self.rows.append(op)
            if op["output"]:
                if op["output"] in self.defs:
                    raise link.InventoryError("duplicate High definition")
                self.defs[op["output"]] = op
            for node in op["args"]:
                self.uses[node].append(op)
            self.by_anchor[op["anchor"]].append(op)


def word(node):
    parsed = views.split_node(node)
    return parsed is not None and parsed[2] == 4


def aliases(graph, seeds, advances=False):
    """Follow same-word views without equating unrelated storage contents."""
    nodes, pending = set(seeds), list(seeds)
    while pending:
        node = pending.pop()
        for op in graph.uses[node]:
            if op["opcode"] in {"COPY", "CAST", "MULTIEQUAL"}:
                target = op["output"]
            elif advances and op["opcode"] in {"PTRADD", "INT_ADD"} and op["args"][0] == node:
                target = op["output"]
            else:
                continue
            if target and word(target) and target not in nodes:
                nodes.add(target)
                pending.append(target)
    return nodes


def raw_cell(ins, op):
    """One exact offset-zero dword MOV, independent of High's pointee name."""
    row = ins.get(op["anchor"], {})
    args = operands(row) if row else []
    index = 1 if op["opcode"] == "LOAD" else 0
    if row.get("mnemonic") != "MOV" or len(args) != 2:
        return False
    mem = MEMORY.fullmatch(args[index])
    return (mem is not None and mem[2] not in {"EBP", "ESP"} and
            (not mem[3] or int(mem[3], 0) == 0) and access_width(args, index, mem[1]) == 4)


def cell_graph(graph, ins, entry_slots):
    """Closed first-word transport, never an owner/layout merge.

    The caller supplies independently proven entry pointer-cell roles. Every
    High memory operation must agree with the raw offset-zero MOV. Unknown
    arithmetic, scalar consumers, call/return escapes and external roots refuse
    the complete private family. PHIs need all inputs, not one favorable edge.
    """
    roots = {f"stack:{offset:x}:4" for offset in entry_slots}
    loads = [op for op in graph.rows if op["opcode"] == "LOAD"]
    if not roots or not loads or any(not raw_cell(ins, op) for op in graph.rows
                                    if op["opcode"] in {"LOAD", "STORE"}):
        return set()
    # Load results are candidates, not independent pointer seeds. Their roots
    # and every use are checked below against the complete closed family.
    if any(len(op["args"]) != 2 or not word(op["output"]) or not word(op["args"][1]) for op in loads):
        return set()
    nodes = aliases(graph, roots | {op["output"] for op in loads})
    # All candidate components must connect to an independently proved entry
    # root. Mutually recursive unknown loads cannot prove themselves.
    reached = set(roots)
    while True:
        following = reached | {op["output"] for op in graph.rows if
            (op["opcode"] == "LOAD" and op["args"][1] in reached) or
            (op["opcode"] in {"COPY", "CAST", "MULTIEQUAL"} and any(n in reached for n in op["args"]))}
        if following == reached:
            break
        reached = following
    if not nodes <= reached:
        return set()
    for node in nodes:
        definition = graph.defs.get(node)
        if definition and definition["opcode"] in {"COPY", "CAST", "MULTIEQUAL"}:
            if not definition["args"] or any(not word(n) or (n not in nodes and views.const(n) != 0) for n in definition["args"]):
                return set()
        for op in graph.uses[node]:
            kind, args = op["opcode"], op["args"]
            if kind in {"COPY", "CAST", "MULTIEQUAL"} and op["output"] in nodes:
                continue
            if kind == "LOAD" and len(args) == 2 and args[1] == node and word(op["output"]):
                continue
            if kind == "STORE" and len(args) == 3 and args[1] in nodes and word(args[2]) and (args[2] in nodes or views.const(args[2]) == 0):
                continue
            if kind in {"INT_EQUAL", "INT_NOTEQUAL"} and len(args) == 2 and all(word(n) and (n in nodes or views.const(n) == 0) for n in args):
                continue
            return set()
    if any(op["args"][1] not in nodes for op in loads):
        return set()
    return nodes - roots


def cursor_graph(graph, ins, seeds):
    """One private address lifetime consumed only by physical REP byte copies."""
    nodes = aliases(graph, seeds, advances=True)
    accesses = set()
    for node in nodes:
        definition = graph.defs.get(node)
        if node not in seeds and definition and definition["opcode"] in {"COPY", "CAST", "MULTIEQUAL"}:
            if not definition["args"] or any(n not in nodes for n in definition["args"]):
                return set()
        for op in graph.uses[node]:
            kind, args = op["opcode"], op["args"]
            machine = ins.get(op["anchor"], {})
            rep = machine.get("instruction") in {"MOVSD.REP ES:EDI,ESI", "MOVSB.REP ES:EDI,ESI"}
            if kind in {"COPY", "CAST", "MULTIEQUAL"} and op["output"] in nodes:
                continue
            if kind in {"PTRADD", "INT_ADD"} and args[0] == node and rep:
                step = views.const(args[1]) if len(args) == 2 else (
                    views.const(args[1]) * views.const(args[2]) if len(args) == 3 and
                    all(views.const(n) is not None for n in args[1:]) else None)
                expected = 4 if machine["instruction"].startswith("MOVSD") else 1
                if step == expected and op["output"] in nodes:
                    continue
            if kind in {"LOAD", "STORE"} and len(args) >= 2 and args[1] == node and rep:
                value = op["output"] if kind == "LOAD" else args[2]
                width = views.split_node(value)
                expected = 4 if machine["instruction"].startswith("MOVSD") else 1
                if width and width[2] == expected:
                    accesses.add((op["anchor"], kind, expected))
                    continue
            return set()
    # One homogeneous source/destination role over both parts of the copy.
    if {width for _, _, width in accesses} != {1, 4} or len({kind for _, kind, _ in accesses}) != 1:
        return set()
    return nodes


def physical_anchor(graph, ins, nodes, kind, proved):
    """Bind before type propagation to one actual full-register definition.

    A late High hash may preserve only a name. Walk transparent SSA ancestry
    to a physical definition instead; a branch-attached synthetic COPY is not
    itself a machine register definition. Unknown/mixed roots stay unbound.
    """
    pending, seen, candidates = list(nodes), set(), []
    for_cursor = kind == "private_byte_cursor"
    accesses = {(op["opcode"], op["anchor"]) for n in proved for op in graph.uses[n]
                if op["opcode"] in {"LOAD", "STORE"} and len(op["args"]) >= 2 and op["args"][1] == n}
    role = {k for k, _ in accesses}
    expected_register = "ESI" if role == {"LOAD"} else "EDI" if role == {"STORE"} else ""
    while pending:
        node = pending.pop()
        if node in seen:
            continue
        seen.add(node)
        op = graph.defs.get(node)
        if not op:
            continue
        if op["opcode"] in {"COPY", "CAST", "MULTIEQUAL"}:
            pending.extend(op["args"])
            continue
        machine = ins.get(op["anchor"], {})
        args = operands(machine) if machine else []
        if for_cursor and machine.get("instruction") in {"MOVSD.REP ES:EDI,ESI", "MOVSB.REP ES:EDI,ESI"}:
            if op["opcode"] in {"INT_ADD", "PTRADD"}:
                pending.append(op["args"][0])
            continue
        if len(args) != 2 or args[0] not in REGS:
            continue
        if for_cursor:
            if (args[0] != expected_register or machine["mnemonic"] not in {"MOV", "LEA", "ADD"} or
                    op["opcode"] not in {"LOAD", "INT_ADD", "PTRADD", "PTRSUB"}):
                continue
            family = cursor_graph(graph, ins, {node})
            if not nodes <= family:
                continue
        else:
            if op["opcode"] != "LOAD" or not raw_cell(ins, op) or node not in proved:
                continue
            family = proved
        candidates.append((op["anchor"], args[0], node, family))
    if not candidates:
        return None
    return min(candidates, key=lambda c: c[:3])


def derive(instructions, proofs, high_ops, tokens):
    ins, ops, markup = defaultdict(dict), defaultdict(list), defaultdict(list)
    for row in instructions:
        ins[row["function"]][row["address"]] = row
    for row in high_ops:
        ops[row["function"]].append(row)
    for row in tokens:
        if row["variable"] and row["node"]:
            markup[row["function"]].append(row)
    cells, cell_witnesses = defaultdict(set), set()
    for proof in proofs:
        if proof["status"] == "proved_opaque_pointer_domain":
            cells[proof["function"]].add(int(proof["storage"].split(":")[1]))
            if proof["pointer_cell_evidence"]:
                cell_witnesses.add(proof["function"])
    result = []
    for address in sorted(ops):
        graph = Graph(ops[address])
        private_cells = cell_graph(graph, ins[address], cells[address]) if address in cell_witnesses else set()
        variables = defaultdict(list)
        for token in markup[address]:
            variables[token["variable"]].append(token)
        for name, uses in sorted(variables.items()):
            if {r["type"] for r in uses} != {"/undefined4 *"}:
                continue
            nodes = {r["node"] for r in uses}
            kind, proposed, proved = "", "", set()
            if nodes <= private_cells:
                kind, proposed, proved = "private_word_cell", "/void * *", private_cells
            else:
                # The first exact full definition anchors the new cursor;
                # later PHIs cannot borrow another incoming root as evidence.
                candidates = sorted(nodes, key=lambda n: (graph.defs.get(n, {}).get("anchor", ""), n))
                for node in candidates:
                    definition = graph.defs.get(node)
                    if not definition or definition["opcode"] != "COPY" or len(definition["args"]) != 1:
                        continue
                    family = cursor_graph(graph, ins[address], {node})
                    if nodes <= family:
                        kind, proposed, proved = "private_byte_cursor", "/byte *", family
                        break
            if not kind:
                continue
            binding = physical_anchor(graph, ins[address], nodes, kind, proved)
            if binding is None:
                continue
            binding_anchor, register, binding_node, proved = binding
            anchor = min(uses, key=lambda r: (r["anchor"], int(r["line"]), int(r["index"])))
            definition = graph.defs.get(anchor["node"])
            if definition is None:
                continue
            identity = hashlib.sha256((address + ":" + binding_anchor + ":" + register + ":" + kind).encode()).hexdigest()[:12]
            result.append(dict(function=address, variable=name, kind=kind, proposed_type=proposed,
                new_name=("byte_cursor_" if kind == "private_byte_cursor" else "word_cell_") + identity,
                binding_anchor=binding_anchor, binding_node=binding_node, storage=register + ":4",
                first_use_anchors="|".join(sorted({binding_anchor} | {
                    graph.defs[n]["anchor"] for n in proved if n in graph.defs})),
                node=anchor["node"], anchor=definition["anchor"], expected_type="/undefined4 *",
                nodes="|".join(sorted(nodes)), proof_nodes="|".join(sorted(proved)),
                status="trial_only", reason="closed machine/High private storage domain; protected/local merge-group and fresh attachment checks still required"))
    return result


def control_candidates(repo, scope, stage):
    # A readability rejection is input to this investigation, never acceptance.
    try:
        parameters.verify_trial(repo, scope, stage / "plan", stage / "trial")
    except trials.TrialReadabilityError:
        pass
    else:
        raise link.InventoryError("private investigation requires the rejected opaque-parameter control")
    return derive(link.read_tsv(scope / "boundary_audit/machine/instructions.tsv"),
        link.read_json(stage / "plan/proofs.json"), link.read_tsv(stage / "trial/after/high_ops.tsv"),
        link.read_tsv(stage / "trial/after/tokens.tsv"))


def inspect(repo, scope, stage, output):
    rows = control_candidates(repo, scope, stage)
    if not output.resolve().is_relative_to((repo / ".st-local").resolve()):
        raise link.InventoryError("private trials must remain in ignored local staging")
    output.mkdir(parents=True, exist_ok=True)
    link.write_tsv(output / "private_locals.tsv", list(rows[0]) if rows else ["function", "status"], rows)
    link.write_json(output / "manifest.json", dict(schema="st-library-private-lifetimes-v1", status="trial_only",
        abi_accepted=False, persistent_application=False, producer_sha256=producer_digest(Path(__file__)),
        neutral_trial_sha256=link.sha(stage / "trial/manifest.tsv"),
        private_locals_sha256=link.sha(output / "private_locals.tsv"), candidates=len(rows)))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        print("Private local trial candidates:", len(inspect(args.repo.resolve(), args.scope.resolve(),
                                                           args.stage.resolve(), args.output.resolve())))
    except (ValueError, KeyError, OSError, link.InventoryError) as exc:
        parser.exit(1, f"Private lifetime proof refused: {exc}\n")


if __name__ == "__main__":
    main()
