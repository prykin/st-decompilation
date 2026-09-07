"""Exact local machine witnesses for stack arguments at direct x86 calls.

No prototype supplies argument count or type. The requested stack slot comes
from an independently inspected callee access. This records address/value
transport only; caller consumption and output-object extent are separate.
"""
import re

from st_x86_forwarding import REGS, PARTIAL, operands


def argument(rows, callsite, target, stack_offset, budget=96, *, disjoint_frame_writes=False):
    unknown = dict(kind="unknown", offset="", anchor="", expression="", reason="no exact contiguous push/definition witness")
    if stack_offset < 4 or stack_offset % 4:
        return dict(unknown, reason="callee slot is not a whole x86 argument word")
    code = {r["address"]: r for r in rows}
    if len(code) != len(rows):
        return dict(unknown, reason="duplicate instruction addresses")
    call = code.get(callsite, {})
    if call.get("mnemonic") != "CALL" or call.get("targets") != target or "COMPUTED" in call.get("flow", ""):
        return dict(unknown, reason="not one exact direct call")
    ordered = sorted(rows, key=lambda r: r["address"])
    stable_frame = len(ordered) >= 2 and [r["instruction"] for r in ordered[:2]] == ["PUSH EBP", "MOV EBP,ESP"]
    for r in ordered[2:]:
        args = operands(r)
        if args and PARTIAL.get(args[0], args[0]) == "EBP" and r["mnemonic"] not in {"CMP", "TEST", "PUSH"}:
            if r["instruction"] != "POP EBP" or not code.get(r["fallthrough"], {}).get("mnemonic") == "RET":
                stable_frame = False
    if not stable_frame:
        return dict(unknown, reason="no stable machine-proven EBP frame")
    locations, disjoint_writes = {}, set()
    if disjoint_frame_writes:
        # Lazy import avoids a module cycle: the neutral coordinate engine
        # also uses the ordinary argument witness. Recompute from instructions;
        # no caller-supplied coordinate or convention label is trusted.
        from st_x86_stack_locations import locations as locate, memory_width, displacement, MEMORY
        locations = locate(ordered[0]["address"], rows)

    def outside_argument(row, args):
        if not locations or len(args) != 2 or row["mnemonic"] not in {"MOV", "ADD", "SUB", "XOR", "OR", "AND"}:
            return False
        mem = MEMORY.fullmatch(args[0])
        if mem is None or mem[2] not in {"ESP", "EBP"}:
            return False
        sp, bp = locations.get(row["address"], (None, None))
        call_sp = locations.get(callsite, (None, None))[0]
        origin = sp if mem[2] == "ESP" else bp
        width = memory_width(args, 0, mem[1])
        if origin is None or call_sp is None or width is None:
            return False
        start = origin + displacement(mem[3])
        wanted_start = call_sp + stack_offset - 4
        proved = start + width <= wanted_start or start >= wanted_start + 4
        if proved:
            disjoint_writes.add(f"{row['address']}:{start:+d}/{width}:argument={wanted_start:+d}/4")
        return proved

    def completed(**fact):
        if disjoint_writes:
            fact["reason"] += "; independent entry-relative stack nonoverlap: " + "|".join(sorted(disjoint_writes))
        return fact
    predecessors = {}
    for r in ordered:
        if r["fallthrough"]:
            predecessors.setdefault(r["fallthrough"], []).append(r)
        if "CALL" not in r["flow"]:
            for at in filter(None, r["targets"].split("|")):
                predecessors.setdefault(at, []).append(r)
    at, pushes, wanted, push_at = callsite, 0, None, ""
    for _ in range(budget):
        previous = predecessors.get(at, [])
        if len(previous) != 1:
            return dict(unknown, reason="argument witness crosses a CFG join or missing predecessor")
        r = previous[0]
        op, args = r["mnemonic"], operands(r)
        at = r["address"]
        if "CALL" in r["flow"] or "JUMP" in r["flow"] or op in {"POP", "RET", "ENTER", "LEAVE"}:
            return dict(unknown, reason="argument witness crosses a call, branch or stack restoration")
        if op not in {"MOV", "MOVSX", "MOVZX", "LEA", "PUSH", "CMP", "TEST", "NOP", "ADD", "SUB",
                      "XOR", "OR", "AND", "INC", "DEC", "NEG", "NOT", "SHL", "SHR", "SAR", "IMUL"} or (
                op == "IMUL" and len(args) not in {2, 3}):
            return dict(unknown, reason="unsupported implicit instruction effect: " + op)
        if args and args[0] in {"ESP", "SP", "EBP", "BP"} and op not in {"PUSH", "CMP", "TEST"}:
            return dict(unknown, reason="argument witness crosses a frame/stack definition")
        if args and "[" in args[0] and op not in {"PUSH", "CMP", "TEST"}:
            if not outside_argument(r, args):
                return dict(unknown, reason="memory write may replace a pushed argument; alias proof unavailable")
        if wanted is None:
            if op != "PUSH" or len(args) != 1:
                continue
            if args[0] in PARTIAL or re.match(r"(?:byte|word|qword) ptr ", args[0]):
                return dict(unknown, reason="non-word PUSH breaks x86 argument-slot counting")
            pushes += 1
            if pushes != stack_offset // 4:
                continue
            push_at = at
            wanted = args[0]
        elif wanted in REGS and args and PARTIAL.get(args[0], args[0]) == wanted and op not in {"CMP", "TEST", "PUSH"}:
            if op == "LEA" and args[0] == wanted and len(args) == 2:
                match = re.fullmatch(r"\[EBP(?: \+ (-?0x[0-9a-fA-F]+|-?\d+))?\]", args[1])
                if match:
                    return completed(kind="stack_address", offset=str(int(match[1], 0) if match[1] else 0), anchor=at,
                                expression=r["instruction"], reason="exact LEA of stable EBP storage forwarded unchanged to PUSH " + push_at)
                return dict(unknown, anchor=at, expression=r["instruction"], reason="non-stack or adjusted address needs separate provenance")
            if op != "MOV" or len(args) != 2 or args[0] != wanted:
                return dict(unknown, anchor=at, expression=r["instruction"], reason="partial, arithmetic or unsupported argument definition")
            wanted = args[1]
        if wanted in REGS:
            continue
        match = re.fullmatch(r"dword ptr \[EBP(?: \+ (-?0x[0-9a-fA-F]+|-?\d+))?\]", wanted)
        if match:
            return completed(kind="stack_value", offset=str(int(match[1], 0) if match[1] else 0), anchor=at,
                        expression=wanted, reason="exact stack word forwarded to PUSH " + push_at + "; entry versus overwritten lifetime is not inferred")
        try:
            value = int(wanted, 0) & 0xffffffff
            return completed(kind="null" if value == 0 else "constant", offset="", anchor=at, expression=f"0x{value:08x}",
                        reason="exact immediate argument word; nonzero constants are not inferred pointers")
        except ValueError:
            return dict(unknown, anchor=at, expression=wanted, reason="memory/receiver origin needs full interprocedural proof")
    return dict(unknown, reason="argument backward-slice budget exhausted")
