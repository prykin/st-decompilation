"""Machine-bounded, function-private views of a recursive pointer walk.

This proof does not merge records, type a global/parameter, or accept a call
boundary. One loop-carried value must come from one exact image-word load and
subsequent offset-zero word loads. Every field access is checked against its
raw instruction; High's current nominal pointee and scaled geometry are not
evidence. The output is a layout/attachment proposal, never an apply receipt.
"""
from collections import defaultdict
import re

from st_library_private_lifetimes import Graph, word
from st_library_views import const, split_node
from st_x86_forwarding import PARTIAL, operands
from st_x86_memory_effects import MEMORY
from st_x86_result_uses import GPRS, access_width


def address_view(graph, node, limit=32):
    """Peel only same-word casts and constant byte offsets, with no wrap."""
    offset, seen = 0, set()
    while node not in seen and len(seen) < limit:
        seen.add(node)
        if not word(node):
            return None
        op = graph.defs.get(node)
        if not op:
            return node, offset
        args, kind = op["args"], op["opcode"]
        if kind == "CAST" and len(args) == 1 and word(args[0]):
            node = args[0]
        elif kind in {"INT_ADD", "PTRSUB"} and len(args) == 2 and const(args[1]) is not None:
            value = const(args[1])
            value = value - 2**32 if value >= 2**31 else value
            node, offset = args[0], offset + value
        elif kind == "PTRADD" and len(args) == 3 and all(const(n) is not None for n in args[1:]):
            index = const(args[1])
            index = index - 2**32 if index >= 2**31 else index
            node, offset = args[0], offset + index * const(args[2])
        else:
            return node, offset
        if not -0x10000 <= offset <= 0x10000:
            return None
    return None


def raw_access(ins, op, offset):
    row = ins.get(op["anchor"], {})
    args = operands(row) if row else []
    kind = op["opcode"]
    if kind not in {"LOAD", "STORE"} or len(op["args"]) != (2 if kind == "LOAD" else 3):
        return None
    value = split_node(op["output"] if kind == "LOAD" else op["args"][2])
    if not value or value[2] not in {1, 2, 4}:
        return None
    # One physical memory operand, not just a same-width neighboring access.
    memories = [(i, MEMORY.fullmatch(a)) for i, a in enumerate(args) if "[" in a]
    if len(memories) != 1 or memories[0][1] is None:
        return None
    index, mem = memories[0]
    if (mem[2] not in GPRS or mem[2] in {"ESP", "EBP"} or
            int(mem[3] or "0", 0) != offset or access_width(args, index, mem[1]) != value[2]):
        return None
    if kind == "STORE":
        valid = row.get("mnemonic") == "MOV" and index == 0
    else:
        valid = (row.get("mnemonic") in {"MOV", "MOVSX", "MOVZX"} and index == 1 or
                 row.get("mnemonic") in {"CMP", "TEST"})
    return (mem[2], value[2]) if valid else None


def image_seed(graph, ins, copy):
    """A private COPY of an image word, anchored to an actual register load.

    High may move the initial copy to the immediately following null branch.
    Accept only the exact MOV / TEST / JZ-or-JNZ prefix with no intervening
    operation. Never follow a RAM INDIRECT: it describes memory effects, not
    preservation of the old pointer across a call.
    """
    if copy["opcode"] != "COPY" or len(copy["args"]) != 1 or not word(copy["output"]):
        return None
    source = split_node(copy["args"][0])
    if not source or source[0] != "ram" or source[2] != 4:
        return None
    found = []
    for at, row in ins.items():
        args = operands(row)
        mem = re.fullmatch(r"(?:dword ptr )?\[0x([0-9a-fA-F]+)\]", args[1]) if len(args) == 2 else None
        if row["mnemonic"] != "MOV" or not mem or args[0] not in GPRS or int(mem[1], 16) != source[1]:
            continue
        if at == copy["anchor"]:
            found.append((at, args[0], source[1]))
            continue
        test = ins.get(row.get("fallthrough", ""), {})
        branch = ins.get(test.get("fallthrough", ""), {})
        if (test.get("instruction") == "TEST " + args[0] + "," + args[0] and
                branch.get("address") == copy["anchor"] and
                branch.get("mnemonic") in {"JZ", "JNZ", "JE", "JNE"}):
            found.append((at, args[0], source[1]))
    return found[0] if len(found) == 1 else None


