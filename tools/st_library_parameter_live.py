#!/usr/bin/env python3
"""Promote an exact saved parameter candidate, without accepting its successor.

Historical proofs are rerun with their actual old verifier/input epoch. Live
application uses today's applier, but must reproduce those exact declarations,
High anchors, ABI report and whole-Program fingerprints before committing.
"""
import argparse
from pathlib import Path
import re

import st_library_parameter_history as history
from sttool.producers import dependency_files
from sttool.snapshot import file_digest

promotion = history.promotion
link = promotion.link
SCHEMA = "st-library-parameter-live-promotion-v1"
APPLIER = "scripts/STLibraryParameterLiveApplier.java"
PUBLISHER = "tools/st_library_parameter_epoch.py"


def live_target(repo, root, name):
    root = root.resolve()
    if (root != (repo / "proj").resolve() or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", name) or
            not (root / (name + ".gpr")).is_file()):
        raise link.InventoryError("live target is not the configured authoritative project")
    return root


def history_inputs(repo, replay):
    manifest = link.read_json(replay / "manifest.json")
    result = link.read_json(replay / "replay.json")
    if (manifest.get("schema") != history.SCHEMA or manifest.get("status") != "retained_not_promoted" or
            result.get("status") != "historical_saved_clone_verified" or
            result.get("live_application") is not False or result.get("successor_accepted") is not False or
            any(result.get(k) != manifest.get(k) for k in
                ("before_semantic_sha256", "candidate_semantic_sha256", "predecessor_epoch_sha256"))):
        raise link.InventoryError("missing exact historical saved-clone replay")
    old_promotion = repo / manifest["promotion"] / "promotion.tsv"
    if file_digest(old_promotion) != manifest["files"].get(promotion.relative(repo, old_promotion)):
        raise link.InventoryError("historical clone promotion changed")
    contract = promotion.pairs(old_promotion)
    if (contract.get("schema") != promotion.SCHEMA or contract.get("status") != "passed_clone_only" or
            any(contract.get(k) != result[k] for k in ("before_semantic_sha256", "candidate_semantic_sha256"))):
        raise link.InventoryError("historical clone contract differs from the replay")
    return manifest, result, contract


def derive(repo, scope, archive, replay, project_root, project_name):
    root = live_target(repo, project_root, project_name)
    manifest, result, old = history_inputs(repo, replay)
    if result["archive_sha256"] != file_digest(archive) or manifest["scope"] != promotion.relative(repo, scope):
        raise link.InventoryError("historical replay belongs to another archive/scope")
    stage = repo / old["control_stage"]
    inputs = {}
    # Only these existing artifacts are used by the live Java probe. Complete
    # source/compiler controls remain sealed in the independently replayed
    # archive; do not relabel their old producer table with today's applier.
    for family in ("plan", "trial"):
        actual = {promotion.relative(repo, stage / family / p): h
                  for p, h in promotion.reference.file_hashes(stage / family).items()}
        prefix = promotion.relative(repo, stage / family) + "/"
        expected = {p: h for p, h in manifest["files"].items() if p.startswith(prefix)}
        if actual != expected:
            raise link.InventoryError("changed/incomplete historical live-probe inputs")
        inputs.update(actual)
    predecessor = repo / manifest.get("predecessor_epoch", manifest["scope"] + "/accepted_return_epoch.json")
    if predecessor.parent != scope or predecessor.name not in {"accepted_return_epoch.json", history.DECLARATION_EPOCH}:
        raise link.InventoryError("foreign historical predecessor capsule")
    for path in (stage / "game_source_gate.json", stage / "affected-library-compiler-gate/gate.json",
                 predecessor, repo / "recovery/ST.exe/export_receipt.json",
                 repo / "src/ST.exe/source_manifest.json", repo / "ghidra/ST.exe.snapshot.tsv"):
        name = promotion.relative(repo, path)
        if file_digest(path) != manifest["files"].get(name):
            raise link.InventoryError("changed predecessor acceptance/control: " + name)
        inputs[name] = file_digest(path)
    receipt = link.read_json(repo / "recovery/ST.exe/export_receipt.json")
    if receipt.get("status") != "passed" or receipt.get("program_semantic_sha256") != old["before_semantic_sha256"]:
        raise link.InventoryError("live promotion predecessor is not the accepted Program")
    for path in (archive, replay / "manifest.json", replay / "replay.json"):
        inputs[promotion.relative(repo, path)] = file_digest(path)
    for source in (Path(__file__), repo / APPLIER, repo / PUBLISHER):
        files, _ = dependency_files(source)
        inputs.update({promotion.relative(repo, p): file_digest(p) for p in files})
    values = {k: old[k] for k in ("control_stage", "before_semantic_sha256", "candidate_semantic_sha256",
                                  "plan_sha256", "trial_sha256", "game_gate_sha256", "library_gate_sha256")}
    values.update(schema=SCHEMA, status="passed_exact_live_candidate",
        project_root=promotion.relative(repo, root), project_name=project_name,
        history_archive=promotion.relative(repo, archive), history_sha256=file_digest(archive),
        history_replay=promotion.relative(repo, replay / "replay.json"), history_replay_sha256=file_digest(replay / "replay.json"),
        predecessor_epoch=promotion.relative(repo, predecessor),
        predecessor_epoch_sha256=result["predecessor_epoch_sha256"],
        predecessor_receipt="recovery/ST.exe/export_receipt.json",
        predecessor_receipt_sha256=file_digest(repo / "recovery/ST.exe/export_receipt.json"))
    return values, inputs


