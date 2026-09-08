#!/usr/bin/env python3
"""Full game source/compile controls for a rollback-only private-boundary trial.

An isolated, genuinely exported/gated corpus is the input to the existing sole
source writer. No phase is relabelled as the accepted repository corpus, and
these game controls do not yet grant library/provider or persistence approval.
"""
from __future__ import annotations
import argparse
from collections import Counter
import os
from pathlib import Path
import shutil
import tempfile

import st_library_private_parameter_trial as private
import st_library_return_trial as trials
import st_library_reference as reference
import st_library_trial_compile as compile_trial
import st_link_surface as link
import st_source_reuse as reuse
from st_source_tree import SourceTreeGenerator
from sttool.snapshot import verified

SCHEMA = "st-library-private-source-trial-v1"
TOOLS = private.TOOLS + ("tools/st_library_private_source_trial.py", "tools/st_source_reuse.py",
    "scripts/STLibraryPrivateSourceTrial.java", "scripts/STLibraryCorpusControl.java", "scripts/STLibrarySourceControl.java",
    "scripts/STDecompExport.java", "scripts/STExportRegressionGate.java")


def accepted_source(repo):
    result = reuse.verify(repo, repo / "decomp/ST.exe", repo / "recovery/ST.exe/export_receipt.json", repo / "src/ST.exe")
    if not result.reusable:
        raise link.InventoryError("accepted source binding is not intact: " + result.reason)


def source_binding(repo, plan_root, producer_tools=TOOLS, extra=None):
    accepted_source(repo)
    files = reference.file_hashes(repo / "decomp/ST.exe")
    if not files:
        raise link.InventoryError("empty corpus control")
    link.write_tsv(plan_root / "source_files.tsv", ["path", "sha256"],
        [dict(path=p, sha256=h) for p, h in sorted(files.items())])
    binding = dict(schema=SCHEMA, private_plan_sha256=link.sha(plan_root / "binding.tsv"),
                   source_files_sha256=link.sha(plan_root / "source_files.tsv"))
    binding.update(trials.tool_bindings(repo, producer_tools))
    binding.update({p: link.sha(repo / p) for p in (
        "src/ST.exe/source_manifest.json", "recovery/ST.exe/export_receipt.json",
        "recovery/ST.exe/local_lifetime_proposals.tsv", "decomp/ST.exe/manifest.json")})
    if extra:
        if binding.keys() & extra.keys():
            raise link.InventoryError("source control cannot replace an existing binding")
        binding.update(extra)
    link.write_tsv(plan_root / "source_binding.tsv", ["key", "value"],
        [dict(key=k, value=v) for k, v in sorted(binding.items())])


def plan(repo, parent, output, neutral_control):
    proposals, locals_ = private.plan(repo, parent, output, neutral_control)
    source_binding(repo, output)
    require_space(repo)
    return proposals, locals_


def require_space(repo):
    corpus_size = sum(p.stat().st_size for p in (repo / "decomp/ST.exe").rglob("*") if p.is_file())
    if shutil.disk_usage(repo).free < 3 * corpus_size + 512 * 1024 * 1024:
        raise link.InventoryError("insufficient space for isolated full corpus/source controls")


@verified
def verify_plan(repo, parent, output):
    result = private.verify_plan(repo, parent, output)
    with tempfile.TemporaryDirectory(prefix="st-private-source-plan-") as temporary:
        expected = Path(temporary)
        shutil.copyfile(output / "binding.tsv", expected / "binding.tsv")
        source_binding(repo, expected)
        for name in ("source_files.tsv", "source_binding.tsv"):
            if link.sha(expected / name) != link.sha(output / name):
                raise link.InventoryError("source trial plan no longer replays: " + name)
    return result


def source_payload(root):
    manifest = link.read_json(root / "source_manifest.json")
    rows = manifest["files"]
    payload = {}
    for row in rows:
        path = reuse.safe_relative(row.get("path"))
        if (path is None or path in payload or path in {reuse.MARKER, reuse.MANIFEST} or
                path == "libraries" or path.startswith("libraries/")):
            raise link.InventoryError("unsafe/duplicate game payload path")
        payload[path] = row["sha256"]
    actual = {}
    for path in root.rglob("*"):
        relative = path.relative_to(root).as_posix()
        # Independent quarantined library projections are not game payloads.
        if relative == "libraries" or relative.startswith("libraries/"):
            continue
        if path.is_symlink():
            raise link.InventoryError("symlink in game control")
        if path.is_file() and relative not in {reuse.MANIFEST, reuse.MARKER}:
            actual[relative] = link.sha(path)
    if not payload or payload != actual:
        raise link.InventoryError("game payload inventory/hash mismatch")
    return payload


