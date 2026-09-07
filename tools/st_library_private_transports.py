"""Private image-rooted word-transport spans; no semantic field/type inference.

An exact local root and complete constant-offset memory uses prove neutral
machine-word members. This never types a global, changes a public boundary,
merges layouts or treats the observed prefix extent as an allocation size.
Results are proof candidates only; a separate fresh-attachment trial is needed.
"""
from collections import Counter, defaultdict
import re

from st_library_private_lifetimes import Graph, word
from st_library_private_prefixes import address_view, image_seed, raw_access
from st_library_views import const, split_node
from st_x86_forwarding import operands
from st_x86_result_uses import GPRS
import st_link_surface as link


def regressed_functions(control):
    """Diagnostics bound the inspection queue; machine facts prove each view."""
    counts = {}
    for phase in ("before", "after"):
        counts[phase] = Counter()
        for row in link.read_jsonl(control / "full-source" / phase / "decomp/ST.exe/decomp_quality_issues.jsonl"):
            if row["kind"] in {"undefined_type", "raw_pointer_offset"}:
                counts[phase][row["function_address"], row["kind"]] += row["occurrences"]
    return {address for address, _ in counts["after"] - counts["before"]}


def entry_image_seed(graph, ins, copy):
    source = split_node(copy["args"][0]) if len(copy["args"]) == 1 else None
    if not source or source[0] != "ram" or source[2] != 4 or "@" in copy["args"][0]:
        return None
    exact = image_seed(graph, ins, copy)
    if exact:
        return exact
    # High can hoist a private image COPY to the function entry across a
    # register-only prologue. No call, branch, memory assignment or use of the
    # new register value may be crossed. PUSH saves the *old* callee-saved value.
    if (not ins or copy["anchor"] != min(ins) or copy["opcode"] != "COPY" or
            len(copy["args"]) != 1 or not word(copy["output"])):
        return None
    found = []
    for anchor, row in ins.items():
        args = operands(row)
        memory = re.fullmatch(r"(?:dword ptr )?\[0x([0-9a-fA-F]+)\]", args[1]) if len(args) == 2 else None
        if (row["mnemonic"] != "MOV" or not memory or args[0] not in GPRS - {"ESP", "EBP"} or
                int(memory[1], 16) != source[1]):
            continue
        register, at, visited = args[0], copy["anchor"], set()
        while at != anchor and at in ins and at not in visited and len(visited) < 12:
            visited.add(at)
            previous = ins[at]
            parts = operands(previous)
            if previous.get("flow") != "FALL_THROUGH" or previous.get("targets"):
                break
            if previous["mnemonic"] == "PUSH" and len(parts) == 1 and parts[0] in GPRS:
                pass
            elif previous["mnemonic"] == "NOP":
                pass
            elif (previous["mnemonic"] == "MOV" and len(parts) == 2 and
                    parts[0] in GPRS - {register, "ESP", "EBP"} and
                    not re.search(r"\b" + register + r"\b", parts[1])):
                pass
            else:
                break
            at = previous.get("fallthrough", "")
        if at == anchor:
            found.append((anchor, register, source[1]))
    return found[0] if len(found) == 1 else None


