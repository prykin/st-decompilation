"""Small machine-only contracts; no semantic types or prototype mutations."""
from collections import deque
import re

REGS = ("EAX", "ECX", "EDX", "EBX", "ESP", "EBP", "ESI", "EDI")
PARTIAL = {"AL": "EAX", "AH": "EAX", "AX": "EAX", "CL": "ECX", "CH": "ECX", "CX": "ECX",
           "DL": "EDX", "DH": "EDX", "DX": "EDX", "BL": "EBX", "BH": "EBX", "BX": "EBX",
           "SI": "ESI", "DI": "EDI", "SP": "ESP", "BP": "EBP"}


def operands(row):
    text = row["instruction"].split(" ", 1)
    return [p.strip() for p in text[1].split(",")] if len(text) == 2 else []


def return_cleanup(function, rows):
    """Unanimous RET immediate on a closed intraprocedural CFG.

    Calls contribute their normal continuation, not an inferred result. This
    proves only the cleanup at reachable returns, never termination or a type.
    Missing/tail/computed control-flow edges fail closed.
    """
    by_at = {r["address"]: r for r in rows}
    if len(by_at) != len(rows) or function not in by_at:
        return None
    pending, seen, returns = [function], set(), {}
    while pending:
        at = pending.pop()
        if at in seen:
            continue
        seen.add(at)
        r = by_at.get(at)
        if r is None:
            return None
        op, args = r["mnemonic"], operands(r)
        targets = list(filter(None, r["targets"].split("|")))
        if op == "RET":
            m = re.fullmatch(r"RET(?: (0x[0-9a-fA-F]+|[0-9]+))?", r["instruction"])
            if not m or r["fallthrough"] or targets:
                return None
            returns[at] = int(m[1], 0) if m[1] else 0
            if not 0 <= returns[at] <= 65535:
                return None
            continue
        if op == "CALL":
            if "CALL" not in r["flow"] or not r["fallthrough"]:
                return None
            successors = [r["fallthrough"]]
        elif op.startswith("J"):
            if ("COMPUTED" in r["flow"] or len(targets) != 1 or len(args) != 1 or
                    not re.fullmatch(r"0x[0-9a-fA-F]+", args[0]) or int(args[0], 16) != int(targets[0], 16) or
                    (op == "JMP" and r["fallthrough"]) or (op != "JMP" and not r["fallthrough"])):
                return None
            successors = targets + ([r["fallthrough"]] if r["fallthrough"] else [])
        elif r["flow"] == "FALL_THROUGH" and r["fallthrough"] and not targets:
            successors = [r["fallthrough"]]
        else:
            return None
        pending.extend(successors)
    if not returns or len(set(returns.values())) != 1:
        return None
    return dict(cleanup=next(iter(returns.values())), return_sites="|".join(sorted(returns)))


def linear_wrapper(function, rows, machine=None):
    """Exact frame-based stack forwarding, including one receiver-member load.

    No labels/branches, saved extra registers, stores, arithmetic or adjusted
    receiver are accepted. EAX and x87 survive unchanged after the single call;
    that alone does NOT decide which is the actual return domain.
    """
    rows = sorted(rows, key=lambda r: r["address"])
    if not 7 <= len(rows) <= 24 or rows[0]["address"] != function:
        return None
    if [r["instruction"] for r in rows[:2]] != ["PUSH EBP", "MOV EBP,ESP"]:
        return None
    if any(a["fallthrough"] != b["address"] for a, b in zip(rows[:-1], rows[1:])):
        return None
    regs, pushed, call = {"ECX": "receiver"}, [], None
    for row in rows[2:]:
        op, args = row["mnemonic"], operands(row)
        if call is not None:
            break
        if op == "MOV" and len(args) == 2 and args[0] in REGS and args[0] not in {"ESP", "EBP"}:
            slot = re.fullmatch(r"dword ptr \[EBP \+ (0x[0-9a-fA-F]+)\]", args[1])
            member = re.fullmatch(r"dword ptr \[(EAX|ECX|EDX|EBX|ESI|EDI)(?: \+ (0x[0-9a-fA-F]+))?\]", args[1])
            if slot and int(slot[1], 16) >= 8 and int(slot[1], 16) % 4 == 0:
                regs[args[0]] = "stack:" + str(int(slot[1], 16) - 4)
            elif member and regs.get(member[1]) == "receiver":
                regs[args[0]] = "receiver_member:" + str(int(member[2], 16) if member[2] else 0)
            elif args[1] in regs:
                regs[args[0]] = regs[args[1]]
            else:
                return None
        elif op == "PUSH" and len(args) == 1:
            value = regs.get(args[0])
            if value is None:
                try:
                    value = "constant:" + str(int(args[0], 0) & 0xffffffff)
                except ValueError:
                    return None
            pushed.append(value)
        elif (op == "CALL" and "COMPUTED" not in row["flow"] and
              re.fullmatch(r"[0-9A-F]{8}", row["targets"]) and len(args) == 1 and
              re.fullmatch(r"0x[0-9a-fA-F]+", args[0]) and int(args[0], 16) == int(row["targets"], 16)):
            call = row
        else:
            return None
    if call is None or not pushed:
        return None
    tail = rows[rows.index(call) + 1:]
    caller_cleanup, callee = 0, None
    if len(tail) == 3 and tail[0]["mnemonic"] == "ADD" and operands(tail[0]) == ["ESP", hex(4 * len(pushed))]:
        caller_cleanup = 4 * len(pushed)
        if machine is not None:
            callee = return_cleanup(call["targets"], machine.get(call["targets"], []))
            if not callee or callee["cleanup"] != 0:
                return None  # Do not accept a double cleanup merely from ADD ESP.
        tail = tail[1:]
    elif len(tail) == 2 and machine is not None:
        callee = return_cleanup(call["targets"], machine.get(call["targets"], []))
        if not callee or callee["cleanup"] != 4 * len(pushed):
            return None
    else:
        return None
    ret = re.fullmatch(r"RET(?: (0x[0-9a-fA-F]+|[0-9]+))?", tail[-1]["instruction"])
    if tail[0]["instruction"] != "POP EBP" or ret is None or tail[-1]["fallthrough"] or tail[-1]["targets"]:
        return None
    cleanup = int(ret[1], 0) if ret[1] else 0
    slots = {int(p.split(":")[1]) for p in pushed if p.startswith("stack:")}
    if slots and max(slots) > cleanup:
        return None
    return dict(function=function, callsite=call["address"], target=call["targets"],
                arguments="|".join(reversed(pushed)), caller_cleanup=caller_cleanup, return_cleanup=cleanup,
                callee_cleanup=callee["cleanup"] if callee else "",
                callee_return_sites=callee["return_sites"] if callee else "",
                return_forwarding="EAX and x87 unchanged after direct call; domain not inferred")


