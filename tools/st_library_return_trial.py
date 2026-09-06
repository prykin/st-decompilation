#!/usr/bin/env python3
"""Machine-derived return proposals and a rollback-only Ghidra regression trial.

No address/name rules and no semantic type votes. Unsigned int represents an
exact 32-bit EAX word, not a claim about signedness or an original status enum.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re
import sys
import tempfile

import st_library_boundary as boundary
import st_library_breakpoints as bp
import st_library_reference as reference
import st_library_scope as scope
import st_link_surface as link
import st_x86_forwarding as forwarding
from sttool.producers import producer_digest
from sttool.snapshot import digest, verified

SCHEMA = "st-library-return-trial-v1"


class TrialReadabilityError(link.InventoryError):
    """A fully rolled-back trial which passed structural checks, not acceptance."""
    def __init__(self, findings, abi):
        self.findings, self.abi = findings, abi
        super().__init__("new generic declarations/pointer towers in trial: " +
                         ", ".join(r["function"] for r in findings))


TOOLS = ("tools/st_library_return_trial.py", "tools/st_x86_forwarding.py",
         "tools/st_library_trial_compile.py", "tools/st_source_tree.py", "tools/st_compile_audit.py",
         "tools/st_library_boundary.py", "tools/st_library_breakpoints.py", "tools/st_library_reference.py",
         "tools/st_library_scope.py", "tools/st_library_views.py", "tools/st_link_surface.py",
         "scripts/STLibraryReturnTrial.java", "scripts/STLibraryControlFlowView.java",
         "scripts/STLibraryScope.java", "scripts/STLibraryViewFacts.java",
         "scripts/STLibraryReturnApplier.java", "scripts/STAbiRegressionGate.java", "scripts/STEvidenceLedger.java",
         "config/abi-regression-rules.tsv", "config/abi-regression-transitions.tsv", "recovery/ST.exe/abi_fixture_baseline.tsv")


def tool_bindings(repo, tools=TOOLS):
    """Return distinct cross-language byte and Python dependency identities."""
    result = {name: digest(repo / name) for name in tools}
    result.update({"producer:" + name: producer_digest(repo / name) for name in tools})
    return result


def infer(functions, slots, instructions, references, recorded, selected):
    by_function = {r["address"]: r for r in functions}
    ins = defaultdict(list)
    for row in instructions:
        ins[row["function"]].append(row)
    at = {(r["function"], r["address"]): r for r in instructions}
    returns = {r["function"]: r for r in slots if r["kind"] == "return"}
    proposals, review = [], []
    for address in sorted(selected):
        wrapper = forwarding.linear_wrapper(address, ins[address], ins)
        if wrapper is None:
            continue
        callee = forwarding.constant_eax_returns(wrapper["target"], ins[wrapper["target"]])
        if callee is None:
            continue
        incoming = [r for r in references if r["to"] == address]
        sites = {(r["function"], r["from"]) for r in incoming if "CALL" in r["kind"]}
        consumers, failure = [], []
        if any("CALL" not in r["kind"] for r in incoming):
            failure.append("non-call incoming references require independent target coverage")
        if not sites or {f for f, _ in sites} != recorded.get(address, set()):
            failure.append("incomplete recorded direct caller coverage")
        for caller, anchor in sorted(sites):
            call = at.get((caller, anchor), {})
            following = at.get((caller, call.get("fallthrough")), {})
            if not boundary.exact_direct_call(call, address) or not re.fullmatch(
                r"(?:TEST EAX,EAX|CMP EAX,(?:-?0x[0-9a-fA-F]+|-?\d+))", following.get("instruction", "")):
                failure.append("caller has no exact immediate full-EAX test:" + caller + ":" + anchor)
            else:
                consumers.append(caller + ":" + following["address"])
        f, ret = by_function[address], returns[address]
        if f["custom_storage"] != "false" or f["varargs"] != "false" or f["thunk"] != "false":
            failure.append("custom/variadic/thunk ABI requires a separate proof")
        if f["convention"] != "__thiscall" or wrapper["return_cleanup"] <= 0:
            failure.append("unsupported wrapper calling convention")
        if ret["source"] in scope.PROTECTED or f["signature_source"] in scope.PROTECTED:
            failure.append("protected baseline requires an exact reviewed transition; source flag is not evidence")
        if ret["type"] not in {"/undefined", "/undefined4", "/void", "/uint"}:
            failure.append("retain existing concrete return domain")
        if ret["type"] == "/uint" and ret["storage"] == "EAX:4":
            status = "unchanged"
        else:
            status = "review" if failure else "proposed"
        row = dict(function=address, status=status, target=wrapper["target"],
            callsite=wrapper["callsite"], return_sites=callee["return_sites"], values=callee["eax_values"],
            consumers="|".join(consumers), expected_name=f["name"], expected_prototype=f["prototype"],
            expected_source=f["signature_source"], expected_return_type=ret["type"],
            expected_return_source=ret["source"], expected_return_storage=ret["storage"],
            proposed_return_type="/uint", proposed_return_storage="EAX:4",
            reason="; ".join(failure) if failure else "closed call-free/x87-free EAX constant definitions, exact unchanged wrapper forwarding and complete direct full-width caller tests; machine-word representation only")
        review.append(row)
        if status == "proposed":
            proposals.append(row)
    return proposals, review


def derive(repo, parent):
    boundary.verify(repo, parent)
    root = parent / "boundary_audit"
    machine = root / "machine"
    recorded = {r["address"]: {str(c).split(" ", 1)[0] for c in r.get("callers", [])}
                for r in link.read_json(repo / "decomp/ST.exe/functions.json")}
    selected = {r["address"] for r in link.read_tsv(parent / "selection.tsv")}
    return infer(*(link.read_tsv(machine / (name + ".tsv")) for name in
        ("functions", "slots", "instructions", "references")), recorded, selected)


def plan(repo, parent, output):
    scope.require_safe_output(repo, output)
    proposals, review = derive(repo, parent)
    output.mkdir(parents=True, exist_ok=True)
    cols = list(review[0]) if review else ["function", "status", "reason"]
    link.write_tsv(output / "proposals.tsv", cols, proposals)
    link.write_tsv(output / "review.tsv", cols, review)
    inspected = {r["function"] for r in proposals}
    inspected.update(c.split(":", 1)[0] for r in proposals for c in r["consumers"].split("|") if c)
    # Keep all selected bodies in both controls: return propagation may expose
    # another error even when that body does not contain the changed definition.
    inspected.update(r["address"] for r in link.read_tsv(parent / "selection.tsv"))
    link.write_tsv(output / "functions.tsv", ["address"], [dict(address=a) for a in sorted(inspected)])
    bindings = dict(schema=SCHEMA, mode="rollback_only", boundary_sha256=link.sha(parent / "boundary_audit/manifest.json"),
        program_semantic_sha256=link.read_json(repo / "recovery/ST.exe/export_receipt.json")["program_semantic_sha256"])
    bindings.update({n: link.sha(output / n) for n in ("proposals.tsv", "review.tsv", "functions.tsv")})
    # The Ghidra-side verifier can and must compare the exact bytes of every
    # cross-language input.  Keep that raw digest under the historical path
    # key.  Python additionally binds the complete local implementation
    # closure under a disjoint key; a transitive producer identity is not a
    # substitute for the file hash Java is able to recompute.
    bindings.update(tool_bindings(repo))
    link.write_tsv(output / "binding.tsv", ["key", "value"], [dict(key=k, value=v) for k, v in sorted(bindings.items())])
    return proposals


@verified
def verify_plan(repo, parent, proposal_root):
    with tempfile.TemporaryDirectory(prefix="st-return-plan-") as temp:
        expected = Path(temp)
        proposals = plan(repo, parent, expected)
        for name in ("proposals.tsv", "review.tsv", "functions.tsv", "binding.tsv"):
            if link.sha(expected / name) != link.sha(proposal_root / name):
                raise link.InventoryError("return plan does not replay: " + name)
    return proposals


def gate(before, after, proposals):
    old, new = ({r["function"]: r for r in rows} for rows in (before, after))
    if len(old) != len(before) or len(new) != len(after) or old.keys() != new.keys():
        raise link.InventoryError("ABI/function coverage changed")
    allowed = {r["function"]: r for r in proposals}
    if len(allowed) != len(proposals) or not allowed.keys() <= old.keys():
        raise link.InventoryError("duplicate or absent ABI proposal target")
    for a, prior in old.items():
        current = new[a]
        permitted = {"return_type", "return_source", "return_storage", "prototype"} if a in allowed else set()
        if any(current[k] != prior[k] for k in prior if k not in permitted):
            raise link.InventoryError("unproposed ABI/name/storage/protection change: " + a)
        if a in allowed:
            if (current["return_type"] != "/uint" or current["return_storage"] != "EAX:4" or
                    current["return_source"] != "ANALYSIS" or prior["return_source"] in scope.PROTECTED):
                raise link.InventoryError("return does not match exact proposal: " + a)
    return dict(status="passed", changed_returns=len(allowed), policy="whole-Program declarations unchanged except machine-proved full-EAX return fields; no parameter/local/type changes")


@verified
def verify_trial(repo, parent, proposal_root, trial, contract=None):
    # Parameter trials share rollback, all-Program and machine-boundary checks,
    # but supply their own proof and exact declaration-delta contract.
    contract = contract or sys.modules[__name__]
    proposals = contract.verify_plan(repo, parent, proposal_root)
    mm_rows = link.read_tsv(trial / "manifest.tsv")
    mm = {r["key"]: r["value"] for r in mm_rows}
    if len(mm) != len(mm_rows) or mm.get("schema") != contract.SCHEMA or mm.get("plan_sha256") != link.sha(proposal_root / "binding.tsv"):
        raise link.InventoryError("wrong return trial binding")
    if mm.get("rollback_verified") != "true" or mm.get("datatype_definitions_unchanged") != "true" or mm.get("persistent_application") != "false":
        raise link.InventoryError("trial did not restore the accepted Program")
    selected = {r["address"] for r in link.read_tsv(proposal_root / "functions.tsv")}
    names = {f"{phase}/{file}" for phase in ("before", "after") for file in
             ("abi.tsv", "functions.tsv", "tokens.tsv", "high_ops.tsv", "image_spans.tsv", "breakpoints.tsv", "blocks.tsv")}
    names.update(f"{phase}/functions/{a}/decomp.c" for phase in ("before", "after") for a in selected)
    if set(mm) != names | {"schema", "plan_sha256", "rollback_verified", "datatype_definitions_unchanged",
                         "candidate_semantic_sha256", "persistent_application", "abi-gate/abi_regression_report.tsv"}:
        raise link.InventoryError("incomplete/foreign trial artifacts")
    for key, value in mm.items():
        if key.startswith(("before/", "after/", "abi-gate/")) and link.sha(trial / key) != value:
            raise link.InventoryError("changed trial artifact: " + key)
    abi = contract.gate(link.read_tsv(trial / "before/abi.tsv"), link.read_tsv(trial / "after/abi.tsv"), proposals)
    binding = {r["key"]: r["value"] for r in link.read_tsv(proposal_root / "binding.tsv")}
    for phase in ("before-state", "restored-state"):
        if (trial / phase / "ST.exe/program_semantic.sha256").read_text().strip() != binding["program_semantic_sha256"]:
            raise link.InventoryError("trial semantic checkpoint differs from accepted Program")
    if (trial / "candidate-state/ST.exe/program_semantic.sha256").read_text().strip() != mm["candidate_semantic_sha256"]:
        raise link.InventoryError("candidate semantic checkpoint mismatch")
    if any(r["severity"] == "error" for r in link.read_tsv(trial / "abi-gate/abi_regression_report.tsv")):
        raise link.InventoryError("existing ABI fixture gate rejected candidate")
    for phase in ("before", "after"):
        if {r["address"] for r in link.read_tsv(trial / phase / "functions.tsv")} != selected:
            raise link.InventoryError("incomplete trial decompilation")
    readability_failures = []
    for a in sorted(selected):
        old = (trial / "before/functions" / a / "decomp.c").read_text()
        new = (trial / "after/functions" / a / "decomp.c").read_text()
        baseline = parent / "breakpoint_view/machine/functions" / a / "decomp.c"
        if baseline.exists() and baseline.read_text() != old:
            raise link.InventoryError("fresh pre-trial body differs from accepted projection: " + a)
        affected = {r["function"] for r in proposals} | {c.split(":", 1)[0] for r in proposals for c in r["consumers"].split("|")}
        if a not in affected and old != new:
            raise link.InventoryError("unrelated trial body changed: " + a)
        before_metrics, after_metrics = bp.readability_metrics(old), bp.readability_metrics(new)
        if any(n > o for o, n in zip(before_metrics, after_metrics)):
            readability_failures.append(dict(function=a, before_declarations=before_metrics[0],
                after_declarations=after_metrics[0], before_generic_depth=before_metrics[1],
                after_generic_depth=after_metrics[1]))
    for phase in ("before", "after"):
        bp.replay(contract.machine_scope(parent) if hasattr(contract, "machine_scope") else parent,
                  trial / phase)  # Independent continuation/storage proof, not copied edits.
    def calls(phase):
        traps = {(r["function"], r["address"].upper()) for r in link.read_tsv(trial / phase / "breakpoints.tsv")}
        return Counter((r["function"], r["anchor"], r["opcode"], r["inputs"].split("|")[0] if r["opcode"] == "CALL" else "")
            for r in link.read_tsv(trial / phase / "high_ops.tsv")
            if r["opcode"] in {"CALL", "CALLIND", "RETURN"} and (r["function"], r["anchor"]) not in traps)
    if calls("before") != calls("after"):
        raise link.InventoryError("trial changed machine call/return anchors or direct targets")
    if readability_failures:
        raise TrialReadabilityError(readability_failures, abi)
    return abi


def verify_applied(repo, parent, proposal_root, trial, applied, reopened):
    """Validate a persisted clone against the exact already-passed rollback delta."""
    verify_trial(repo, parent, proposal_root, trial)
    old_rows, new_rows = link.read_tsv(trial / "manifest.tsv"), link.read_tsv(applied / "manifest.tsv")
    old, new = ({r["key"]: r["value"] for r in rows} for rows in (old_rows, new_rows))
    if len(new) != len(new_rows) or new.keys() != old.keys():
        raise link.InventoryError("applied clone has incomplete/foreign artifacts")
    for key in old:
        expected = "true" if key == "persistent_application" else "false" if key == "rollback_verified" else old[key]
        if new[key] != expected:
            raise link.InventoryError("persisted clone differs from passed trial: " + key)
        if key.startswith(("before/", "after/", "abi-gate/")) and link.sha(applied / key) != new[key]:
            raise link.InventoryError("changed applied artifact: " + key)
    for path in (applied / "restored-state/ST.exe/program_semantic.sha256", reopened / "ST.exe/program_semantic.sha256"):
        if path.read_text().strip() != old["candidate_semantic_sha256"]:
            raise link.InventoryError("persisted/reopened Program did not retain the exact candidate")
    return dict(status="passed", scope="temporary_project_only", candidate_semantic_sha256=old["candidate_semantic_sha256"],
                accepted_program_changed=False)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("plan", "verify", "verify-applied"))
    p.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--scope", type=Path, required=True)
    p.add_argument("--plan", type=Path, required=True)
    p.add_argument("--trial", type=Path)
    p.add_argument("--applied", type=Path)
    p.add_argument("--reopened", type=Path)
    args = p.parse_args()
    try:
        if args.mode == "plan":
            print("Machine-proved return proposals:", len(plan(args.repo, args.scope, args.plan)))
        elif args.mode == "verify-applied":
            if args.trial is None or args.applied is None or args.reopened is None:
                raise ValueError("verify-applied requires --trial, --applied and --reopened")
            print(verify_applied(args.repo, args.scope, args.plan, args.trial, args.applied, args.reopened))
        else:
            if args.trial is None:
                raise ValueError("verify requires --trial")
            print(verify_trial(args.repo, args.scope, args.plan, args.trial))
    except (link.InventoryError, OSError, ValueError, KeyError) as exc:
        p.exit(1, f"Library return trial rejected: {exc}\n")


if __name__ == "__main__":
    main()
