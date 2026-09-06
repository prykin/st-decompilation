#!/usr/bin/env python3
"""Retain frozen library debt across one exactly accepted return-only delta.

This is not a new baseline, an ABI proposal, or permission to edit a Program.
The capsule records the already reproduced rollback candidate, successful game
acceptance and the two *unchanged* old compiler controls. A later projection
must still pass their ordinary per-address nonincrease gates.
"""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

import st_link_surface as link
import st_library_reference as reference
from sttool.producers import producer_digest
from sttool.snapshot import file_digest
from st_library_epoch_guard import (SCHEMA, SIGNATURE_KEYS, epoch_binding,
    validated_epoch, retain_frozen_baseline, signature_control)



def pairs(path):
    rows = link.read_tsv(path)
    values = {r["key"]: r["value"] for r in rows}
    if len(values) != len(rows):
        raise link.InventoryError("duplicate epoch input keys")
    return values


def application_matches(trial, applied):
    old, new = pairs(trial / "manifest.tsv"), pairs(applied / "manifest.tsv")
    if (old.get("schema") != "st-library-return-trial-v1" or old.get("rollback_verified") != "true" or old.get("persistent_application") != "false" or
            old.get("datatype_definitions_unchanged") != "true" or old.keys() != new.keys()):
        raise link.InventoryError("not a complete rolled-back return trial")
    for key, value in old.items():
        expected = "false" if key == "rollback_verified" else "true" if key == "persistent_application" else value
        if new[key] != expected:
            raise link.InventoryError("application differs from the exact passed candidate: " + key)
        if key.startswith(("before/", "after/", "abi-gate/")):
            if file_digest(trial / key) != value or file_digest(applied / key) != value:
                raise link.InventoryError("changed return application artifact: " + key)
    return old["candidate_semantic_sha256"]


def compile_nonincrease(before, after, old_issues, new_issues):
    if (before["configuration"] != after["configuration"] or before["compiler"] != after["compiler"] or
            not after["configuration"].get("warnings_included") or
            before["statistics"]["translation_units"] != after["statistics"]["translation_units"]):
        raise link.InventoryError("game warning controls are not comparable")
    def counted(rows):
        return Counter((r.get("address", ""), r["translation_unit"], r["severity"], r["kind"], r["message"], r.get("option", ""))
                       for r in rows)
    for summary, issues in ((before, old_issues), (after, new_issues)):
        for kind in ("error", "warning"):
            if summary["statistics"][kind + "s"] != sum(r["severity"] == kind for r in issues):
                raise link.InventoryError("game compiler totals do not match complete diagnostics")
    growth = counted(new_issues) - counted(old_issues)
    if growth:
        raise link.InventoryError("new game diagnostic after accepted return: " + str(dict(growth)))


def accepted_game(repo, compile_root, before_compile, prior_source_hash):
    import st_source_reuse
    receipt = link.read_json(repo / "recovery/ST.exe/export_receipt.json")
    sm_path = repo / "src/ST.exe/source_manifest.json"
    sm = link.read_json(sm_path)
    checked = st_source_reuse.verify(repo, repo / "decomp/ST.exe",
        repo / "recovery/ST.exe/export_receipt.json", repo / "src/ST.exe")
    if not checked.reusable:
        raise link.InventoryError("accepted game tree is stale: " + checked.reason)
    audit = link.read_json(compile_root / "summary.json")
    prior = link.read_json(before_compile / "summary.json")
    if prior.get("source_manifest_sha256") != prior_source_hash or prior["statistics"]["errors"] != 0:
        raise link.InventoryError("missing warning-inclusive predecessor source control")
    compile_nonincrease(prior, audit,
        link.read_jsonl(before_compile / "issues.jsonl"), link.read_jsonl(compile_root / "issues.jsonl"))
    count = sum(r["path"].endswith(".cpp") for r in sm["files"])
    stats = audit["statistics"]
    if (receipt.get("status") != "passed" or receipt.get("hard_regression_count") != 0 or
            receipt.get("warning_count") != 0 or audit.get("source_manifest_sha256") != file_digest(sm_path) or
            audit.get("program_semantic_sha256") != receipt["program_semantic_sha256"] or
            not audit["configuration"].get("warnings_included") or
            stats["translation_units"] != count or stats["passing_translation_units"] != count or
            any(stats[k] != 0 for k in ("errors", "failing_translation_units"))):
        raise link.InventoryError("return epoch needs complete warning-inclusive accepted game control")
    snapshot = dict(line.split("\t", 1) for line in (repo / "ghidra/ST.exe.snapshot.tsv").read_text().splitlines())
    if (snapshot.get("semantic_sha256") != receipt["program_semantic_sha256"] or
            snapshot.get("packed_sha256") != file_digest(repo / "ghidra/ST.exe.gzf")):
        raise link.InventoryError("accepted return epoch lacks matching published snapshot")
    return receipt, count


