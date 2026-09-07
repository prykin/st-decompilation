"""Exact pointer-representation stores into existing neutral four-byte fields.

This is a per-use storage view, not a field type, allocator identity, return
ABI proof, or permission to change the Program. Diagnostics do not participate.
"""
import re

from st_x86_forwarding import REGS, PARTIAL, operands
from st_x86_memory_effects import MEMORY

WORD = r"[A-Za-z_][A-Za-z0-9_]*"
STORE = re.compile(rf"(?m)^[ \t]*(?P<base>{WORD})->(?P<field>{WORD})\s*=\s*(?P<value>{WORD})\s*;")


def result_store(instructions, call, anchor):
    """One straight-line full-EAX value, without intervening calls or joins."""
    code = {r["address"]: r for r in instructions}
    if len(code) != len(instructions):
        return False
    first = code.get(call, {})
    if (first.get("mnemonic") != "CALL" or first.get("flow") != "UNCONDITIONAL_CALL" or
            not re.fullmatch(r"[0-9A-F]{8}", first.get("targets", "")) or
            operands(first) != ["0x" + first["targets"].lower()]):
        return False
    predecessors = {}
    for row in instructions:
        successors = [row["fallthrough"]]
        if row["mnemonic"] != "CALL":
            successors += row["targets"].split("|")
        for nxt in filter(None, successors):
            predecessors.setdefault(nxt, set()).add(row["address"])
    previous, current, aliases = call, first["fallthrough"], {"EAX"}
    for _ in range(24):
        row = code.get(current)
        if (not row or predecessors.get(current) != {previous} or
                row["flow"] != "FALL_THROUGH" or row["targets"]):
            return False
        op, args = row["mnemonic"], operands(row)
        if current == anchor:
            memory = MEMORY.fullmatch(args[0]) if len(args) == 2 else None
            return bool(op == "MOV" and memory and memory[1] == "dword" and args[1] in aliases)
        if op not in {"MOV", "MOVSX", "MOVZX", "LEA", "PUSH", "POP", "ADD", "SUB", "XOR", "OR", "AND", "NOP"}:
            return False
        if not args and op != "NOP":
            return False
        if args and args[0] in REGS + tuple(PARTIAL) and op != "PUSH":
            destination = PARTIAL.get(args[0], args[0])
            copied = op == "MOV" and len(args) == 2 and args[0] in REGS and args[1] in aliases
            aliases.discard(destination)
            if copied:
                aliases.add(destination)
        previous, current = current, row["fallthrough"]
    return False


def generate(facts, address, body, mask):
    from st_library_views import split_node
    rows = []
    for match in STORE.finditer(mask):
        line = body.count("\n", 0, match.start()) + 1
        tokens = facts.tokens[address, line]
        def one(name, kind):
            found = [t for t in tokens if t["text"] == name and t.get("kind") == kind]
            return found[0] if len(found) == 1 else None
        base = one(match["base"], "ClangVariableToken")
        value = one(match["value"], "ClangVariableToken")
        field = one(match["field"], "ClangFieldToken")
        if not base or not value or not field:
            continue
        def pointer(t):
            physical = facts.types.get(t["type"], {})
            return (t.get("length") == "4" and physical.get("kind") in {"PointerDB", "PointerDataType"} and
                    physical.get("length") == "4" and t["type"].endswith(" *"))
        if not pointer(base) or not pointer(value):
            continue
        owner = base["type"].removesuffix(" *")
        if facts.types.get(owner, {}).get("kind") != "StructureDB":
            continue
        components = getattr(facts, "components", {}).get(owner, ())
        offset = int(field["field_offset"])
        exact = [c for c in components if c["name"] == match["field"] and int(c["offset"]) == offset and
                 c["type"] == "/undefined4" and int(c["length"]) == 4]
        if len(exact) != 1:
            continue
        record = dict(address=address, kind="pointer_word_store", line=line, start=match.start(), end=match.end(),
            original=body[match.start():match.end()], replacement="", anchor=field["anchor"],
            storage=owner + "::" + match["field"], offset=offset, width=4, status="review", reason="")
        def refuse(why):
            record["reason"] = why
            rows.append(record)
        if "/*" in record["original"] or "//" in record["original"]:
            refuse("source annotation inside the assignment must not be discarded")
            continue
        extent = int(facts.types.get(owner, {}).get("length", 0))
        overlaps = [c for c in components if int(c["offset"]) < offset + 4 and
                    int(c["offset"]) + int(c["length"]) > offset]
        if offset < 0 or offset + 4 > extent or len(overlaps) != 1:
            refuse("not one exact non-overlapping neutral member inside the installed owner extent")
            continue
        at = field["anchor"]
        if not at or base["anchor"] != at or value["anchor"] != at:
            refuse("ambiguous assignment machine anchor")
            continue
        stores = [op for op in facts.ops[address, at] if op["opcode"] == "STORE" and len(op["args"]) == 3]
        if len(stores) != 1 or stores[0]["args"][2] != value["node"] or split_node(value["node"]) is None or split_node(value["node"])[2] != 4:
            refuse("source token is not the exact full-width stored SSA value")
            continue
        if not facts.memory_proof(address, at, base["node"], offset, 4, True):
            refuse("missing exact owner/offset High and raw store-width agreement")
            continue
        source = facts.defs.get((address, facts.unwrap(address, value["node"])), {})
        if source.get("opcode") != "CALL" or not source.get("args"):
            refuse("stored value lacks one unchanged direct-call producer")
            continue
        target = split_node(source["args"][0])
        call = facts.ins.get((address, source["anchor"]), {})
        if (not target or target[0] != "ram" or call.get("targets") != f"{target[1]:08X}" or
                not result_store([r for (a, _), r in facts.ins.items() if a == address], source["anchor"], at)):
            refuse("direct call-result machine transport is open, joined, clobbered or inconsistent with High")
            continue
        # Preserve indentation so token line numbers and the existing projection
        # correspondence stay intact. No public pointer spelling is introduced.
        indent = re.match(r"[ \t]*", record["original"])[0]
        record.update(status="apply", replacement=f"{indent}STLibraryStoreWord<0x{offset:x}>(*{match['base']},{match['value']});",
            reason="exact direct-call EAX value stored by one dword MOV into an existing neutral member; "
                   f"producer={source['anchor']} target={call['targets']}; bit-preserving per-use view only; "
                   "owner field type, pointee and return ABI remain unaccepted")
        rows.append(record)
    return rows
