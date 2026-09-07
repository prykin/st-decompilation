"""Proof prerequisite for lifting a terminal four-byte output write.

Replacing the output address with a private scratch word is not justified by
its size alone. Its only address-sensitive use must be a null test, and every
actual write must finish with a private frame epilogue and exact zero EAX.
No source adapter or mutation is implemented here; alias/order preservation
and exact caller/markup binding remain mandatory at the eventual projection.
"""
import re

import st_x86_output_buffers as outputs
import st_x86_parameter_domains as domains
from st_x86_forwarding import operands


def prove(function, rows, stack_offset):
    extent = outputs.prove(function, rows, stack_offset)
    result = dict(function=function, stack_offset=stack_offset, status="review", store="",
                  width="", suffix="", returns="", commit_return="", reason="")
    if extent["status"] != "proved_word_output_extent":
        result["reason"] = extent["reason"]
        return result
    domain = domains.analyze(function, rows, stack_offset, isolated_frame=True)
    if any(r["kind"] != "null" for r in domain["comparisons"]):
        result["reason"] = "output address has identity-sensitive comparison; scratch substitution is not equivalent"
        return result
    writes = extent["stores"].split("|")
    cases = [r.split(":") for r in extent["return_write_cases"].split("|") if r]
    if (len(writes) != 1 or not cases or extent["nonnull_write_returns"] != "0x00000000" or
            any(value != "0x00000000" for _, value, wrote in cases if wrote == "written=1")):
        result["reason"] = "not one output store with a complete non-null zero-return write discriminator"
        return result
    code = {r["address"]: r for r in rows}
    current, seen, suffix = code[writes[0]]["fallthrough"], set(), []
    while current not in seen and len(seen) < 32:
        row = code.get(current)
        if row is None:
            break
        seen.add(current)
        suffix.append(current)
        op, args = row["mnemonic"], operands(row)
        if op == "RET":
            if (row["targets"] or row["fallthrough"] or not re.fullmatch(r"RET(?: (?:0x[0-9a-fA-F]+|[0-9]+))?", row["instruction"])):
                break
            result.update(status="proved_terminal_word_output", store=writes[0], width=4,
                          suffix="|".join(suffix), returns=current, commit_return="0x00000000",
                          reason="one exact write-only output store, null-only address tests and zero-return discriminator; "
                                 "all following instructions only restore the independently proved private frame or define volatile constants; "
                                 "eligible proof prerequisite, not a caller adapter or public output type")
            return result
        if row["flow"] != "FALL_THROUGH" or row["targets"] or not row["fallthrough"]:
            break
        safe = (op == "POP" and len(args) == 1 and args[0] in {"EBX", "ESI", "EDI", "EBP"} or
                op == "NOP" and not args or row["instruction"] == "MOV ESP,EBP" or
                op == "ADD" and len(args) == 2 and args[0] == "ESP" and
                re.fullmatch(r"0x[0-9a-fA-F]+", args[1]) and 0 < int(args[1], 16) <= 4096 or
                op in {"XOR", "SUB"} and len(args) == 2 and args[0] == args[1] and args[0] in {"EAX", "ECX", "EDX"} or
                op == "MOV" and len(args) == 2 and args[0] in {"EAX", "ECX", "EDX"} and
                re.fullmatch(r"-?(?:0x[0-9a-fA-F]+|[0-9]+)", args[1]))
        if not safe:
            break
        current = row["fallthrough"]
    result.update(store=writes[0], suffix="|".join(suffix),
                  reason="observable/unknown work follows the output store; delayed writeback is not proved equivalent")
    return result