def constant_eax_returns(function, rows):
    """All reachable RET values for a closed call-free, x87-free GPR function.

    Exact whole-register constants only. Joins union small constant sets;
    unknown, partial writes and unsupported definitions stay unknown.
    """
    instructions = {r["address"]: r for r in rows}
    if function not in instructions:
        return None
    unknown = tuple(None for _ in REGS)
    states, pending, returns = {function: unknown}, deque([function]), {}
    steps = 0
    while pending:
        steps += 1
        if steps > 100000:
            return None
        at = pending.popleft()
        row = instructions.get(at)
        if row is None:
            return None
        op, args, state = row["mnemonic"], operands(row), list(states[at])
        if "CALL" in row["flow"] or "COMPUTED" in row["flow"] or op.startswith("F"):
            return None
        allowed = {"MOV", "MOVSX", "MOVZX", "CMP", "TEST", "PUSH", "POP", "XOR", "SUB", "ADD",
                   "OR", "AND", "INC", "DEC", "LEA", "NEG", "NOT", "RET"}
        if op not in allowed and not op.startswith("J") and not (op == "IMUL" and len(args) in {2, 3}):
            return None  # MUL/CDQ/REP/etc. have implicit definitions, not ordinary operand zero.
        if op.startswith("J"):
            targets = list(filter(None, row["targets"].split("|")))
            if len(targets) != 1 or (op == "JMP" and row["fallthrough"]) or (op != "JMP" and not row["fallthrough"]):
                return None  # A missing conditional edge must not silently become a one-path proof.
        if op == "RET":
            if re.fullmatch(r"RET(?: (0x[0-9a-fA-F]+|[0-9]+))?", row["instruction"]) is None:
                return None
            returns[at] = state[0]
            continue
        if op in {"PUSH", "POP"}:
            state[REGS.index("ESP")] = None
        if args:
            destination = args[0]
            register = PARTIAL.get(destination, destination)
            if register in REGS and op not in {"CMP", "TEST", "PUSH"}:
                value = None
                if destination in REGS:
                    if op == "MOV" and len(args) == 2:
                        if args[1] in REGS:
                            value = state[REGS.index(args[1])]
                        else:
                            try:
                                value = frozenset({int(args[1], 0) & 0xffffffff})
                            except ValueError:
                                pass
                    elif op in {"XOR", "SUB"} and len(args) == 2 and args[1] == destination:
                        value = frozenset({0})
                state[REGS.index(register)] = value
        successors = list(filter(None, [row["fallthrough"], *row["targets"].split("|")]))
        if not successors:
            return None
        for target in successors:
            incoming = tuple(state)
            if target in states:
                merged = []
                for a, b in zip(states[target], incoming):
                    merged.append(None if a is None or b is None or len(a | b) > 16 else a | b)
                incoming = tuple(merged)
            if target not in states or states[target] != incoming:
                states[target] = incoming
                pending.append(target)
    if not returns or any(value is None for value in returns.values()):
        return None
    return dict(function=function, return_sites="|".join(sorted(returns)),
                eax_values="|".join(f"{n:08X}" for n in sorted(set().union(*returns.values()))),
                return_domain="full EAX machine word; source signedness/enum not inferred", x87="no reachable x87 or call")
