"""Private stack-word views from a complete address-only helper-use family.

No aggregate, public parameter type or linked-list semantic name is inferred.
The first word may be a pointer without the following stack words sharing its
type. A current nominal High type is never the pointer-role proof.
"""
from collections import defaultdict
import re

import st_library_parameter_trial as parameters
import st_library_private_lifetimes as private
import st_library_views as views
import st_x86_stack_locations as stack
import st_x86_memory_effects as memory
import st_x86_finite_tables as finite_tables
from st_x86_forwarding import operands, return_cleanup
from st_x86_memory_effects import MEMORY
from st_x86_result_uses import access_width


def switch_evidence(repo, instructions, image_blocks):
    """Candidate bytes come from corpus spans; Java must reread them in Program.

    The accepted corpus/receipt selects the snapshot, but its summary manifest
    alone does not authenticate each byte dump. Bind the exact used files and
    require independent live Program equality before any trial-local mutation.
    """
    roots, by_function, used, cached = [], defaultdict(list), set(), {}
    for path in sorted((repo / "decomp/ST.exe/unclaimed").glob("*_*/bytes.txt")):
        match = re.fullmatch(r"([0-9A-F]{8})_([0-9A-F]{8})", path.parent.name)
        if match and not path.is_symlink():
            roots.append((int(match[1], 16), int(match[2], 16), path))
    def read_bytes(at, size):
        if size <= 0 or size > 4096 or at + size > 1 << 32:
            return None
        blocks = [b for b in image_blocks if b.get("read") is True and b.get("write") is False and
                  b.get("initialized") is True and b.get("volatile") is False and
                  int(b["start"], 16) <= at <= at + size - 1 <= int(b["end"], 16)]
        sources = [(start, end, path) for start, end, path in roots if start <= at <= at + size - 1 <= end]
        if len(blocks) != 1 or len(sources) != 1:
            return None
        start, end, path = sources[0]
        if path not in cached:
            data = bytearray()
            for line in path.read_text().splitlines():
                parts = line.split("|", 1)[0].split()
                if not parts or not re.fullmatch(r"[0-9A-F]{8}", parts[0]) or int(parts[0], 16) != start + len(data):
                    return None
                if not all(re.fullmatch(r"[0-9A-F]{2}", p) for p in parts[1:]):
                    return None
                data.extend(int(p, 16) for p in parts[1:])
            if len(data) != end - start + 1:
                return None
            cached[path] = bytes(data)
        used.add(path)
        return cached[path][at-start:at-start+size]
    for row in instructions:
        by_function[row["function"]].append(row)
    switches = [p for function, rows in sorted(by_function.items()) for p in finite_tables.derive(function, rows, read_bytes)]
    return switches, sorted(used)


def signed_offset(value):
    return value - (1 << 32) if value >= 1 << 31 else value


def stack_storage(text):
    match = re.fullmatch(r"Stack\[(-?0x[0-9a-fA-F]+)\]:(\d+)", text)
    return (int(match[1], 0), int(match[2])) if match else None


