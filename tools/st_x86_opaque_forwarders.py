"""Exact nullable word-forwarding wrappers, without a semantic pointee claim.

This proves only unchanged input transport to one closed callee boundary. It
does not turn an integer into a pointer, trust an existing nominal prototype,
propagate a callee return, or authorize any public ABI mutation.
"""
import re

from st_x86_forwarding import operands, return_cleanup


def nullable_word_forwarder(function, machine):
    rows = sorted(machine.get(function, ()), key=lambda r: r["address"])
    if len(rows) != 10 or rows[0]["address"] != function:
        return None
    if [r["instruction"] for r in rows[:2]] != ["PUSH EBP", "MOV EBP,ESP"]:
        return None
    load = operands(rows[2])
    slot = re.fullmatch(r"dword ptr \[EBP \+ (0x[0-9a-fA-F]+)\]", load[1]) if len(load) == 2 else None
    if (rows[2]["mnemonic"] != "MOV" or not slot or load[0] not in {"EAX", "ECX", "EDX"} or
            int(slot[1], 16) < 8 or int(slot[1], 16) % 4):
        return None
    register = load[0]
    if (rows[3]["instruction"] != f"TEST {register},{register}" or
            rows[4]["mnemonic"] not in {"JZ", "JE"} or
            rows[4]["targets"] != rows[8]["address"] or
            operands(rows[4]) != ["0x" + rows[8]["address"].lower()] or
            rows[5]["instruction"] != "PUSH " + register or
            rows[6]["mnemonic"] != "CALL" or rows[6]["flow"] != "UNCONDITIONAL_CALL" or
            not re.fullmatch(r"[0-9A-F]{8}", rows[6]["targets"]) or
            operands(rows[6]) != ["0x" + rows[6]["targets"].lower()] or
            rows[7]["instruction"] != "ADD ESP,0x4" or rows[8]["instruction"] != "POP EBP"):
        return None
    # Every physical edge must match the template. Extra branch/data targets,
    # holes, tail calls and hidden instructions cannot disappear in sorting.
    for i, row in enumerate(rows[:-1]):
        if row["fallthrough"] != rows[i + 1]["address"]:
            return None
        if i not in {4, 6} and (row["flow"] != "FALL_THROUGH" or row["targets"]):
            return None
    own = return_cleanup(function, rows)
    if not own or own["cleanup"] != 4 or int(slot[1], 16) != 8:
        return None
    direct = target = rows[6]["targets"]
    chain, seen = [], {function}
    while target not in seen:
        seen.add(target)
        body = machine.get(target, ())
        if len(body) != 1:
            break
        jump = body[0]
        if (jump["address"] != target or jump["mnemonic"] != "JMP" or
                jump["flow"] != "UNCONDITIONAL_JUMP" or jump["fallthrough"] or
                not re.fullmatch(r"[0-9A-F]{8}", jump["targets"]) or
                operands(jump) != ["0x" + jump["targets"].lower()]):
            return None
        chain.append(target)
        target = jump["targets"]
    else:
        return None
    callee = return_cleanup(target, machine.get(target, ()))
    if not callee or callee["cleanup"] != 0:
        return None
    return dict(function=function, stack_offset=4, width=4, load=rows[2]["address"],
        null_test=rows[3]["address"], null_branch=rows[4]["address"],
        call=rows[6]["address"], direct_target=direct, thunk_chain=chain, target=target,
        callee_return_sites=callee["return_sites"], wrapper_return_sites=own["return_sites"],
        incoming_uses=[rows[i]["address"] for i in (2, 3, 5)],
        status="proved_nullable_word_forwarding_only",
        reason="one full incoming word, null guard, unchanged push, exact thunk chain and closed matching cleanup; no pointee or return type inference")
