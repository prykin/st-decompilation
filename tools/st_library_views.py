#!/usr/bin/env python3
"""Evidence-bound object-representation views for quarantined library references.

No Program writes, semantic type inference, source writer, or ABI acceptance.
Every edit is regenerated from current markup + p-code + machine instructions.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import st_library_reference as reference
import st_link_surface as link
from sttool.snapshot import verified

SCHEMA = "st-library-source-views-v1"
TOOLS = ("tools/st_library_views.py", "tools/st_source_tree.py", "config/library-reference-views.hpp",
         "config/library-word-output.hpp", "config/library-word-argument.hpp", "config/library-word-alias.hpp")
WORD = r"[A-Za-z_][A-Za-z0-9_]*"
PIECE = re.compile(rf"\b(?P<base>{WORD})\._(?P<offset>\d+)_(?P<width>\d+)_")
GAP = re.compile(rf"\*\((?P<type>{WORD})\s*\*\)\s*&(?P<base>{WORD})->(?P<field>field_0x(?P<offset>[0-9a-fA-F]+))")


def split_node(node):
    m = re.fullmatch(r"([^:]+):([0-9a-f]+):(\d+)(?:@([0-9A-F]+):(-?\d+))?", node)
    return (m[1], int(m[2], 16), int(m[3])) if m else None


def const(node):
    n = split_node(node)
    return n[1] if n and n[0] == "const" else None


class Facts:
    def __init__(self, plan, raw):
        self.tokens = defaultdict(list)
        self.ops = defaultdict(list)
        self.defs = {}
        self.ins = {}
        self.raw_ops = defaultdict(list)
        self.types = {r["path"]: r for r in link.read_tsv(plan / "machine/types.tsv")}
        self.components = defaultdict(list)
        for r in link.read_tsv(plan / "machine/components.tsv"):
            self.components[r["path"]].append(r)
        self.slots = defaultdict(list)
        self.functions = {r["address"]: r for r in link.read_tsv(plan / "machine/functions.tsv")}
        for t in link.read_tsv(raw / "tokens.tsv"):
            self.tokens[t["function"], int(t["line"])].append(t)
        for op in link.read_tsv(raw / "high_ops.tsv"):
            op["args"] = op["inputs"].split("|") if op["inputs"] else []
            self.ops[op["function"], op["anchor"]].append(op)
            if op["output"]:
                self.defs[op["function"], op["output"]] = op
        for row in link.read_tsv(plan / "machine/instructions.tsv"):
            self.ins[row["function"], row["address"]] = row
        for row in link.read_tsv(plan / "machine/pcode.tsv"):
            self.raw_ops[row["function"], row["address"]].append(row["pcode"])
        for row in link.read_tsv(plan / "machine/slots.tsv"):
            self.slots[row["function"]].append(row)

    def unwrap(self, address, node):
        seen = set()
        while node not in seen:
            seen.add(node)
            op = self.defs.get((address, node))
            if not op or op["opcode"] not in {"COPY", "CAST"} or len(op["args"]) != 1:
                return node
            if split_node(node)[2] != split_node(op["args"][0])[2]:
                return node
            node = op["args"][0]
        return node

    def stack_origin(self, address, node, width, expected, seen=None):
        """Exact storage, including unanimous PHI inputs; no type/name votes."""
        seen = set() if seen is None else seen
        if node in seen:
            return False
        seen = seen | {node}
        n = split_node(node)
        if not n or n[2] != width:
            return False
        if n[0] == "stack":
            # Ghidra serializes negative offsets as unsigned 64-bit values.
            signed = n[1] - (1 << 64) if n[1] >= 1 << 63 else n[1]
            return signed == expected
        op = self.defs.get((address, node))
        if not op or op["opcode"] not in {"COPY", "CAST", "MULTIEQUAL"} or not op["args"]:
            return False
        return all(self.stack_origin(address, x, width, expected, seen) for x in op["args"])

    def type_width(self, name):
        lengths = {int(r["length"]) for p, r in self.types.items() if p.rsplit("/", 1)[-1] == name}
        return next(iter(lengths)) if len(lengths) == 1 else None

    def memory_proof(self, address, anchor, base, offset, width, store):
        ins = self.ins.get((address, anchor))
        if not ins or ins["mnemonic"] not in {"MOV", "MOVSX", "MOVZX"}:
            return False
        # Verify the High address is exactly this base + this offset, not just
        # another access with the same width in the containing instruction.
        for op in self.ops[address, anchor]:
            if op["opcode"] != ("STORE" if store else "LOAD") or len(op["args"]) < 2:
                continue
            size = split_node(op["args"][2] if store else op["output"])[2]
            ptr = self.defs.get((address, self.unwrap(address, op["args"][1])))
            if (size != width or not ptr or ptr["opcode"] != "PTRSUB" or len(ptr["args"]) != 2 or
                const(ptr["args"][1]) != offset or ptr["args"][0] != base):
                continue
            # Raw LOAD/STORE at the same instruction independently confirms
            # the machine memory width (High CAST/typing is insufficient).
            raw = self.raw_ops[address, anchor]
            if store:
                return any(re.search(r" STORE .*\([^()]+, " + str(width) + r"\)$", p) for p in raw)
            return any(re.match(r"\([^()]+, " + str(width) + r"\) LOAD ", p) for p in raw)
        return False


def tokens_for_match(facts, address, body, match, text):
    line = body.count("\n", 0, match.start()) + 1
    return line, [t for t in facts.tokens[address, line] if t["text"] == text]


def storage_candidate(facts, address, body, match, piece):
    base = match["base"]
    offset = int(match["offset"], 10 if piece else 16)
    width = int(match["width"]) if piece else facts.type_width(match["type"])
    # No volatile, pointer, float, enum, aggregate or arbitrary semantic casts.
    scalar = "uint" if piece and width == 4 else ("ushort" if piece and width == 2 else "byte")
    scalar = scalar if piece else match["type"]
    scalar_widths = {"byte": 1, "char": 1, "undefined1": 1, "short": 2, "ushort": 2,
                     "undefined2": 2, "int": 4, "uint": 4, "DWORD": 4, "undefined4": 4}
    store = bool(re.match(r"\s*=(?!=)", body[match.end():]))
    line, candidates = tokens_for_match(facts, address, body, match, base)
    result = dict(address=address, kind="piece" if piece else "gap_view", line=line,
                  start=match.start(), end=match.end(), original=match.group(), replacement="",
                  anchor="", storage=base, offset=offset, width=width or 0, status="review", reason="")
    def refuse(reason):
        result["reason"] = reason
        return result
    if width not in {1, 2, 4} or scalar_widths.get(scalar) != width:
        return refuse("no independently bounded supported scalar width")
    if re.match(r"\s*(?:\+=|-=|\+\+|--|\*=|/=|\|=|&=)", body[match.end():]):
        return refuse("compound/escaping lvalue is outside exact load/store adapter")
    if piece:
        # Piece token order is authoritative when several uses share a line.
        all_on_line = [m for m in PIECE.finditer(body) if body.count("\n", 0, m.start()) + 1 == line and m["base"] == base]
        ordinal = next(i for i, m in enumerate(all_on_line) if m.start() == match.start())
        if len(candidates) != len(all_on_line):
            return refuse("ambiguous local token coverage")
        token = candidates[ordinal]
        slots = [s for s in facts.slots[address] if s["name"] == base and s["kind"] == "local"]
        declared = re.findall(rf"(?m)^\s*({WORD})\s+{re.escape(base)}\s*;", body)
        if len(slots) != 1 or len(declared) != 1:
            return refuse("no unique declared object and persistent local root")
        sm = re.fullmatch(r"Stack\[(-?0x[0-9a-fA-F]+)\]:\d+", slots[0]["storage"])
        extent = facts.type_width(declared[0])
        if not sm or extent is None or offset + width > extent:
            return refuse("piece exceeds exact declared object storage")
        if not facts.stack_origin(address, token["node"], width, int(sm[1], 16) + offset):
            return refuse("piece does not trace to the exact stack subspan on every SSA input")
        anchor = token["anchor"]
        if (address, anchor) not in facts.ins:
            return refuse("missing instruction anchor")
        reason = "exact stack subspan/width through unanimous SSA storage; object bounds only, not semantic member evidence"
        expr = base
    else:
        _, fields = tokens_for_match(facts, address, body, match, match["field"])
        fields = [t for t in fields if int(t["field_offset"]) == offset]
        if len(fields) != 1:
            return refuse("ambiguous field token coverage")
        anchor = fields[0]["anchor"]
        candidates = [t for t in candidates if t["anchor"] == anchor and t["node"]]
        if len(candidates) != 1:
            return refuse("ambiguous pointer root token")
        token = candidates[0]
        pointee = token["type"].removesuffix(" *")
        extent = int(facts.types.get(pointee, {}).get("length", 0))
        if not token["type"].endswith(" *") or offset + width > extent:
            return refuse("unbounded or adjusted object view")
        if not facts.memory_proof(address, anchor, token["node"], offset, width, store):
            return refuse("missing exact base+offset High and machine load/store-width agreement")
        reason = "exact pointer root + PTRSUB offset + raw machine memory width; no member or ABI type installed"
        expr = "*" + base
    result.update(anchor=anchor, status="apply", reason=reason,
                  replacement=f"STLibrary{'View' if store else 'Read'}<{scalar}, 0x{offset:x}>({expr})")
    return result


def generate(facts, bodies, images, continuations=()):
    from st_source_tree import code_mask
    from st_library_stack_views import generate as stack_views
    from st_library_word_stores import generate as word_stores
    from st_library_word_outputs import contracts as output_contracts, generate as word_outputs
    from st_library_word_arguments import generate as word_arguments
    from st_library_word_aliases import generate as word_aliases
    rows, declarations = [], {}
    outputs = output_contracts(facts)
    for address, body in sorted(bodies.items()):
        mask = code_mask(body)
        spans = stack_views(facts, address, body, mask)
        rows.extend(spans)
        rows.extend(word_arguments(facts, address, body, mask, spans, continuations))
        rows.extend(word_stores(facts, address, body, mask))
        rows.extend(word_outputs(facts, address, body, mask, outputs))
        rows.extend(word_aliases(facts, address, body, mask))
        for pattern, piece in ((PIECE, True), (GAP, False)):
            for match in pattern.finditer(mask):
                rows.append(storage_candidate(facts, address, body, match, piece))
        for match in re.finditer(r"\bswi\(3\)", mask):
            line, tokens = tokens_for_match(facts, address, body, match, "swi")
            anchors = sorted({t["anchor"] for t in tokens})
            anchor = anchors[0] if len(anchors) == 1 else ""
            ins = facts.ins.get((address, anchor), {})
            continuation = f"{int(anchor, 16) + 1:08X}" if anchor else ""
            exact = ins.get("mnemonic") == "INT3" and ins.get("length") == "1" and (address, continuation) in facts.ins
            rows.append(dict(address=address, kind="breakpoint", line=line, start=match.start(), end=match.end(),
                original=match.group(), replacement="", anchor=anchor, storage="", offset=0, width=0,
                status="review", reason=(f"machine INT3 resumes at {continuation}; High emits synthetic CALLIND/RETURN; "
                "needs restructured continuation/SSA proof, not abort or a swi provider" if exact else "missing exact resumable INT3 anchor")))
        for match in re.finditer(rf"&(?P<name>{WORD})\b", mask):
            found = [r for r in images if r["function"] == address and r["name"] == match["name"] and r["status"] == "bounded_ascii"]
            if not found:
                continue
            # The machine anchor must be an exact address reference; same-name
            # symbols or address arithmetic do not qualify for array decay.
            if re.match(r"\s*(?:\+|-|\[|->|\.)", body[match.end():]):
                continue
            unique = {(r["address"], r["length"], r["text"], r["writable"]) for r in found}
            if len(unique) != 1:
                continue
            at, length, text, writable = next(iter(unique))
            line, ts = tokens_for_match(facts, address, body, match, match["name"])
            if len(ts) != 1 or ts[0]["opcode"] != "PTRSUB":
                continue
            high = facts.ops[address, ts[0]["anchor"]]
            if not any(o["opcode"] == "PTRSUB" and len(o["args"]) == 2 and const(o["args"][0]) == 0 and
                       const(o["args"][1]) == int(at, 16) for o in high):
                continue
            declarations[match["name"]] = dict(address=at, length=int(length), writable=writable, text=text)
            rows.append(dict(address=address, kind="image_declaration", line=line, start=match.start(), end=match.end(),
                original=match.group(), replacement=match["name"], anchor="|".join(sorted(r["anchor"] for r in found)),
                storage=at, offset=0, width=int(length), status="apply",
                reason="exact image reference and printable NUL span; extern char array + address-preserving decay, no definition"))
    for r in rows:
        r["id"] = hashlib.sha256((r["address"] + "|" + r["kind"] + "|" + r["anchor"] + "|" +
                                 r["storage"] + "|" + str(r["offset"]) + "|" + str(r["width"]) + "|" + r["original"]).encode()).hexdigest()[:20]
    return sorted(rows, key=lambda r: (r["address"], r["start"])), declarations


def apply_body(body, edits):
    last = len(body) + 1
    for r in sorted((e for e in edits if e["status"] == "apply"), key=lambda e: e["start"], reverse=True):
        if r["end"] > last or body[r["start"]:r["end"]] != r["original"]:
            raise link.InventoryError("overlapping or stale library source view")
        body = body[:r["start"]] + r["replacement"] + body[r["end"]:]
        last = r["start"]
    return body


BASELINE_REPORT_PAYLOADS = ("abi_debt.tsv", "diagnostics.tsv", "members.tsv")
BASELINE_SOURCE_KEYS = ("schema", "schema_version", "mode", "program_semantic_sha256",
                        "library_family", "abi_accepted", "function_identity", "files")


def equivalent_compiler_baseline(baseline, current_debt, current_source):
    """Prove a producer-only rebind without ratcheting compiler/source debt.

    Manifests and tool identities may legitimately change after a tooling
    refactor.  The complete generated source payload and every accepted
    compiler diagnostic/member row may not.  Callers must verify both trees
    before using this predicate.
    """
    try:
        if any((baseline / name).read_bytes() != (current_debt / name).read_bytes()
               for name in BASELINE_REPORT_PAYLOADS):
            return False
        old_summary = link.read_json(baseline / "summary.json")
        new_summary = link.read_json(current_debt / "summary.json")
        # Producer/source bindings are provenance, not compiler debt.  Every
        # count, compiler identity, coverage field and quarantine flag must
        # remain exact after removing that one metadata object.
        old_summary.pop("binding", None)
        new_summary.pop("binding", None)
        if old_summary != new_summary:
            return False
        old = link.read_json(baseline / "source_manifest.json")
        new = link.read_json(current_source / "source_manifest.json")
        return all(old.get(key) == new.get(key) for key in BASELINE_SOURCE_KEYS)
    except (OSError, KeyError, TypeError):
        return False


def analyze(repo, plan):
    from st_library_epoch_guard import epoch_binding, retain_frozen_baseline
    reference.verify(repo, plan)
    _, roots, binding = reference.context(repo, plan)
    raw = roots["decomp"]
    facts = Facts(plan, raw)
    bodies = {r["address"]: (raw / "functions" / r["address"] / "decomp.c").read_text()
              for r in link.read_tsv(raw / "functions.tsv")}
    rows, declarations = generate(facts, bodies, link.read_tsv(raw / "image_spans.tsv"))
    output = plan / "source_views"
    with tempfile.TemporaryDirectory(prefix=".view-stage-", dir=plan) as tmp:
        stage = Path(tmp) / "tree"
        stage.mkdir()
        if output.exists():
            # Keep the first unadapted compile baseline, never ratchet it to
            # the current normalized output.  A producer-only manifest change
            # may be rebound only when all source/compiler payload is exact.
            old = link.read_json(output / "manifest.json")
            reference.check_files(output / "baseline", {p.removeprefix("baseline/"): h for p, h in old["files"].items() if p.startswith("baseline/")})
            if old["reference_sha256"] == link.sha(raw / "reference_manifest.json"):
                shutil.copytree(output / "baseline", stage / "baseline")
            elif retain_frozen_baseline(repo, plan, "source_views", old["reference_sha256"],
                    output / "baseline", raw, old.get("accepted_return_epoch_sha256", "")):
                shutil.copytree(output / "baseline", stage / "baseline")
            else:
                reference.verify_debt(repo, plan)
                if not equivalent_compiler_baseline(output / "baseline", plan / "reference_debt", roots["source"]):
                    raise link.InventoryError("new reference changes source/compiler payload; requires separate review")
                shutil.copytree(plan / "reference_debt", stage / "baseline")
                shutil.copyfile(roots["source"] / "source_manifest.json", stage / "baseline/source_manifest.json")
        else:
            reference.verify_debt(repo, plan)
            sm = link.read_json(roots["source"] / "source_manifest.json")
            if sm.get("library_views_sha256"):
                raise link.InventoryError("cannot establish a baseline from already adapted source")
            shutil.copytree(plan / "reference_debt", stage / "baseline")
            shutil.copyfile(roots["source"] / "source_manifest.json", stage / "baseline/source_manifest.json")
        link.write_json(stage / "views.json", dict(edits=rows, declarations=declarations))
        link.write_tsv(stage / "proofs.tsv", list(rows[0]) if rows else ["address", "status", "reason"], rows)
        diagnostics = link.read_tsv(stage / "baseline/diagnostics.tsv")
        review = boundary_review(facts, diagnostics, plan, repo)
        link.write_tsv(stage / "boundary_review.tsv", list(review[0]) if review else ["address", "reason"], review)
        coverage = []
        for d in diagnostics:
            if d["severity"] != "error":
                continue
            matches = [r for r in rows if r["address"] == d["address"] and r["line"] == int(d["line"])]
            boundary = next((r for r in review if r["diagnostic_id"] == d["id"]), None)
            coverage.append(dict(diagnostic_id=d["id"], address=d["address"], kind=d["kind"], line=d["line"],
                proof_ids="|".join(r["id"] for r in matches), boundary_id=boundary["id"] if boundary else "",
                status="adapter_candidate" if matches and all(r["status"] == "apply" for r in matches) else "review",
                reason="; ".join(sorted({r["reason"] for r in matches})) if matches else
                       boundary["reason"] if boundary else "no exact supported adapter; diagnostic remains explicit review debt"))
        link.write_tsv(stage / "diagnostic_coverage.tsv", list(coverage[0]) if coverage else ["address", "reason"], coverage)
        summary = dict(schema=SCHEMA, abi_accepted=False, mutation_enabled=False, binding=binding,
                       candidates=len(rows), applied=sum(r["status"] == "apply" for r in rows),
                       counts=dict(sorted(Counter(r["kind"] + ":" + r["status"] for r in rows).items())),
                       boundary_diagnostics=len(review), image_declarations=len(declarations))
        link.write_json(stage / "summary.json", summary)
        link.write_json(stage / "manifest.json", dict(schema=SCHEMA, reference_sha256=link.sha(raw / "reference_manifest.json"),
            accepted_return_epoch_sha256=epoch_binding(plan),
            scope_sha256=link.sha(plan / "manifest.json"), tools={p: link.sha(repo / p) for p in TOOLS},
            files=reference.file_hashes(stage)))
        reference.promote(stage, output, "manifest.json")
    return summary


def boundary_review(facts, diagnostics, plan, repo):
    rows = []
    refs = link.read_tsv(plan / "machine/references.tsv")
    cfg = {r["function"]: r for r in link.read_tsv(plan / "machine_facts.tsv")}
    functions = {r["address"]: r for r in link.read_json(repo / "decomp/ST.exe/functions.json")}
    for d in diagnostics:
        if d["severity"] != "error" or d["layer"] not in {"call_boundary_review", "value_domain_review"}:
            continue
        a, line = d["address"], int(d["line"])
        # Multiline diagnostics may point inside an argument list. Keep all
        # exact anchors on this line, no proximity-derived callee identity.
        tokens = facts.tokens[a, line]
        anchors = sorted({t["anchor"] for t in tokens if t["anchor"]})
        callees = sorted({r["to"] for r in refs if r["function"] == a and r["from"] in anchors and "CALL" in r["kind"]})
        covered = [c for c in callees if c in cfg]
        required_callers = {str(c).split(" ", 1)[0] for target in [a, *callees]
                            for c in functions.get(target, {}).get("callers", [])}
        missing_callers = sorted(required_callers - set(cfg))
        stable_id = hashlib.sha256((a + "|" + "|".join(anchors) + "|" + d["kind"] + "|" + d["message"]).encode()).hexdigest()[:20]
        rows.append(dict(id=stable_id, diagnostic_id=d["id"], address=a, line=line, kind=d["kind"], message=d["message"],
            machine_anchors="|".join(anchors), direct_callees="|".join(callees), machine_covered_callees="|".join(covered),
            recorded_required_callers="|".join(sorted(required_callers)), missing_machine_callers="|".join(missing_callers),
            coverage="recorded edges only; computed/address-taken frontiers are not closed by this audit",
            consumed_storage="|".join(sorted({t["node"] for t in tokens if t["node"]})),
            observed_domains="|".join(sorted({t["type"] for t in tokens if t["type"]})),
            cfg_complete=cfg[a]["complete"], status="review", automatic_apply=0,
            reason="current High/Listing domains are quarantined; needs complete def-use/lifetime and caller-consumption proof, not a compiler-directed cast"))
    return rows


@verified
def verify(repo, plan):
    from st_library_epoch_guard import epoch_binding, validated_epoch
    reference.verify(repo, plan)
    _, roots, _ = reference.context(repo, plan)
    output = plan / "source_views"
    m = link.read_json(output / "manifest.json")
    if (m.get("schema") != SCHEMA or m.get("reference_sha256") != link.sha(roots["decomp"] / "reference_manifest.json") or
        m.get("scope_sha256") != link.sha(plan / "manifest.json") or m.get("tools") != {p: link.sha(repo / p) for p in TOOLS} or
        m.get("accepted_return_epoch_sha256", "") != epoch_binding(plan)):
        raise link.InventoryError("stale source-view binding")
    validated_epoch(repo, plan)
    reference.check_files(output, m["files"], ("manifest.json",))
    data = link.read_json(output / "views.json")
    facts = Facts(plan, roots["decomp"])
    bodies = {r["address"]: (roots["decomp"] / "functions" / r["address"] / "decomp.c").read_text()
              for r in link.read_tsv(roots["decomp"] / "functions.tsv")}
    rows, declarations = generate(facts, bodies, link.read_tsv(roots["decomp"] / "image_spans.tsv"))
    if data != dict(edits=rows, declarations=declarations):
        raise link.InventoryError("source views do not replay from exact machine/markup facts")
    for a, b in bodies.items():
        apply_body(b, [r for r in rows if r["address"] == a])
    return data


def regression_gate(plan, members, diagnostics, probe_members=None, probe_diagnostics=None):
    from st_library_epoch_guard import signature_control
    baseline = signature_control(plan, "source_views", link.read_tsv(plan / "source_views/baseline/members.tsv"))
    before = {r["address"]: r for r in baseline}
    probe = {r["address"]: r for r in (probe_members or baseline)}
    if set(before) != {r["address"] for r in members}:
        raise link.InventoryError("view compiler coverage changed")
    if set(probe) != set(before):
        raise link.InventoryError("declaration probe coverage changed")
    comparisons = []
    for row in members:
        old = before[row["address"]]
        control = probe[row["address"]]
        if (int(control["errors"]) > int(old["errors"]) or int(row["errors"]) > int(control["errors"]) or
            int(row["warnings"]) > int(control["warnings"])) or any(
            row[k] != old[k] for k in ("listing_signature", "decompiler_signature", "signature_source")):
            raise link.InventoryError("per-address compiler/signature regression: " + row["address"])
        comparisons.append(dict(address=row["address"], before_errors=int(old["errors"]), errors=int(row["errors"]),
                                before_warnings=int(old["warnings"]), declaration_probe_errors=int(control["errors"]),
                                declaration_probe_warnings=int(control["warnings"]), warnings=int(row["warnings"])))
    # A disappearing error must not merely become another semantic error.
    old = Counter((d["address"], d["kind"], d["message"]) for d in link.read_tsv(plan / "source_views/baseline/diagnostics.tsv"))
    control = Counter((d["address"], d["kind"], d["message"]) for d in (probe_diagnostics if probe_diagnostics is not None else diagnostics))
    before_errors = Counter((d["address"], d["kind"], d["message"]) for d in link.read_tsv(plan / "source_views/baseline/diagnostics.tsv") if d["severity"] == "error")
    probe_errors = Counter((d["address"], d["kind"], d["message"]) for d in (probe_diagnostics if probe_diagnostics is not None else diagnostics) if d["severity"] == "error")
    if probe_errors - before_errors:
        raise link.InventoryError("new error introduced by exact image declaration probe")
    from st_library_diagnostic_views import comparison
    comparable, extent_changes = comparison(plan, probe_diagnostics if probe_diagnostics is not None else
        link.read_tsv(plan / "source_views/baseline/diagnostics.tsv"), diagnostics)
    new = Counter((d["address"], d["kind"], d["message"]) for d in comparable)
    growth = new - (control if probe_diagnostics is not None else old)
    if growth:
        raise link.InventoryError("new diagnostic family after library source views: " + str(dict(growth)))
    return dict(status="passed", policy="per-address errors nonincreasing from raw; errors/warnings and diagnostic families nonincreasing from declaration-only control; signatures unchanged",
                newly_visible_probe_diagnostics=sum((control - old).values()) if probe_diagnostics is not None else 0,
                members=comparisons, proved_carrier_extent_diagnostics=extent_changes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("analyze", "verify"))
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--scope", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = analyze(args.repo, args.scope) if args.mode == "analyze" else verify(args.repo, args.scope)
        if args.mode == "analyze":
            print(f"Library source views: {result['applied']}/{result['candidates']} exact adapters; ABI remains quarantined")
    except (link.InventoryError, OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"Library source views rejected: {exc}\n")


if __name__ == "__main__":
    main()
