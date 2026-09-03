#!/usr/bin/env python3
"""Publish and verify quarantined library reference bodies and compile debt.

This module never writes src/, mutates Ghidra, or promotes a Listing type to
trusted evidence. Source assembly is exclusively in st_source_tree.py.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import tempfile
from collections import Counter
from pathlib import Path

import st_library_scope as scope
import st_link_surface as link
from sttool.snapshot import artifact_paths, verified

SCHEMA = "st-library-reference-v1"
PROFILE = "default-options;decompile;C+syntax-tree;timeout=120"


@verified
def context(repo, plan):
    scope.verify(repo, repo / "recovery/ST.exe/link_surface", plan)
    spec = link.read_json(plan / "scope.json")
    if len(spec["families"]) != 1:
        raise link.InventoryError("reference export currently requires one exact family per artifact root")
    family = spec["families"][0]
    suffix = family.removeprefix("LIBRARY_").replace("_", "/", 1)
    roots = {"decomp": repo / "decomp/ST.exe/libraries" / suffix,
             "source": repo / "src/ST.exe/libraries" / suffix}
    # Derive paths independently; a modified manifest cannot redirect writers.
    for kind, path in roots.items():
        if spec["artifact_roots"][family][kind] != path.relative_to(repo).as_posix():
            raise link.InventoryError("invalid reserved library root")
        if path.resolve() != path.absolute():
            raise link.InventoryError("symlink in reserved library root")
    binding = link.read_json(plan / "manifest.json")["binding"]
    return family, roots, binding


def file_hashes(root, exclude=()):
    result = {}
    for path in artifact_paths(root):
        if path.is_symlink():
            raise link.InventoryError("symlinks are not reference artifacts")
        if path.is_file() and path.relative_to(root).as_posix() not in exclude:
            result[path.relative_to(root).as_posix()] = link.sha(path)
    return result


def check_files(root, expected, exclude=()):
    if any(Path(p).is_absolute() or ".." in Path(p).parts for p in expected):
        raise link.InventoryError("unsafe manifest path")
    if file_hashes(root, exclude) != expected:
        raise link.InventoryError("reference file inventory/hash mismatch")


def machine_inputs(repo, plan, raw):
    family, roots, binding = context(repo, plan)
    pairs = link.read_tsv(raw / "manifest.tsv")
    mm = {r["key"]: r["value"] for r in pairs}
    if len(mm) != len(pairs):
        raise link.InventoryError("duplicate body manifest key")
    expected = dict(schema="st-library-body-machine-v2", program_semantic_sha256=binding["program_semantic_sha256"],
        scope_manifest_sha256=link.sha(plan / "manifest.json"),
        exporter_sha256=link.sha(repo / "scripts/STLibraryBodyExport.java"),
        scope_helper_sha256=link.sha(repo / "scripts/STLibraryScope.java"),
        view_facts_sha256=link.sha(repo / "scripts/STLibraryViewFacts.java"), profile=PROFILE)
    if any(mm.get(k) != v for k, v in expected.items()):
        raise link.InventoryError("stale library body input/profile binding")
    selected = {r["address"]: r["family"] for r in link.read_tsv(plan / "selection.tsv")}
    rows = link.read_tsv(raw / "functions.tsv")
    if len(rows) != len(selected) or {r["address"]: r["family"] for r in rows} != selected:
        raise link.InventoryError("incomplete/foreign library body coverage")
    files = {"functions.tsv", "tokens.tsv", "high_ops.tsv", "image_spans.tsv"} | {f"functions/{a}/{name}" for a in selected for name in ("decomp.c", "disasm.txt")}
    if set(mm) != set(expected) | files:
        raise link.InventoryError("unexpected library body manifest entries")
    for name in files:
        if not (raw / name).is_file() or link.sha(raw / name) != mm[name]:
            raise link.InventoryError("missing/changed library body: " + name)
    if any(r["trust"] != "reference_only" for r in rows):
        raise link.InventoryError("body export cannot accept ABI")
    return family, roots, binding, rows, files


def promote(staging, output, marker):
    previous = output.with_name("." + output.name + ".reference-previous")
    if previous.exists():
        raise link.InventoryError("interrupted reference promotion needs inspection: " + str(previous))
    if output.exists():
        if not (output / marker).is_file():
            raise link.InventoryError("refusing to replace non-reference directory")
        os.replace(output, previous)
    try:
        os.replace(staging, output)
    except Exception:
        if previous.exists():
            os.replace(previous, output)
        raise
    if previous.exists():
        shutil.rmtree(previous)


def publish(repo, plan, raw):
    family, roots, binding, rows, files = machine_inputs(repo, plan, raw)
    output = roots["decomp"]
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".reference-stage-", dir=output.parent) as temp:
        staging = Path(temp) / "tree"
        staging.mkdir()
        for name in sorted(files | {"manifest.tsv"}):
            target = staging / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(raw / name, target)
        (staging / "README.md").write_text(
            "# Quarantined library reference\n\n"
            f"Family: `{family}`. Exact current Ghidra C and instruction listing, selected by the accepted closure.\n\n"
            "Not part of the accepted application corpus. No type propagation or ABI acceptance.\n"
            "Legacy/manual Listing types influence these bodies and remain untrusted.\n"
            "Instruction text is exported; original binary bytes are not included.\n", encoding="utf-8")
        manifest = dict(schema=SCHEMA, mode="reference_only", integrity_status="complete",
            abi_accepted=False, mutation_enabled=False, family=family,
            binding=binding, scope_manifest_sha256=link.sha(plan / "manifest.json"),
            publisher_sha256=link.sha(Path(__file__)), selected_addresses=sorted(r["address"] for r in rows),
            files=file_hashes(staging))
        link.write_json(staging / "reference_manifest.json", manifest)
        promote(staging, output, "reference_manifest.json")
    return manifest


@verified
def verify(repo, plan):
    _, roots, binding = context(repo, plan)
    output = roots["decomp"]
    manifest = link.read_json(output / "reference_manifest.json")
    if (manifest.get("schema") != SCHEMA or manifest.get("binding") != binding or
        manifest.get("publisher_sha256") != link.sha(Path(__file__)) or
        manifest.get("scope_manifest_sha256") != link.sha(plan / "manifest.json") or
        manifest.get("mode") != "reference_only" or manifest.get("abi_accepted") is not False or
        manifest.get("mutation_enabled") is not False):
        raise link.InventoryError("reference binding/trust mismatch")
    check_files(output, manifest["files"], ("reference_manifest.json",))
    family, _, _, rows, _ = machine_inputs(repo, plan, output)
    if manifest["family"] != family or manifest["selected_addresses"] != sorted(r["address"] for r in rows):
        raise link.InventoryError("reference selection changed")
    return manifest


def abi_debt(plan, body_rows):
    """Join facts, do not infer an ABI from a decompiler/USER_DEFINED vote."""
    facts = {r["function"]: r for r in link.read_tsv(plan / "machine_facts.tsv")}
    slots = link.read_tsv(plan / "machine/slots.tsv")
    rows = []
    for body in sorted(body_rows, key=lambda r: r["address"]):
        address = body["address"]
        fact = facts[address]
        current = [r for r in slots if r["function"] == address]
        normalized = []
        for signature in (body["listing_signature"], body["decompiler_signature"]):
            # Text difference is a discovery flag, never a type contradiction proof.
            signature = signature.replace(body["name"], "FUNCTION")
            leaf = body["name"].rsplit("::", 1)[-1]
            signature = re.sub(re.escape(leaf) + r"(?=\s*\()", "FUNCTION", signature)
            normalized.append(re.sub(r"\s+", "", signature).rstrip(";"))
        rows.append(dict(address=address, signature_source=body["signature_source"],
            signature_text_differs=int(normalized[0] != normalized[1]),
            listing_return="|".join(r["type"] + " @ " + r["storage"] for r in current if r["kind"] == "return"),
            listing_parameters="|".join(r["name"] + ":" + r["type"] + " @ " + r["storage"]
                                        for r in current if r["kind"] in {"parameter", "auto_parameter"}),
            cfg_complete=fact["complete"], return_sites=fact["return_sites"], cleanup_bytes=fact["cleanup_bytes"],
            unresolved_exits=fact["unresolved_exits"], decompiler_message=body["decompiler_message"],
            status="review", reason="RET cleanup alone does not establish EAX/x87 domains, full caller coverage or argument semantics; legacy types remain quarantined"))
    return rows


def debt_layer(kind, message):
    if kind == "undeclared_identifier":
        if re.search(r"identifier '(?:swi|halt|trap|cpuid[^']*)'", message):
            return "pseudocode_intrinsic_assembly"
        if re.search(r"identifier '(?:DAT|PTR|s)_[^']*[0-9A-Fa-f]{8}'", message):
            return "image_symbol_declaration"
        return "declaration_assembly"
    if kind == "missing_record_member":
        if re.search(r"member named '_\d+_\d+_'", message):
            return "pseudocode_piece_assembly"
        return "layout_view_review"
    if kind == "call_argument_type":
        return "call_boundary_review"
    if kind in {"assignment_type", "non_callable_value"} or "void *" in message:
        return "value_domain_review"
    return "source_review"


def compile_debt(repo, plan, jobs):
    # Run compiler directly: diagnostics are the result, not a reason to fill holes.
    import concurrent.futures
    import st_compile_audit as compiler
    manifest = verify(repo, plan)
    family, roots, binding = context(repo, plan)
    source = roots["source"]
    sm = link.read_json(source / "source_manifest.json")
    if (sm.get("library_reference_sha256") != link.sha(roots["decomp"] / "reference_manifest.json") or
        sm.get("generator_sha256") != link.sha(repo / "tools/st_source_tree.py") or sm.get("mode") != "reference_only"):
        raise link.InventoryError("stale/non-reference library source")
    if sm.get("library_views_sha256"):
        import st_library_views as views
        views.verify(repo, plan)
        if sm["library_views_sha256"] != link.sha(plan / "source_views/manifest.json"):
            raise link.InventoryError("stale source-view replay")
    class LibraryCompiler(compiler.CompileAudit):
        def command(self, unit):
            return [arg for arg in super().command(unit) if arg != "-Wno-writable-strings"]
    audit = LibraryCompiler(source, repo / ".st-local/library-reference-compiler", "clang++", jobs, 0, True)
    units = audit.validate()
    selected = set(manifest["selected_addresses"])
    if {p.stem for p in units} != selected or len(units) != len(selected):
        raise link.InventoryError("compiler TU coverage differs from selection")
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        results = list(pool.map(audit.compile_one, units))
    probe_results = None
    if sm.get("library_views_sha256"):
        probe_source = repo / ".st-local/library-declaration-probe" / family
        probe_manifest = link.read_json(probe_source / "source_manifest.json")
        if (probe_manifest.get("library_declaration_probe") is not True or
            probe_manifest.get("library_views_sha256") != sm["library_views_sha256"] or
            probe_manifest.get("generator_sha256") != sm["generator_sha256"] or
            probe_manifest.get("library_reference_sha256") != sm["library_reference_sha256"]):
            raise link.InventoryError("missing/stale declaration-only diagnostic control")
        probe_audit = LibraryCompiler(probe_source, repo / ".st-local/library-probe-compiler", "clang++", jobs, 0, True)
        probe_units = probe_audit.validate()
        if {p.stem for p in probe_units} != selected or len(probe_units) != len(selected):
            raise link.InventoryError("declaration probe TU coverage differs from selection")
        with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
            probe_results = list(pool.map(probe_audit.compile_one, probe_units))
        if any(d.kind == "compiler_driver_failure" for r in probe_results for d in r.diagnostics):
            raise link.InventoryError("declaration control compiler failed")
    if any(d.kind == "compiler_driver_failure" for r in results for d in r.diagnostics):
        raise link.InventoryError("compiler infrastructure failed; refusing an incomplete debt audit")
    diagnostics, members = [], []
    functions = {r["address"]: r for r in link.read_tsv(roots["decomp"] / "functions.tsv")}
    abi_rows = abi_debt(plan, list(functions.values()))
    for result in results:
        address = Path(result.translation_unit).stem
        for d in result.diagnostics:
            # Each member is its own TU; header errors retain an explicit header location.
            location = d.location.replace(str(repo) + "/", "<repo>/")
            message = d.message.replace(str(repo), "<repo>")
            canonical = re.sub(r"\s+", " ", message)
            key = hashlib.sha256((address + "|" + d.kind + "|" + location + "|" + canonical).encode()).hexdigest()[:20]
            diagnostics.append(dict(id=key, address=address, location=location, line=d.line, column=d.column,
                severity=d.severity, kind=d.kind, layer=debt_layer(d.kind, message), domain=d.value_domain_family, message=message,
                reason="compiler discovery only; requires independent machine evidence before ABI/type repair"))
        f = functions[address]
        members.append(dict(address=address, family=family, compiled=int(result.return_code == 0),
            errors=sum(d.severity == "error" for d in result.diagnostics),
            warnings=sum(d.severity == "warning" for d in result.diagnostics),
            signature_source=f["signature_source"], listing_signature=f["listing_signature"],
            decompiler_signature=f["decompiler_signature"], abi_status="quarantined",
            machine_evidence=f"../machine_facts.tsv; function={address}",
            reason="current Listing and decompiler views, not independently established full ABI"))
    output = plan / "reference_debt"
    with tempfile.TemporaryDirectory(prefix=".debt-stage-", dir=plan) as temp:
        stage = Path(temp) / "tree"
        stage.mkdir()
        if sm.get("library_views_sha256"):
            probe_members = [dict(address=Path(r.translation_unit).stem,
                                  errors=sum(d.severity == "error" for d in r.diagnostics),
                                  warnings=sum(d.severity == "warning" for d in r.diagnostics)) for r in probe_results]
            probe_diagnostics = [dict(address=Path(r.translation_unit).stem, kind=d.kind, severity=d.severity,
                                      line=d.line, column=d.column, message=d.message.replace(str(repo), "<repo>"))
                                 for r in probe_results for d in r.diagnostics]
            link.write_tsv(stage / "declaration_probe_members.tsv", ["address", "errors", "warnings"], probe_members)
            link.write_tsv(stage / "declaration_probe_diagnostics.tsv", ["address", "kind", "severity", "line", "column", "message"], probe_diagnostics)
            link.write_json(stage / "declaration_probe_source_manifest.json", probe_manifest)
            link.write_json(stage / "source_view_gate.json", views.regression_gate(plan, members, diagnostics, probe_members, probe_diagnostics))
        link.write_tsv(stage / "diagnostics.tsv", ["id", "address", "location", "line", "column", "severity", "kind", "layer", "domain", "message", "reason"],
                       sorted(diagnostics, key=lambda r: (r["address"], r["location"], r["line"], r["column"], r["message"])))
        link.write_tsv(stage / "members.tsv", list(members[0]), sorted(members, key=lambda r: r["address"]))
        link.write_tsv(stage / "abi_debt.tsv", list(abi_rows[0]), abi_rows)
        summary = dict(schema="st-library-reference-debt-v1", family=family, abi_accepted=False,
            profile="Clang ILP32 C++17/MS extensions syntax discovery; not Windows ABI acceptance",
            compiler=audit.compiler_version, error_limit=0, warnings_included=True,
            translation_units=len(results), passing_translation_units=sum(r.return_code == 0 for r in results),
            errors=sum(r["severity"] == "error" for r in diagnostics), warnings=sum(r["severity"] == "warning" for r in diagnostics),
            error_kinds=dict(sorted(Counter(r["kind"] for r in diagnostics if r["severity"] == "error").items())),
            error_layers=dict(sorted(Counter(r["layer"] for r in diagnostics if r["severity"] == "error").items())),
            value_domain_errors=dict(sorted(Counter(r["domain"] for r in diagnostics if r["severity"] == "error" and r["domain"]).items())),
            quarantined_member_abis=len(members),
            listing_high_signature_differences=sum(r["signature_text_differs"] for r in abi_rows),
            complete_cfg_members=sum(r["cfg_complete"].lower() == "true" for r in abi_rows), binding=binding)
        link.write_json(stage / "summary.json", summary)
        link.write_json(stage / "manifest.json", dict(schema=summary["schema"],
            scope_manifest_sha256=link.sha(plan / "manifest.json"),
            library_reference_sha256=link.sha(roots["decomp"] / "reference_manifest.json"),
            source_manifest_sha256=link.sha(source / "source_manifest.json"),
            tools={name: link.sha(repo / "tools" / name) for name in
                   ("st_library_reference.py", "st_source_tree.py", "st_compile_audit.py")}, files=file_hashes(stage)))
        promote(stage, output, "manifest.json")
    return summary


@verified
def verify_debt(repo, plan):
    reference = verify(repo, plan)
    _, roots, _ = context(repo, plan)
    source = roots["source"]
    sm = link.read_json(source / "source_manifest.json")
    if (sm.get("mode") != "reference_only" or sm.get("abi_accepted") is not False or
        sm.get("library_reference_sha256") != link.sha(roots["decomp"] / "reference_manifest.json")):
        raise link.InventoryError("source quarantine/binding changed")
    check_files(source, {r["path"]: r["sha256"] for r in sm["files"]},
                ("source_manifest.json", ".st-generated-source-tree.json"))
    if sm.get("library_views_sha256"):
        import st_library_views as views
        views.verify(repo, plan)
        if sm["library_views_sha256"] != link.sha(plan / "source_views/manifest.json"):
            raise link.InventoryError("stale source-view proof manifest")
    debt = plan / "reference_debt"
    manifest = link.read_json(debt / "manifest.json")
    if (manifest["scope_manifest_sha256"] != link.sha(plan / "manifest.json") or
        manifest["library_reference_sha256"] != link.sha(roots["decomp"] / "reference_manifest.json") or
        manifest["source_manifest_sha256"] != link.sha(source / "source_manifest.json")):
        raise link.InventoryError("debt audit input binding changed")
    if set(manifest["tools"]) != {"st_library_reference.py", "st_source_tree.py", "st_compile_audit.py"}:
        raise link.InventoryError("incomplete debt tool binding")
    for name, digest in manifest["tools"].items():
        if name not in {"st_library_reference.py", "st_source_tree.py", "st_compile_audit.py"} or link.sha(repo / "tools" / name) != digest:
            raise link.InventoryError("debt audit tool binding changed")
    check_files(debt, manifest["files"], ("manifest.json",))
    members = link.read_tsv(debt / "members.tsv")
    if sorted(r["address"] for r in members) != reference["selected_addresses"]:
        raise link.InventoryError("incomplete debt coverage")
    if sm.get("library_views_sha256"):
        pm = link.read_json(debt / "declaration_probe_source_manifest.json")
        if (pm.get("library_declaration_probe") is not True or pm.get("library_views_sha256") != sm["library_views_sha256"] or
            pm.get("generator_sha256") != sm["generator_sha256"] or pm.get("library_reference_sha256") != sm["library_reference_sha256"]):
            raise link.InventoryError("declaration probe binding changed")
        expected = views.regression_gate(plan, members, link.read_tsv(debt / "diagnostics.tsv"),
                                        link.read_tsv(debt / "declaration_probe_members.tsv"),
                                        link.read_tsv(debt / "declaration_probe_diagnostics.tsv"))
        if link.read_json(debt / "source_view_gate.json") != expected:
            raise link.InventoryError("source-view gate does not replay")
    return link.read_json(debt / "summary.json")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("check", "publish", "verify", "verify-debt", "compile"))
    p.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--scope", type=Path, required=True)
    p.add_argument("--raw", type=Path)
    p.add_argument("--jobs", type=int, default=4)
    args = p.parse_args()
    try:
        if args.jobs < 1:
            raise ValueError("jobs must be positive")
        if args.mode == "check":
            context(args.repo, args.scope)
        elif args.mode == "publish":
            if args.raw is None:
                raise ValueError("publish requires --raw")
            publish(args.repo, args.scope, args.raw)
        elif args.mode == "compile":
            result = compile_debt(args.repo, args.scope, args.jobs)
            print(f"Library reference compile: {result['passing_translation_units']}/{result['translation_units']} TUs; "
                  f"errors={result['errors']}, warnings={result['warnings']}; ABI remains quarantined")
        elif args.mode == "verify-debt":
            verify_debt(args.repo, args.scope)
        else:
            verify(args.repo, args.scope)
    except (link.InventoryError, OSError, ValueError, KeyError) as exc:
        p.exit(1, f"Library reference rejected: {exc}\n")


if __name__ == "__main__":
    main()
