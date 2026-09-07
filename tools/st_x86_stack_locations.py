"""Machine-only stack coordinates for a bounded outgoing-address witness.

Unknown calls/joins destroy coordinates. No prototype, current nominal type,
or expected calling convention supplies a stack delta. This is not a general
stack-object or output-type recovery pass.
"""
from collections import deque
import re

import st_x86_call_arguments as arguments
from st_x86_forwarding import operands, REGS, PARTIAL, return_cleanup
from st_x86_memory_effects import MEMORY
from st_x86_result_uses import access_width

ORDINARY = {"MOV", "MOVSX", "MOVZX", "LEA", "ADD", "SUB", "XOR", "OR", "AND", "INC", "DEC",
            "NEG", "NOT", "SHL", "SHR", "SAR", "CMP", "TEST", "NOP", "IMUL"}
REPS = {"MOVSD.REP ES:EDI,ESI", "MOVSB.REP ES:EDI,ESI", "STOSD.REP ES:EDI", "STOSB.REP ES:EDI"}


def displacement(text):
    value = int(text, 0) if text else 0
    return value - (1 << 32) if 1 << 31 <= value < 1 << 32 else value


def memory_width(args, index, explicit):
    if explicit not in {None, "byte", "word", "dword"}:
        return {"qword": 8, "tbyte": 10, "xmmword": 16, "oword": 16}.get(explicit)
    return access_width(args, index, explicit)


def add(value, delta):
    result = None if value is None else value + delta
    return result if result is not None and -(1 << 31) <= result < (1 << 31) else None


def successors(row, continuations, finite_jumps=None):
    op, args = row["mnemonic"], operands(row)
    targets = list(filter(None, row["targets"].split("|")))
    fallthrough = row["fallthrough"]
    if op == "JMP" and row["address"] in (finite_jumps or {}):
        proved = tuple(finite_jumps[row["address"]])
        if not proved or fallthrough or "COMPUTED" not in row["flow"] or set(proved) != set(targets):
            raise ValueError("finite dispatch does not match recorded targets")
        return proved
    if op == "INT3" and row["address"] in continuations:
        # The caller must replay the existing exact one-byte trap/continuation
        # contract before supplying these additional edges.
        # Boundary machine tables retain decoded mnemonic/length rather than
        # raw bytes. Their separately sealed breakpoint ledger has already
        # checked CC in Program. If bytes are present they must still agree.
        one_byte = row.get("bytes", "").lower() == "cc" or (
            "bytes" not in row and row.get("length") == "1" and row["instruction"] == "INT3")
        if (not one_byte or targets or
                int(continuations[row["address"]], 16) != int(row["address"], 16) + 1):
            raise ValueError("not an exact one-byte trap")
        return (continuations[row["address"]],)
    if op == "RET":
        if targets or fallthrough or not re.fullmatch(r"RET(?: (?:0x[0-9a-fA-F]+|[0-9]+))?", row["instruction"]):
            raise ValueError("incomplete return")
        return ()
    if op == "CALL" and "CALL" in row["flow"] and fallthrough:
        return (fallthrough,)
    if op.startswith("J"):
        if ("COMPUTED" in row["flow"] or len(targets) != 1 or len(args) != 1 or
                not re.fullmatch(r"0x[0-9a-fA-F]+", args[0]) or int(args[0], 16) != int(targets[0], 16) or
                (op == "JMP") == bool(fallthrough)):
            raise ValueError("unproved branch coverage")
        return tuple(filter(None, (fallthrough, *targets)))
    if row["flow"] != "FALL_THROUGH" or targets or not fallthrough:
        raise ValueError("unknown control-flow edge")
    return (fallthrough,)


def transfer(row, state, summaries):
    sp, bp = state
    op, args = row["mnemonic"], operands(row)
    if op in {"RET", "INT3"} or op.startswith("J") or op in {"CMP", "TEST", "NOP"} or row["instruction"] in REPS:
        return sp, bp
    if op == "CALL":
        contract = summaries.get(row["targets"])
        if (contract is None or "COMPUTED" in row["flow"] or len(args) != 1 or
                not re.fullmatch(r"0x[0-9a-fA-F]+", args[0]) or int(args[0], 16) != int(row["targets"], 16)):
            return None, None
        return add(sp, contract["cleanup"]), bp
    if op in {"PUSH", "POP"}:
        if len(args) != 1 or args[0] in PARTIAL or re.match(r"(?:byte|word|qword) ptr ", args[0]):
            return None, None
        if op == "PUSH":
            return add(sp, -4), bp
        return (None if args[0] == "ESP" else add(sp, 4)), (None if args[0] == "EBP" else bp)
    if op not in ORDINARY or op == "IMUL" and len(args) not in {2, 3} or not args:
        return None, None
    dest = PARTIAL.get(args[0], args[0])
    if dest not in {"ESP", "EBP"}:
        return sp, bp  # A memory destination never defines its base register.
    value = None
    if op == "MOV" and len(args) == 2 and args[0] == dest:
        value = {"ESP": sp, "EBP": bp}.get(args[1])
    elif op in {"ADD", "SUB"} and len(args) == 2 and args[0] == dest:
        try:
            value = add(sp if dest == "ESP" else bp, int(args[1], 0) * (1 if op == "ADD" else -1))
        except ValueError:
            pass
    elif op == "LEA" and len(args) == 2 and args[0] == dest:
        mem = MEMORY.fullmatch(args[1])
        if mem and not mem[1] and mem[2] in {"ESP", "EBP"}:
            value = add(sp if mem[2] == "ESP" else bp, displacement(mem[3]))
    return (value, bp) if dest == "ESP" else (sp, value)


