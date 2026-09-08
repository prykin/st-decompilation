#!/usr/bin/env python3
"""Bind a proved shared-parameter candidate for exact application in a clone.

No Ghidra mutation is performed here. Compiler comparison is necessary, not
whole-library ABI/provider acceptance. The authoritative project is excluded.
"""
import argparse
from pathlib import Path

import st_library_parameter_control as control
import st_library_reference as reference
import st_link_surface as link
from sttool.producers import dependency_files
from sttool.snapshot import file_digest, verified

SCHEMA = "st-library-parameter-clone-promotion-v1"
APPLIER = "scripts/STLibraryParameterApplier.java"
ROOTS = ("plan", "trial", "full-source", "game-before-source", "game-after-source",
         "game-before-compiler", "game-after-compiler", "library-before-source", "library-after-source",
         "affected-library-compiler-gate", "phase-input-facts")
FILES = ("game_source_gate.json", "affected_compiler_coverage.tsv", "affected_compiler_coverage.json",
         "corpus_presentation_gate.json")


def pairs(path):
    rows = link.read_tsv(path)
    values = {r["key"]: r["value"] for r in rows}
    if len(rows) != len(values):
        raise link.InventoryError("duplicate promotion/trial binding")
    return values


def relative(repo, path):
    path = Path(path)
    if path.is_symlink() or not path.resolve().is_relative_to(repo.resolve()):
        raise link.InventoryError("promotion input escaped the local repository")
    return path.resolve().relative_to(repo.resolve()).as_posix()


def clone_target(repo, root):
    root = Path(root).resolve()
    allowed = (repo / "proj/parameter-trials").resolve()
    if root == allowed or not root.is_relative_to(allowed):
        raise link.InventoryError("parameter promotion is restricted to a dedicated temporary project")
    return root


@verified
def derive(repo, scope, stage, clone_root):
    clone_root = clone_target(repo, clone_root)
    control.verify(repo, scope, stage)
    trial = pairs(stage / "trial/manifest.tsv")
    plan = pairs(stage / "plan/binding.tsv")
    if (trial["schema"] != "st-library-parameter-trial-v1" or trial["rollback_verified"] != "true" or
            trial["persistent_application"] != "false" or trial["datatype_definitions_unchanged"] != "true"):
        raise link.InventoryError("parameter promotion requires the complete rolled-back candidate")
    inputs = {}
    for name in ROOTS:
        root = stage / name
        files = reference.file_hashes(root)
        if not files:
            raise link.InventoryError("empty promotion input family: " + name)
        inputs.update({relative(repo, root / p): h for p, h in files.items()})
    for name in FILES:
        inputs[relative(repo, stage / name)] = link.sha(stage / name)
    resume = stage / "compiler_resume.json"
    if resume.exists():
        inputs[relative(repo, resume)] = link.sha(resume)
        old_tools = repo / link.read_json(resume)["baseline_tools"]
        files, _ = dependency_files(old_tools / "st_library_parameter_compile.py")
        inputs.update({relative(repo, p): file_digest(p) for p in files})
    # Raw hashes are understood by Java; the Python verifier already checks
    # the transitive producer identities and independently replays all proofs.
    for source in (Path(__file__), repo / APPLIER):
        files, _ = dependency_files(source)
        inputs.update({relative(repo, p): file_digest(p) for p in files})
    values = dict(schema=SCHEMA, status="passed_clone_only", project_root=relative(repo, clone_root),
        project_name="candidate", control_stage=relative(repo, stage),
        before_semantic_sha256=plan["program_semantic_sha256"],
        candidate_semantic_sha256=trial["candidate_semantic_sha256"],
        plan_sha256=link.sha(stage / "plan/binding.tsv"),
        trial_sha256=link.sha(stage / "trial/manifest.tsv"),
        game_gate_sha256=link.sha(stage / "game_source_gate.json"),
        library_gate_sha256=link.sha(stage / "affected-library-compiler-gate/gate.json"))
    return values, inputs


