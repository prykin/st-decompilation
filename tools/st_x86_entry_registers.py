"""No-use-before-definition witnesses for exact incoming x86 registers.

This consumes only independently checked frame contracts. Saved nonvolatile
register words are not arguments only when their sole use is their matching
POP; private-slot loads/stores or argument consumption refuse the frame rule.
No prototype or source type follows from this absence-of-use fact.
"""
from collections import deque
import re

from st_x86_forwarding import REGS, PARTIAL, operands
from st_x86_frame_contracts import SAVED

NUMBER = r"-?(?:0x[0-9a-fA-F]+|[0-9]+)"


def no_use(function, rows, register, frames, known):
    frame = frames.get(function, {})
    if register not in {"EAX", "EBX", "ESI", "EDI"} or frame.get("status") != "proved_frame_contract":
        return None
    by_at = {r["address"]: r for r in rows}
    if len(by_at) != len(rows) or function not in by_at:
        return None
    pending, seen, terminals, saves, calls = deque([(function, True)]), set(), set(), set(), set()
    restores = set(frame.get("stack_restores", "").split("|"))
    while pending:
        at, live = pending.popleft()
        if (at, live) in seen:
            continue
        if len(seen) > 10000 or at not in by_at:
            return None
        seen.add((at, live))
        row = by_at[at]
        op, args = row["mnemonic"], operands(row)
        mentions = lambda arg: register in {PARTIAL.get(r, r) for r in re.findall(r"\b[A-Z][A-Z0-9]*\b", arg)}
        if op == "RET":
            if register == "EAX" and live:
                return None  # Untouched EAX at RET is input forwarding.
            terminals.add(at + (":preserved_state_return" if live else ":defined_value_return"))
            continue
        if op == "CALL":
            target = row["targets"]
            if ((live and (target, register) not in known) or row["flow"] != "UNCONDITIONAL_CALL" or
                    args != ["0x" + target.lower()]):
                return None
            if live:
                calls.add(at + ":" + target)
            if register == "EAX":
                # A complete callee no-use proof for EAX cannot end in an
                # untouched RET: all its finite returns have a new definition.
                terminals.add(at + ":callee_defines_return_word")
                live = False
        elif op == "PUSH" and args == [register] and register in SAVED:
            if live:
                saves.add(at)  # The frame proof forbids reading this as an argument.
        elif op == "POP" and args == [register] and register in SAVED:
            # Its exact saved-word restoration is part of the frame proof.
            # This is not a new semantic value, so continue checking later uses.
            live = at + ":" + register in restores
        elif op in {"XOR", "SUB"} and args == [register, register]:
            terminals.add(at + ":independent_zero")
            live = False
        else:
            writes = (op in {"MOV", "MOVSX", "MOVZX", "LEA"} and len(args) == 2 and args[0] == register)
            reads = args[1:] if writes else args
            if live and any(mentions(arg) for arg in reads):
                return None
            if writes:
                terminals.add(at + ":full_definition")
                live = False
        successors = [row["fallthrough"]]
        if op.startswith("J"):
            successors += row["targets"].split("|")
        pending.extend((successor, live) for successor in filter(None, successors))
    if not terminals:
        return None
    return dict(function=function, register=register, status="proved_no_incoming_register_use",
                checked="|".join(sorted({at for at, _ in seen})), terminals="|".join(sorted(terminals)),
                saved_pushes="|".join(sorted(saves)), calls="|".join(sorted(calls)),
                reason="all checked paths define the full register before a semantic read, or only save/restore nonvolatile state; exact frame and independent callee contracts required; no source ABI inferred")


def infer(machine, frames):
    known = {}
    pending = {(function, register) for function in machine for register in ("EAX", "EBX", "ESI", "EDI")}
    while pending:
        ready = {key: proof for key in sorted(pending)
                 if (proof := no_use(key[0], machine[key[0]], key[1], frames, known))}
        if not ready:
            break
        known.update(ready)
        pending.difference_update(ready)
    return [known[key] for key in sorted(known)]
