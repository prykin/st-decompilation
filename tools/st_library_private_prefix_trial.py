#!/usr/bin/env python3
"""Plan a rollback-only attachment probe from sealed failure-time High facts.

The accepted Program and coupled candidate semantic hashes are both required.
A historical failed receipt is diagnostic input, never export/source acceptance.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import tempfile
import shutil

import st_library_private_prefixes as prefixes
import st_library_private_transports as transports
import st_library_private_parameter_trial as private
import st_library_private_source_trial as source
import st_library_reference as reference
import st_library_scope as scope
import st_library_return_trial as trials
import st_link_surface as link
from sttool.snapshot import verified

SCHEMA = "st-library-private-prefix-trial-v1"
TOOLS = private.TOOLS + ("tools/st_library_private_prefix_trial.py", "tools/st_library_private_prefixes.py",
                         "scripts/STLibraryPrivatePrefixTrial.java", "scripts/STLibraryPrivatePrefixSourceTrial.java")
FILES = ("prefix_records.tsv", "prefix_fields.tsv", "prefix_locals.tsv", "prefix_proofs.json", "prefix_binding.tsv")
SOURCE_FILES = ("source_files.tsv", "source_binding.tsv")


def mapping(path):
    rows = link.read_tsv(path)
    result = {r["key"]: r["value"] for r in rows}
    if len(result) != len(rows):
        raise link.InventoryError("duplicate binding: " + path.name)
    return result


def rejected_facts(repo, rejected):
    private.local_stage(repo, rejected)
    root = rejected / "full-source"
    inventory = link.read_tsv(root / "files.tsv")
    expected = {r["path"]: r["sha256"] for r in inventory}
    if not expected or len(expected) != len(inventory):
        raise link.InventoryError("no exact rejected-export inventory")
    reference.check_files(root, expected, ("files.tsv",))
    high = root / "rejected-high"
    manifest = mapping(high / "manifest.tsv")
    if (manifest.pop("schema", None) != "st-rejected-library-high-v1" or
            manifest.pop("status", None) != "diagnostic_only_not_accepted" or
            manifest.pop("source_binding_sha256", None) != link.sha(rejected / "plan/source_binding.tsv")):
        raise link.InventoryError("no sealed failure-time High capture")
    reference.check_files(high, manifest, ("manifest.tsv",))
    accepted = link.read_json(repo / "recovery/ST.exe/export_receipt.json")
    before = link.read_json(root / "before/recovery/ST.exe/export_receipt.json")
    after = link.read_json(root / "after/recovery/ST.exe/export_receipt.json")
    restored = (rejected / "refused-state/ST.exe/program_semantic.sha256").read_text().strip()
    candidate = (high / "state/ST.exe/program_semantic.sha256").read_text().strip()
    if (accepted.get("status") != "passed" or before.get("status") != "passed" or
            after.get("status") != "failed" or not after.get("hard_regression_count") or
            before.get("program_semantic_sha256") != accepted["program_semantic_sha256"] or
            restored != accepted["program_semantic_sha256"] or candidate != after.get("program_semantic_sha256") or
            link.sha(root / "before/decomp/ST.exe/manifest.json") != link.sha(repo / "decomp/ST.exe/manifest.json") or
            after.get("current_manifest_sha256") != link.sha(root / "after/decomp/ST.exe/manifest.json")):
        raise link.InventoryError("failure capture has no exact accepted/coupled/rollback Program chain")
    return high, candidate


def records(proofs, tokens):
    markup = defaultdict(lambda: defaultdict(list))
    for row in tokens:
        if row["variable"] and row["node"]:
            markup[row["function"]][row["variable"]].append(row)
    result, fields, locals_ = [], [], []
    owners = Counter(p["function"] for p in proofs)
    for proof in proofs:
        address = proof["function"]
        if len(proof["seeds"]) != 1 or owners[address] != 1:
            continue
        transport = proof.get("kind") == "image_transport"
        root_node = proof["root"] if transport else proof["phi"]
        anchor = proof["seeds"][0][1] if transport else min(a for a, _ in proof["links"])
        identity = ("PrivateTransport_" if transport else "PrivatePrefix_") + address + "_" + anchor
        path = "/SubmarineTitans/Recovered/LibraryPrivate/" + identity
        candidates, loop_observed = [], False
        for name, uses in sorted(markup[address].items()):
            nodes = {r["node"] for r in uses}
            types = {r["type"] for r in uses}
            if not nodes <= set(proof["nodes"]) or len(types) != 1:
                continue
            # Nominal records/imported pointers are outside this private
            # diagnostic attachment. This filter is protection, not evidence.
            if next(iter(types)) not in {"/short *", "/ushort *", "/int *", "/uint *", "/undefined4 *", "/void *"}:
                continue
            loop_observed |= root_node in nodes
            # The image load can disappear even from normalized High. Bind
            # the same completely proved lifetime at one of its own physical
            # recursive LOADs, never at a synthetic branch COPY. This is not
            # whole-local typing from a late use: every instance and every
            # origin/use of the complete loop family is checked separately.
            matches = ([(anchor, root_node)] if root_node in nodes else []) if transport else [
                (a, n) for a, n in proof["links"] if n in nodes]
            if not matches:
                continue
            machine_anchor, node = min(matches)
            kind = "image_word" if transport else "link_word"
            candidates.append(dict(function=address, record=path, variable=name,
                expected_type=next(iter(types)), node=min(nodes), proof_nodes="|".join(proof["nodes"]),
                binding_anchor=machine_anchor, binding_node=node, kind=kind,
                image=proof["image"],
                role="image_transport" if transport else "loop_carried" if root_node in nodes else "saved_link",
                new_name=("private_transport_" if transport else "private_prefix_") + machine_anchor.lower(),
                proposed_type=path + " *", status="trial_only"))
        # A synthetic loop COPY may have no surviving physical definition.
        # It need not get a fabricated Listing local: an attached recursive
        # LOAD can propagate to it. The verifier still requires *every*
        # rendered member of the complete family to have this exact view.
        if not candidates or not loop_observed:
            continue
        result.append(dict(function=address, path=path, name=identity, extent=proof["extent"],
                           image=proof["image"], phi=root_node,
                           kind="image_transport" if transport else "recursive_prefix", status="trial_only"))
        fields.extend(dict(record=path, offset=o, width=w, kind=k,
                           name=f"field_{o:04X}") for o, w, k in proof["fields"])
        locals_.extend(candidates)
    return result, fields, locals_


def plan(repo, parent, output, neutral, rejected, full_source=False, *, check_space=True):
    high, semantic = rejected_facts(repo, rejected)
    private.plan(repo, parent, output, neutral)
    proof = prefixes.derive(link.read_tsv(parent / "boundary_audit/machine/instructions.tsv"),
        link.read_tsv(high / "high_ops.tsv"), link.read_json(repo / "decomp/ST.exe/memory_map.json"))
    proof += transports.derive(link.read_tsv(parent / "boundary_audit/machine/instructions.tsv"),
        link.read_tsv(high / "high_ops.tsv"), link.read_json(repo / "decomp/ST.exe/memory_map.json"),
        transports.regressed_functions(rejected))
    recs, fields, locals_ = records(proof, link.read_tsv(high / "tokens.tsv"))
    selected = {r["address"] for r in link.read_tsv(output / "functions.tsv")}
    if not recs or any(r["function"] not in selected for r in recs):
        raise link.InventoryError("no closed prefix in the exact coupled private inspection")
    for name, rows in (("prefix_records.tsv", recs), ("prefix_fields.tsv", fields), ("prefix_locals.tsv", locals_)):
        link.write_tsv(output / name, list(rows[0]), rows)
    link.write_json(output / "prefix_proofs.json", proof)
    binding = dict(schema=SCHEMA, mode="rollback_only_full_source_probe" if full_source else "rollback_only_attachment_probe",
        private_plan_sha256=link.sha(output / "binding.tsv"),
        coupled_semantic_sha256=semantic, rejected_control=rejected.relative_to(repo).as_posix(),
        rejected_high_sha256=link.sha(high / "manifest.tsv"), rejected_files_sha256=link.sha(rejected / "full-source/files.tsv"))
    binding.update({name: link.sha(output / name) for name in FILES if name != "prefix_binding.tsv"})
    binding.update(trials.tool_bindings(repo, TOOLS))
    link.write_tsv(output / "prefix_binding.tsv", ["key", "value"], [dict(key=k, value=v) for k, v in sorted(binding.items())])
    if full_source:
        source.source_binding(repo, output)
        corpus_size = sum(p.stat().st_size for p in (repo / "decomp/ST.exe").rglob("*") if p.is_file())
        if check_space and shutil.disk_usage(repo).free < 3 * corpus_size + 512 * 1024 * 1024:
            raise link.InventoryError("insufficient space for full private-prefix corpus controls")
    return recs, locals_


@verified
def verify_plan(repo, parent, output):
    binding, base = mapping(output / "prefix_binding.tsv"), mapping(output / "binding.tsv")
    full_source = binding["mode"] == "rollback_only_full_source_probe"
    with tempfile.TemporaryDirectory(prefix="st-private-prefix-plan-") as temporary:
        expected = Path(temporary)
        result = plan(repo, parent, expected, private.local_stage(repo, repo / base["neutral_control"]),
                      private.local_stage(repo, repo / binding["rejected_control"]), full_source, check_space=False)
        for name in (*private.FILES, *FILES, *(SOURCE_FILES if full_source else ())):
            if link.sha(expected / name) != link.sha(output / name):
                raise link.InventoryError("private prefix plan no longer replays: " + name)
    return result


def canonical(proof):
    return dict(function=proof["function"], image=proof["image"], fields=proof["fields"], extent=proof["extent"],
                seeds=sorted(s[1:] for s in proof["seeds"]), links=sorted(a for a, _ in proof.get("links", [])),
                accesses=proof["accesses"], calls=proof["calls"])


@verified
def verify_trial(repo, parent, plan_root, candidate):
    verify_plan(repo, parent, plan_root)
    private.local_stage(repo, candidate)
    manifest = mapping(candidate / "manifest.tsv")
    if (manifest.pop("schema", None) != "st-library-private-prefix-probe-v1" or
            manifest.pop("status", None) != "attachment_only_no_abi_or_compiler_acceptance" or
            manifest.pop("prefix_plan_sha256", None) != link.sha(plan_root / "prefix_binding.tsv")):
        raise link.InventoryError("no exact completed attachment probe")
    reference.check_files(candidate, manifest, ("manifest.tsv",))
    base, binding = mapping(plan_root / "binding.tsv"), mapping(plan_root / "prefix_binding.tsv")
    for name, expected in (("before-state", base["program_semantic_sha256"]),
                           ("restored-state", base["program_semantic_sha256"]),
                           ("coupled-state", binding["coupled_semantic_sha256"])):
        if (candidate / name / "ST.exe/program_semantic.sha256").read_text().strip() != expected:
            raise link.InventoryError("private prefix semantic control mismatch")
    instructions = link.read_tsv(parent / "boundary_audit/machine/instructions.tsv")
    blocks = link.read_json(repo / "decomp/ST.exe/memory_map.json")
    records_ = link.read_tsv(plan_root / "prefix_records.tsv")
    selected = {r["function"] for r in records_}
    expected = sorted((canonical(p) for p in link.read_json(plan_root / "prefix_proofs.json") if p["function"] in selected), key=lambda p: p["function"])
    for phase in ("before-prefix", "after-prefix"):
        proofs = prefixes.derive(instructions, link.read_tsv(candidate / phase / "high_ops.tsv"), blocks)
        proofs += transports.derive(instructions, link.read_tsv(candidate / phase / "high_ops.tsv"), blocks,
            {r["function"] for r in records_ if r["kind"] == "image_transport"})
        actual = sorted(map(canonical, proofs), key=lambda p: p["function"])
        # JSON lists and in-memory tuples are representation-equivalent here.
        import json
        if json.dumps(actual, sort_keys=True) != json.dumps(expected, sort_keys=True):
            raise link.InventoryError("fresh prefix graph differs from complete machine-use proof: " + phase)
        if phase == "after-prefix":
            tokens = link.read_tsv(candidate / phase / "tokens.tsv")
            proved = {p["function"]: set(p["nodes"]) for p in proofs}
            proposed_types = {r["function"]: r["path"] + " *" for r in records_}
            for token in tokens:
                if (token["variable"] and token["node"] in proved.get(token["function"], set()) and
                        token["type"] != proposed_types[token["function"]]):
                    raise link.InventoryError("one recursive lifetime still has a conflicting pointee")
            for local in link.read_tsv(plan_root / "prefix_locals.tsv"):
                uses = [r for r in tokens if r["function"] == local["function"] and r["variable"] == local["new_name"] and r["node"]]
                if (not uses or {r["type"] for r in uses} != {local["proposed_type"]} or
                        not {r["node"] for r in uses} <= proved.get(local["function"], set())):
                    raise link.InventoryError("private prefix lost exact whole-lifetime reattachment")
    return len(records_)


def verify_source_controls(repo, plan_root, candidate):
    root = candidate.parent / "full-source"
    rows = link.read_tsv(root / "files.tsv")
    expected = {r["path"]: r["sha256"] for r in rows}
    if not expected or len(expected) != len(rows):
        raise link.InventoryError("missing/duplicate full private-prefix corpus inventory")
    reference.check_files(root, expected, ("files.tsv",))
    abi = link.read_tsv(candidate / "abi-gate/abi_regression_report.tsv")
    if not abi or any(r["severity"] == "error" for r in abi):
        raise link.InventoryError("existing ABI fixture gate rejected private-prefix candidate")
    semantic = dict(before=mapping(plan_root / "binding.tsv")["program_semantic_sha256"],
        after=(candidate / "candidate-state/ST.exe/program_semantic.sha256").read_text().strip())
    for phase in ("before", "after"):
        receipt = link.read_json(root / phase / "recovery/ST.exe/export_receipt.json")
        if (receipt.get("status") != "passed" or receipt.get("program_semantic_sha256") != semantic[phase] or
                receipt.get("current_manifest_sha256") != link.sha(root / phase / "decomp/ST.exe/manifest.json")):
            raise link.InventoryError("private-prefix export is not a genuine passed phase receipt")
    return source.compile_game_controls(repo, candidate.parent, semantic)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("plan", "verify-plan", "verify"))
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--neutral-control", type=Path)
    parser.add_argument("--rejected", type=Path)
    parser.add_argument("--trial", type=Path)
    parser.add_argument("--full-source", action="store_true")
    args = parser.parse_args()
    try:
        repo, parent, output = args.repo.resolve(), args.scope.resolve(), args.plan.resolve()
        private.local_stage(repo, output)
        if args.mode == "plan":
            if args.neutral_control is None or args.rejected is None:
                raise ValueError("plan requires both sealed controls")
            recs, locals_ = plan(repo, parent, output, args.neutral_control.resolve(), args.rejected.resolve(), args.full_source)
        elif args.mode == "verify-plan":
            recs, locals_ = verify_plan(repo, parent, output)
        else:
            if args.trial is None:
                raise ValueError("verify requires --trial")
            count = verify_trial(repo, parent, output, args.trial.resolve())
            if mapping(output / "prefix_binding.tsv")["mode"] == "rollback_only_full_source_probe":
                candidate = args.trial.resolve()
                try:
                    compiled = verify_source_controls(repo, output, candidate)
                except (link.InventoryError, ValueError, OSError, RuntimeError) as failure:
                    link.write_json(candidate.parent / "game_source_gate.json", dict(schema=SCHEMA,
                        status="rejected", reason=str(failure), abi_accepted=False, persistent_application=False,
                        library_compiler_checked=False, trial_sha256=link.sha(candidate / "manifest.tsv")))
                    raise
                link.write_json(candidate.parent / "game_source_gate.json", dict(schema=SCHEMA,
                    status="game_controls_passed", abi_accepted=False, persistent_application=False,
                    library_compiler_checked=False, trial_sha256=link.sha(candidate / "manifest.tsv"), **compiled))
                print("Private-prefix full game controls passed; affected-library compiler/provider acceptance still required")
                return
            print(f"Private prefix attachment verified: {count} records; Program rolled back; no source/ABI/compiler acceptance")
            return
        print(f"Private prefix/transport probe: {len(recs)} separate records, {len(locals_)} locals; no public type/ABI/persistence acceptance")
    except (link.InventoryError, ValueError, KeyError, OSError, RuntimeError) as failure:
        parser.exit(1, f"Private prefix probe refused: {failure}\n")


if __name__ == "__main__":
    main()