def compiler_diagnostics(root):
    rows = link.read_jsonl(root / "issues.jsonl")
    if any(r["kind"] == "compiler_driver_failure" for r in rows):
        raise link.InventoryError("game compiler infrastructure failure")
    return Counter((r.get("address", ""), r["severity"], r["kind"], r["message"]) for r in rows)


def corpus_presentation_control(stage):
    """Reject known presentation losses before the expensive source writer.

    The ordinary export gate treats aggregate undefined occurrences as a
    warning. That is not sufficient for accepting this coupled boundary trial.
    Nor may another function's new copy fold compensate for an existing fold
    which disappeared. These are rejection criteria, never type evidence.
    Callers must first verify the complete sealed corpus and genuine receipts.
    """
    counts, copies, manifests = {}, {}, {}
    for phase in ("before", "after"):
        corpus = stage / "full-source" / phase / "decomp/ST.exe"
        summary = link.read_json(corpus / "decomp_quality_summary.json")
        categories = summary.get("categories", [])
        undefined = [r for r in categories if r.get("kind") == "undefined_type"]
        if len(undefined) != 1 or type(undefined[0].get("occurrences")) is not int or undefined[0]["occurrences"] < 0:
            raise link.InventoryError("missing/ambiguous exact undefined-occurrence control")
        counts[phase] = undefined[0]["occurrences"]
        copies[phase] = Counter()
        for row in link.read_jsonl(corpus / "pseudocode_idioms.jsonl"):
            if row.get("kind") != "bulk_byte_copy" or row.get("status") != "normalized":
                continue
            address, occurrences = row.get("function_address", ""), row.get("occurrences")
            if (len(address) != 8 or any(c not in "0123456789ABCDEF" for c in address) or
                    type(occurrences) is not int or occurrences <= 0):
                raise link.InventoryError("invalid address-stable bulk-copy control")
            copies[phase][address] += occurrences
        manifests[phase] = link.sha(corpus / "manifest.json")
    losses = [dict(function=a, before=copies["before"][a], after=copies["after"][a])
              for a in sorted(copies["before"]) if copies["after"][a] < copies["before"][a]]
    reasons = []
    if counts["after"] > counts["before"]:
        reasons.append(f"undefined occurrences increased: {counts['before']} -> {counts['after']}")
    if losses:
        reasons.append("normalized bulk-copy loss: " + ", ".join(r["function"] for r in losses))
    result = dict(schema="st-library-corpus-presentation-control-v1",
        status="rejected" if reasons else "passed", reasons=reasons,
        manifests=manifests, undefined_occurrences=counts, bulk_copy_losses=losses,
        abi_accepted=False, persistent_application=False)
    link.write_json(stage / "corpus_presentation_gate.json", result)
    if reasons:
        raise link.InventoryError("; ".join(reasons))
    return result


def compile_game_controls(repo, stage, semantic):
    results, snapshots, manifests, payloads = {}, {}, {}, {}
    accepted = source_payload(repo / "src/ST.exe")
    # Validate both phases and cheap presentation controls before spending
    # minutes rendering the accepted before source of an already bad candidate.
    for phase in ("before", "after"):
        receipt = stage / "full-source" / phase / "recovery/ST.exe/export_receipt.json"
        actual = link.read_json(receipt)
        if actual.get("status") != "passed" or actual.get("program_semantic_sha256") != semantic[phase]:
            raise link.InventoryError("full game export lacks the exact trial Program receipt: " + phase)
    corpus_presentation_control(stage)
    for phase in ("before", "after"):
        control = stage / "full-source" / phase
        corpus = control / "decomp/ST.exe"
        receipt = control / "recovery/ST.exe/export_receipt.json"
        actual = link.read_json(receipt)
        if actual.get("status") != "passed" or actual.get("program_semantic_sha256") != semantic[phase]:
            raise link.InventoryError("full game export lacks the exact trial Program receipt: " + phase)
        output = stage / ("game-" + phase + "-source")
        if output.exists():
            raise link.InventoryError("game compiler control output already exists")
        if phase == "after":
            # The existing writer's ordinary per-address readability gate now
            # compares against the complete before tree, not an empty baseline.
            shutil.copytree(stage / "game-before-source", output)
        writer = SourceTreeGenerator(repo, corpus, output, receipt)
        writer.generate()
        payloads[phase] = source_payload(output)
        manifests[phase] = link.sha(output / "source_manifest.json")
        if phase == "before" and payloads[phase] != accepted:
            raise link.InventoryError("fresh before game source is not byte-equivalent to the accepted payload")
        audit = compile_trial.TrialCompiler(output, stage / ("game-" + phase + "-compiler"), "clang++",
            min(4, max(1, int(os.environ.get("ST_COMPILE_JOBS", "2")))), 0, True)
        summary, snapshot, regression = audit.run(snapshots.get("before"))
        results[phase], snapshots[phase] = summary, snapshot
        if summary["statistics"]["errors"] or summary["statistics"]["failing_translation_units"]:
            raise link.InventoryError("full game compiler errors remain in " + phase + " control")
        if phase == "after" and regression["status"] != "passed":
            raise link.InventoryError("full game compiler regression gate failed")
    if (results["before"]["compiler"] != results["after"]["compiler"] or
            results["before"]["statistics"]["translation_units"] != results["after"]["statistics"]["translation_units"]):
        raise link.InventoryError("game compiler/toolchain coverage changed")
    old = compiler_diagnostics(stage / "game-before-compiler")
    new = compiler_diagnostics(stage / "game-after-compiler")
    growth = new - old
    if growth:
        raise link.InventoryError("new per-address game diagnostics: " + str(dict(growth)))
    return dict(source_manifests=manifests, before=results["before"]["statistics"], after=results["after"]["statistics"],
        compiler_files={phase: reference.file_hashes(stage / ("game-" + phase + "-compiler"))
                        for phase in ("before", "after")})