def locations(function, rows, summaries=None, continuations=None, finite_jumps=None):
    code = {r["address"]: r for r in rows}
    if len(code) != len(rows) or function not in code:
        return {}
    summaries, continuations = summaries or {}, continuations or {}
    pending, states = deque([function]), {function: (0, None)}
    steps = 0
    while pending:
        at = pending.popleft()
        steps += 1
        if at not in code or steps > 100000:
            return {}
        row = code[at]
        try:
            following = successors(row, continuations, finite_jumps)
        except ValueError:
            return {}
        result = transfer(row, states[at], summaries)
        for dest in following:
            if dest not in code:
                return {}
            old = states.get(dest)
            joined = result if old is None else tuple(x if x == y else None for x, y in zip(old, result))
            if old != joined:
                states[dest] = joined
                pending.append(dest)
    return states


def leaf_stack_contract(function, rows):
    """Closed call-free, EBP-preserving leaf with balanced stack at every RET."""
    cleanup = return_cleanup(function, rows)
    if cleanup is None:
        return None
    for row in rows:
        op, args = row["mnemonic"], operands(row)
        if op == "CALL" or (args and PARTIAL.get(args[0], args[0]) == "EBP" and op not in {"PUSH", "CMP", "TEST"}):
            return None
    states = locations(function, rows)
    if not states or any(states.get(at, (None, None))[0] != 0 for at in cleanup["return_sites"].split("|")):
        return None
    return dict(cleanup, ebp_preserved=True, stack_balanced=True)


def frame_stack_contracts(machine):
    """Closed stack/EBP preservation, including inductive recursive frames.

    This is not recursive return-type inference. A retained SCC proves only:
    if a nested call returns, its private save/restore frame returns intact.
    Every reachable RET must balance its own stack and restore the entry EBP;
    missing callees or a failing member remove all dependent contracts.
    """
    contracts, framed = {}, set()
    for function, rows in machine.items():
        leaf = leaf_stack_contract(function, rows)
        if leaf:
            contracts[function] = leaf
            continue
        cleanup = return_cleanup(function, rows)
        ordered = sorted(rows, key=lambda r: r["address"])
        if (not cleanup or len(ordered) < 4 or
                [r["instruction"] for r in ordered[:2]] != ["PUSH EBP", "MOV EBP,ESP"] or
                ordered[0]["fallthrough"] != ordered[1]["address"]):
            continue
        contracts[function] = dict(cleanup, ebp_preserved=True, stack_balanced=True)
        framed.add(function)
    while True:
        refused = set()
        for function in framed & contracts.keys():
            rows = machine[function]
            code = {r["address"]: r for r in rows}
            prologue = code[function]["fallthrough"]
            states = locations(function, rows, contracts)
            if not states:
                refused.add(function)
                continue
            restores = set()
            for at, (sp, bp) in states.items():
                row = code[at]
                op, args = row["mnemonic"], operands(row)
                if row["instruction"] in REPS:
                    refused.add(function)
                if ((op == "LEA" and any("EBP" in arg or "ESP" in arg for arg in args[1:])) or
                        (any(arg in {"ESP", "EBP", "SP", "BP"} for arg in args[1:]) and
                         row["instruction"] not in {"MOV EBP,ESP", "MOV ESP,EBP"}) or
                        (op == "PUSH" and args == ["EBP"] and at != function)):
                    refused.add(function)  # Do not let the private frame address escape.
                if op == "CALL" and row["targets"] not in contracts:
                    refused.add(function)
                if op == "RET" and sp != 0:
                    refused.add(function)
                if args and PARTIAL.get(args[0], args[0]) == "EBP" and op not in {"PUSH", "CMP", "TEST"}:
                    if at == prologue:
                        if sp != -4:
                            refused.add(function)
                    elif op == "POP" and args == ["EBP"] and sp == -4 and bp == -4 and code.get(row["fallthrough"], {}).get("mnemonic") == "RET":
                        restores.add(row["fallthrough"])
                    else:
                        refused.add(function)
                # No raw write into the saved EBP/return address or a dynamic
                # stack index; unknown implicit writes were killed by transfer.
                if args and "[" in args[0] and op not in {"CMP", "TEST", "PUSH"}:
                    mem = MEMORY.fullmatch(args[0])
                    if "EBP" in args[0] or "ESP" in args[0]:
                        if not mem or mem[2] not in {"EBP", "ESP"}:
                            refused.add(function)
                            continue
                        width = memory_width(args, 0, mem[1])
                        start = add(bp if mem[2] == "EBP" else sp, displacement(mem[3]))
                        if start is None or not width or max(start, -4) < min(start + width, 4):
                            refused.add(function)
            if restores != set(contracts[function]["return_sites"].split("|")):
                refused.add(function)
        if not refused:
            return contracts
        for function in refused:
            contracts.pop(function, None)