def promote(repo, scope, stage, clone_root, output):
    control.control.full.private.local_stage(repo, output)
    if output.exists():
        raise link.InventoryError("promotion output already exists; retain the prior attempt")
    values, inputs = derive(repo, scope, stage, clone_root)
    output.mkdir(parents=True)
    link.write_tsv(output / "files.tsv", ["path", "sha256"],
                   [dict(path=p, sha256=h) for p, h in sorted(inputs.items())])
    values["files_sha256"] = link.sha(output / "files.tsv")
    link.write_tsv(output / "promotion.tsv", ["key", "value"],
                   [dict(key=k, value=v) for k, v in sorted(values.items())])
    return values


@verified
def verify_promotion(repo, scope, output):
    control.control.full.private.local_stage(repo, output)
    values = pairs(output / "promotion.tsv")
    expected, files = derive(repo, scope, repo / values["control_stage"], repo / values["project_root"])
    rows = link.read_tsv(output / "files.tsv")
    actual = {r["path"]: r["sha256"] for r in rows}
    expected["files_sha256"] = link.sha(output / "files.tsv")
    if values != expected or len(actual) != len(rows) or actual != files:
        raise link.InventoryError("stale, incomplete or changed parameter promotion")
    return values


@verified
def verify_applied(repo, scope, promotion, applied, reopened):
    expected = verify_promotion(repo, scope, promotion)
    prior = repo / expected["control_stage"] / "trial"
    fresh = applied / "fresh-trial"
    control.control.full.parameters.verify_trial(repo, scope, prior.parent / "plan", fresh)
    if pairs(fresh / "manifest.tsv") != pairs(prior / "manifest.tsv"):
        raise link.InventoryError("fresh clone probe differs from the exact passed candidate")
    actual = pairs(applied / "application.tsv")
    required = dict(schema=SCHEMA, status="applied_clone_only",
        promotion_sha256=link.sha(promotion / "promotion.tsv"),
        fresh_trial_sha256=link.sha(fresh / "manifest.tsv"),
        abi_gate_sha256=link.sha(applied / "abi-gate/abi_regression_report.tsv"),
        candidate_semantic_sha256=expected["candidate_semantic_sha256"])
    if actual != required or required["abi_gate_sha256"] != pairs(prior / "manifest.tsv")["abi-gate/abi_regression_report.tsv"]:
        raise link.InventoryError("clone application did not retain its exact promotion")
    for root in (applied / "candidate-state", applied / "committed-state", reopened):
        paths = list(root.glob("*/program_semantic.sha256"))
        if len(paths) != 1 or paths[0].read_text().strip() != expected["candidate_semantic_sha256"]:
            raise link.InventoryError("saved/reopened clone differs from the proved candidate")
    return dict(status="passed", result="saved_and_reopened_clone_only", canonical_program_changed=False,
                candidate_semantic_sha256=expected["candidate_semantic_sha256"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("promote", "verify", "verify-applied"))
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--promotion", type=Path, required=True)
    parser.add_argument("--stage", type=Path)
    parser.add_argument("--clone-root", type=Path)
    parser.add_argument("--applied", type=Path)
    parser.add_argument("--reopened", type=Path)
    args = parser.parse_args()
    try:
        repo, scope, promotion = args.repo.resolve(), args.scope.resolve(), args.promotion.resolve()
        if args.mode == "promote":
            if args.stage is None or args.clone_root is None:
                raise ValueError("promote requires --stage and --clone-root")
            result = promote(repo, scope, args.stage.resolve(), args.clone_root.resolve(), promotion)
        elif args.mode == "verify":
            result = verify_promotion(repo, scope, promotion)
        else:
            if args.applied is None or args.reopened is None:
                raise ValueError("verify-applied requires --applied and --reopened")
            result = verify_applied(repo, scope, promotion, args.applied.resolve(), args.reopened.resolve())
        print("Parameter clone control:", result["status"])
    except (link.InventoryError, ValueError, KeyError, OSError, RuntimeError) as exc:
        parser.exit(1, f"Parameter clone control rejected: {exc}\n")


if __name__ == "__main__":
    main()