@verified
def verify_exports(repo, parent, plan_root, candidate):
    verify_plan(repo, parent, plan_root)
    structural = private.verify_trial(repo, parent, plan_root, candidate)
    return structural, verify_phase_exports(plan_root, candidate)


def verify_phase_exports(plan_root, candidate):
    root = candidate.parent / "full-source"
    rows = link.read_tsv(root / "files.tsv")
    expected = {r["path"]: r["sha256"] for r in rows}
    if not expected or len(expected) != len(rows):
        raise link.InventoryError("empty/duplicate full-source inventory")
    reference.check_files(root, expected, ("files.tsv",))
    manifest = {r["key"]: r["value"] for r in link.read_tsv(candidate / "manifest.tsv")}
    binding = {r["key"]: r["value"] for r in link.read_tsv(plan_root / "binding.tsv")}
    semantic = dict(before=binding["program_semantic_sha256"], after=manifest["candidate_semantic_sha256"])
    for phase in ("before", "after"):
        corpus = root / phase / "decomp/ST.exe"
        receipt = link.read_json(root / phase / "recovery/ST.exe/export_receipt.json")
        if (receipt.get("status") != "passed" or receipt.get("program_semantic_sha256") != semantic[phase] or
                receipt.get("current_manifest_sha256") != link.sha(corpus / "manifest.json")):
            raise link.InventoryError("export is not bound to its exact trial phase")
    return semantic


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("plan", "verify"))
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--neutral-control", type=Path)
    parser.add_argument("--trial", type=Path)
    args = parser.parse_args()
    try:
        repo, parent, output = args.repo.resolve(), args.scope.resolve(), args.plan.resolve()
        private.local_stage(repo, output)
        if args.mode == "plan":
            if args.neutral_control is None:
                raise ValueError("plan requires --neutral-control")
            plan(repo, parent, output, args.neutral_control.resolve())
            print("Full-source rollback control planned; original Program/corpus/source remain read-only")
        else:
            if args.trial is None:
                raise ValueError("verify requires --trial")
            candidate = private.local_stage(repo, args.trial)
            structural, semantic = verify_exports(repo, parent, output, candidate)
            try:
                compiled = compile_game_controls(repo, candidate.parent, semantic)
            except (link.InventoryError, ValueError, OSError, RuntimeError) as failure:
                link.write_json(candidate.parent / "game_source_gate.json", dict(schema=SCHEMA,
                    status="rejected", reason=str(failure), abi_accepted=False, persistent_application=False,
                    library_compiler_checked=False, trial_sha256=link.sha(candidate / "manifest.tsv")))
                raise
            link.write_json(candidate.parent / "game_source_gate.json", dict(schema=SCHEMA,
                status="game_controls_passed", abi_accepted=False, persistent_application=False,
                library_compiler_checked=False, trial_sha256=link.sha(candidate / "manifest.tsv"),
                structural=structural, **compiled))
            print("Full game source/compile controls passed; shared library/compiler and provider acceptance still required")
    except (link.InventoryError, ValueError, KeyError, OSError, RuntimeError) as exc:
        parser.exit(1, f"Private full-source trial rejected: {exc}\n")


if __name__ == "__main__":
    main()
