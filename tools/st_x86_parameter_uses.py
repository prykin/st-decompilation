"""Exact first incoming-stack-word loads and their bounded GPR consumers.

No Listing signature or caller spelling supplies a domain. The initial load
must dominate the entire ordinary frame body and precede every call, branch,
memory write and ambiguous frame operation. Subsequent aliases are exact GPR
copies only; all escape/call frontiers remain in the shared slice report.
"""
import re

from st_x86_forwarding import REGS, operands
from st_x86_result_uses import GPRS, register_slice

NUMBER = r"-?(?:0x[0-9a-fA-F]+|[0-9]+)"
SLOT = re.compile(r"(?:(byte|word|dword) ptr )?\[EBP(?: \+ (" + NUMBER + r"))?\]")


def analyze(function, rows, stack_offset, budget=64, *, call_boundary=None):
    """A machine parameter's first exact full-word value, not all entry uses.

    stack_offset is relative to entry ESP, excluding the return address (the
    first word is 4). Reloads do not extend this value's identity. A field read
    proves a pointer role at that use, not a semantic pointee or ABI acceptance.
    """
    result = dict(function=function, storage=f"stack:{stack_offset}", status="review",
                  load="", register="", dereferences=0, scalar_uses=0, frontiers=0,
                  cycles=0, reason="", accesses=[], flows=[], issues=[])

    def refuse(reason):
        return dict(result, reason=reason)

    if stack_offset < 4 or stack_offset % 4:
        return refuse("not one incoming x86 stack word")
    code = {r["address"]: r for r in rows}
    if len(code) != len(rows) or function not in code:
        return refuse("missing entry or duplicate machine instructions")
    entry = code[function]
    frame = code.get(entry["fallthrough"], {})
    if entry["instruction"] != "PUSH EBP" or frame.get("instruction") != "MOV EBP,ESP":
        return refuse("no exact ordinary incoming EBP frame")
    predecessors = {}
    for row in rows:
        successors = [row["fallthrough"]]
        if "CALL" not in row["flow"]:
            successors += row["targets"].split("|")
        for successor in filter(None, successors):
            predecessors.setdefault(successor, set()).add(row["address"])
    at, previous = function, None
    for _ in range(budget):
        row = code.get(at)
        if row is None or predecessors.get(at, set()) != ({previous} if previous else set()):
            return refuse("incoming load crosses a missing instruction, CFG join or reentered prologue")
        if row["flow"] != "FALL_THROUGH" or row["targets"] or not row["fallthrough"]:
            return refuse("incoming load follows a branch, call or unsupported continuation")
        op, args = row["mnemonic"], operands(row)
        if at not in {function, entry["fallthrough"]}:
            # Only full-register definitions and stack allocation/saves before
            # the first load. A write through an arbitrary base may alias the
            # incoming word; do not recover its entry value after that write.
            if op == "PUSH" and len(args) == 1 and args[0] in GPRS:
                pass
            elif op == "SUB" and len(args) == 2 and args[0] == "ESP" and re.fullmatch(NUMBER, args[1]) and 0 < int(args[1], 0) <= 4096:
                pass
            elif op == "MOV" and len(args) == 2 and args[0] in GPRS:
                match = SLOT.fullmatch(args[1])
                if match and int(match[2] or "0", 0) == stack_offset + 4:
                    if match[1] != "dword":
                        return refuse("incoming load is not explicitly the complete machine word")
                    sliced = register_slice(function, rows, at, function, row["fallthrough"], args[0], call_boundary=call_boundary)
                    result.update(load=at, register=args[0], dereferences=sliced["dereferences"],
                                  scalar_uses=sliced["scalar_uses"], frontiers=sliced["frontiers"],
                                  cycles=sliced["cycles"])
                    for key in ("accesses", "flows", "issues"):
                        result[key] = [dict(r, incoming_storage=result["storage"], load=at) for r in sliced[key]]
                    if call_boundary is not None:
                        result["call_crossings"] = sliced["call_crossings"]
                    result["status"] = ("pointer_and_scalar_review" if sliced["scalar_uses"] and sliced["dereferences"] else
                                        "pointer_use_with_frontiers" if sliced["dereferences"] and (sliced["issues"] or sliced["cycles"]) else
                                        "pointer_use_in_closed_slice" if sliced["dereferences"] else "review")
                    result["reason"] = ("exact entry-dominating pre-write full-word load; " + sliced["reason"] +
                                        "; only this value lifetime is inspected, later slot reloads and caller ABI remain separate")
                    return result
                if args[1] not in REGS and not (match and match[1] == "dword") and not re.fullmatch(NUMBER, args[1]):
                    return refuse("unsupported pre-load value or potentially exceptional memory access")
            elif op == "NOP" and not args:
                pass
            else:
                return refuse("incoming load follows an unproved write, frame change or partial/implicit effect")
        previous, at = at, row["fallthrough"]
    return refuse("incoming-load prefix exceeds the proof budget")
