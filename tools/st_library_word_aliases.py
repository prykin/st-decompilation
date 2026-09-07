"""Corresponding signed/unsigned word views, not semantic pointer recovery.

C++17 [basic.lval]/8 permits accesses through the corresponding signed or
unsigned type. This does not license array walking through a reinterpreted
pointer. Accept only an existing scalar member, or a local whose complete
rendered family consists of that member address and independently proved
single-cell call operands. No diagnostics participate in the proof.
"""
import re

from st_library_word_arguments import CALL, WORD, stack_contract
from st_x86_parameter_domains import analyze

KINDS = {"/int": ("IntegerDataType", "signed"),
         "/uint": ("UnsignedIntegerDataType", "unsigned"),
         "/undefined4": ("Undefined4DataType", "unsigned")}
MEMBER = re.compile(rf"&(?P<base>{WORD})->(?P<field>{WORD})")
ASSIGN = re.compile(rf"(?m)^[ \t]*(?P<local>{WORD})\s*=\s*(?P<member>&{WORD}->{WORD})\s*;")


def word(facts, path):
    expected = KINDS.get(path)
    actual = facts.types.get(path, {})
    return expected[1] if expected and actual.get("kind") == expected[0] and actual.get("length") == "4" else None


def pointer(facts, path):
    physical = facts.types.get(path, {})
    return path[:-2] if (path.endswith(" *") and physical.get("length") == "4" and
                         physical.get("kind") in {"PointerDB", "PointerDataType"} and word(facts, path[:-2])) else None


def cell_contract(facts, target, params, ordinal):
    slot = params[ordinal]
    storage = re.fullmatch(r"Stack\[(0x[0-9a-f]+)\]:4", slot.get("storage", ""))
    if (not storage or slot["kind"] != "parameter" or
            facts.functions.get(target, {}).get("custom_storage") != "false" or
            facts.functions[target].get("varargs") != "false" or
            facts.functions[target].get("convention") not in {"__cdecl", "__stdcall", "__thiscall"} or
            stack_contract(facts, target, params, ()) is None):
        return None
    offset = int(storage[1], 16)
    machine = [r for (fn, _), r in facts.ins.items() if fn == target]
    proof = analyze(target, machine, offset, isolated_frame=True)
    accesses = [a for a in proof["accesses"] if a["level"] == 1]
    source_returns = [s["type"] for s in facts.slots[target] if s["kind"] == "return"]
    if (proof["status"] != "proved_opaque_pointer_domain" or not accesses or proof["transfers"] or
            any(a["offset"] != 0 or a["width"] != 4 for a in accesses) or
            proof["forwarded_returns"] and source_returns != ["/void"]):
        return None
    # Child-word traversal is not arithmetic on the input cell. The domain
    # engine distinguishes these roots and rejects adjusted/escaping roots.
    return dict(offset=offset, reads="|".join(a["anchor"] for a in accesses),
                returns="|".join(proof["returns"]))


def member(facts, address, body, start, end):
    match = MEMBER.fullmatch(body[start:end])
    if not match:
        return None
    line = body.count("\n", 0, start) + 1
    ts = facts.tokens[address, line]
    bases = [t for t in ts if t.get("kind") == "ClangVariableToken" and t["text"] == match["base"]]
    fields = [t for t in ts if t.get("kind") == "ClangFieldToken" and t["text"] == match["field"]]
    if len(bases) != 1 or len(fields) != 1 or not bases[0]["type"].endswith(" *"):
        return None
    base, field = bases[0], fields[0]
    owner, offset = base["type"][:-2], int(field["field_offset"])
    layout = facts.types.get(owner, {})
    if layout.get("kind") != "StructureDB" or offset < 0 or offset + 4 > int(layout.get("length", 0)):
        return None
    components = [c for c in facts.components[owner] if int(c["offset"]) < offset + 4 and int(c["offset"]) + int(c["length"]) > offset]
    if (len(components) != 1 or components[0]["name"] != match["field"] or
            int(components[0]["offset"]) != offset or int(components[0]["length"]) != 4 or
            not word(facts, components[0]["type"])):
        return None
    anchor = field["anchor"]
    origins = [p for p in facts.ops[address, anchor] if p["opcode"] == "PTRSUB" and
               p["args"] == [base["node"], f"const:{offset:x}:4"]]
    ins = facts.ins.get((address, anchor), {})
    # The exact High field coordinate must have a real full-word address
    # operation, not an access whose name/geometry merely resembles a member.
    lea = re.fullmatch(r"LEA (EAX|ECX|EDX|EBX|ESI|EDI),\[(EAX|ECX|EDX|EBX|ESI|EDI) \+ (0x[0-9a-f]+)\]", ins.get("instruction", ""))
    add = re.fullmatch(r"ADD (EAX|ECX|EDX|EBX|ESI|EDI),(0x[0-9a-f]+)", ins.get("instruction", ""))
    displacement = int(lea[3], 16) if lea else int(add[2], 16) if add else None
    if (len(origins) != 1 or displacement != offset or not any(" INT_ADD " in p for p in facts.raw_ops[address, anchor])):
        return None
    return dict(type=components[0]["type"], node=origins[0]["output"], anchor=anchor,
                storage=owner + "::" + field["text"], offset=offset)


