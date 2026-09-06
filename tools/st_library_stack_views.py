"""Exact neutral stack-span assembly for quarantined C, not semantic arrays.

Keep the existing machine-word carrier and zero loop. Widen it only to an exact
REP-STOS footprint; all swallowed scalar locals must have complete exact stack
token coverage and become byte views of that same carrier. No Program types,
prototype or recovered member names are created here.
"""
import re
from collections import Counter

WORD = r"[A-Za-z_][A-Za-z0-9_]*"
NUMBER = r"(?:0x[0-9a-fA-F]+|[0-9]+)"
LOOP = re.compile(rf"\b(?P<pointer>{WORD})\s*=\s*(?P<base>{WORD})\s*;\s*"
                  rf"for\s*\(\s*(?P<count>{WORD})\s*=\s*(?P<n>{NUMBER})\s*;\s*"
                  rf"(?P=count)\s*!=\s*0\s*;\s*(?P=count)\s*=\s*(?P=count)\s*\+\s*-1\s*\)\s*"
                  rf"\{{\s*\*(?P=pointer)\s*=\s*0\s*;\s*"
                  rf"(?P=pointer)\s*=\s*(?P=pointer)\s*\+\s*1\s*;\s*\}}")
SCALARS = {"undefined1": 1, "undefined2": 2, "undefined4": 4, "byte": 1}


def stack_slot(slot):
    match = re.fullmatch(r"Stack\[(-?0x[0-9a-fA-F]+)\]:(\d+)", slot.get("storage", ""))
    return int(match[1], 16) if match and slot.get("kind") == "local" else None