def register_origin(ins, consumer, register, load_anchor, budget=256):
    """All incoming machine paths carry this full word, not just any GPR."""
    predecessors = defaultdict(set)
    for row in ins.values():
        for at in filter(None, [row.get("fallthrough", "")] +
                         ([] if "CALL" in row.get("flow", "") else row.get("targets", "").split("|"))):
            predecessors[at].add(row["address"])
    visited = set()

    def before(at, reg, path):
        key = at, reg
        if key in path or len(visited) >= budget or not predecessors[at]:
            return False
        visited.add(key)
        for previous in predecessors[at]:
            row = ins.get(previous, {})
            args, kind = operands(row) if row else [], row.get("mnemonic", "")
            if not row or "CALL" in row.get("flow", ""):
                return False
            if kind.startswith("J") or kind in {"CMP", "TEST", "PUSH", "NOP"}:
                pass
            elif kind not in {"MOV", "MOVSX", "MOVZX", "LEA", "ADD", "SUB", "AND", "OR", "XOR", "INC", "DEC", "POP"}:
                return False
            elif args and PARTIAL.get(args[0], args[0]) == reg:
                if previous == load_anchor and kind == "MOV" and args[0] == reg:
                    continue
                if kind == "MOV" and len(args) == 2 and args[0] == reg and args[1] in GPRS:
                    if not before(previous, args[1], path | {key}):
                        return False
                    continue
                return False
            if not before(previous, reg, path | {key}):
                return False
        return True

    return register in GPRS and before(consumer, register, set())


def signed_comparison_word(graph, ins, node):
    """Every use is an exact signed word comparison, not a nominal int vote."""
    origin = graph.defs.get(node)
    if not origin or origin["opcode"] != "LOAD":
        return None
    pending, seen, witnesses = [node], set(), set()
    while pending:
        value = pending.pop()
        if value in seen:
            continue
        seen.add(value)
        if not word(value):
            return None
        for op in graph.uses[value]:
            if op["opcode"] in {"COPY", "CAST"} and len(op["args"]) == 1 and word(op["output"]):
                pending.append(op["output"])
                continue
            if op["opcode"] not in {"INT_SLESS", "INT_SLESSEQUAL"} or not all(word(n) for n in op["args"]):
                return None
            row = ins.get(op["anchor"], {})
            branch = ins.get(row.get("fallthrough", ""), {})
            # Some High comparisons are anchored at the consuming Jcc rather
            # than CMP. Require its unique adjacent physical flags definition.
            if row.get("mnemonic") in {"JL", "JLE", "JG", "JGE", "JS", "JNS"}:
                previous = [r for r in ins.values() if r.get("fallthrough") == op["anchor"]]
                if len(previous) != 1:
                    return None
                branch, row = row, previous[0]
            if (row.get("mnemonic") not in {"CMP", "TEST"} or
                    branch.get("mnemonic") not in {"JL", "JLE", "JG", "JGE", "JS", "JNS"}):
                return None
            args = operands(row)
            if len(args) != 2 or not any(a in GPRS for a in args):
                return None
            if row["address"] != origin["anchor"] and not any(
                    register_origin(ins, row["address"], a, origin["anchor"]) for a in args if a in GPRS):
                return None
            witnesses.add((row["address"], branch["address"]))
    return sorted(witnesses) if witnesses else None


