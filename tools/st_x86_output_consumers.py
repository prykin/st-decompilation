"""Guarded reload witnesses for an independently proved fixed output cell.

These are exact path-local definitions, not whole caller-lifetime or pointee
proofs. Unknown calls/writes stop memory-value provenance. Other aliases and
paths entering a reload from outside the selected success edge remain a
separate obligation; no local or public parameter may be retyped from this
report alone.
"""
from collections import deque
import re

import st_x86_call_arguments as arguments
from st_x86_forwarding import REGS, PARTIAL, operands
from st_x86_memory_effects import MEMORY, _successors
from st_x86_result_uses import GPRS, access_width, direct_call, register_slice
from st_x86_stack_locations import displacement


def analyze(function, rows, callsite, target, extent):
    common = dict(function=function, callsite=callsite, target=target,
                  incoming_storage="stack:" + str(extent.get("stack_offset", "")))
    result = dict(common, status="review", stack_offset="", guard="", success="", reloads=0,
                  pointer_reads=0, scalar_reads=0, frontier_count=0, reason="",
                  reads=[], accesses=[], flows=[], frontiers=[])

    def refuse(reason):
        return dict(result, reason=reason)

    if (extent.get("function") != target or extent.get("status") != "proved_word_output_extent" or
            extent.get("width") != 4 or extent.get("offset") != 0 or
            "0x00000000" not in extent.get("nonnull_write_returns", "").split("|")):
        return refuse("no independently proved non-null word output on exact zero EAX")
    transport = arguments.argument(rows, callsite, target, extent["stack_offset"], disjoint_frame_writes=True)
    if transport["kind"] != "stack_address":
        return refuse("output is not one independently identified non-null EBP address: " + transport["reason"])
    offset = int(transport["offset"])
    # A positive 32-bit displacement is still a negative x86 displacement.
    if 1 << 31 <= offset < 1 << 32:
        offset -= 1 << 32
    code = {r["address"]: r for r in rows}
    call = code.get(callsite, {})
    test = code.get(call.get("fallthrough", ""), {})
    branch = code.get(test.get("fallthrough", ""), {})
    if (not direct_call(call, target) or test.get("instruction") not in
            {"TEST EAX,EAX", "CMP EAX,0x0", "CMP EAX,0"} or
            test.get("flow") != "FALL_THROUGH" or test.get("targets") or
            branch.get("mnemonic") not in {"JZ", "JE", "JNZ", "JNE"}):
        return refuse("no exact adjacent full-EAX zero test and equality branch after the output call")
    try:
        _successors(branch)
    except (ValueError, KeyError):
        return refuse("malformed or incomplete return-status branch")
    args = operands(branch)
    if (len(args) != 1 or not re.fullmatch(r"0x[0-9a-fA-F]+", args[0]) or
            int(args[0], 16) != int(branch["targets"], 16)):
        return refuse("return-status branch operand disagrees with its recorded edge")
    success = branch["targets"] if branch["mnemonic"] in {"JZ", "JE"} else branch["fallthrough"]
    result.update(stack_offset=offset, guard=branch["address"], success=success)
    pending, seen, reads, frontiers, endings = deque([success]), set(), {}, set(), set()
    while pending:
        at = pending.popleft()
        if at in seen:
            continue
        if len(seen) >= 10000:
            frontiers.add((at, "budget", "guarded output reachability budget exhausted"))
            break
        seen.add(at)
        row = code.get(at)
        if row is None:
            frontiers.add((at, "missing_instruction", "guarded output reaches an uninspected edge"))
            continue
        op, args = row["mnemonic"], operands(row)
        if op == "CALL":
            frontiers.add((at, "call_before_reload", "call may change the escaped output cell; no memory-preservation contract"))
            continue
        if op == "RET":
            endings.add(at)
            continue
        try:
            following = _successors(row)
        except (ValueError, KeyError) as exc:
            frontiers.add((at, "open_control_flow", str(exc)))
            continue
        if op.startswith("J"):
            if (len(args) != 1 or not re.fullmatch(r"0x[0-9a-fA-F]+", args[0]) or
                    int(args[0], 16) != int(row["targets"], 16)):
                frontiers.add((at, "open_control_flow", "branch operand/recorded target disagree"))
                continue
            pending.extend(following)
            continue
        if op not in {"MOV", "MOVSX", "MOVZX", "LEA", "CMP", "TEST", "PUSH", "POP", "NOP",
                      "ADD", "SUB", "AND", "OR", "XOR", "INC", "DEC", "NEG", "NOT", "IMUL"}:
            frontiers.add((at, "unknown_effect", row["instruction"]))
            continue
        if args and PARTIAL.get(args[0], args[0]) == "EBP" and op not in {"CMP", "TEST", "PUSH"}:
            if row["instruction"] == "POP EBP" and code.get(row["fallthrough"], {}).get("mnemonic") == "RET":
                endings.add(at)
            else:
                frontiers.add((at, "frame_change", "the outgoing cell's original EBP coordinate no longer applies"))
            continue
        stopped = False
        for index, arg in enumerate(args):
            if "[" not in arg:
                continue
            mem = MEMORY.fullmatch(arg)
            is_read = index > 0 or op in {"CMP", "TEST", "PUSH"}
            if op == "LEA":
                if mem and mem[2] == "EBP" and offset <= displacement(mem[3]) < offset + 4:
                    frontiers.add((at, "cell_address_escape", "a new address-based output lifetime requires a separate consumer proof"))
                    stopped = True
                continue
            width = access_width(args, index, mem[1]) if mem else None
            exact_frame = mem is not None and mem[2] == "EBP" and width is not None
            start = displacement(mem[3]) if exact_frame else None
            overlaps = exact_frame and start < offset + 4 and offset < start + width
            if overlaps:
                if not is_read:
                    if op == "MOV" and start == offset and width == 4:
                        endings.add(at)  # A different whole-word definition.
                    else:
                        frontiers.add((at, "partial_or_combined_cell_write", row["instruction"]))
                elif op == "MOV" and index == 1 and args[0] in GPRS and start == offset and width == 4:
                    sliced = register_slice(function, rows, at, target, row["fallthrough"], args[0])
                    reads[at] = dict(common, output_guard=branch["address"], stack_offset=offset,
                        load=at, register=args[0], status=sliced["status"], dereferences=sliced["dereferences"],
                        scalar_uses=sliced["scalar_uses"], equality_tests=sliced["equality_tests"],
                        null_tests=sliced["null_tests"], frontiers=sliced["frontiers"], cycles=sliced["cycles"],
                        reason="exact full-word reload reached from the proved non-null/zero-return edge before any unproved write or call; "
                               "other aliases, foreign incoming paths and later reloads remain unproved",
                        slice=sliced)
                else:
                    frontiers.add((at, "partial_or_noncopy_cell_read", row["instruction"]))
                stopped = True
            elif not is_read and not exact_frame:
                frontiers.add((at, "may_alias_cell_write", "non-EBP or unknown-width write may replace the output word"))
                stopped = True
        if not stopped:
            pending.extend(following)
    result["reads"] = [{k: v for k, v in r.items() if k != "slice"} for _, r in sorted(reads.items())]
    for r in reads.values():
        for key in ("accesses", "flows"):
            result[key].extend(dict(item, output_callsite=callsite, load=r["load"], stack_offset=offset)
                               for item in r["slice"][key])
        frontiers.update((i["anchor"], i["kind"], "reload " + r["load"] + ": " + i["reason"])
                         for i in r["slice"]["issues"])
    result["frontiers"] = [dict(common, anchor=a, kind=k, reason=r) for a, k, r in sorted(frontiers)]
    result.update(status="guarded_reload_witnesses" if reads else "review", reloads=len(reads),
                  pointer_reads=sum(r["dereferences"] > 0 for r in reads.values()),
                  scalar_reads=sum(r["scalar_uses"] > 0 for r in reads.values()), frontier_count=len(frontiers),
                  reason="path-local output definitions only; complete caller lifetime, alias and outside-guard entry coverage remain separate; "
                         "no source type or parameter mutation accepted")
    return result
