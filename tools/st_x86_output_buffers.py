"""Exact fixed-word output extents, without inferred output pointee types.

The incoming pointer's complete address-only lifetime and a separate unescaped
callee-frame proof must agree with every recorded store. Optional writes stay
optional. A reloaded heap word does not become a pointer merely because an
earlier load from the same address was dereferenced.
"""
from collections import deque

import st_x86_memory_effects as memory
import st_x86_parameter_domains as domains
from st_x86_forwarding import REGS, operands


def conditional_writes(function, rows, stack_offset, stores):
    """Path-complete word writes under a non-null output argument.

    Called only after the independent fixed-cell/frame proof. Exact EAX bits
    label return paths; this is not a source return-type or signedness proof.
    Unknown unwritten returns may match any status and therefore cancel it.
    """
    code = {r["address"]: r for r in rows}
    entry = memory.State(tuple(memory.Value("entry_register", r) if r not in {"ESP", "EBP"}
                               else None for r in REGS))
    root = memory.Value("parameter", str(stack_offset))
    zero = memory.Value("constant", "0")
    pending, seen, cases = deque([(function, entry, False, None)]), set(), set()
    while pending:
        key = pending.popleft()
        if key in seen:
            continue
        if len(seen) >= 20000:
            return "", "", "conditional output state budget exhausted"
        seen.add(key)
        at, state, written, zero_flag = key
        row = code.get(at)
        if row is None:
            return "", "", "conditional output reaches an uninspected instruction"
        op, args = row["mnemonic"], operands(row)
        if op == "RET":
            eax = state.registers[REGS.index("EAX")]
            value = f"0x{int(eax.identity) & 0xffffffff:08x}" if eax and eax.kind == "constant" and not eax.offset else "unknown"
            cases.add((at, value, written))
            continue
        try:
            successors = memory._successors(row)
            if op in {"JZ", "JE", "JNZ", "JNE"} and zero_flag is not None:
                taken = zero_flag == (op in {"JZ", "JE"})
                successors = (row["targets"] if taken else row["fallthrough"],)
            next_flag = None
            values = [state.registers[REGS.index(a)] if a in REGS else
                      zero if a in {"0", "0x0"} else None for a in args]
            if (op == "TEST" and len(args) == 2 and args[0] == args[1] and values[0] == root or
                    op == "CMP" and len(values) == 2 and (values == [root, zero] or values == [zero, root])):
                next_flag = False  # Exact selected output argument is non-null.
            after = memory._step(row, state)
            for nxt in successors:
                pending.append((nxt, after, written or at in stores, next_flag))
        except (ValueError, KeyError) as exc:
            return "", "", "conditional output proof refused: " + str(exc)
    candidates = {v for _, v, wrote in cases if wrote and v != "unknown"}
    proved = [v for v in sorted(candidates) if all(wrote for _, actual, wrote in cases if actual in {v, "unknown"})]
    witnesses = "|".join(f"{at}:{v}:written={int(wrote)}" for at, v, wrote in sorted(cases))
    return "|".join(proved), witnesses, "nonnull path constraint only; exact full-EAX status bits, no output pointee or unconditional lifetime kill"


def prove(function, rows, stack_offset):
    result = dict(function=function, stack_offset=stack_offset, status="review",
                  offset="", width="", loads="", stores="", returns="",
                  write_guarantee="", stored_domains="", nonnull_write_returns="",
                  return_write_cases="", conditional_reason="", reason="")
    effect = memory.analyze(function, rows)
    domain = domains.analyze(function, rows, stack_offset, isolated_frame=True)
    if effect["status"] != "analyzed" or domain["status"] != "proved_opaque_pointer_domain":
        result["reason"] = (effect["reason"] if effect["status"] != "analyzed" else
                            domain["reason"] + "; " + "; ".join(
                                r["anchor"] + ":" + r["reason"] for r in domain["conflicts"]))
        return result
    accesses = domain["accesses"]
    stores = [e for e in effect["effects"] if e["stack_offset"] == stack_offset]
    if (not accesses or not stores or domain["transfers"] or domain["forwarded_returns"] or
            any((a["level"], a["offset"], a["width"], a["access"]) != (1, 0, 4, "write")
                for a in accesses) or
            {a["anchor"] for a in accesses} != {e["store"] for e in stores} or
            any(e["width"] != 4 for e in stores)):
        result["reason"] = "not a closed, nonescaping, write-only exact four-byte output cell"
        return result
    guarantees = {e["write_guarantee"] for e in stores}
    # Do not synthesize a stronger union-of-paths guarantee from separate
    # may-write sites. A later lifetime adapter must prove its own path guard.
    guarantee = (next(iter(guarantees)) if len(guarantees) == 1 else
                 "conditional_or_path_dependent")
    status_values, cases, conditional_reason = conditional_writes(function, rows, stack_offset,
                                                                 {e["store"] for e in stores})
    result.update(status="proved_word_output_extent", offset=0, width=4,
                  loads="|".join(domain["loads"]), stores="|".join(sorted(e["store"] for e in stores)),
                  returns="|".join(domain["returns"]), write_guarantee=guarantee,
                  stored_domains="|".join(sorted({e["domain"] for e in stores})),
                  nonnull_write_returns=status_values, return_write_cases=cases, conditional_reason=conditional_reason,
                  reason="complete address-only entry-word lifetime in an independently isolated frame; "
                         "all accesses are exact four-byte stores; no output value type, caller storage extent, "
                         "alias separation or public ABI accepted")
    return result
