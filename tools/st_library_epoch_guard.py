"""Consumption contract for an accepted return epoch, not a proposal publisher.

Keep the source writer independent of trial orchestration and boundary planning.
An accepted transition is bound to its Program and exact frozen controls; a
later publisher change is not a new semantic epoch or a new compiler baseline.
"""
from pathlib import Path

from sttool.artifacts import InventoryError, read_json, read_tsv
from sttool.artifact_inventory import check_files
from sttool.producers import producer_digest
from sttool.snapshot import file_digest

SCHEMA = "st-library-accepted-return-epoch-v1"
SIGNATURE_KEYS = {"listing_signature", "decompiler_signature", "signature_source"}


def epoch_binding(scope):
    capsule = scope / "accepted_return_epoch.json"
    return file_digest(capsule) if capsule.is_file() else ""


def validated_epoch(repo, scope):
    capsule = scope / "accepted_return_epoch.json"
    if not capsule.is_file():
        return None
    data = read_json(capsule)
    receipt = read_json(repo / "recovery/ST.exe/export_receipt.json")
    if (data.get("schema") != SCHEMA or data.get("status") != "accepted_return_only" or
            data.get("validation_sha256") != producer_digest(Path(__file__)) or
            data.get("candidate_program") != receipt.get("program_semantic_sha256") or
            data.get("accepted_receipt_sha256") != file_digest(repo / "recovery/ST.exe/export_receipt.json") or
            data.get("accepted_source_sha256") != file_digest(repo / "src/ST.exe/source_manifest.json") or
            data.get("accepted_snapshot_sha256") != file_digest(repo / "ghidra/ST.exe.snapshot.tsv")):
        raise InventoryError("stale accepted return epoch; no baseline migration authorized")
    return data


def retain_frozen_baseline(repo, scope, layer, old_reference, baseline, current_raw, prior_epoch=""):
    """Retain only the exact sealed predecessor debt, never replace it.

    Intermediate report/capsule hashes may change during a producer revalidation.
    Their ancestry is not needed to retain byte-identical original controls:
    every baseline file and the current candidate Program are checked below.
    The historical parameters remain only for caller API compatibility.
    """
    data = validated_epoch(repo, scope)
    if data is None:
        return False
    raw = read_json(current_raw / "reference_manifest.json")
    if raw.get("binding", {}).get("program_semantic_sha256") != data["candidate_program"]:
        raise InventoryError("reference does not belong to the accepted return epoch")
    check_files(baseline, data["frozen_controls"][layer])
    return True


def signature_control(scope, layer, members, repo=None):
    """Replay only the exact accepted signature delta; keep all debt counts."""
    repo = repo or Path(__file__).resolve().parents[1]
    data = validated_epoch(repo, scope)
    if data is None:
        return members
    check_files(scope / layer / "baseline", data["frozen_controls"][layer])
    raw = repo / "decomp/ST.exe/libraries" / scope.relative_to(repo / "recovery/ST.exe/libraries")
    current = {r["address"]: r for r in read_tsv(raw / "functions.tsv")}
    proposed = {r["function"] for r in data["returns"]}
    if set(data["signature_transitions"]) - proposed:
        raise InventoryError("unproposed accepted signature transition")
    result = []
    for member in members:
        row = dict(member)
        delta = data["signature_transitions"].get(row["address"])
        if delta:
            if (set(delta) != {"before", "after"} or set(delta["before"]) != SIGNATURE_KEYS or
                    set(delta["after"]) != SIGNATURE_KEYS):
                raise InventoryError("signature transition may not change debt counts or arbitrary fields")
            if any(row[k] != value for k, value in delta["before"].items()):
                raise InventoryError("frozen signature does not match accepted predecessor")
            if any(current[row["address"]][k] != value for k, value in delta["after"].items()):
                raise InventoryError("signature transition differs from fresh accepted reference")
            row.update(delta["after"])
        result.append(row)
    return result
