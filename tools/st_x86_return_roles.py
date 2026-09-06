"""Closed x86 return roles, independent of declarations and semantic types.

This is an audit proof, not a prototype proposal. A recursive result is a
separate induction term: it cannot bootstrap a pointer root from itself.
"""
from collections import deque
from dataclasses import dataclass
import re

from st_x86_forwarding import REGS, PARTIAL, operands, return_cleanup


@dataclass(frozen=True)
class State:
    domains: tuple = tuple(frozenset({"unknown"}) for _ in REGS)
    witnesses: tuple = tuple(frozenset() for _ in REGS)
    aliases: frozenset = frozenset()


def assign(state, destination, domains, witnesses=(), source=None):
    index = REGS.index(destination)
    ds, ws = list(state.domains), list(state.witnesses)
    ds[index], ws[index] = frozenset(domains), frozenset(witnesses)
    peers = {source} if source else set()
    for pair in state.aliases:
        if source in pair:
            peers.update(pair)
    aliases = {p for p in state.aliases if destination not in p}
    aliases.update(tuple(sorted((destination, p))) for p in peers if p != destination)
    return State(tuple(ds), tuple(ws), frozenset(aliases))


def join(a, b):
    return State(tuple(x | y for x, y in zip(a.domains, b.domains)),
                 tuple(x | y for x, y in zip(a.witnesses, b.witnesses)), a.aliases & b.aliases)


def dereference(state, base, at):
    # Equivalence is killed at each definition, including a repeated load on
    # a loop backedge. Equal instruction addresses do not make two loads equal.
    peers = {base}
    for pair in state.aliases:
        if base in pair:
            peers.update(pair)
    ds, ws = list(state.domains), list(state.witnesses)
    for register in peers:
        i = REGS.index(register)
        ds[i] = (ds[i] - {"unknown"}) | ({"pointer"} if "unknown" in ds[i] else set())
        ws[i] = ws[i] | {"use@" + at}
    return State(tuple(ds), tuple(ws), state.aliases)


def recursive_arguments(by_at, call, cleanup):
    """Exact contiguous dword pushes; a join/call/store ends the witness."""
    predecessors = {}
    for r in by_at.values():
        # Calls do not create intraprocedural edges to their callee.
        for target in [r["fallthrough"], *([] if r["mnemonic"] == "CALL" else r["targets"].split("|"))]:
            if target:
                predecessors.setdefault(target, []).append(r)
    at, pushes, anchors = call, 0, []
    for _ in range(32):
        incoming = predecessors.get(at, [])
        if len(incoming) != 1:
            return None
        r = incoming[0]
        if r["flow"] != "FALL_THROUGH" or r["targets"]:
            return None
        op, args = r["mnemonic"], operands(r)
        if op == "PUSH" and len(args) == 1 and (args[0] in REGS and args[0] not in {"ESP", "EBP"} or
                                               re.fullmatch(r"-?0x[0-9a-fA-F]+|[0-9]+", args[0])):
            pushes += 4
            anchors.append(r["address"])
            if pushes == cleanup:
                return "|".join(sorted(anchors))
        elif not (op == "MOV" and len(args) == 2 and args[0] in REGS and args[0] not in {"ESP", "EBP"}):
            return None
        at = r["address"]
    return None