def cell_contracts(proofs, machine):
    contracts = {}
    for proof in proofs:
        if proof["status"] != "proved_opaque_pointer_domain":
            continue
        at, offset = proof["function"], int(proof["storage"].split(":")[1])
        accesses = [a for a in proof["accesses"] if a["level"] == 1]
        if not accesses or any(a["offset"] != 0 or a["width"] != 4 for a in accesses):
            continue
        cleanup = return_cleanup(at, machine[at])
        if not cleanup or cleanup["cleanup"] < offset or cleanup["cleanup"] % 4:
            continue
        if proof["pointer_cell_evidence"]:
            kind = "pointer_cell"
        elif all(a["access"] == "write" for a in accesses):
            effect = memory.analyze(at, machine[at])
            writes = [e for e in effect.get("effects", []) if e["stack_offset"] == offset]
            if (effect["status"] != "analyzed" or {e["store"] for e in writes} != {a["anchor"] for a in accesses} or
                    any(e["width"] != 4 or e["domain"] != "zero_word" for e in writes)):
                continue
            kind = "zero_word_only"
        else:
            continue
        contracts[(at, offset)] = dict(kind=kind, arguments=cleanup["cleanup"] // 4)
    return contracts


def raw_roots(rows, offset):
    """No direct partial/scalar overlap or unbounded EBP indexing."""
    roots = set()
    for row in rows:
        args = operands(row)
        for index, arg in enumerate(args):
            if "[" in arg and "ESP" in arg:
                return None  # No inferred alias separation for an ESP-relative access.
            if "[" not in arg or "EBP" not in arg:
                continue
            mem = MEMORY.fullmatch(arg)
            if not mem or mem[2] != "EBP":
                return None
            start = stack.displacement(mem[3])
            if row["mnemonic"] == "LEA":
                if offset <= start < offset + 4:
                    if index != 1 or start != offset or args[0] not in private.REGS:
                        return None
                    roots.add(row["address"])
                continue
            width = stack.memory_width(args, index, mem[1])
            if width is None or max(start, offset) < min(start + width, offset + 4):
                return None
    return roots


def family(function, graph, machine, offset, contracts, continuations, image_blocks, finite_jumps=None):
    roots = [op for op in graph.rows if op["opcode"] == "PTRSUB" and len(op["args"]) == 2 and
             op["args"][0] == "register:10:4" and views.const(op["args"][1]) is not None and
             signed_offset(views.const(op["args"][1])) == offset]
    if not roots or any(not private.word(op["output"]) for op in roots):
        return None
    # Ghidra's entry-ESP stack offset is EBP-relative displacement minus the
    # initial PUSH EBP. The argument witness separately verifies that frame.
    raw = raw_roots(machine[function], offset + 4)
    if raw is None or raw != {op["anchor"] for op in roots}:
        return None
    nodes = private.aliases(graph, {op["output"] for op in roots})
    sites, kinds, transparent = set(), set(), []
    for node in nodes:
        definition = graph.defs.get(node)
        if definition and definition["opcode"] in {"COPY", "CAST", "MULTIEQUAL"} and (
                not definition["args"] or any(n not in nodes for n in definition["args"])):
            return None
        for op in graph.uses[node]:
            if op["opcode"] in {"COPY", "CAST", "MULTIEQUAL"} and op["output"] in nodes:
                continue
            args = op["args"]
            if op["opcode"] != "CALL" or not args:
                return None
            target_node = views.split_node(args[0])
            positions = [i for i, n in enumerate(args) if n == node]
            if target_node is None or target_node[0] != "ram" or len(positions) != 1 or positions[0] == 0:
                return None
            target, slot = f"{target_node[1]:08X}", positions[0] * 4
            contract = contracts.get((target, slot))
            if not contract or len(args) != contract["arguments"] + 1:
                return None
            witness, stores = stack.address_argument(function, machine[function], op["anchor"], target,
                slot, machine, continuations, image_blocks, finite_jumps)
            if witness["kind"] != "stack_address" or int(witness["offset"]) != offset + 4 or witness["anchor"] not in raw:
                return None
            sites.add((op["anchor"], target, slot, witness["anchor"]))
            kinds.add(contract["kind"])
            transparent.extend(stores)
    if len(sites) < 2 or "pointer_cell" not in kinds:
        return None
    # A direct stack-space value is a distinct content use. It cannot borrow
    # a pointer type merely because the same word's address was passed later.
    for node in set(graph.defs) | set(graph.uses):
        parsed = views.split_node(node)
        if parsed and parsed[0] == "stack":
            start = parsed[1] - (1 << 64) if parsed[1] >= 1 << 63 else signed_offset(parsed[1])
            if max(start, offset) < min(start + parsed[2], offset + 4):
                return None
    return dict(nodes="|".join(sorted(nodes)), anchors="|".join(sorted(raw)),
                calls="|".join(f"{a}:{t}:{s}:{r}" for a, t, s, r in sorted(sites)),
                transparent_stores="|".join(sorted({r["anchor"] for r in transparent})))


def derive(instructions, proofs, high_ops, abi, breakpoints, image_blocks, switches=()):
    machine, operations, traps = defaultdict(list), defaultdict(list), defaultdict(dict)
    for row in instructions:
        machine[row["function"]].append(row)
    for row in high_ops:
        operations[row["function"]].append(row)
    for row in breakpoints:
        traps[row["function"]][row["address"].upper()] = row["continuation"].upper()
    contracts = cell_contracts(proofs, machine)
    jumps = defaultdict(dict)
    for row in switches:
        jumps[row["function"]][row["jump"]] = row["targets"].split("|")
    result = []
    for item in sorted(abi, key=lambda r: r["function"]):
        function = item["function"]
        graph = private.Graph(operations[function])
        locals_ = parameters.parameter_rows(item["locals"])
        for local in locals_:
            storage = stack_storage(local[2])
            if (storage is None or storage[0] >= 0 or storage[1] not in {1, 4} or
                    local[1] not in {"/undefined", "/undefined4"} or local[3:] != ["DEFAULT", "0"]):
                continue
            offset = storage[0]
            other = [stack_storage(r[2]) for r in locals_ if r is not local]
            if any(s and max(offset, s[0]) < min(offset + 4, s[0] + s[1]) for s in other):
                continue
            proof = family(function, graph, machine, offset, contracts, traps[function], image_blocks, jumps[function])
            if proof:
                result.append(dict(function=function, name=local[0], expected_type=local[1],
                    expected_storage=local[2], expected_source=local[3], expected_first_use=local[4],
                    proposed_type="/void *", stack_offset=offset, **proof,
                    status="trial_only", reason="complete machine-matched address-only family accesses one pointer-bearing word; adjacent stack storage and public ABIs are not retyped"))
    return result
