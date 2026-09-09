#!/usr/bin/env python3
"""Verify an isolated, resumable INT3 decompiler projection; never mutate Program.

Raw Q-062 references and the Q-063 source/control remain independent. Only the
source-tree generator writes the separately quarantined projected C++ tree.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import concurrent.futures
from pathlib import Path
import re
import shutil
import tempfile

import st_library_reference as reference
import st_library_views as views
import st_link_surface as link
from sttool.snapshot import verified

SCHEMA = "st-library-breakpoints-v1"
PROFILE = "default-options;decompile;C+syntax-tree;INT3-session-callback;timeout=120"
JAVA = ("STLibraryBreakpointExport.java", "STLibraryControlFlowView.java", "STLibraryViewFacts.java", "STLibraryScope.java")
TOOLS = ("tools/st_library_breakpoints.py", "tools/st_library_views.py", "tools/st_source_tree.py",
         "tools/st_compile_audit.py", "config/library-breakpoint.hpp", "config/library-reference-views.hpp")


def roots(repo, plan):
    family, _, _ = reference.context(repo, plan)
    source = repo / "src/library-projections" / family.removeprefix("LIBRARY_").replace("_", "/", 1)
    if source.resolve() != source.absolute():
        raise link.InventoryError("symlink in projected source root")
    return plan / "breakpoint_view", source


def machine_inputs(repo, plan, raw):
    reference.verify(repo, plan)
    _, original, binding = reference.context(repo, plan)
    pairs = link.read_tsv(raw / "manifest.tsv")
    mm = {r["key"]: r["value"] for r in pairs}
    expected = dict(schema="st-library-breakpoint-machine-v1", profile=PROFILE,
                    program_semantic_sha256=binding["program_semantic_sha256"],
                    scope_manifest_sha256=link.sha(plan / "manifest.json"))
    expected.update({p: link.sha(repo / "scripts" / p) for p in JAVA})
    selected = {r["address"] for r in link.read_tsv(plan / "selection.tsv")}
    files = {"functions.tsv", "tokens.tsv", "high_ops.tsv", "image_spans.tsv", "blocks.tsv", "breakpoints.tsv"}
    files |= {f"functions/{a}/decomp.c" for a in selected}
    if len(mm) != len(pairs) or set(mm) != set(expected) | files or any(mm[k] != v for k, v in expected.items()):
        raise link.InventoryError("stale/incomplete breakpoint machine manifest")
    for name in files:
        if not (raw / name).is_file() or link.sha(raw / name) != mm[name]:
            raise link.InventoryError("changed breakpoint machine artifact: " + name)
    before = link.read_tsv(original["decomp"] / "functions.tsv")
    after = link.read_tsv(raw / "functions.tsv")
    if before != after:
        raise link.InventoryError("breakpoint view changed function coverage, signature, protection or warnings")
    unaffected_control(original["decomp"], raw, selected)
    return files, original["decomp"]


def readability_metrics(body):
    from st_source_tree import code_mask
    generic = re.findall(r"(?m)^\s*undefined[1248]\s+([* ]*)[A-Za-z_][A-Za-z0-9_]*\s*(?:\[[^;]*\])?\s*;", code_mask(body))
    return len(generic), max((g.count("*") for g in generic), default=0)


def unaffected_control(original, projected, selected):
    traps = {(r["function"], r["address"].upper()) for r in link.read_tsv(projected / "breakpoints.tsv")}
    def exits(root):
        return Counter((r["function"], r["anchor"], r["opcode"], r["inputs"].split("|")[0] if r["opcode"] == "CALL" else "")
                       for r in link.read_tsv(root / "high_ops.tsv")
                       if r["opcode"] in {"CALL", "CALLIND", "RETURN"} and (r["function"], r["anchor"]) not in traps)
    if exits(original) != exits(projected):
        raise link.InventoryError("non-INT3 call/return machine anchors changed")
    changed_functions = {a for a, _ in traps}
    for a in selected:
        old = (original / "functions" / a / "decomp.c").read_text()
        new = (projected / "functions" / a / "decomp.c").read_text()
        if a not in changed_functions and old != new:
            raise link.InventoryError("function without INT3 changed: " + a)
        if any(n > o for o, n in zip(readability_metrics(old), readability_metrics(new))):
            raise link.InventoryError("new generic declaration/pointer tower in projection: " + a)


def continuation_proof(site, facts, blocks, tokens):
    a, at, next_at = site["function"], site["address"].upper(), site["continuation"].upper()
    ins = facts.ins.get((a, at), {})
    if (ins.get("mnemonic") != "INT3" or ins.get("length") != "1" or
        next_at != f"{int(at, 16) + 1:08X}" or (a, next_at) not in facts.ins or site["mode"] != "session_only"):
        raise link.InventoryError("not an exact in-body resumable INT3: " + at)
    raw = "; ".join(facts.raw_ops[a, at])
    if raw != site["original_pcode"]:
        raise link.InventoryError("INT3 instruction contract differs from scoped machine facts: " + at)
    # The Java callback also verifies the language's swi identity, raw opcode
    # shape, CC byte, absence of overrides, temporary width and body ownership.
    ops = facts.ops[a, at]
    if (len(ops) != 1 or ops[0]["opcode"] != "CALLOTHER" or ops[0]["output"] or
        len(ops[0]["args"]) != 1 or views.const(ops[0]["args"][0]) is None):
        raise link.InventoryError("synthetic call/return or register output survived INT3: " + at)
    ts = [t for t in tokens if t["function"] == a and t["anchor"] == at and t["text"] == "STLibraryBreakpoint"]
    if len(ts) != 1 or ts[0]["opcode"] != "CALLOTHER":
        raise link.InventoryError("missing/duplicated breakpoint source token: " + at)
    containing = [b for b in blocks if b["function"] == a and int(b["start"], 16) <= int(at, 16) <= int(b["stop"], 16)]
    if len(containing) != 1:
        raise link.InventoryError("ambiguous breakpoint High CFG block: " + at)
    block = containing[0]
    successors = [b for b in blocks if b["function"] == a and b["index"] in block["successors"].split("|")]
    if (block["stop"].upper() != at or len(successors) != 1 or successors[0]["start"].upper() != next_at):
        raise link.InventoryError("High CFG does not prove exact continuation: " + at)
    return dict(function=a, address=at, continuation=next_at, high_block=block["index"],
                successor_block=successors[0]["index"], source_line=int(ts[0]["line"]), status="proved",
                reason="exact CC/INT3 contract; output-free opaque breakpoint; one High CFG successor at next machine instruction; no Program changes")


def replay(plan, raw):
    facts = views.Facts(plan, raw)
    sites = link.read_tsv(raw / "breakpoints.tsv")
    tokens = link.read_tsv(raw / "tokens.tsv")
    blocks = link.read_tsv(raw / "blocks.tsv")
    selected = {r["address"] for r in link.read_tsv(raw / "functions.tsv")}
    expected = {(a, at) for (a, at), ins in facts.ins.items() if a in selected and ins["mnemonic"] == "INT3"}
    actual = {(r["function"], r["address"].upper()) for r in sites}
    if len(actual) != len(sites) or actual != expected:
        raise link.InventoryError("missing/foreign/duplicate breakpoint sites")
    helpers = {(t["function"], t["anchor"]) for t in tokens if t["text"] == "STLibraryBreakpoint"}
    if helpers != expected:
        raise link.InventoryError("unproved breakpoint helper token")
    proofs = [continuation_proof(s, facts, blocks, tokens) for s in sites]
    bodies = {a: (raw / "functions" / a / "decomp.c").read_text() for a in sorted(selected)}
    edits, declarations = views.generate(facts, bodies, link.read_tsv(raw / "image_spans.tsv"), proofs)
    if any(r["kind"] == "breakpoint" for r in edits):
        raise link.InventoryError("synthetic swi remains in projected source")
    return proofs, dict(edits=edits, declarations=declarations)


def publish(repo, plan, raw):
    from st_library_epoch_chain import epoch_binding, retain_frozen_baseline
    files, original = machine_inputs(repo, plan, raw)
    proofs, adapters = replay(plan, raw)
    output, _ = roots(repo, plan)
    with tempfile.TemporaryDirectory(prefix=".breakpoint-stage-", dir=plan) as temp:
        stage = Path(temp) / "tree"
        stage.mkdir()
        if output.exists():
            old = link.read_json(output / "manifest.json")
            reference.check_files(output / "baseline", {p.removeprefix("baseline/"): h for p, h in old["files"].items() if p.startswith("baseline/")})
            if old["reference_sha256"] == link.sha(original / "reference_manifest.json"):
                shutil.copytree(output / "baseline", stage / "baseline")
            elif retain_frozen_baseline(repo, plan, "breakpoint_view", old["reference_sha256"],
                    output / "baseline", original, old.get("accepted_return_epoch_sha256", "")):
                shutil.copytree(output / "baseline", stage / "baseline")
            else:
                reference.verify_debt(repo, plan)
                _, rr, _ = reference.context(repo, plan)
                if not views.equivalent_compiler_baseline(output / "baseline", plan / "reference_debt", rr["source"]):
                    raise link.InventoryError("new raw reference changes source/compiler payload; requires separate review")
                shutil.copytree(plan / "reference_debt", stage / "baseline")
                shutil.copyfile(rr["source"] / "source_manifest.json", stage / "baseline/source_manifest.json")
        else:
            reference.verify_debt(repo, plan)
            _, rr, _ = reference.context(repo, plan)
            shutil.copytree(plan / "reference_debt", stage / "baseline")
            shutil.copyfile(rr["source"] / "source_manifest.json", stage / "baseline/source_manifest.json")
        for name in sorted(files | {"manifest.tsv"}):
            target = stage / "machine" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(raw / name, target)
        link.write_tsv(stage / "continuations.tsv", list(proofs[0]) if proofs else ["function", "address", "status", "reason"], proofs)
        link.write_json(stage / "views.json", adapters)
        link.write_tsv(stage / "storage_views.tsv", list(adapters["edits"][0]) if adapters["edits"] else ["address", "status", "reason"], adapters["edits"])
        summary = dict(schema=SCHEMA, status="proved_reference_projection", abi_accepted=False, mutation_enabled=False,
                       functions=len(link.read_tsv(raw / "functions.tsv")), breakpoint_sites=len(proofs),
                       breakpoint_functions=len({p["function"] for p in proofs}),
                       storage_adapters=sum(r["status"] == "apply" for r in adapters["edits"]))
        link.write_json(stage / "summary.json", summary)
        link.write_json(stage / "manifest.json", dict(schema=SCHEMA,
            accepted_return_epoch_sha256=epoch_binding(plan),
            reference_sha256=link.sha(original / "reference_manifest.json"), scope_sha256=link.sha(plan / "manifest.json"),
            tools={p: link.sha(repo / p) for p in TOOLS}, files=reference.file_hashes(stage)))
        reference.promote(stage, output, "manifest.json")
    return summary


@verified
def verify(repo, plan):
    from st_library_epoch_chain import epoch_binding, validated_epoch
    output, _ = roots(repo, plan)
    _, original = machine_inputs(repo, plan, output / "machine")
    manifest = link.read_json(output / "manifest.json")
    if (manifest.get("schema") != SCHEMA or manifest.get("reference_sha256") != link.sha(original / "reference_manifest.json") or
        manifest.get("scope_sha256") != link.sha(plan / "manifest.json") or
        manifest.get("tools") != {p: link.sha(repo / p) for p in TOOLS} or
        manifest.get("accepted_return_epoch_sha256", "") != epoch_binding(plan)):
        raise link.InventoryError("stale breakpoint projection binding")
    validated_epoch(repo, plan)
    reference.check_files(output, manifest["files"], ("manifest.json",))
    proofs, adapters = replay(plan, output / "machine")
    if (link.read_tsv(output / "continuations.tsv") != [{k: str(v) for k, v in r.items()} for r in proofs] or
        link.read_json(output / "views.json") != adapters):
        raise link.InventoryError("breakpoint proofs/storage views do not replay")
    return adapters


def regression_gate(before, after, diagnostics_before, diagnostics_after, *, scope=None, repo=None):
    if scope is not None:
        from st_library_epoch_chain import signature_control
        before = signature_control(scope, "breakpoint_view", before, repo)
    old = {r["address"]: r for r in before}
    if len(after) != len(old) or {r["address"] for r in after} != set(old):
        raise link.InventoryError("projection compiler coverage changed")
    for row in after:
        prior = old[row["address"]]
        if (any(row[k] != prior[k] for k in ("listing_signature", "decompiler_signature", "signature_source")) or
            int(row["errors"]) > int(prior["errors"]) or int(row["warnings"]) > int(prior["warnings"])):
            raise link.InventoryError("per-address projection compiler/signature regression: " + row["address"])
    key = lambda d: (d["address"], d["severity"], d["kind"], d["message"])
    from st_library_diagnostic_views import comparison
    comparable, extent_changes = comparison(scope, diagnostics_before, diagnostics_after, projected=True, repo=repo) if scope is not None else (diagnostics_after, [])
    new = Counter(map(key, comparable)) - Counter(map(key, diagnostics_before))
    if new:
        raise link.InventoryError("new diagnostic after breakpoint projection: " + str(dict(new)))
    return dict(status="passed", policy="per-address errors/warnings and diagnostic families nonincreasing; Listing/High signatures and protections unchanged",
                proved_carrier_extent_diagnostics=extent_changes)


def compile_debt(repo, plan, jobs):
    import st_compile_audit as compiler
    verify(repo, plan)
    output, source = roots(repo, plan)
    sm = link.read_json(source / "source_manifest.json")
    if sm.get("library_breakpoints_sha256") != link.sha(output / "manifest.json"):
        raise link.InventoryError("source does not bind current breakpoint proofs")
    class ProjectionCompiler(compiler.CompileAudit):
        def command(self, unit):
            return [arg for arg in super().command(unit) if arg != "-Wno-writable-strings"]
    audit = ProjectionCompiler(source, repo / ".st-local/library-breakpoint-compiler", "clang++", jobs, 0, True)
    units = audit.validate()
    functions = {r["address"]: r for r in link.read_tsv(output / "machine/functions.tsv")}
    if {p.stem for p in units} != set(functions) or len(units) != len(functions):
        raise link.InventoryError("incomplete projected TU coverage")
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        results = list(pool.map(audit.compile_one, units))
    if any(d.kind == "compiler_driver_failure" for r in results for d in r.diagnostics):
        raise link.InventoryError("projection compiler infrastructure failed")
    members, diagnostics = [], []
    for result in results:
        a = Path(result.translation_unit).stem
        members.append(dict(address=a, compiled=int(result.return_code == 0),
            errors=sum(d.severity == "error" for d in result.diagnostics),
            warnings=sum(d.severity == "warning" for d in result.diagnostics),
            **{k: functions[a][k] for k in ("listing_signature", "decompiler_signature", "signature_source")}))
        for d in result.diagnostics:
            message = d.message.replace(str(repo), "<repo>")
            diagnostics.append(dict(address=a, severity=d.severity, kind=d.kind, line=d.line, column=d.column,
                location=d.location.replace(str(repo) + "/", "<repo>/"), message=message,
                layer=reference.debt_layer(d.kind, message), domain=d.value_domain_family))
    gate = regression_gate(link.read_tsv(output / "baseline/members.tsv"), members,
                           link.read_tsv(output / "baseline/diagnostics.tsv"), diagnostics, scope=plan, repo=repo)
    debt = plan / "breakpoint_debt"
    with tempfile.TemporaryDirectory(prefix=".breakpoint-debt-", dir=plan) as tmp:
        stage = Path(tmp) / "tree"
        stage.mkdir()
        link.write_tsv(stage / "members.tsv", list(members[0]), members)
        link.write_tsv(stage / "diagnostics.tsv", ["address", "severity", "kind", "line", "column", "location", "message", "layer", "domain"], diagnostics)
        link.write_json(stage / "gate.json", gate)
        summary = dict(schema=SCHEMA, abi_accepted=False, compiler=audit.compiler_version,
                       translation_units=len(units), passing_translation_units=sum(r.return_code == 0 for r in results),
                       errors=sum(r["errors"] for r in members), warnings=sum(r["warnings"] for r in members),
                       error_layers=dict(sorted(Counter(d["layer"] for d in diagnostics if d["severity"] == "error").items())))
        link.write_json(stage / "summary.json", summary)
        link.write_json(stage / "manifest.json", dict(schema=SCHEMA,
            projection_sha256=link.sha(output / "manifest.json"), source_sha256=link.sha(source / "source_manifest.json"),
            tools={p: link.sha(repo / p) for p in TOOLS}, files=reference.file_hashes(stage)))
        reference.promote(stage, debt, "manifest.json")
    return summary


@verified
def verify_debt(repo, plan):
    verify(repo, plan)
    output, source = roots(repo, plan)
    debt = plan / "breakpoint_debt"
    m = link.read_json(debt / "manifest.json")
    if (m.get("schema") != SCHEMA or m.get("projection_sha256") != link.sha(output / "manifest.json") or
        m.get("source_sha256") != link.sha(source / "source_manifest.json") or m.get("tools") != {p: link.sha(repo / p) for p in TOOLS}):
        raise link.InventoryError("stale breakpoint debt")
    sm = link.read_json(source / "source_manifest.json")
    if sm.get("abi_accepted") is not False or sm.get("library_breakpoints_sha256") != m["projection_sha256"]:
        raise link.InventoryError("projection source quarantine lost")
    reference.check_files(source, {r["path"]: r["sha256"] for r in sm["files"]}, ("source_manifest.json", ".st-generated-source-tree.json"))
    reference.check_files(debt, m["files"], ("manifest.json",))
    gate = regression_gate(link.read_tsv(output / "baseline/members.tsv"), link.read_tsv(debt / "members.tsv"),
                           link.read_tsv(output / "baseline/diagnostics.tsv"), link.read_tsv(debt / "diagnostics.tsv"), scope=plan, repo=repo)
    if link.read_json(debt / "gate.json") != gate:
        raise link.InventoryError("projection gate does not replay")
    return link.read_json(debt / "summary.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("publish", "verify", "compile", "verify-debt"))
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--raw", type=Path)
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    try:
        if args.mode == "publish":
            if args.raw is None:
                raise ValueError("publish requires machine staging")
            result = publish(args.repo, args.scope, args.raw)
        elif args.mode == "compile":
            if args.jobs < 1:
                raise ValueError("jobs must be positive")
            result = compile_debt(args.repo, args.scope, args.jobs)
        elif args.mode == "verify-debt":
            result = verify_debt(args.repo, args.scope)
        else:
            result = verify(args.repo, args.scope)
        if args.mode in {"publish", "compile"}:
            print(result)
    except (link.InventoryError, OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"Library breakpoint projection rejected: {exc}\n")


if __name__ == "__main__":
    main()