def analyze(function, rows):
    result = dict(function=function, status="review", return_sites="", domains="", pointer_anchors="",
                  recursive_calls="", cleanup="", reason="", returns=[])

    def refuse(reason):
        result["reason"] = reason
        return result

    contract = return_cleanup(function, rows)
    if not contract:
        return refuse("no closed CFG with unanimous reachable RET cleanup")
    result.update(return_sites=contract["return_sites"], cleanup=contract["cleanup"])
    by_at = {r["address"]: r for r in rows}
    pending, states, returns, recursive = deque([function]), {function: State()}, {}, {}
    steps = 0
    while pending:
        steps += 1
        if steps > 100000:
            return refuse("return-role fixed point did not converge within the bounded budget")
        at = pending.popleft()
        r, state = by_at[at], states[at]
        op, args = r["mnemonic"], operands(r)
        if op == "RET":
            returns[at] = state
            continue
        if op == "CALL":
            if ("COMPUTED" in r["flow"] or r["targets"] != function or len(args) != 1 or
                    not re.fullmatch(r"0x[0-9a-fA-F]+", args[0]) or int(args[0], 16) != int(function, 16)):
                return refuse("non-self or computed call requires an independent return/memory contract:" + at)
            pushes = recursive_arguments(by_at, at, contract["cleanup"])
            if contract["cleanup"] <= 0 or not pushes:
                return refuse("recursive call lacks exact callee-cleaned argument pushes:" + at)
            recursive[at] = pushes
            # Do not assume preservation from the current convention label.
            # Nonvolatile-register preservation needs a separate machine proof.
            for register in REGS:
                state = assign(state, register, {"recursive"} if register == "EAX" else {"unknown"}, ["call@" + at])
        elif op.startswith("J"):
            pass  # Complete edges were independently checked above.
        else:
            allowed = {"MOV", "MOVSX", "MOVZX", "LEA", "CMP", "TEST", "PUSH", "POP", "XOR", "SUB", "ADD",
                       "OR", "AND", "INC", "DEC", "NEG", "NOT"}
            if op not in allowed and not (op == "IMUL" and len(args) in {2, 3}):
                return refuse("unsupported implicit/partial/floating instruction:" + at + ":" + op)
            # LEA computes an address; it does not prove a dereference. Exact
            # single-base memory operands do prove a pointer role of that word.
            if op != "LEA":
                for operand in args:
                    if "[" not in operand:
                        continue
                    m = re.fullmatch(r"(?:(?:byte|word|dword) ptr )?\[(EAX|ECX|EDX|EBX|ESP|EBP|ESI|EDI)(?: \+ -?0x[0-9a-fA-F]+)?\]", operand)
                    if m:
                        if m[1] not in {"ESP", "EBP"}:
                            state = dereference(state, m[1], at)
                    elif not re.fullmatch(r"(?:(?:byte|word|dword) ptr )?\[0x[0-9a-fA-F]+\]", operand):
                        return refuse("unresolved indexed/segment memory role:" + at)
            if args:
                dest = PARTIAL.get(args[0], args[0])
                if dest in REGS and op not in {"CMP", "TEST", "PUSH"}:
                    domains, witnesses, source = {"unknown"}, {"def@" + at}, None
                    if args[0] in REGS and op == "MOV" and len(args) == 2:
                        if args[1] in REGS:
                            source = args[1]
                            index = REGS.index(source)
                            domains, witnesses = state.domains[index], state.witnesses[index]
                        elif re.fullmatch(r"-?0x[0-9a-fA-F]+|[0-9]+", args[1]):
                            domains = {"zero" if int(args[1], 0) & 0xffffffff == 0 else "nonzero_scalar"}
                    elif args[0] in REGS and op in {"XOR", "SUB"} and len(args) == 2 and args[1] == args[0]:
                        domains = {"zero"}
                    state = assign(state, dest, domains, witnesses, source)
        successors = [r["fallthrough"]] if op == "CALL" else [r["fallthrough"], *r["targets"].split("|")]
        for successor in filter(None, successors):
            incoming = join(states[successor], state) if successor in states else state
            if states.get(successor) != incoming:
                states[successor] = incoming
                pending.append(successor)
    domains = set().union(*(s.domains[0] for s in returns.values()))
    result["domains"] = "|".join(sorted(domains))
    result["recursive_calls"] = "|".join(sorted(recursive))
    result["returns"] = [dict(function=function, return_site=at, domains="|".join(sorted(s.domains[0])),
                              witnesses="|".join(sorted(s.witnesses[0]))) for at, s in sorted(returns.items())]
    result["pointer_anchors"] = "|".join(sorted({a.removeprefix("use@") for s in returns.values()
                                                if "pointer" in s.domains[0] for a in s.witnesses[0]
                                                if a.startswith("use@")}))
    if "pointer" not in domains or domains - {"pointer", "zero", "recursive"}:
        return refuse("return has no independent pointer root or retains an unknown/scalar word")
    result.update(status="proved_pointer_role", reason="every reachable full-EAX return is an independently dereferenced word, zero, or unchanged self-call result; induction over finite returns only; pointee, signedness, callers and ABI mutation not inferred")
    return result