def generate(facts, address, body, mask):
    from st_library_views import const, split_node
    rows = []
    loops = list(LOOP.finditer(mask))
    if not loops:
        return rows
    root_counts = Counter(m["base"] for m in loops)
    instructions = {at: row for (f, at), row in facts.ins.items() if f == address}
    predecessors = {}
    for row in instructions.values():
        for target in filter(None, [row["fallthrough"], *([] if row["mnemonic"] == "CALL" else row["targets"].split("|"))]):
            predecessors.setdefault(target, set()).add(row["address"])

    def tokens(name, match):
        line = body.count("\n", 0, match.start()) + 1
        return [t for t in facts.tokens[address, line] if t["text"] == name]

    def edit(match, kind, replacement, anchor, base, offset, width, reason, status="apply"):
        return dict(address=address, kind=kind, line=body.count("\n", 0, match.start()) + 1,
                    start=match.start(), end=match.end(), original=body[match.start():match.end()],
                    replacement=replacement, anchor=anchor, storage=base, offset=offset, width=width,
                    status=status, reason=reason)

    for loop in loops:
        base, pointer, count = loop["base"], loop["pointer"], int(loop["n"], 0)
        declarations = list(re.finditer(rf"(?m)^\s*(?P<type>undefined[124])\s+{re.escape(base)}\s*\[\s*(?P<n>{NUMBER})\s*\]\s*;", mask))
        if len(declarations) != 1:
            continue
        declaration = declarations[0]
        width, old_count = SCALARS[declaration["type"]], int(declaration["n"], 0)
        if not old_count < count or not 0 < count * width <= 4096:
            continue
        reason, pending = "", []
        # A refusal owns the exact oversized zero loop, not a compiler line.
        refusal = edit(loop, "stack_span", "", "", base, 0, count * width, "", "review")
        if root_counts[base] != 1:
            refusal["reason"] = "multiple zero spans for one rendered buffer require a unified lifetime proof"
            rows.append(refusal)
            continue
        root_slots = [s for s in facts.slots[address] if s["name"] == base and stack_slot(s) is not None]
        root_tokens = tokens(base, loop)
        root = stack_slot(root_slots[0]) if len(root_slots) == 1 else None
        if (root is None or len(root_tokens) != 1 or root_slots[0]["source"] not in {"DEFAULT", "ANALYSIS"} or
                root_slots[0]["type"] not in {"/undefined", "/undefined1", "/undefined2", "/undefined4"}):
            reason = "no unique unprotected generic Listing stack root"
        anchor = root_tokens[0]["anchor"] if len(root_tokens) == 1 else ""
        lea = instructions.get(anchor, {})
        before = [instructions[a] for a in predecessors.get(anchor, ())]
        before2 = [instructions[a] for a in predecessors.get(before[0]["address"], ())] if len(before) == 1 else []
        rep = instructions.get(lea.get("fallthrough", ""), {})
        expected_op = {1: "STOSB.REP", 2: "STOSW.REP", 4: "STOSD.REP"}[width]
        if not reason and (lea.get("instruction") != f"LEA EDI,[EBP + {hex(root + 4)}]" or
            len(before) != 1 or before[0]["instruction"] != "XOR EAX,EAX" or
            len(before2) != 1 or before2[0]["instruction"] != f"MOV ECX,{hex(count)}" or
            any(r["flow"] != "FALL_THROUGH" or r["targets"] for r in [lea, *before, *before2]) or
            rep.get("mnemonic") != expected_op or predecessors.get(rep.get("address")) != {anchor}):
            reason = "missing exact single-entry MOV-count / zero / EBP-root / REP-STOS machine chain"
        if not reason:
            entry = instructions.get(address, {})
            frame = instructions.get(entry.get("fallthrough", ""), {})
            # Full machine frame-relative offsets must agree with the High
            # entry-stack PTRSUB at every spelling of this buffer.
            if entry.get("instruction") != "PUSH EBP" or frame.get("instruction") != "MOV EBP,ESP":
                reason = "no ordinary entry EBP frame for exact stack-coordinate agreement"
            for ins in instructions.values():
                if (re.match(r"(?:MOV|LEA|ADD|SUB|AND|OR|XOR|INC|DEC) EBP(?:,|$)", ins["instruction"]) and
                        ins["address"] != frame.get("address")):
                    reason = "frame register has a second definition"
                if ins["instruction"] == "POP EBP" and instructions.get(ins["fallthrough"], {}).get("mnemonic") != "RET":
                    reason = "frame restored outside a terminal epilogue"
        if not reason:
            occurrences = list(re.finditer(rf"\b{re.escape(base)}\b", mask))
            for use in occurrences:
                if declaration.start() <= use.start() < declaration.end():
                    continue
                ts = tokens(base, use)
                if len(ts) != 1:
                    reason = "ambiguous complete buffer token coverage"
                    break
                t = ts[0]
                ops = [o for o in facts.ops[address, t["anchor"]] if o["opcode"] == "PTRSUB" and
                       len(o["args"]) == 2 and o["args"][0] == "register:10:4" and
                       const(o["args"][1]) == (root & 0xffffffff)]
                raw = instructions.get(t["anchor"], {}).get("instruction", "")
                if len(ops) != 1 or not re.fullmatch(rf"LEA (?:EAX|ECX|EDX|EBX|ESI|EDI),\[EBP \+ {re.escape(hex(root + 4))}\]", raw):
                    reason = "buffer use does not match exact High and machine stack root"
                    break
        rep_at = rep.get("address", "")
        if not reason:
            # Retain the source loop only when High independently retains a
            # forward, exact-width zero STORE and pointer increment. This does
            # not change DF semantics or turn REP into a fabricated helper.
            ops = facts.ops[address, rep_at]
            stores = [o for o in ops if o["opcode"] == "STORE" and len(o["args"]) == 3 and
                      const(o["args"][2]) == 0 and split_node(o["args"][2])[2] == width]
            increments = [o for o in ops if o["opcode"] == "PTRADD" and len(o["args"]) == 3 and
                          const(o["args"][1]) == 1 and const(o["args"][2]) == width]
            if (len(stores) != 1 or len(increments) != 1 or stores[0]["args"][1] != increments[0]["args"][0] or
                not any(re.search(r" STORE .*\([^()]+, " + str(width) + r"\)$", p) for p in facts.raw_ops[address, rep_at])):
                reason = "missing exact raw store width and forward High zero-loop agreement"
            if not reason:
                root_ops = [o for o in facts.ops[address, anchor] if o["opcode"] == "PTRSUB" and
                            o["args"] == ["register:10:4", f"const:{root & 0xffffffff:x}:4"]]
                phi = facts.defs.get((address, stores[0]["args"][1]), {})
                if (len(root_ops) != 1 or phi.get("opcode") != "MULTIEQUAL" or len(phi["args"]) != 2 or
                    {facts.unwrap(address, n) for n in phi["args"]} != {root_ops[0]["output"], increments[0]["output"]}):
                    reason = "High store cursor does not have exactly the same stack root and forward backedge"
            pointer_tokens = [t for (f, _), ts in facts.tokens.items() if f == address for t in ts
                              if t["text"] == pointer and t["anchor"]]
            if not pointer_tokens or any(t["anchor"] not in {anchor, rep_at} for t in pointer_tokens):
                reason = "zero cursor has another lifetime/use; cannot assemble this neutral span"
        if not reason:
            end = root + count * width
            boundaries = [stack_slot(s) for s in facts.slots[address] if stack_slot(s) is not None and stack_slot(s) >= end]
            if not boundaries or min(boundaries) != end or end > 0:
                reason = "zero footprint does not end at a distinct exact stack-object boundary"
            for slot in facts.slots[address]:
                offset = stack_slot(slot)
                if offset is None or slot["name"] == base:
                    continue
                # Listing may keep a one-byte placeholder while High renders
                # a larger concrete local (SEH frame, record, array). Retain
                # that whole storage extent as a barrier, not just one byte.
                declared = re.findall(rf"(?m)^\s*({WORD})\s+{re.escape(slot['name'])}\s*(?:\[\s*({NUMBER})\s*\])?\s*;", mask)
                high_extent = facts.type_width(declared[0][0]) if len(declared) == 1 else None
                if high_extent is not None and declared[0][1]:
                    high_extent *= int(declared[0][1], 0)
                extent = max(int(slot["length"]), high_extent or 0)
                if offset >= end or offset + extent <= root:
                    continue
                name, size = slot["name"], int(slot["length"])
                scalar = slot["type"].removeprefix("/")
                decls = list(re.finditer(rf"(?m)^\s*{re.escape(scalar)}\s+{re.escape(name)}\s*;", mask))
                if (slot["source"] not in {"DEFAULT", "ANALYSIS"} or SCALARS.get(scalar) != size or
                    offset < root or offset + extent > end or extent != size or len(decls) != 1):
                    reason = "protected, non-generic or partially overlapping stack object"
                    break
                decl = decls[0]
                uses = [m for m in re.finditer(rf"\b{re.escape(name)}\b", mask) if not decl.start() <= m.start() < decl.end()]
                if not uses:
                    reason = "overlapping Listing object has no exact source use coverage"
                    break
                for use in uses:
                    ts = tokens(name, use)
                    # Restrict this first rule to exact non-escaping scalar
                    # stores. Loading, address-taking and compound use need a
                    # separately proved lifetime/view rather than a guess.
                    machine = instructions.get(ts[0]["anchor"], {}) if len(ts) == 1 else {}
                    instruction = machine.get("instruction", "")
                    line_prefix = mask[mask.rfind("\n", 0, use.start()) + 1:use.start()]
                    if (len(ts) != 1 or not facts.stack_origin(address, ts[0]["node"], size, offset) or
                        line_prefix.strip() or not re.match(r"[ \t]*=(?!=)[^;\n]*;[ \t]*(?:\n|$)", mask[use.end():]) or
                        not re.fullmatch(rf"MOV {dict(zip((1,2,4), ('byte','word','dword')))[size]} ptr \[EBP \+ {re.escape(hex(offset + 4))}\],(?:EAX|ECX|EDX|EBX|ESI|EDI|{NUMBER})", instruction)):
                        reason = "overlap lacks complete exact non-escaping machine/High scalar store coverage"
                        break
                    if not any(re.search(r" STORE .*\([^()]+, " + str(size) + r"\)$", p) for p in facts.raw_ops[address, ts[0]["anchor"]]):
                        reason = "overlap store lacks exact raw width"
                        break
                    pending.append(edit(use, "stack_subspan_store", f"STLibraryView<{scalar}, 0x{offset-root:x}>({base})",
                                        ts[0]["anchor"], base, offset-root, size, "same exact stack bytes as the neutral REP carrier; no independent scalar object"))
                if reason:
                    break
                # Keep newlines/#line provenance stable when removing a local.
                pending.append(edit(decl, "stack_subspan_declaration", "\n" * body[decl.start():decl.end()].count("\n"),
                                    rep_at, base, offset-root, size, "contained generic scalar represented by the exact shared storage view"))
        if reason:
            refusal.update(anchor=rep_at or anchor, reason=reason)
            rows.append(refusal)
        else:
            original = body[declaration.start():declaration.end()]
            local_start = declaration.start("n") - declaration.start()
            local_end = declaration.end("n") - declaration.start()
            replacement = original[:local_start] + str(count) + original[local_end:]
            rows.append(edit(declaration, "stack_span_declaration", replacement, rep_at, base, root, count * width,
                             "exact REP-STOS footprint and adjacent stack boundary; existing undefined-word carrier only, not a recovered semantic array"))
            rows.extend(pending)
    return rows