def prepare(repo, scope, archive, output, root, name):
    promotion.control.control.full.private.local_stage(repo, output)
    if output.exists():
        raise link.InventoryError("live promotion output already exists")
    output.mkdir()
    history.replay(repo, archive, output / "history")
    values, files = derive(repo, scope, archive, output / "history", root, name)
    link.write_tsv(output / "files.tsv", ["path", "sha256"], [dict(path=p, sha256=h) for p, h in sorted(files.items())])
    values["files_sha256"] = file_digest(output / "files.tsv")
    link.write_tsv(output / "promotion.tsv", ["key", "value"], [dict(key=k, value=v) for k, v in sorted(values.items())])
    return values


def verify_files(repo, output):
    contract = promotion.pairs(output / "promotion.tsv")
    if (contract.get("schema") != SCHEMA or contract.get("status") != "passed_exact_live_candidate" or
            contract.get("files_sha256") != file_digest(output / "files.tsv")):
        raise link.InventoryError("missing exact live parameter promotion")
    rows = link.read_tsv(output / "files.tsv")
    if not rows or len({r["path"] for r in rows}) != len(rows):
        raise link.InventoryError("empty/duplicate live promotion inputs")
    for row in rows:
        path = repo / history.safe_name(row["path"])
        if promotion.relative(repo, path) != row["path"] or file_digest(path) != row["sha256"]:
            raise link.InventoryError("changed live promotion input: " + row["path"])
    return contract


def verify_applied(repo, output, applied, reopened):
    contract = verify_files(repo, output)
    manifest, _, old = history_inputs(repo, output / "history")
    expected, files = derive(repo, repo / manifest["scope"], repo / contract["history_archive"], output / "history",
                             repo / contract["project_root"], contract["project_name"])
    expected["files_sha256"] = file_digest(output / "files.tsv")
    if expected != contract or {r["path"]: r["sha256"] for r in link.read_tsv(output / "files.tsv")} != files:
        raise link.InventoryError("live promotion no longer derives from the complete predecessor")
    trial = repo / old["control_stage"] / "trial"
    fresh = applied / "fresh-trial"
    hashes = promotion.pairs(trial / "manifest.tsv")
    if promotion.pairs(fresh / "manifest.tsv") != hashes:
        raise link.InventoryError("live rollback probe differs from the compiler-controlled candidate")
    for name, digest in hashes.items():
        if name.startswith(("before/", "after/", "abi-gate/")) and file_digest(fresh / name) != digest:
            raise link.InventoryError("changed live probe artifact: " + name)
    required = dict(schema=SCHEMA, status="applied_live_unpublished", promotion_sha256=file_digest(output / "promotion.tsv"),
        fresh_trial_sha256=file_digest(fresh / "manifest.tsv"),
        abi_gate_sha256=hashes["abi-gate/abi_regression_report.tsv"], candidate_semantic_sha256=contract["candidate_semantic_sha256"])
    if promotion.pairs(applied / "application.tsv") != required or file_digest(applied / "abi-gate/abi_regression_report.tsv") != required["abi_gate_sha256"]:
        raise link.InventoryError("live application/report differs from the exact candidate")
    for directory in (applied / "candidate-state", applied / "committed-state", reopened):
        states = list(directory.glob("*/program_semantic.sha256"))
        if len(states) != 1 or states[0].read_text().strip() != contract["candidate_semantic_sha256"]:
            raise link.InventoryError("live saved/reopened Program differs from the candidate")
    return dict(status="saved_live_candidate_unpublished", candidate_semantic_sha256=contract["candidate_semantic_sha256"],
                successor_accepted=False, windows_provider_accepted=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "verify-applied"))
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    for name in ("scope", "archive", "promotion", "project-root", "applied", "reopened"):
        parser.add_argument("--" + name, type=Path)
    parser.add_argument("--project-name")
    args = parser.parse_args()
    try:
        if args.mode == "prepare":
            result = prepare(args.repo.resolve(), args.scope.resolve(), args.archive.resolve(), args.promotion.resolve(),
                             args.project_root.resolve(), args.project_name)
        else:
            result = verify_applied(args.repo.resolve(), args.promotion.resolve(), args.applied.resolve(), args.reopened.resolve())
        print("Live parameter candidate:", result["status"])
    except (link.InventoryError, OSError, KeyError, ValueError, RuntimeError) as exc:
        parser.exit(1, f"Live parameter candidate rejected: {exc}\n")


if __name__ == "__main__":
    main()
