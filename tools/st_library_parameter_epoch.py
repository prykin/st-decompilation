#!/usr/bin/env python3
"""Accept one exact parameter successor after complete live game publication.

The original return capsule and frozen library debt are retained verbatim.
This accepts a declaration transition, not whole-library ABI/provider coverage.
"""
import argparse
from pathlib import Path

import st_library_epoch as legacy
import st_library_epoch_chain as chain
import st_library_parameter_live as live
from sttool.producers import producer_digest
from sttool.snapshot import file_digest

link = live.link
ACCEPTED = {"recovery/ST.exe/export_receipt.json", "src/ST.exe/source_manifest.json", "ghidra/ST.exe.snapshot.tsv"}


def applied_candidate(repo, promotion, applied, reopened, manifest):
    """Replay exact saved results after only the accepted publication files move."""
    contract = live.promotion.pairs(promotion / "promotion.tsv")
    if (contract.get("schema") != live.SCHEMA or contract.get("status") != "passed_exact_live_candidate" or
            contract.get("files_sha256") != file_digest(promotion / "files.tsv")):
        raise link.InventoryError("missing exact live promotion")
    rows = link.read_tsv(promotion / "files.tsv")
    if not rows or len(rows) != len({r["path"] for r in rows}):
        raise link.InventoryError("incomplete/duplicate promotion file coverage")
    for row in rows:
        name = live.history.safe_name(row["path"])
        if name in ACCEPTED:
            # These three old payloads remain in the replayed historical
            # archive. Their successors are independently checked below;
            # never exempt a tool, proof or diagnostic from exact hashing.
            if manifest["files"].get(name) != row["sha256"]:
                raise link.InventoryError("publication lost its exact predecessor binding")
        elif live.promotion.relative(repo, repo / name) != name or file_digest(repo / name) != row["sha256"]:
            raise link.InventoryError("changed application tool/control: " + name)
    fresh = applied / "fresh-trial"
    stage = repo / contract["control_stage"]
    old = live.promotion.pairs(stage / "trial/manifest.tsv")
    current = live.promotion.pairs(fresh / "manifest.tsv")
    if old != current or file_digest(stage / "trial/manifest.tsv") != contract["trial_sha256"]:
        raise link.InventoryError("live probe differs from the compiler-controlled candidate")
    for name, digest in old.items():
        if name.startswith(("before/", "after/", "abi-gate/")) and file_digest(fresh / name) != digest:
            raise link.InventoryError("changed live proof artifact")
    expected = dict(schema=live.SCHEMA, status="applied_live_unpublished",
        promotion_sha256=file_digest(promotion / "promotion.tsv"), fresh_trial_sha256=file_digest(fresh / "manifest.tsv"),
        abi_gate_sha256=old["abi-gate/abi_regression_report.tsv"], candidate_semantic_sha256=contract["candidate_semantic_sha256"])
    if (live.promotion.pairs(applied / "application.tsv") != expected or
            file_digest(applied / "abi-gate/abi_regression_report.tsv") != expected["abi_gate_sha256"]):
        raise link.InventoryError("live application lacks the exact repeated ABI gate")
    for root in (applied / "candidate-state", applied / "committed-state", reopened):
        paths = list(root.glob("*/program_semantic.sha256"))
        if len(paths) != 1 or paths[0].read_text().strip() != contract["candidate_semantic_sha256"]:
            raise link.InventoryError("saved/reopened live Program is not the exact candidate")
    return contract, fresh, stage