def generate(facts, address, body, mask):
    from st_library_views import split_node
    from sttool.source.common import call_argument_spans
    calls, contracts = [], {}
    for match in CALL.finditer(mask):
        parsed = call_argument_spans(mask, match.end() - 1, body)
        if not parsed:
            continue
        args, _ = parsed
        line = body.count("\n", 0, match.start()) + 1
        names = [t for t in facts.tokens[address, line] if t.get("kind") == "ClangFuncNameToken" and
                 t["text"] == match["callee"].split("::")[-1] and t["opcode"] == "CALL"]
        if len(names) != 1:
            continue
        anchor = names[0]["anchor"]
        ins = facts.ins.get((address, anchor), {})
        target = ins.get("targets", "")
        if ins.get("instruction") != "CALL 0x" + target.lower():
            continue
        params = sorted([s for s in facts.slots[target] if s["kind"] in {"parameter", "auto_parameter"}], key=lambda s: int(s["ordinal"]))
        high = [p for p in facts.ops[address, anchor] if p["opcode"] == "CALL"]
        if (len(params) != len(args) or [int(s["ordinal"]) for s in params] != list(range(len(params))) or
                len(high) != 1 or len(high[0]["args"]) != len(args) + 1 or
                split_node(high[0]["args"][0]) != ("ram", int(target, 16), 8)):
            continue
        for ordinal, (start, end) in enumerate(args):
            to = pointer(facts, params[ordinal]["type"])
            expr = body[start:end]
            if not to or not (re.fullmatch(WORD, expr) or MEMBER.fullmatch(expr)):
                continue
            key = target, ordinal
            if key not in contracts:
                contracts[key] = cell_contract(facts, target, params, ordinal)
            if contracts[key] is None:
                continue
            argline = body.count("\n", 0, start) + 1
            origin = member(facts, address, body, start, end)
            if origin is None and re.fullmatch(WORD, expr):
                ts = [t for t in facts.tokens[address, argline] if t.get("kind") == "ClangVariableToken" and t["text"] == expr]
                if len(ts) == 1 and pointer(facts, ts[0]["type"]):
                    origin = dict(type=pointer(facts, ts[0]["type"]), node=ts[0]["node"], storage=expr, offset=0, anchor=ts[0]["anchor"])
            if origin is None or facts.unwrap(address, origin["node"]) != facts.unwrap(address, high[0]["args"][ordinal + 1]):
                continue
            calls.append(dict(start=start, end=end, line=argline, expr=expr, to=to, origin=origin,
                              anchor=anchor, target=target, contract=contracts[key]))
    assignments, valid_locals = [], set()
    for m in ASSIGN.finditer(mask):
        local = m["local"]
        origin = member(facts, address, body, m.start("member"), m.end("member"))
        declarations = list(re.finditer(rf"(?m)^[ \t]*(int|uint|undefined4)\s*\*\s*{re.escape(local)}\s*;", mask))
        uses = [c for c in calls if c["expr"] == local]
        occurrences = list(re.finditer(rf"\b{re.escape(local)}\b", mask))
        allowed = [(m.start("local"), m.end("local"))] + [(c["start"], c["end"]) for c in uses]
        if len(declarations) == 1:
            allowed.append((declarations[0].start(), declarations[0].end()))
        if (not origin or len(declarations) != 1 or not uses or
                any(not any(a <= x.start() and x.end() <= b for a, b in allowed) for x in occurrences)):
            continue
        to = "/" + declarations[0][1]
        line = body.count("\n", 0, m.start("local")) + 1
        ts = [t for t in facts.tokens[address, line] if t["text"] == local and t.get("kind") == "ClangVariableToken"]
        if (len(ts) != 1 or ts[0]["node"] != origin["node"] or pointer(facts, ts[0]["type"]) != to or
                any(c["origin"]["type"] != to for c in uses)):
            continue
        valid_locals.add(local)
        assignments.append(dict(start=m.start("member"), end=m.end("member"), line=line, expr=m["member"], to=to,
                                origin=origin, anchor=origin["anchor"], target="", contract={},
                                consumers="|".join(c["anchor"] + ":" + c["target"] for c in uses)))
    rows = []
    for c in assignments + calls:
        if c["expr"] in valid_locals or MEMBER.fullmatch(c["expr"]):
            origin = c["origin"]
            if word(facts, origin["type"]) == word(facts, c["to"]):
                continue
            kind = "word_alias_argument" if c["target"] else "word_alias_assignment"
            rows.append(dict(address=address, kind=kind, line=c["line"], start=c["start"], end=c["end"],
                original=c["expr"], replacement=f"STLibraryWordAlias<{c['to'][1:]}>({c['expr']})",
                anchor=c["anchor"], storage=origin["storage"], offset=origin["offset"], width=4, status="apply",
                reason=f"corresponding signed/unsigned scalar-cell view; from={origin['type']} to={c['to']}; "
                       f"callee={c['target']} contract={c['contract']} consumers={c.get('consumers', '')}; "
                       "C++17 basic.lval/8; exact address identity, no cell-root arithmetic or escape; unchanged public types and lifetimes"))
    return rows
