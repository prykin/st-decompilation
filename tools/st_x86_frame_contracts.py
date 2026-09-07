"""Exact saved-register/stack contracts for closed leaf or self-recursive CFGs.

No calling-convention label, nominal type, or generic signature is evidence.
The proof concerns finite normal returns, not termination or memory safety.
External calls, escaping private stack addresses and unknown stack operations
remain refusals. Self recursion uses induction over independently balanced
frames and requires a reachable non-recursive return path.
"""
from collections import deque
import re

from st_x86_forwarding import REGS, PARTIAL, operands, return_cleanup

SAVED = ("EBX", "ESI", "EDI", "EBP")
NUMBER = r"-?(?:0x[0-9a-fA-F]+|[0-9]+)"
MEMORY = re.compile(r"(?:(byte|word|dword) ptr )?\[(EAX|ECX|EDX|EBX|ESP|EBP|ESI|EDI)(?: \+ (" + NUMBER + r"))?\]")


def prove(function, rows, callees=None):
    """`callees` contains only fresh results of this same machine proof."""
    callees = callees or {}
    refused = lambda reason: dict(function=function, status="review", reason=reason,
                                   preserved="", cleanup="", returns="", recursive_calls="",
                                   entry_reads="", stack_restores="")
    by_at = {r["address"]: r for r in rows}
    cleanup = return_cleanup(function, rows)
    if len(by_at) != len(rows) or not cleanup:
        return refused("incomplete RET/CFG cleanup contract")
    first = by_at.get(function, {})
    second = by_at.get(first.get("fallthrough", ""), {})
    if first.get("instruction") != "PUSH EBP" or second.get("instruction") != "MOV EBP,ESP":
        return refused("no exact entry EBP frame")
    # A stack origin is never copied into an ordinary GPR, stored, or passed.
    # Only ESP/EBP hold the frame address; stack words carry saved values.
    initial = tuple("entry:" + r for r in REGS)
    state = (initial, 0, None, (), False)
    read_entries, restores, returns, recursive = set(), set(), set(), set()
    base_return = False
    count = 0

    def merge(old, incoming):
        if old[1:3] != incoming[1:3] or old[4] != incoming[4]:
            return None
        regs = tuple(a if a == b else "unknown" for a, b in zip(old[0], incoming[0]))
        a, b = dict(old[3]), dict(incoming[3])
        stack = tuple(sorted((k, a.get(k, "unknown") if a.get(k) == b.get(k) else "unknown") for k in a.keys() | b.keys()))
        return regs, old[1], old[2], stack, old[4]

    # The recursion flag is part of the CFG key: one base path must not borrow
    # a return reached only after a recursive call, or vice versa.
    states = {(function, False): state}
    pending = deque([(function, False)])
    while pending:
        count += 1
        if count > 20000:
            return refused("frame-state convergence budget exceeded")
        key = pending.popleft()
        at, _ = key
        row = by_at.get(at)
        if row is None:
            return refused("missing instruction at " + at)
        values, sp, bp, items, recursed = states[key]
        regs, stack = dict(zip(REGS, values)), dict(items)
        op, args = row["mnemonic"], operands(row)
        def value(arg, reading=True):
            register = PARTIAL.get(arg, arg)
            if register in REGS:
                result = regs[register]
                if reading and result.startswith("entry:"):
                    read_entries.add((at, result.split(":")[1]))
                return result
            return "unknown"
        def register_width(arg):
            return 4 if arg in REGS else (1 if arg.endswith(("L", "H")) else 2) if arg in PARTIAL else None
        def memory(arg, width=None):
            match = MEMORY.fullmatch(arg)
            if not match:
                return None
            size = {"byte": 1, "word": 2, "dword": 4}.get(match[1], width)
            if size is None:
                return None
            base, offset = match[2], int(match[3] or "0", 0)
            if base in {"EBP", "ESP"}:
                origin = bp if base == "EBP" else sp
                return (origin + offset, size) if origin is not None else None
            value(base)
            return "external", size
        if at in {function, second.get("address")} and (recursed or count > 2):
            return refused("entry frame can be reentered")
        if op == "RET":
            if sp != 0 or any(regs[r] != "entry:" + r for r in SAVED):
                return refused("unbalanced stack or unrestored register at " + at)
            returns.add(at)
            value("EAX")  # An unchanged incoming EAX returned is a use, not a kill.
            base_return |= not recursed
            continue
        if op == "CALL":
            target = row["targets"]
            contract = callees.get(target, {})
            is_self = target == function
            if (not re.fullmatch(r"[0-9A-F]{8}", target) or args != ["0x" + target.lower()] or
                    row["flow"] != "UNCONDITIONAL_CALL" or not row["fallthrough"]):
                return refused("computed or overridden call at " + at)
            if not is_self and (contract.get("status") != "proved_frame_contract" or
                                contract.get("preserved") != "|".join(SAVED)):
                return refused("callee frame contract unproved at " + at)
            n = cleanup["cleanup"] if is_self else contract["cleanup"]
            if bp is None or sp + n > bp or any(i not in stack for i in range(sp, sp + n, 4)):
                return refused("recursive arguments have no complete stack footprint at " + at)
            if any(stack[i] in {"entry:" + r for r in SAVED} for i in range(sp, sp + n, 4)):
                return refused("saved incoming register consumed as a stack argument at " + at)
            # Preserve only the simultaneous induction hypothesis checked at
            # every actual RET below. Volatile values never survive by default.
            for r in set(REGS) - {"ESP", "EBP"}:
                value(r)  # Conservative implicit-input accounting, not a guessed arity.
            for r in ("EAX", "ECX", "EDX"):
                regs[r] = "unknown"
            for i in list(stack):
                if sp <= i < sp + n:
                    del stack[i]
            sp += n
            if is_self:
                recursive.add(at)
                recursed = True
        elif op == "PUSH":
            if len(args) != 1 or args[0] in PARTIAL or args[0] == "ESP":
                return refused("unsupported push at " + at)
            if args[0] == "EBP" and at != function:
                return refused("private frame address escape at " + at)
            if args[0] not in REGS and not re.fullmatch(NUMBER, args[0]):
                return refused("non-word push at " + at)
            sp -= 4
            stack[sp] = value(args[0])
        elif op == "POP":
            if len(args) != 1 or args[0] not in REGS or args[0] == "ESP" or sp not in stack:
                return refused("unknown pop at " + at)
            saved = stack.pop(sp)
            if saved in {"entry:" + r for r in SAVED} and saved != "entry:" + args[0]:
                return refused("saved incoming register loaded into a different register at " + at)
            regs[args[0]] = saved
            if args[0] in SAVED and regs[args[0]] == "entry:" + args[0]:
                restores.add((at, args[0]))
            sp += 4
            if args[0] == "EBP":
                bp = None
        elif op == "MOV" and len(args) == 2:
            dest, source = args
            if dest == "EBP" and source == "ESP" and at == second.get("address"):
                bp = sp
                regs["EBP"] = "frame"
            elif dest == "ESP" and source == "EBP" and bp is not None:
                sp = bp
            elif "ESP" in args or "EBP" in args:
                return refused("private frame transport or definition at " + at)
            elif dest in REGS or dest in PARTIAL:
                reg = PARTIAL.get(dest, dest)
                if dest in PARTIAL:
                    value(reg)  # Unwritten upper bits retain the prior input.
                if "[" in source:
                    mem = memory(source, register_width(dest))
                    if not mem:
                        return refused("unknown memory operand at " + at)
                    if isinstance(mem[0], int) and any(
                            saved in {"entry:" + r for r in SAVED} and
                            offset < mem[0] + mem[1] and mem[0] < offset + 4
                            for offset, saved in stack.items()):
                        return refused("saved incoming register read outside matching POP at " + at)
                    regs[reg] = stack.get(mem[0], "unknown") if mem[1] == 4 else "unknown"
                else:
                    copied = value(source)
                    regs[reg] = copied if dest in REGS and source in REGS else "unknown"
            elif "[" in dest:
                mem = memory(dest, register_width(source))
                if not mem:
                    return refused("unknown store at " + at)
                transported = value(source)
                if isinstance(mem[0], int):
                    if mem[0] + mem[1] > 0:
                        return refused("incoming/return-address storage mutation at " + at)
                    # A partial overlap kills the entire saved word.
                    for offset in list(stack):
                        if offset < mem[0] + mem[1] and mem[0] < offset + 4:
                            if stack[offset] in {"entry:" + r for r in SAVED}:
                                return refused("saved incoming register overwritten at " + at)
                            stack[offset] = "unknown"
                    if mem[1] == 4:
                        stack[mem[0]] = transported
                elif transported.startswith("entry:") and transported.split(":")[1] in SAVED:
                    return refused("saved register escapes to memory at " + at)
            else:
                return refused("unsupported MOV at " + at)
        elif op in {"ADD", "SUB"} and len(args) == 2 and args[0] == "ESP":
            if not re.fullmatch(NUMBER, args[1]) or int(args[1], 0) % 4:
                return refused("unaligned/dynamic stack adjustment at " + at)
            sp += int(args[1], 0) * (1 if op == "ADD" else -1)
        else:
            safe = {"CMP", "TEST", "XOR", "SUB", "ADD", "AND", "OR", "INC", "DEC", "NEG", "NOT", "LEA", "MOVSX", "MOVZX", "NOP"}
            if op not in safe and not op.startswith("J") and not (op == "IMUL" and len(args) in {2, 3}):
                return refused("unsupported register effects at " + at)
            self_zero = op in {"XOR", "SUB"} and len(args) == 2 and args[0] == args[1] and args[0] in REGS
            for arg in args:
                if "ESP" in arg or "EBP" in arg:
                    return refused("unmodeled frame use at " + at)
                if "[" in arg and memory(arg, 4) is None:
                    return refused("unknown memory addressing at " + at)
                if not self_zero:
                    value(arg)
            if op not in {"CMP", "TEST", "NOP"} and not op.startswith("J") and args:
                dest = PARTIAL.get(args[0], args[0])
                if dest in REGS:
                    regs[dest] = "unknown"
                elif "[" in args[0]:
                    return refused("unmodeled read-modify-write memory at " + at)
        if not -0x10000 <= sp <= 0:
            return refused("unbounded or incoming stack cursor at " + at)
        successors = [row["fallthrough"]]
        if op.startswith("J"):
            successors += row["targets"].split("|")
        incoming = tuple(regs[r] for r in REGS), sp, bp, tuple(sorted(stack.items())), recursed
        for target in filter(None, successors):
            target_key = target, recursed
            combined = merge(states[target_key], incoming) if target_key in states else incoming
            if combined is None:
                return refused("inconsistent frame geometry at " + target)
            if states.get(target_key) != combined:
                states[target_key] = combined
                pending.append(target_key)
    if not returns or not base_return:
        return refused("no independently reachable non-recursive return")
    return dict(function=function, status="proved_frame_contract", preserved="|".join(SAVED),
                cleanup=cleanup["cleanup"], returns="|".join(sorted(returns)),
                recursive_calls="|".join(sorted(recursive)),
                entry_reads="|".join(at + ":" + reg for at, reg in sorted(read_entries)),
                stack_restores="|".join(at + ":" + reg for at, reg in sorted(restores)),
                reason="closed balanced EBP frame; exact saved words restored at every finite normal RET; self recursion has a non-recursive base path; no semantic return or pointee inference")


def infer(machine):
    """Bottom-up closed contracts. Mutual recursion cannot bootstrap itself."""
    proved, pending = {}, set(machine)
    while pending:
        ready = {address: result for address in sorted(pending)
                 if (result := prove(address, machine[address], proved))["status"] == "proved_frame_contract"}
        if not ready:
            break
        proved.update(ready)
        pending.difference_update(ready)
    return {address: proved.get(address) or prove(address, machine[address], proved) for address in sorted(machine)}