def publish(repo, scope, promotion, applied, reopened, compile_root, before_compile, replay):
    original = live.promotion.pairs(promotion / "promotion.tsv")
    archive = repo / original["history_archive"]
    # Do not accept a standalone 'passed' flag or an old compiler hash. Rerun
    # the original complete machine/compiler/clone controls in their own epoch.
    history_result = live.history.replay(repo, archive, replay)
    manifest = link.read_json(replay / "manifest.json")
    if (manifest["scope"] != live.promotion.relative(repo, scope) or
            history_result["archive_sha256"] != original["history_sha256"]):
        raise link.InventoryError("publication history belongs to another scope/candidate")
    contract, fresh, stage = applied_candidate(repo, promotion, applied, reopened, manifest)
    if (contract["before_semantic_sha256"] != history_result["before_semantic_sha256"] or
            contract["candidate_semantic_sha256"] != history_result["candidate_semantic_sha256"]):
        raise link.InventoryError("live candidate is disconnected from its proved predecessor")
    parent_path = scope / chain.NAME if (scope / chain.NAME).is_file() else scope / "accepted_return_epoch.json"
    parent_hash = file_digest(parent_path)
    if parent_hash != history_result["predecessor_epoch_sha256"]:
        raise link.InventoryError("accepted predecessor changed before publication")
    parent = link.read_json(parent_path)
    if parent.get("candidate_program") != contract["before_semantic_sha256"]:
        raise link.InventoryError("declaration transition does not continue the accepted Program")
    if parent_path.name == chain.NAME:
        chain.ancestry(scope, parent)
    elif parent.get("schema") != chain.legacy.SCHEMA or parent.get("status") != "accepted_return_only":
        raise link.InventoryError("unaccepted predecessor epoch")
    proposals = link.read_tsv(stage / "plan/proposals.tsv")
    # Recheck the all-Program ABI delta with the current strict parameter gate,
    # independently of the archived verifier's compiler comparison.
    live.promotion.control.control.full.parameters.gate(
        link.read_tsv(fresh / "before/abi.tsv"), link.read_tsv(fresh / "after/abi.tsv"), proposals)
    receipt, tus = legacy.accepted_game(repo, compile_root, before_compile,
        manifest["files"]["src/ST.exe/source_manifest.json"])
    if receipt["program_semantic_sha256"] != contract["candidate_semantic_sha256"]:
        raise link.InventoryError("accepted export is not the saved parameter candidate")
    for layer, files in parent["frozen_controls"].items():
        chain.check_files(scope / layer / "baseline", files)
    functions = [{r["address"]: r for r in link.read_tsv(fresh / phase / "functions.tsv")}
                 for phase in ("before", "after")]
    if functions[0].keys() != functions[1].keys():
        raise link.InventoryError("parameter function-signature coverage changed")
    signatures = {a: {p: {k: f[a][k] for k in chain.legacy.SIGNATURE_KEYS} for p, f in zip(("before", "after"), functions)}
                  for a in functions[0] if any(functions[0][a][k] != functions[1][a][k] for k in chain.legacy.SIGNATURE_KEYS)}
    if set(signatures) - {r["function"] for r in proposals}:
        raise link.InventoryError("unproposed source signature changed")
    result = {k: parent.get(k) for k in chain.INHERITED}
    result.update(schema=chain.SCHEMA, status="accepted_parameter_transition",
        library_abi_accepted=False, windows_provider_accepted=False,
        predecessor_epoch=("accepted_declaration_epochs/" + parent_hash + ".json" if parent_path.name == chain.NAME else parent_path.name),
        predecessor_epoch_sha256=parent_hash, predecessor_program=parent["candidate_program"],
        candidate_program=contract["candidate_semantic_sha256"],
        parameters=parent.get("parameters", []) + proposals, parameter_transition=proposals,
        parameter_signature_transitions=signatures,
        signature_transitions=chain.compose_signatures(parent["signature_transitions"], signatures),
        history_archive_sha256=file_digest(archive), history_replay_sha256=file_digest(replay / "replay.json"),
        promotion_sha256=file_digest(promotion / "promotion.tsv"), applied_sha256=file_digest(applied / "application.tsv"),
        trial_sha256=contract["trial_sha256"], game_trial_gate_sha256=contract["game_gate_sha256"],
        library_trial_gate_sha256=contract["library_gate_sha256"],
        warning_inclusive_game_tus=tus,
        accepted_receipt_sha256=file_digest(repo / "recovery/ST.exe/export_receipt.json"),
        accepted_source_sha256=file_digest(repo / "src/ST.exe/source_manifest.json"),
        accepted_snapshot_sha256=file_digest(repo / "ghidra/ST.exe.snapshot.tsv"),
        game_compile_controls={phase: {name: file_digest(root / name) for name in ("summary.json", "issues.jsonl")}
                               for phase, root in (("before", before_compile), ("after", compile_root))},
        validation_sha256=producer_digest(Path(chain.__file__)), producer_sha256=producer_digest(Path(__file__)),
        reason="exact saved/reopened parameter delta; complete historical proof replay and fresh game/export/snapshot acceptance; inherited frozen library debt is not rebased")
    if parent_path.name == chain.NAME:
        retained = scope / result["predecessor_epoch"]
        if retained.exists() and file_digest(retained) != parent_hash:
            raise link.InventoryError("changed immutable predecessor capsule")
        retained.parent.mkdir(parents=True, exist_ok=True)
        if not retained.exists():
            retained.write_bytes(parent_path.read_bytes())
    chain.ancestry(scope, result)
    link.write_json(scope / chain.NAME, result)
    chain.validated_epoch(repo, scope)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    for name in ("scope", "promotion", "applied", "reopened", "game-compile", "prior-game-compile", "replay"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        result = publish(args.repo.resolve(), args.scope.resolve(), args.promotion.resolve(), args.applied.resolve(),
            args.reopened.resolve(), args.game_compile.resolve(), args.prior_game_compile.resolve(), args.replay.resolve())
        print("Library declaration epoch:", result["status"])
    except (link.InventoryError, OSError, KeyError, ValueError, RuntimeError) as exc:
        parser.exit(1, f"Library declaration epoch rejected: {exc}\n")


if __name__ == "__main__":
    main()