def predecessor_declarations(functions, slots, before, after, proposals):
    """Recreate only the proven return delta in memory for proof replay.

    Machine instructions remain from the exact accepted candidate. No current
    parameter, local, type or body is rewritten, even in the temporary view.
    The all-Program gate and semantic fingerprint bind everything else.
    """
    proposed = {r["function"]: r for r in proposals}
    old = {r["function"]: r for r in before}
    new = {r["function"]: r for r in after}
    result, returns = [dict(r) for r in functions], [dict(r) for r in slots]
    for address, p in proposed.items():
        f = next(r for r in result if r["address"] == address)
        ret = next(r for r in returns if r["function"] == address and r["kind"] == "return")
        for key in ("name", "prototype", "signature_source"):
            if f[key] != new[address][key]:
                raise link.InventoryError("accepted declaration changed before return replay")
        for key in ("type", "source", "storage"):
            if ret[key] != new[address]["return_" + key]:
                raise link.InventoryError("accepted return storage changed before replay")
            if p["expected_return_" + key] != old[address]["return_" + key]:
                raise link.InventoryError("proposal differs from predecessor ABI control")
            ret[key] = old[address]["return_" + key]
        if (p["expected_prototype"] != old[address]["prototype"] or
                p["expected_source"] != old[address]["signature_source"] or
                p["expected_name"] != old[address]["name"]):
            raise link.InventoryError("proposal differs from predecessor declaration control")
        f.update(prototype=old[address]["prototype"], signature_source=old[address]["signature_source"])
    return result, returns