def family(graph, ins, phi, image_blocks):
    """Prove one closed recursive origin, then every use of its address values."""
    refused = lambda reason: dict(status="review", reason=reason, phi=phi["output"])
    if phi["opcode"] != "MULTIEQUAL" or not word(phi["output"]):
        return refused("not a loop-carried machine word")
    nodes, pending, seeds, links = set(), [phi["output"]], [], []
    while pending:
        node = pending.pop()
        if node in nodes or const(node) == 0 and word(node):
            continue
        op = graph.defs.get(node)
        if not word(node) or not op or split_node(node)[0] in {"ram", "stack"}:
            return refused("unbound, public or conflicting recursive origin")
        nodes.add(node)
        seed = image_seed(graph, ins, op)
        if seed:
            seeds.append((node, *seed))
        elif op["opcode"] in {"COPY", "CAST", "MULTIEQUAL"} and op["args"]:
            pending.extend(op["args"])
        elif op["opcode"] == "LOAD" and len(op["args"]) == 2:
            root = address_view(graph, op["args"][1])
            if not root or root[1] != 0 or raw_access(ins, op, 0) is None:
                return refused("recursive edge is not an exact offset-zero word load")
            pending.append(root[0])
            links.append((op["anchor"], node))
        else:
            return refused("adjusted, call-produced or scalar recursive origin")
    globals_ = {s[3] for s in seeds}
    if len(globals_) != 1 or not links:
        return refused("no unique independent image root plus recursive link")
    image = next(iter(globals_))
    if sum(b.get("read") is True and b.get("execute") is False and
           int(b["start"], 16) <= image <= image + 3 <= int(b["end"], 16) for b in image_blocks) != 1:
        return refused("root is not one complete readable non-executable image word")
    # Transparent outgoing views may have been omitted from the backward SCC.
    while True:
        extra = {op["output"] for n in nodes for op in graph.uses[n] if
                 op["opcode"] in {"COPY", "CAST", "MULTIEQUAL"} and word(op["output"]) and
                 split_node(op["output"])[0] not in {"ram", "stack"} and
                 all(x in nodes or const(x) == 0 and word(x) for x in op["args"])}
        if extra <= nodes:
            break
        nodes |= extra
    accesses, calls, address_nodes = [], [], {}
    for op in graph.rows:
        if op["output"] and op["output"] not in nodes:
            view = address_view(graph, op["output"])
            if view and view[0] in nodes:
                address_nodes[op["output"]] = view[1]
    for node in sorted(nodes | address_nodes.keys()):
        offset = address_nodes.get(node, 0)
        for op in graph.uses[node]:
            args, kind = op["args"], op["opcode"]
            if kind in {"COPY", "CAST", "MULTIEQUAL"} and op["output"] in nodes:
                continue
            if op["output"] in address_nodes and kind in {"CAST", "PTRADD", "PTRSUB", "INT_ADD"}:
                continue
            if kind in {"LOAD", "STORE"} and len(args) >= 2 and args[1] == node:
                raw = raw_access(ins, op, offset)
                if not raw or offset < 0 or offset > 4096:
                    return refused("field address/width does not match the complete raw memory operand")
                width = raw[1]
                recursive = kind == "LOAD" and op["output"] in nodes
                if offset == 0 and not recursive:
                    return refused("recursive link has a competing transport/assignment view")
                if kind == "STORE" and args[2] in nodes:
                    return refused("unproved second recursive pointer field")
                signed = signed_comparison_word(graph, ins, op["output"]) if kind == "LOAD" and not recursive else []
                if not recursive and (kind != "LOAD" or width != 4 or not signed):
                    return refused("non-link field requires complete independently signed word-comparison consumers")
                accesses.append(dict(anchor=op["anchor"], offset=offset, width=width,
                                     kind="link" if recursive else "signed_word", access=kind.lower(), signed_consumers=signed))
                continue
            if offset == 0 and kind in {"INT_EQUAL", "INT_NOTEQUAL"} and len(args) == 2 and all(
                    n in nodes or const(n) == 0 and word(n) for n in args):
                continue
            if offset == 0 and kind == "CALL" and node in args[1:] and node != args[0]:
                machine = ins.get(op["anchor"], {})
                target = split_node(args[0])
                raw_args = operands(machine) if machine else []
                if (machine.get("flow") != "UNCONDITIONAL_CALL" or not target or target[0] != "ram" or
                        raw_args != [f"0x{target[1]:08x}"] or machine.get("targets") != f"{target[1]:08X}"):
                    return refused("call boundary is not one exact direct machine target")
                for index, value in enumerate(args[1:], 1):
                    if value == node:
                        calls.append(dict(anchor=op["anchor"], target=f"{target[1]:08X}", operand=index,
                                          reason="existing word transport only; callee pointee/ABI not inferred"))
                continue
            return refused("open scalar, adjusted, stored, return or indirect-call escape of private root")
    fields = sorted({(a["offset"], a["width"], a["kind"]) for a in accesses})
    if len([f for f in fields if f[2] == "signed_word"]) < 2:
        return refused("insufficient independently accessed non-link storage")
    if any(a[0] + a[1] > b[0] for a, b in zip(fields, fields[1:])):
        return refused("overlapping or competing physical field views")
    return dict(status="proved_private_prefix_shape", reason="one exact image load and recursive offset-zero flow; full local use coverage; private layout only, no merge/public ABI acceptance",
                phi=phi["output"], image=f"{image:08X}", nodes=sorted(nodes), seeds=sorted(seeds),
                links=sorted(links), fields=fields, accesses=sorted(accesses, key=lambda a: (a["anchor"], a["offset"])),
                calls=sorted(calls, key=lambda c: (c["anchor"], c["operand"])), extent=max(o + w for o, w, _ in fields))


def derive(instructions, high_ops, image_blocks):
    machine, operations = defaultdict(dict), defaultdict(list)
    for row in instructions:
        machine[row["function"]][row["address"]] = row
    for row in high_ops:
        operations[row["function"]].append(row)
    results = []
    for function, rows in sorted(operations.items()):
        graph = Graph(rows)
        seen = set()
        for phi in graph.rows:
            if phi["opcode"] != "MULTIEQUAL" or phi["output"] in seen:
                continue
            proof = family(graph, machine[function], phi, image_blocks)
            if proof["status"] == "proved_private_prefix_shape":
                seen.update(proof["nodes"])
                results.append(dict(function=function, **proof))
    return results
