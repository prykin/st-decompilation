"""Complete finite successors for exact bounded byte-remapped x86 switches.

Recorded jump references are a comparison, never a completeness proof. The
unsigned guard, byte selector and every selected table word supply that proof.
This module creates no switch override or Program mutation.
"""
import re
from st_x86_forwarding import operands, PARTIAL, REGS


def derive(function, rows, read_bytes):
    code = {r["address"]: r for r in rows}
    if len(code) != len(rows) or function not in code:
        return []
    predecessors = {}
    for row in rows:
        destinations = [row["fallthrough"]]
        if "CALL" not in row["flow"]:
            destinations += row["targets"].split("|")
        for at in filter(None, destinations):
            predecessors.setdefault(at, []).append(row)
    def previous(row):
        prior = predecessors.get(row["address"], [])
        return prior[0] if len(prior) == 1 and prior[0]["fallthrough"] == row["address"] else None
    result = []
    low = {"EAX": "AL", "EBX": "BL", "ECX": "CL", "EDX": "DL"}
    for jump in sorted(rows, key=lambda r: r["address"]):
        args = operands(jump)
        if jump["mnemonic"] != "JMP" or "COMPUTED" not in jump["flow"] or jump["fallthrough"] or len(args) != 1:
            continue
        dispatch = re.fullmatch(r"dword ptr \[(EAX|EBX|ECX|EDX)\*0x4 \+ (0x[0-9a-fA-F]+)\]", args[0])
        selector = previous(jump)
        if not dispatch or not selector or selector["mnemonic"] != "MOV":
            continue
        select_args = operands(selector)
        if len(select_args) != 2 or select_args[0] != low[dispatch[1]]:
            continue
        table = re.fullmatch(r"byte ptr \[(EAX|EBX|ECX|EDX|ESI|EDI) \+ (0x[0-9a-fA-F]+)\]", select_args[1])
        zero = previous(selector)
        if not table or table[1] == dispatch[1] or not zero or zero["instruction"] != f"XOR {dispatch[1]},{dispatch[1]}":
            continue
        guard = previous(zero)
        if not guard or guard["mnemonic"] != "JA" or "COMPUTED" in guard["flow"]:
            continue
        guard_args = operands(guard)
        if (len(guard_args) != 1 or not re.fullmatch(r"0x[0-9a-fA-F]+", guard_args[0]) or
                guard["targets"] != f"{int(guard_args[0], 16):08X}" or guard["targets"] not in code):
            continue
        compare = previous(guard)
        chain = [guard["address"], zero["address"], selector["address"], jump["address"]]
        # MOV preserves flags; it may not redefine the guarded index. Limit
        # this exact slice, rather than accepting arbitrary flag provenance.
        for _ in range(4):
            if not compare or compare["mnemonic"] != "MOV":
                break
            move = operands(compare)
            if len(move) != 2 or PARTIAL.get(move[0], move[0]) in {table[1], "ESP", "EBP"}:
                compare = None
                break
            chain.append(compare["address"])
            compare = previous(compare)
        if not compare or compare["mnemonic"] != "CMP":
            continue
        compare_args = operands(compare)
        if len(compare_args) != 2 or compare_args[0] != table[1]:
            continue
        try:
            bound = int(compare_args[1], 0)
        except ValueError:
            continue
        if not 0 <= bound < 4096:
            continue
        selector_at, target_at = int(table[2], 16), int(dispatch[2], 16)
        selector_bytes = read_bytes(selector_at, bound + 1)
        if selector_bytes is None or len(selector_bytes) != bound + 1:
            continue
        target_bytes = read_bytes(target_at, (max(selector_bytes) + 1) * 4)
        if target_bytes is None or len(target_bytes) != (max(selector_bytes) + 1) * 4:
            continue
        destinations = {f"{int.from_bytes(target_bytes[index*4:index*4+4], 'little'):08X}" for index in selector_bytes}
        if not destinations <= code.keys() or destinations != set(jump["targets"].split("|")):
            continue
        chain.append(compare["address"])
        result.append(dict(function=function, jump=jump["address"], targets="|".join(sorted(destinations)),
            guard=guard["address"], compare=compare["address"], bound=bound,
            selector_address=f"{selector_at:08X}", selector_hex=selector_bytes.hex(),
            table_address=f"{target_at:08X}", table_hex=target_bytes.hex(),
            machine_anchors="|".join(sorted(chain)), status="trial_only",
            reason="unique-predecessor unsigned bound; zero-extended byte selector; every selected immutable table word matches an in-function recorded target"))
    return result
