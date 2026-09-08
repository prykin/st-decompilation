"""Consume composed declaration epochs without rewriting return-only ancestry.

This module is a small input contract, never an inference or publication tool.
The historical return reader stays unchanged so its existing capsule remains
valid until an independently accepted successor is actually published.
"""
from pathlib import Path
import re

import st_library_epoch_guard as legacy
from sttool.artifacts import InventoryError, read_json, read_tsv
from sttool.artifact_inventory import check_files
from sttool.producers import producer_digest
from sttool.snapshot import file_digest

SCHEMA = "st-library-accepted-declaration-epoch-v1"
NAME = "accepted_declaration_epoch.json"
INHERITED = ("predecessor_reference", "frozen_controls", "returns",
             "compiler_control_extent_transitions", "compiler_control_storage_transitions",
             "compiler_control_output_transitions", "compiler_control_argument_transitions",
             "compiler_control_word_alias_transitions")


def epoch_binding(scope):
    path = scope / NAME
    return file_digest(path) if path.is_file() else legacy.epoch_binding(scope)


def compose_signatures(prior, following):
    result = {address: dict(delta) for address, delta in prior.items()}
    for address, delta in following.items():
        if (set(delta) != {"before", "after"} or
                any(set(delta[p]) != legacy.SIGNATURE_KEYS for p in ("before", "after"))):
            raise InventoryError("declaration transition may not change debt or unrelated member fields")
        if address in result:
            if result[address]["after"] != delta["before"]:
                raise InventoryError("disconnected signature transition ancestry")
            result[address] = dict(before=result[address]["before"], after=delta["after"])
        else:
            result[address] = delta
    return result


def ancestry(scope, data, seen=None):
    seen = set() if seen is None else seen
    if data.get("schema") != SCHEMA or data.get("status") != "accepted_parameter_transition":
        raise InventoryError("unsupported declaration epoch")
    path, digest = data.get("predecessor_epoch", ""), data.get("predecessor_epoch_sha256", "")
    if not re.fullmatch(r"[0-9a-f]{64}", digest) or digest in seen:
        raise InventoryError("missing or cyclic epoch ancestry")
    if path not in {"accepted_return_epoch.json", "accepted_declaration_epochs/" + digest + ".json"}:
        raise InventoryError("foreign declaration predecessor path")
    parent = scope / path
    if parent.is_symlink() or not parent.resolve().is_relative_to(scope.resolve()) or file_digest(parent) != digest:
        raise InventoryError("changed declaration predecessor")
    previous = read_json(parent)
    if previous.get("schema") == SCHEMA:
        ancestry(scope, previous, seen | {digest})
    elif previous.get("schema") != legacy.SCHEMA or previous.get("status") != "accepted_return_only":
        raise InventoryError("declaration ancestry does not end at an accepted return epoch")
    if (data.get("predecessor_program") != previous.get("candidate_program") or
            data.get("candidate_program") == data.get("predecessor_program") or
            any(data.get(k) != previous.get(k) for k in INHERITED) or
            data.get("library_abi_accepted") is not False or data.get("windows_provider_accepted") is not False):
        raise InventoryError("declaration transition changed inherited acceptance or overclaimed scope")
    added = data.get("parameter_transition", [])
    old = previous.get("parameters", [])
    keys = [(r["function"], r["ordinal"]) for r in old + added]
    if (not added or len(keys) != len(set(keys)) or data.get("parameters") != old + added or
            any(r.get("status") != "proposed" or r.get("proposed_parameter_type") != "/void *" for r in added)):
        raise InventoryError("unsupported, duplicate or invented parameter transition")
    signatures = data.get("parameter_signature_transitions", {})
    if set(signatures) - {r["function"] for r in added} or data.get("signature_transitions") != compose_signatures(
            previous["signature_transitions"], signatures):
        raise InventoryError("signature chain differs from the exact parameter proposal set")
    return previous


def validated_epoch(repo, scope):
    path = scope / NAME
    if not path.is_file():
        return legacy.validated_epoch(repo, scope)
    data = read_json(path)
    ancestry(scope, data)
    receipt = read_json(repo / "recovery/ST.exe/export_receipt.json")
    if (data.get("validation_sha256") != producer_digest(Path(__file__)) or
            receipt.get("status") != "passed" or data.get("candidate_program") != receipt.get("program_semantic_sha256") or
            any(data.get(key) != file_digest(repo / name) for key, name in (
                ("accepted_receipt_sha256", "recovery/ST.exe/export_receipt.json"),
                ("accepted_source_sha256", "src/ST.exe/source_manifest.json"),
                ("accepted_snapshot_sha256", "ghidra/ST.exe.snapshot.tsv")))):
        raise InventoryError("stale accepted declaration epoch; no baseline migration authorized")
    return data


def retain_frozen_baseline(repo, scope, layer, old_reference, baseline, current_raw, prior_epoch=""):
    data = validated_epoch(repo, scope)
    if data is None:
        return False
    if read_json(current_raw / "reference_manifest.json").get("binding", {}).get("program_semantic_sha256") != data["candidate_program"]:
        raise InventoryError("library reference does not belong to the accepted declaration epoch")
    check_files(baseline, data["frozen_controls"][layer])
    return True


def signature_control(scope, layer, members, repo=None):
    repo = repo or Path(__file__).resolve().parents[1]
    if not (scope / NAME).is_file():
        return legacy.signature_control(scope, layer, members, repo)
    data = validated_epoch(repo, scope)
    check_files(scope / layer / "baseline", data["frozen_controls"][layer])
    raw = repo / "decomp/ST.exe/libraries" / scope.relative_to(repo / "recovery/ST.exe/libraries")
    current = {r["address"]: r for r in read_tsv(raw / "functions.tsv")}
    proposed = {r["function"] for r in data["returns"] + data["parameters"]}
    if set(data["signature_transitions"]) - proposed:
        raise InventoryError("unproposed accepted signature transition")
    result = []
    for member in members:
        row = dict(member)
        delta = data["signature_transitions"].get(row["address"])
        if delta:
            compose_signatures({}, {row["address"]: delta})
            if any(row.get(k) != v for k, v in delta["before"].items()) or any(
                    current[row["address"]].get(k) != v for k, v in delta["after"].items()):
                raise InventoryError("frozen/current signature differs from the accepted chain")
            row.update(delta["after"])
        result.append(row)
    return result