def image_store(row, image_blocks):
    """An exact static image cell is not part of the abstract entry stack.

    Only the accepted Program memory map supplies this storage separation;
    a hexadecimal constant on its own proves nothing. This does not classify
    the value being stored or permit a dynamic base/index.
    """
    args = operands(row)
    if row["mnemonic"] != "MOV" or len(args) != 2:
        return None
    match = re.fullmatch(r"(?:(byte|word|dword) ptr )?\[(0x[0-9a-fA-F]+)\]", args[0])
    if not match:
        return None
    width = access_width(args, 0, match[1])
    start = int(match[2], 16)
    if not width or start + width > 1 << 32:
        return None
    blocks = [b for b in image_blocks if b.get("write") is True and b.get("execute") is False and
              int(b["start"], 16) <= start <= start + width - 1 <= int(b["end"], 16)]
    if len(blocks) != 1:
        return None
    return dict(anchor=row["address"], instruction=row["instruction"], image_start=start, width=width,
                reason="exact writable non-executable Program image cell, separate from the entry-stack object")


def address_argument(function, rows, callsite, target, offset, machine, continuations=None, image_blocks=(), finite_jumps=None):
    original = arguments.argument(rows, callsite, target, offset)
    if original["kind"] != "unknown" or "memory write" not in original["reason"]:
        return original, []
    cleanup = return_cleanup(target, machine.get(target, []))
    if cleanup is None or cleanup["cleanup"] < offset:
        return original, []
    image_writes = {row["address"]: proof for row in rows if (proof := image_store(row, image_blocks))}
    image_control = [dict(row, instruction="NOP", mnemonic="NOP") if row["address"] in image_writes else row for row in rows]
    found = arguments.argument(image_control, callsite, target, offset)
    if found["kind"] == "stack_address":
        used = [proof for at, proof in sorted(image_writes.items()) if found["anchor"] <= at < callsite]
        return dict(found, reason=found["reason"] + "; intervening exact image cells are separate from entry-stack storage"), used
    contracts = frame_stack_contracts(machine)
    states = locations(function, rows, contracts, continuations, finite_jumps)
    sp, bp = states.get(callsite, (None, None))
    if sp is None or bp is None:
        return original, []
    outgoing = (sp, sp + cleanup["cleanup"])
    transparent, rewritten = [], []
    for row in image_control:
        args = operands(row)
        mem = MEMORY.fullmatch(args[0]) if args else None
        if row["mnemonic"] == "MOV" and len(args) == 2 and mem and mem[2] == "EBP" and states.get(row["address"], (None, None))[1] == bp:
            width = memory_width(args, 0, mem[1])
            start = bp + displacement(mem[3])
            if width and (start + width <= outgoing[0] or start >= outgoing[1]):
                transparent.append(dict(anchor=row["address"], instruction=row["instruction"],
                    stack_start=start, width=width, outgoing_start=outgoing[0], outgoing_end=outgoing[1]))
                rewritten.append(dict(row, instruction="NOP", mnemonic="NOP"))
                continue
        rewritten.append(row)
    found = arguments.argument(rewritten, callsite, target, offset)
    if found["kind"] != "stack_address":
        return original, []  # This proof says nothing about stored word contents.
    used = [proof for proof in transparent + list(image_writes.values()) if found["anchor"] <= proof["anchor"] < callsite]
    return dict(found, reason=found["reason"] + "; intervening local MOV stores are outside the machine-proved outgoing argument span"), sorted(used, key=lambda p: p["anchor"])