def capture(repo, scope, stage, applied, compile_root, before_compile):
    # Delayed imports avoid a cycle: the projection writers consume capsules,
    # whereas only this explicit publisher needs the return inference driver.
    import st_library_return_trial as machine
    import st_library_trial_compile as compiler
    import st_library_scope as scope_tools
    spec = link.read_json(scope / "scope.json")
    families = spec.get("families", [])
    if len(families) != 1:
        raise link.InventoryError("one exact library scope is required")
    expected = repo / "recovery/ST.exe/libraries" / families[0].removeprefix("LIBRARY_").replace("_", "/", 1)
    if scope.absolute() != expected.absolute() or scope.resolve() != scope.absolute():
        raise link.InventoryError("epoch output is not the exact reserved scope")
    trial, plan = stage / "trial", stage / "plan"
    candidate = application_matches(trial, applied)
    binding = pairs(plan / "binding.tsv")
    if pairs(trial / "manifest.tsv")["plan_sha256"] != file_digest(plan / "binding.tsv"):
        raise link.InventoryError("return epoch plan changed")
    for name in ("proposals.tsv", "review.tsv", "functions.tsv"):
        if binding.get(name) != file_digest(plan / name):
            raise link.InventoryError("return epoch proposal payload changed")
    old = scope / "boundary_audit"
    reference.check_files(old, link.read_json(old / "manifest.json")["files"], ("manifest.json",))
    proposals = link.read_tsv(plan / "proposals.tsv")
    before_abi, after_abi = (link.read_tsv(trial / phase / "abi.tsv") for phase in ("before", "after"))
    machine.gate(before_abi, after_abi, proposals)
    out = scope / "accepted_return_epoch.json"
    previous = link.read_json(out) if out.is_file() else None
    facts = [link.read_tsv(old / "machine" / (name + ".tsv")) for name in
             ("functions", "slots", "instructions", "references")]
    if previous is not None:
        if (previous.get("schema") != SCHEMA or previous.get("status") != "accepted_return_only" or
                previous.get("candidate_program") != candidate or
                previous.get("predecessor_program") != binding["program_semantic_sha256"] or
                previous.get("trial_manifest_sha256") != file_digest(trial / "manifest.tsv") or
                previous.get("applied_manifest_sha256") != file_digest(applied / "manifest.tsv") or
                previous.get("returns") != proposals):
            raise link.InventoryError("different return epoch needs an explicit composed-transition protocol")
        # Replaying tooling on the same accepted Program does not require the
        # old live database. Validate the fresh machine snapshot, then invert
        # exactly the already accepted declaration delta for independent proof.
        scope_tools.verify_machine(repo, old / "plan", old / "machine")
        if pairs(old / "machine/manifest.tsv")["program_semantic_sha256"] != candidate:
            raise link.InventoryError("return revalidation needs the exact accepted machine epoch")
        facts[:2] = predecessor_declarations(*facts[:2], before_abi, after_abi, proposals)
    elif binding["boundary_sha256"] != file_digest(old / "manifest.json"):
        raise link.InventoryError("predecessor boundary evidence is no longer available")
    recorded = {f["address"]: {str(c).split(" ", 1)[0] for c in f.get("callers", [])}
                for f in link.read_json(repo / "decomp/ST.exe/functions.json")}
    selected = {r["address"] for r in link.read_tsv(scope / "selection.tsv")}
    derived, _ = machine.infer(*facts, recorded, selected)
    if not proposals or proposals != derived:
        raise link.InventoryError("accepted return facts do not independently rederive")
    report = stage / "compiler-gate"
    gate = link.read_json(report / "gate.json")
    if gate.get("status") != "passed" or gate["trial_sha256"] != file_digest(trial / "manifest.tsv"):
        raise link.InventoryError("missing exact passed return compiler trial")
    compiler.verify_report(report, gate)
    base = repo / ".st-local/library-return-inputs" / gate["trial_sha256"]
    for phase in ("before", "after"):
        source = base / (phase + "-source")
        sm = link.read_json(source / "source_manifest.json")
        if file_digest(source / "source_manifest.json") != gate["source_manifests"][phase]:
            raise link.InventoryError("changed compiled return control")
        reference.check_files(source, {r["path"]: r["sha256"] for r in sm["files"]},
                              ("source_manifest.json", ".st-generated-source-tree.json"))
    for a in selected:
        compiler.readability_gate((base / "before-source/source" / (a + ".cpp")).read_text(),
                                  (base / "after-source/source" / (a + ".cpp")).read_text())
    prior_source = link.read_json(scope / "return_trial_audit/manifest.json")["binding"]["accepted_source_manifest_sha256"]
    receipt, count = accepted_game(repo, compile_root, before_compile, prior_source)
    if len(link.read_tsv(trial / "before/abi.tsv")) != receipt["function_count"]:
        raise link.InventoryError("return control does not cover every Program declaration")
    if candidate != receipt["program_semantic_sha256"] or candidate == binding["program_semantic_sha256"]:
        raise link.InventoryError("accepted Program is not the exact new return candidate")
    if Counter(map(compiler.diagnostic_key, link.read_tsv(scope / "breakpoint_debt/diagnostics.tsv"))) != Counter(
            map(compiler.diagnostic_key, link.read_tsv(report / "before_diagnostics.tsv"))):
        raise link.InventoryError("predecessor compiler control differs from return trial")
    original = repo / "decomp/ST.exe/libraries" / scope.relative_to(repo / "recovery/ST.exe/libraries")
    old_reference = previous["predecessor_reference"] if previous else file_digest(original / "reference_manifest.json")
    controls = {}
    for name in ("source_views", "breakpoint_view"):
        manifest = link.read_json(scope / name / "manifest.json")
        baseline = scope / name / "baseline"
        expected = (previous["frozen_controls"][name] if previous else
                    {p.removeprefix("baseline/"): h for p, h in manifest["files"].items() if p.startswith("baseline/")})
        reference.check_files(baseline, expected)
        if previous is None and manifest["reference_sha256"] != old_reference:
            raise link.InventoryError("predecessor baseline belongs to a different raw reference")
        controls[name] = expected
    signature_keys = sorted(SIGNATURE_KEYS)
    old_functions = {r["address"]: r for r in link.read_tsv(trial / "before/functions.tsv")}
    new_functions = {r["address"]: r for r in link.read_tsv(trial / "after/functions.tsv")}
    signatures = {a: {phase: {k: f[k] for k in signature_keys} for phase, f in
                     (("before", old_functions[a]), ("after", new_functions[a]))}
                  for a in selected if any(old_functions[a][k] != new_functions[a][k] for k in signature_keys)}
    if set(signatures) - {r["function"] for r in proposals}:
        raise link.InventoryError("unproposed decompiler signature transition")
    if previous is not None and previous.get("signature_transitions") != signatures:
        raise link.InventoryError("accepted signature transitions changed during revalidation")
    result = dict(schema=SCHEMA, status="accepted_return_only", library_abi_accepted=False,
        predecessor_program=binding["program_semantic_sha256"], candidate_program=candidate,
        predecessor_reference=old_reference, frozen_controls=controls,
        trial_manifest_sha256=file_digest(trial / "manifest.tsv"),
        applied_manifest_sha256=file_digest(applied / "manifest.tsv"),
        trial_compiler_gate_sha256=file_digest(report / "gate.json"),
        accepted_receipt_sha256=file_digest(repo / "recovery/ST.exe/export_receipt.json"),
        accepted_source_sha256=file_digest(repo / "src/ST.exe/source_manifest.json"),
        accepted_snapshot_sha256=file_digest(repo / "ghidra/ST.exe.snapshot.tsv"),
        warning_inclusive_game_tus=count, returns=proposals, signature_transitions=signatures,
        game_compile_controls={phase: {name: file_digest(root / name) for name in ("summary.json", "issues.jsonl")}
                               for phase, root in (("before", before_compile), ("after", compile_root))},
        game_warnings={phase: link.read_json(root / "summary.json")["statistics"]["warnings"]
                       for phase, root in (("before", before_compile), ("after", compile_root))},
        reason="exact independently rederived return delta; retain predecessor debt unchanged; ordinary per-address gates remain mandatory",
        validation_sha256=producer_digest(repo / "tools/st_library_epoch_guard.py"),
        producer_sha256=producer_digest(Path(__file__)))
    link.write_json(out, result)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--scope", type=Path, required=True)
    p.add_argument("--stage", type=Path, required=True)
    p.add_argument("--applied", type=Path, required=True)
    p.add_argument("--game-compile", type=Path, required=True)
    p.add_argument("--prior-game-compile", type=Path, required=True)
    a = p.parse_args()
    try:
        print(capture(a.repo, a.scope, a.stage, a.applied, a.game_compile, a.prior_game_compile)["status"])
    except (link.InventoryError, OSError, ValueError, KeyError) as exc:
        p.exit(1, f"Library epoch rejected: {exc}\n")


if __name__ == "__main__":
    main()
