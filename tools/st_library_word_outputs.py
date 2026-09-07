"""Terminal output representation transport in quarantined library sources.

No compiler diagnostics or nominal type votes enter the proof. A private word
may replace one output address only after the leaf's complete machine contract
and every transparent wrapper establish a final observable write on success.
The caller binding retains the original local and public callee declaration.
"""
from collections import defaultdict
import re

import st_x86_call_arguments as arguments
import st_x86_terminal_outputs as terminal
from st_x86_forwarding import linear_wrapper
from st_x86_result_uses import direct_call

WORD = r"[A-Za-z_][A-Za-z0-9_]*"
CALL = re.compile(rf"(?m)^[ \t]*{WORD}\s*=\s*(?P<callee>{WORD}(?:::{WORD})*)\s*\(")
STACK = re.compile(r"Stack\[(-?0x[0-9a-fA-F]+)\]:4")
SCALARS = {"/undefined4": "undefined4", "/uint": "uint", "/int": "int"}


def contracts(facts):
    """Fresh machine proofs, keyed by callee + incoming stack offset."""
    machine = defaultdict(list)
    for (fn, _), row in facts.ins.items():
        machine[fn].append(row)
    wrappers = {fn: w for fn, rows in sorted(machine.items())
                if (w := linear_wrapper(fn, rows, machine)) is not None}
    proved = {}
    for fn, slots in sorted(facts.slots.items()):
        # A leaf has no unproved callee effects. Slot declarations select an
        # inspection coordinate; they never prove the write or discriminator.
        if fn in wrappers or any(r.get("mnemonic") == "CALL" for r in machine[fn]):
            continue
        for slot in slots:
            match = STACK.fullmatch(slot.get("storage", ""))
            if slot["kind"] != "parameter" or not match or int(match[1], 16) <= 0:
                continue
            offset = int(match[1], 16)
            proof = terminal.prove(fn, machine[fn], offset)
            if proof["status"] == "proved_terminal_word_output":
                proved[fn, offset] = dict(proof, root=fn, root_stack_offset=offset, chain="")
    while True:
        added = {}
        for fn, wrapper in wrappers.items():
            origins = wrapper["arguments"].split("|")
            for (target, offset), proof in sorted(proved.items()):
                if target != wrapper["target"] or offset % 4 or not 1 <= offset // 4 <= len(origins):
                    continue
                incoming = origins[offset // 4 - 1]
                if not incoming.startswith("stack:") or origins.count(incoming) != 1:
                    continue
                key = fn, int(incoming.split(":")[1])
                if key in proved:
                    continue
                added[key] = dict(proof, function=fn, stack_offset=key[1],
                                  chain=wrapper["callsite"] + ("|" + proof["chain"] if proof["chain"] else ""))
        if not added:
            return proved
        proved.update(added)


def generate(facts, address, body, mask, proofs):
    from st_library_views import const, split_node
    from sttool.source.common import call_argument_spans
    rows = []
    for match in CALL.finditer(mask):
        opened = match.end() - 1
        parsed = call_argument_spans(mask, opened, body)
        if not parsed:
            continue
        spans, closing = parsed
        # One complete assignment RHS, not part of a larger value expression.
        if not re.match(r"\s*;", mask[closing + 1:]):
            continue
        line = body.count("\n", 0, match.start("callee")) + 1
        endline = body.count("\n", 0, opened) + 1
        names = [t for n in range(line, endline + 1) for t in facts.tokens[address, n]
                 if t.get("kind") == "ClangFuncNameToken" and t["text"] == match["callee"].split("::")[-1]]
        if len(names) != 1 or names[0].get("opcode") != "CALL":
            continue
        anchor = names[0]["anchor"]
        ins = facts.ins.get((address, anchor), {})
        target = ins.get("targets", "")
        if not ins or not direct_call(ins, target):
            continue
        selected = [(offset, p) for (fn, offset), p in proofs.items() if fn == target]
        for offset, proof in sorted(selected):
            params = sorted([s for s in facts.slots[target] if s["kind"] in {"parameter", "auto_parameter"}],
                            key=lambda s: int(s["ordinal"]))
            chosen = [s for s in params if s["kind"] == "parameter" and
                      s["storage"] == f"Stack[{hex(offset)}]:4"]
            if len(chosen) != 1 or len(params) != len(spans) or [int(s["ordinal"]) for s in params] != list(range(len(params))):
                continue
            slot = chosen[0]
            word = SCALARS.get(slot["type"].removesuffix(" *")) if slot["type"].endswith(" *") else None
            if not word:
                continue
            ordinal = int(slot["ordinal"])
            start, end = spans[ordinal]
            local = re.fullmatch(rf"&\s*({WORD})", mask[start:end])
            if not local:
                continue
            local = local[1]
            record = dict(address=address, kind="terminal_word_output", line=line,
                start=match.start("callee"), end=closing + 1, original=body[match.start("callee"):closing + 1],
                replacement="", anchor=anchor, storage=local, offset=offset, width=4, status="review", reason="")
            def refuse(reason):
                rows.append(dict(record, reason=reason))
            meta = getattr(facts, "functions", {}).get(target, {})
            returns = [s for s in facts.slots[target] if s["kind"] == "return"]
            if (meta.get("custom_storage") != "false" or meta.get("varargs") != "false" or
                    meta.get("convention") not in {"__cdecl", "__thiscall", "__stdcall"} or
                    len(returns) != 1 or returns[0]["storage"] != "EAX:4" or returns[0]["type"] not in SCALARS):
                refuse("current public call has no exact non-varargs word-return representation")
                continue
            # Delaying pure argument values into a lambda is safe; nested calls,
            # member reads, arithmetic, volatile values and side effects are not.
            pure = re.compile(rf"(?:{WORD}|-?(?:0x[0-9a-fA-F]+|[0-9]+)|\(\s*{WORD}\s*\*\s*\)\s*0x0|&\s*{WORD})")
            if ("/*" in record["original"] or "//" in record["original"] or
                    any(not pure.fullmatch(mask[a:b]) for a, b in spans) or
                    re.search(r"\bvolatile\b", mask)):
                refuse("call arguments are not a complete side-effect-free nonvolatile family")
                continue
            calls = [op for op in facts.ops[address, anchor] if op["opcode"] == "CALL"]
            if (len(calls) != 1 or len(calls[0]["args"]) != len(params) + 1 or
                    split_node(calls[0]["args"][0]) != ("ram", int(target, 16), 8) or
                    split_node(calls[0]["output"]) is None or split_node(calls[0]["output"])[:3] != ("register", 0, 4)):
                refuse("no exact machine target/full-EAX High call and complete argument correspondence")
                continue
            node = facts.unwrap(address, calls[0]["args"][ordinal + 1])
            origin = facts.defs.get((address, node), {})
            if (origin.get("opcode") != "PTRSUB" or len(origin["args"]) != 2 or
                    split_node(origin["args"][0]) != ("register", 0x10, 4) or const(origin["args"][1]) is None):
                refuse("output High argument is not the exact unadjusted stack address")
                continue
            stack = const(origin["args"][1])
            stack = stack - (1 << 32) if stack >= 1 << 31 else stack
            transport = arguments.argument([r for (a, _), r in facts.ins.items() if a == address], anchor, target,
                                           offset, disjoint_frame_writes=True)
            locals_ = [s for s in facts.slots[address] if s["kind"] == "local" and s["name"] == local]
            decls = re.findall(rf"(?m)^\s*({WORD}(?:::{WORD})*\s*\*+)\s*{re.escape(local)}\s*;", mask)
            tokenline = body.count("\n", 0, start) + 1
            tokens = [t for t in facts.tokens[address, tokenline] if t["text"] == local and t.get("kind") == "ClangVariableToken"]
            if (transport["kind"] != "stack_address" or int(transport["offset"]) != stack + 4 or
                    len(locals_) != 1 or locals_[0]["storage"] != f"Stack[{hex(stack)}]:4" or
                    locals_[0]["source"] not in {"DEFAULT", "ANALYSIS"} or len(decls) != 1 or
                    len(tokens) != 1 or tokens[0]["anchor"] != origin["anchor"] or
                    tokens[0].get("opcode") != "PTRSUB"):
                refuse("machine push, exact High root, markup and unprotected four-byte pointer local disagree")
                continue
            # Only a complete call expression changes. The actual callee and all
            # other arguments retain their bytes and evaluate once.
            variable = "st_output_word_" + anchor
            while re.search(rf"\b{variable}\b", mask):
                variable += "_"
            original = record["original"]
            relative = start - record["start"]
            adapted = original[:relative] + variable + original[end - record["start"]:]
            record.update(status="apply", replacement=f"STLibraryWordOutput<{word}>(&{local}, [&]({word} *{variable}) {{ return {adapted}; }})",
                reason=f"root={proof['root']} stack={proof['root_stack_offset']} store={proof['store']} wrappers={proof['chain']}; "
                       "exact terminal four-byte write and zero-status discriminator; call/stack/markup agree; "
                       "private word then guarded representation copy, unchanged ABI/local type; no semantic pointee acceptance")
            rows.append(record)
    return rows
