"""Bounded x86 incoming-storage and indirect-memory effects, without type votes.

The fixed point carries only exact whole-register origins. A load is identified
by its instruction, never by a guessed heap type. Reloaded memory is deliberately
not the same value: a matching address is recorded separately as a field-role
witness, and cannot prove absence of aliasing or an output lifetime by itself.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import re

from st_x86_forwarding import REGS, PARTIAL, operands


@dataclass(frozen=True)
class Value:
    kind: str
    identity: str
    offset: int = 0

    def text(self):
        return self.kind + ":" + self.identity + (f"{self.offset:+d}" if self.offset else "")


@dataclass(frozen=True)
class State:
    registers: tuple
    overwritten: frozenset = frozenset()
    frame: bool = False


WIDTHS = {"byte": 1, "word": 2, "dword": 4, "qword": 8}
MEMORY = re.compile(r"(?:(byte|word|dword|qword) ptr )?\[(EAX|ECX|EDX|EBX|ESP|EBP|ESI|EDI)(?: \+ (-?0x[0-9a-fA-F]+|-?\d+))?\]")
INERT = {"CMP", "TEST", "NOP"}
ORDINARY = {"MOV", "MOVSX", "MOVZX", "LEA", "ADD", "SUB", "XOR", "OR", "AND", "INC", "DEC", "NEG", "NOT", "SHL", "SHR", "SAR"}


def memory(text, state):
    match = MEMORY.fullmatch(text)
    if match is None:
        return None
    base, delta = match[2], int(match[3], 0) if match[3] else 0
    width = WIDTHS.get(match[1], 0)
    if base == "EBP" and state.frame:
        return Value("frame", "EBP", delta), width
    origin = state.registers[REGS.index(base)]
    if origin is None:
        return None, width
    return Value(origin.kind, origin.identity, origin.offset + delta), width


def join(a, b):
    return State(tuple(x if x == y else None for x, y in zip(a.registers, b.registers)),
                 a.overwritten | b.overwritten, a.frame and b.frame)


def _successors(row):
    op = row["mnemonic"]
    targets = list(filter(None, row["targets"].split("|")))
    fallthrough = row["fallthrough"]
    if op == "RET":
        if targets or fallthrough or not re.fullmatch(r"RET(?: (?:0x[0-9a-fA-F]+|[0-9]+))?", row["instruction"]):
            raise ValueError("incomplete RET contract")
        return ()
    if op.startswith("J"):
        if len(targets) != 1 or (op == "JMP") == bool(fallthrough):
            raise ValueError("incomplete direct branch contract")
        return tuple(filter(None, (fallthrough, *targets)))
    if "COMPUTED" in row["flow"] or "CALL" in row["flow"] or op.startswith("F"):
        raise ValueError("calls, computed flow or x87 require an independent effect summary")
    if targets or not fallthrough:
        raise ValueError("missing or foreign fallthrough")
    return (fallthrough,)


def _step(row, state):
    op, args, at = row["mnemonic"], operands(row), row["address"]
    regs, overwritten, frame = list(state.registers), set(state.overwritten), state.frame
    if op == "RET" or op.startswith("J") or op in INERT:
        return state
    if op not in ORDINARY | {"PUSH", "POP", "IMUL"}:
        raise ValueError("unsupported implicit/register effect: " + op)
    if op == "IMUL" and len(args) not in {2, 3}:
        raise ValueError("implicit IMUL accumulator effect")
    if op in {"PUSH", "POP"}:
        regs[REGS.index("ESP")] = None
    if op == "PUSH":
        return State(tuple(regs), frozenset(overwritten), frame)
    if not args:
        raise ValueError("missing instruction operands")
    dest = args[0]
    written = memory(dest, state)
    if written:
        address, width = written
        if address and address.kind == "frame":
            overwritten.update(range(address.offset, address.offset + max(width, 1)))
        # The addressing register embedded in a store is never a definition.
        return State(tuple(regs), frozenset(overwritten), frame)
    # Reject unsupported memory syntax rather than treating it as a GPR.
    full = PARTIAL.get(dest, dest)
    if full not in REGS:
        raise ValueError("unsupported destination operand: " + dest)
    value = None
    if op == "MOV" and dest in REGS and len(args) == 2:
        source = args[1]
        if source in REGS:
            value = regs[REGS.index(source)]
        else:
            read = memory(source, state)
            if read:
                address, width = read
                if width == 4:
                    if address and address.kind == "frame" and address.offset >= 8 and address.offset % 4 == 0:
                        if not any(n in overwritten for n in range(address.offset, address.offset + 4)):
                            value = Value("parameter", str(address.offset - 4))
                    else:
                        value = Value("load", at)
            else:
                try:
                    value = Value("constant", str(int(source, 0) & 0xffffffff))
                except ValueError:
                    raise ValueError("unsupported MOV source: " + source)
    elif op == "LEA" and dest in REGS and len(args) == 2:
        read = memory(args[1], state)
        value = read[0] if read else None
    elif dest in REGS and op in {"XOR", "SUB"} and len(args) == 2 and args[0] == args[1]:
        value = Value("constant", "0")
    elif dest in REGS and op in {"ADD", "SUB"} and len(args) == 2:
        # Arithmetic is a fresh machine value, never transparent parameter flow.
        value = Value("computed", at)
    elif dest in REGS and op in ORDINARY | {"IMUL"}:
        value = Value("computed", at)
    regs[REGS.index(full)] = value
    if full == "EBP":
        frame = row["instruction"] == "MOV EBP,ESP"
    return State(tuple(regs), frozenset(overwritten), frame)


def analyze(function, rows, budget=100000):
    """Complete call-free CFG effects; failure is explicit and grants no type.

    Results distinguish entry storage from later writes, exact same-value
    pointer use from a same-location reload, and optional writes from definite
    writes. Only the converged states produce witnesses.
    """
    code = {r["address"]: r for r in rows}
    failure = ""
    if len(code) != len(rows) or function not in code:
        return dict(function=function, status="review", reason="duplicate instructions or missing entry", effects=[])
    if code[function]["instruction"] != "PUSH EBP" or code.get(code[function]["fallthrough"], {}).get("instruction") != "MOV EBP,ESP":
        return dict(function=function, status="review", reason="no exact incoming EBP frame", effects=[])
    frame_anchor = code[function]["fallthrough"]
    initial = State(tuple(Value("entry_register", r) if r not in {"ESP", "EBP"} else None for r in REGS))
    states, todo, steps = {function: initial}, deque([function]), 0
    try:
        while todo:
            steps += 1
            if steps > budget:
                raise ValueError("fixed-point budget exhausted")
            at = todo.popleft()
            row = code[at]
            if row["instruction"] == "MOV EBP,ESP" and at != frame_anchor:
                raise ValueError("later frame reset is not the incoming argument frame")
            outgoing = _step(row, states[at])
            for target in _successors(row):
                if target == function or target == frame_anchor and at != function:
                    raise ValueError("incoming frame prologue is reentered")
                if target not in code:
                    raise ValueError("reachable edge leaves inspected function: " + target)
                incoming = join(states[target], outgoing) if target in states else outgoing
                if target not in states or incoming != states[target]:
                    states[target] = incoming
                    todo.append(target)
    except ValueError as exc:
        failure = str(exc)
    if failure:
        return dict(function=function, status="review", reason=failure, effects=[])
    returns = sorted(at for at in states if code[at]["mnemonic"] == "RET")
    if not returns:
        return dict(function=function, status="review", reason="no reachable return", effects=[])
    effects, dereferences, loads = [], {}, {}
    for at, state in sorted(states.items()):
        row, args = code[at], operands(code[at])
        for index, text in enumerate(args):
            access = memory(text, state)
            if not access or not access[1] or not access[0]:
                continue
            address, width = access
            if address.kind != "frame":
                root = Value(address.kind, address.identity)
                dereferences.setdefault(root, []).append(at)
            if row["mnemonic"] == "MOV" and index == 1 and args[0] in REGS and width == 4:
                loads[Value("load", at)] = address
            if row["mnemonic"] != "MOV" or index != 0 or address.kind != "parameter" or address.offset != 0:
                continue
            source = state.registers[REGS.index(args[1])] if args[1] in REGS else None
            if source is None:
                try:
                    source = Value("constant", str(int(args[1], 0) & 0xffffffff))
                except ValueError:
                    pass
            effects.append(dict(function=function, stack_offset=int(address.identity), store=at, width=width,
                                source=source.text() if source else "unknown", source_value=source))
    # Must-write facts intersect at CFG joins. A conditional store must not
    # kill an incoming caller lifetime on an early-return path which skips it.
    writes = {}
    for effect in effects:
        writes.setdefault(effect["store"], set()).update(
            (effect["stack_offset"], i) for i in range(effect["width"]))
    universe = set().union(*writes.values()) if writes else set()
    predecessors = {at: set() for at in states}
    for at in states:
        for target in _successors(code[at]):
            predecessors[target].add(at)
    must = {at: set(universe) for at in states}
    todo = deque(sorted(states))
    while todo:
        at = todo.popleft()
        incoming = set() if at == function else set.intersection(*(must[p] for p in predecessors[at]))
        new = incoming | writes.get(at, set())
        if new != must[at]:
            must[at] = new
            todo.extend(_successors(code[at]))
    guaranteed = set.intersection(*(must[at] for at in returns))
    for effect in effects:
        source = effect.pop("source_value")
        witnesses = dereferences.get(source, [])
        reloads = sorted(value.identity for value, address in loads.items() if value in dereferences and
                         source in loads and address == loads[source] and value != source)
        effect.update(domain="pointer_word" if witnesses and effect["width"] == 4 else
                      "zero_word" if source == Value("constant", "0") and effect["width"] == 4 else "opaque_word",
                      pointer_uses="|".join(sorted(set(witnesses))), reload_role_witnesses="|".join(reloads),
                      write_guarantee="every_return" if all((effect["stack_offset"], i) in guaranteed for i in range(effect["width"])) else
                      "conditional_or_path_dependent", return_sites="|".join(returns),
                      reason="exact converged incoming-slot store; pointer domain only from the same whole-register value used as a memory base; reloads require separate alias/consumer proof")
    return dict(function=function, status="analyzed", reason="complete call-free CFG; no semantic signature inferred",
                effects=effects, reachable_instructions=len(states), return_sites="|".join(returns),
                load_origins=[dict(anchor=v.identity, origin=a.text(), pointer_uses="|".join(sorted(set(dereferences.get(v, [])))))
                              for v, a in sorted(loads.items(), key=lambda item: item[0].identity) if a is not None])
