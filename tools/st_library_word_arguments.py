"""Exact stack-address bits in a neutral x86 argument word.

This is object-representation transport, not pointer/scalar type recovery. It
requires a separately proved neutral stack carrier, an unchanged undefined4
parameter and exact machine/High/markup call coordinates. No compiler result
enters the rule; the public pointee/domain obligation remains review-only.
"""
import re

from st_x86_call_arguments import argument
from st_x86_forwarding import operands, return_cleanup
from st_x86_result_uses import direct_call

WORD = r"[A-Za-z_][A-Za-z0-9_]*"
CALL = re.compile(rf"\b(?P<callee>{WORD}(?:::{WORD})*)\s*\(")


def stack_contract(facts, target, params, continuations):
    """Physical slot/cleanup agreement, deliberately not a value-domain ABI."""
    rows = sorted((dict(r) for (fn, _), r in facts.ins.items() if fn == target), key=lambda r: r["address"])
    if len(rows) < 3 or [r["instruction"] for r in rows[:2]] != ["PUSH EBP", "MOV EBP,ESP"]:
        return None
    by_at = {r["address"]: r for r in rows}
    for row in rows[2:]:
        args = operands(row)
        if args and args[0] in {"EBP", "BP"} and row["mnemonic"] not in {"CMP", "TEST", "PUSH"}:
            if row["instruction"] != "POP EBP" or by_at.get(row["fallthrough"], {}).get("mnemonic") != "RET":
                return None
        if row["mnemonic"] == "INT3":
            # The caller has already replayed the opaque, resumable language
            # contract and its exact High successor. Never infer fallthrough.
            proved = [p for p in continuations if p["function"] == target and p["address"] == row["address"] and p["status"] == "proved"]
            if len(proved) != 1 or row.get("length") != "1" or proved[0]["continuation"] != f"{int(row['address'], 16) + 1:08X}":
                return None
            row.update(flow="FALL_THROUGH", targets="", fallthrough=proved[0]["continuation"])
    cleanup = return_cleanup(target, rows)
    explicit = [p for p in params if p["kind"] == "parameter"]
    offsets = []
    for p in explicit:
        m = re.fullmatch(r"Stack\[(0x[0-9a-f]+)\]:4", p["storage"])
        if not m:
            return None
        offsets.append(int(m[1], 16))
    if sorted(offsets) != list(range(4, 4 * len(explicit) + 1, 4)):
        return None
    convention = facts.functions[target]["convention"]
    expected = 0 if convention == "__cdecl" else 4 * len(explicit)
    if not cleanup or cleanup["cleanup"] != expected:
        return None
    return cleanup


def generate(facts, address, body, mask, spans, continuations=()):
    from st_library_views import split_node
    from sttool.source.common import call_argument_spans
    carriers = {r["storage"]: r for r in spans if r["kind"] == "stack_span_declaration" and r["status"] == "apply"}
    if not carriers:
        return []
    rows, contracts = [], {}
    for match in CALL.finditer(mask):
        parsed = call_argument_spans(mask, match.end() - 1, body)
        if not parsed:
            continue
        arguments, closing = parsed
        line = body.count("\n", 0, match.start()) + 1
        last = body.count("\n", 0, match.end()) + 1
        names = [t for n in range(line, last + 1) for t in facts.tokens[address, n]
                 if t.get("kind") == "ClangFuncNameToken" and t["text"] == match["callee"].split("::")[-1]]
        if len(names) != 1 or names[0].get("opcode") != "CALL":
            continue
        anchor = names[0]["anchor"]
        ins = facts.ins.get((address, anchor), {})
        target = ins.get("targets", "")
        if not ins or not direct_call(ins, target):
            continue
        params = sorted([s for s in facts.slots[target] if s["kind"] in {"parameter", "auto_parameter"}], key=lambda s: int(s["ordinal"]))
        if len(params) != len(arguments) or [int(s["ordinal"]) for s in params] != list(range(len(params))):
            continue
        meta = facts.functions.get(target, {})
        for ordinal, (start, end) in enumerate(arguments):
            name = mask[start:end]
            slot = params[ordinal]
            if name not in carriers or slot["kind"] != "parameter" or slot["type"] != "/undefined4":
                continue
            span = carriers[name]
            row = dict(address=address, kind="stack_address_word_argument", line=line, start=start, end=end,
                       original=body[start:end], replacement="", anchor=anchor, storage=name,
                       offset=0, width=4, status="review", reason="")
            def refuse(reason):
                rows.append(dict(row, reason=reason))
            if (meta.get("custom_storage") != "false" or meta.get("varargs") != "false" or
                    meta.get("convention") not in {"__cdecl", "__stdcall", "__thiscall"} or
                    slot.get("source") not in {"DEFAULT", "ANALYSIS"}):
                refuse("not an unprotected neutral word in a fixed current stack representation")
                continue
            if target not in contracts:
                contracts[target] = stack_contract(facts, target, params, continuations)
            contract = contracts[target]
            if contract is None:
                refuse("machine frame, complete normal-return cleanup and current argument slots disagree")
                continue
            offset = int(re.fullmatch(r"Stack\[(0x[0-9a-f]+)\]:4", slot["storage"])[1], 16)
            row["offset"] = offset
            # The incoming word must have an independent physical dword read.
            reads = [r for (fn, _), r in facts.ins.items() if fn == target and
                     re.fullmatch(rf"MOV (?:EAX|ECX|EDX|EBX|ESI|EDI),dword ptr \[EBP \+ {hex(offset + 4)}\]", r["instruction"])]
            reads = [r for r in reads if any(re.match(r"\([^()]+, 4\) LOAD ", p) for p in facts.raw_ops[target, r["address"]])]
            calls = [op for op in facts.ops[address, anchor] if op["opcode"] == "CALL"]
            if (not reads or len(calls) != 1 or len(calls[0]["args"]) != len(params) + 1 or
                    split_node(calls[0]["args"][0]) != ("ram", int(target, 16), 8)):
                refuse("missing exact callee dword read or complete High call-operand correspondence")
                continue
            origin = facts.defs.get((address, facts.unwrap(address, calls[0]["args"][ordinal + 1])), {})
            root = int(span["offset"])
            if (origin.get("opcode") != "PTRSUB" or origin.get("args") != ["register:10:4", f"const:{root & 0xffffffff:x}:4"]):
                refuse("High argument is not the exact unadjusted proved carrier address")
                continue
            at_line = body.count("\n", 0, start) + 1
            ts = [t for t in facts.tokens[address, at_line] if t.get("kind") == "ClangVariableToken" and t["text"] == name]
            machine = argument([r for (fn, _), r in facts.ins.items() if fn == address], anchor, target, offset,
                               disjoint_frame_writes=True)
            if (len(ts) != 1 or ts[0].get("opcode") != "PTRSUB" or ts[0]["anchor"] != origin["anchor"] or
                    machine["kind"] != "stack_address" or int(machine["offset"]) != root + 4 or machine["anchor"] != origin["anchor"]):
                refuse("carrier markup, High root and physical LEA/PUSH argument do not agree")
                continue
            row.update(status="apply", replacement=f"STLibraryStackAddressWord<undefined4>({name})",
                       reason=f"callee={target} stack={offset} reads={'|'.join(r['address'] for r in reads)} returns={contract['return_sites']}; "
                              f"exact LEA/PUSH/High/markup root={root} extent={span['width']} span={span['anchor']}; "
                              "copy pointer representation into unchanged neutral word; no public pointer/pointee ABI acceptance")
            rows.append(row)
    return rows