def family(graph, ins, copy, image_blocks):
    refused = lambda reason: dict(status="review", reason=reason, root=copy.get("output", ""))
    seed = entry_image_seed(graph, ins, copy)
    if seed is None:
        return refused("no exact independent local image-word definition")
    image = seed[2]
    if sum(b.get("read") is True and b.get("execute") is False and
           int(b["start"], 16) <= image <= image + 3 <= int(b["end"], 16) for b in image_blocks) != 1:
        return refused("image word is not uniquely readable/non-executable")
    nodes = {copy["output"]}
    while True:
        following = nodes | {op["output"] for n in nodes for op in graph.uses[n] if
            op["opcode"] in {"COPY", "CAST"} and op["args"] == [n] and word(op["output"]) and
            split_node(op["output"])[0] not in {"ram", "stack"}}
        if following == nodes:
            break
        nodes = following
    addresses = {}
    for op in graph.rows:
        if op["output"] and op["output"] not in nodes:
            view = address_view(graph, op["output"])
            if view and view[0] in nodes:
                addresses[op["output"]] = view[1]
    accesses, calls = [], []
    for node in sorted(nodes | addresses.keys()):
        offset = addresses.get(node, 0)
        for op in graph.uses[node]:
            kind, args = op["opcode"], op["args"]
            if kind in {"COPY", "CAST"} and op["output"] in nodes:
                continue
            if kind in {"CAST", "PTRADD", "PTRSUB", "INT_ADD"} and op["output"] in addresses:
                continue
            if kind in {"LOAD", "STORE"} and len(args) >= 2 and args[1] == node:
                access = raw_access(ins, op, offset)
                if not access or access[1] != 4 or not 0 <= offset <= 4096:
                    return refused("partial/indexed/overlapping view or missing exact machine-word access")
                if kind == "STORE" and args[2] in nodes | addresses.keys():
                    return refused("stored private root requires separate recursive/escape proof")
                accesses.append(dict(anchor=op["anchor"], offset=offset, width=4,
                    access=kind.lower(), kind="neutral_word"))
                continue
            if offset == 0 and kind in {"INT_EQUAL", "INT_NOTEQUAL"} and len(args) == 2 and all(
                    n in nodes or word(n) and const(n) == 0 for n in args):
                continue
            if offset == 0 and kind == "CALL" and node in args[1:] and node != args[0]:
                machine = ins.get(op["anchor"], {})
                target = split_node(args[0])
                if (machine.get("flow") != "UNCONDITIONAL_CALL" or not target or target[0] != "ram" or
                        operands(machine) != [f"0x{target[1]:08x}"] or machine.get("targets") != f"{target[1]:08X}"):
                    return refused("call escape lacks one exact unchanged direct boundary")
                calls.extend(dict(anchor=op["anchor"], target=f"{target[1]:08X}", operand=i,
                    reason="existing word transport only; no semantic pointee or ABI inference")
                    for i, value in enumerate(args[1:], 1) if value == node)
                continue
            return refused("open scalar/return/indirect/adjusted escape or conflicting local origin")
    fields = sorted({(a["offset"], a["width"], a["kind"]) for a in accesses})
    if len(fields) < 3 or len({a["anchor"] for a in accesses}) < 3:
        return refused("insufficient independent exact word accesses")
    if any(a[0] + a[1] > b[0] for a, b in zip(fields, fields[1:])):
        return refused("overlapping physical storage views")
    return dict(status="proved_private_transport_span", kind="image_transport",
        reason="one exact image-word load and complete constant-offset use family; neutral transport only",
        root=copy["output"], image=f"{image:08X}", nodes=sorted(nodes),
        seeds=[(copy["output"], *seed)], fields=fields,
        accesses=sorted(accesses, key=lambda a: (a["anchor"], a["offset"])),
        calls=sorted(calls, key=lambda c: (c["anchor"], c["operand"])),
        extent=max(o + w for o, w, _ in fields))


def derive(instructions, high_ops, image_blocks, selected):
    machine, operations = defaultdict(dict), defaultdict(list)
    for row in instructions:
        if row["function"] in selected:
            machine[row["function"]][row["address"]] = row
    for row in high_ops:
        if row["function"] in selected:
            operations[row["function"]].append(row)
    result = []
    for address, rows in sorted(operations.items()):
        graph, seen = Graph(rows), set()
        for op in graph.rows:
            if op["opcode"] != "COPY" or not op["output"] or op["output"] in seen:
                continue
            proof = family(graph, machine[address], op, image_blocks)
            if proof["status"] == "proved_private_transport_span":
                seen.update(proof["nodes"])
                result.append(dict(function=address, **proof))
    return result
