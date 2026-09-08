#!/usr/bin/env python3
"""Complete affected-library compiler control after a passing full game trial.

Input adapter only: the existing source-tree writer owns every C++ byte. No
selection, library ownership, public signature or source expression is invented.
This is neither a parameter applier nor Windows/provider acceptance.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import tempfile

import st_library_affected_coverage as affected
import st_library_parameter_source_trial as full
import st_library_private_source_trial as game
import st_library_trial_compile as compiler
import st_library_breakpoints as bp
import st_library_reference as reference
import st_link_surface as link
from st_source_tree import LibraryReferenceGenerator
from sttool.producers import dependency_files, producer_digest
from sttool.snapshot import file_digest, verified


def phase_exports(repo, parent, stage):
    resume = stage / "compiler_resume.json"
    if not resume.exists():
        return full.verify_exports(repo, parent, stage / "plan", stage / "trial")
    saved = link.read_json(resume)
    baseline = repo / saved["baseline_tools"]
    if saved != resume_binding(repo, stage, baseline):
        raise link.InventoryError("changed completed-stage compiler continuation")
    # Only the not-yet-successful downstream compiler adapter may change.
    # No old receipt, plan, generated source or diagnostic is rewritten.
    with tempfile.TemporaryDirectory(prefix="st-parameter-compiler-replay-") as tmp:
        output = Path(tmp)
        original = {r["key"]: r["value"] for r in link.read_tsv(stage / "plan/source_binding.tsv")}
        full.plan(repo, parent, output, repo / original["parameter_control"], check_resources=False)
        for name in full.FILES:
            if name == "source_binding.tsv":
                rows = link.read_tsv(output / name)
                expected = {r["key"]: r["value"] for r in rows}
                expected["tools/" + Path(__file__).name] = file_digest(baseline / Path(__file__).name)
                expected["producer:tools/" + Path(__file__).name] = producer_digest(baseline / Path(__file__).name)
                if len(original) != len(link.read_tsv(stage / "plan" / name)) or original != expected:
                    raise link.InventoryError("completed game control changed outside the compiler consumer")
            elif link.sha(output / name) != link.sha(stage / "plan" / name):
                raise link.InventoryError("changed completed parameter/source proof: " + name)
    structural = full.parameters.verify_trial(repo, parent, stage / "plan", stage / "trial")
    semantic = game.verify_phase_exports(stage / "plan", stage / "trial")
    if semantic["after"] != original["expected_candidate_semantic_sha256"]:
        raise link.InventoryError("changed completed candidate Program")
    affected.publish(parent, stage / "plan", stage / "trial")
    return structural, semantic


def resume_binding(repo, stage, baseline):
    baseline = baseline.resolve()
    full.private.local_stage(repo, baseline)
    if baseline.name != "tools":
        raise link.InventoryError("compiler continuation needs the complete retained tools tree")
    maps = []
    for root in (baseline, repo / "tools"):
        files, _ = dependency_files(root / Path(__file__).name)
        maps.append({p.relative_to(root).as_posix(): file_digest(p) for p in files})
    if maps[0].keys() != maps[1].keys() or \
            [p for p in maps[0] if maps[0][p] != maps[1][p]] != [Path(__file__).name]:
        raise link.InventoryError("compiler continuation changed shared proof/source dependencies")
    return dict(schema="st-library-compiler-continuation-v1", baseline_tools=baseline.relative_to(repo).as_posix(),
        baseline_driver_sha256=maps[0][Path(__file__).name],
        candidate_driver_sha256=maps[1][Path(__file__).name],
        game_gate_sha256=link.sha(stage / "game_source_gate.json"),
        source_binding_sha256=link.sha(stage / "plan/source_binding.tsv"),
        trial_sha256=link.sha(stage / "trial/manifest.tsv"),
        policy="completed game/source proof unchanged; downstream compiler consumer only")


def phase_machine(parent, stage, phase):
    """Exact broad machine facts plus only the phase's proved declarations.

    This is an input projection, not an EvidenceAnalyzer manifest or a new
    library selection. Machine bytes, physical types and ownership are copied
    unchanged from the independently verified shared boundary.
    """
    source = parent / "boundary_audit/machine"
    root = stage / "phase-input-facts" / phase
    target = root / "machine"
    files = ("types.tsv", "components.tsv", "instructions.tsv", "pcode.tsv")
    functions = link.read_tsv(source / "functions.tsv")
    slots = link.read_tsv(source / "slots.tsv")
    abi = {r["function"]: r for r in link.read_tsv(stage / "trial" / phase / "abi.tsv")}
    inspected = {r["address"] for r in link.read_tsv(stage / "plan/functions.tsv")}
    if not inspected <= {r["address"] for r in functions}:
        raise link.InventoryError("shared boundary lacks affected machine functions")
    for f in functions:
        if f["address"] in inspected:
            actual = abi[f["address"]]
            for key in ("name", "prototype", "signature_source", "convention"):
                f[key] = actual[key]
    for proposal in link.read_tsv(stage / "plan/proposals.tsv"):
        matches = [r for r in slots if r["function"] == proposal["function"] and
                   r["kind"] == "parameter" and r["ordinal"] == proposal["ordinal"]]
        if len(matches) != 1:
            raise link.InventoryError("missing/duplicate phase parameter slot")
        slot = matches[0]
        for key in ("name", "type", "source", "storage"):
            if slot[key] != proposal["expected_parameter_" + key]:
                raise link.InventoryError("boundary slot differs from exact parameter predecessor")
        actual = full.parameters.parameter_rows(abi[proposal["function"]]["parameters"])[int(proposal["ordinal"])]
        expected_type = proposal["proposed_parameter_type"] if phase == "after" else proposal["expected_parameter_type"]
        if actual[:4] != [slot["name"], expected_type, slot["storage"], slot["source"]] or slot["length"] != "4":
            raise link.InventoryError("phase parameter is not the exact unchanged-width trial declaration")
        slot["type"] = actual[1]
    with tempfile.TemporaryDirectory(prefix="st-phase-machine-") as tmp:
        fresh = Path(tmp)
        for name in files:
            shutil.copyfile(source / name, fresh / name)
        link.write_tsv(fresh / "functions.tsv", list(functions[0]), functions)
        link.write_tsv(fresh / "slots.tsv", list(slots[0]), slots)
        if target.exists():
            reference.check_files(target, reference.file_hashes(fresh))
        else:
            root.mkdir(parents=True, exist_ok=True)
            shutil.copytree(fresh, target)
    return root


@verified
def verify_game(repo, parent, stage):
    full.private.local_stage(repo, stage)
    _, semantic = phase_exports(repo, parent, stage)
    gate = link.read_json(stage / "game_source_gate.json")
    if (gate.get("status") != "game_controls_passed" or
            gate.get("trial_sha256") != link.sha(stage / "trial/manifest.tsv")):
        raise link.InventoryError("affected-library control requires the exact passed whole-game trial")
    reports, diagnostics = {}, {}
    for phase in ("before", "after"):
        root = stage / ("game-" + phase + "-source")
        if link.sha(root / "source_manifest.json") != gate["source_manifests"][phase]:
            raise link.InventoryError("changed full-game source control")
        payload = game.source_payload(root)
        count = sum(name.endswith('.cpp') for name in payload)
        audit_root = stage / ("game-" + phase + "-compiler")
        reference.check_files(audit_root, gate["compiler_files"][phase])
        audit = reports[phase] = link.read_json(audit_root / "summary.json")
        stats, config = audit["statistics"], audit["configuration"]
        if (audit["source_manifest_sha256"] != gate["source_manifests"][phase] or
                audit["program_semantic_sha256"] != semantic[phase] or stats != gate[phase] or
                not config.get("warnings_included") or config.get("error_limit_per_translation_unit") != 0 or
                count == 0 or stats["translation_units"] != count or stats["passing_translation_units"] != count or
                stats["errors"] != 0 or stats["failing_translation_units"] != 0):
            raise link.InventoryError("incomplete or contradictory whole-game compiler control")
        diagnostics[phase] = game.compiler_diagnostics(audit_root)
        for severity in ("error", "warning"):
            if sum(n for key, n in diagnostics[phase].items() if key[1] == severity) != stats[severity + 's']:
                raise link.InventoryError("whole-game compiler totals differ from diagnostics")
    if (reports["before"]["compiler"] != reports["after"]["compiler"] or
            reports["before"]["configuration"] != reports["after"]["configuration"] or
            diagnostics["after"] - diagnostics["before"]):
        raise link.InventoryError("whole-game compiler controls are not nonincreasing/comparable")
    return gate


class AffectedSourceInputs(LibraryReferenceGenerator):
    """Only constructor-selected, independently verified inputs; no writer override."""
    def __init__(self, repo, parent, stage, phase):
        if phase not in ("before", "after"):
            raise link.InventoryError("unknown affected-library phase")
        full.private.local_stage(repo, stage)
        verify_game(repo, parent, stage)
        phase_root = stage / "full-source" / phase
        rows = link.read_tsv(stage / "affected_compiler_coverage.tsv")
        super().__init__(repo, parent, breakpoints=True)
        # Both the declarations and their receipt come from this actual Program
        # phase. Accepted pre-change functions.json cannot describe the candidate.
        self.corpus = phase_root / "decomp/ST.exe"
        self.receipt_path = phase_root / "recovery/ST.exe/export_receipt.json"
        self.library_membership = {r["address"]: r["family"] for r in rows if r["kind"] == "library"}
        self.library_control = dict(phase=phase,
            coverage_sha256=link.sha(stage / "affected_compiler_coverage.json"),
            game_gate_sha256=link.sha(stage / "game_source_gate.json"),
            trial_sha256=link.sha(stage / "trial/manifest.tsv"),
            mutation_scope="exact sealed parameter proposals only; caller ownership retained")
        raw = stage / "trial" / phase
        # Stable #line provenance, not a random staging-directory spelling.
        inputs = repo / ".st-local/library-parameter-inputs" / self.library_control["trial_sha256"] / phase
        expected = reference.file_hashes(raw)
        if inputs.exists():
            reference.check_files(inputs, expected)
        else:
            inputs.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(raw, inputs)
        self.library_body_root = inputs
        facts = phase_machine(parent, stage, phase)
        _, self.library_views = bp.replay(facts, raw)
        self.output = stage / ("library-" + phase + "-source")
        self.input_hashes["library/shared-boundary/coverage.json"] = self.library_control["coverage_sha256"]
        self.input_hashes["library/shared-boundary/game-gate.json"] = self.library_control["game_gate_sha256"]
        self.input_hashes["library/shared-boundary/driver"] = producer_digest(Path(__file__))


@verified
def run(repo, parent, stage, jobs=1):
    verify_game(repo, parent, stage)
    coverage = link.read_tsv(stage / "affected_compiler_coverage.tsv")
    selected = {r["address"] for r in coverage if r["selected"] == "1"}
    libraries = {r["address"] for r in coverage if r["kind"] == "library"}
    results, versions, manifests = {}, set(), {}
    for phase in ("before", "after"):
        generator = AffectedSourceInputs(repo, parent, stage, phase)
        if generator.output.exists():
            raise link.InventoryError("affected-library control already exists; retain it for review")
        generator.generate()
        audit = compiler.TrialCompiler(generator.output, stage / ("library-" + phase + "-compiler"),
                                       "clang++", jobs, 0, True)
        units = audit.validate()
        versions.add(audit.compiler_version)
        if {Path(u).stem for u in units} != libraries or len(units) != len(libraries):
            raise link.InventoryError("source compiler omitted an affected library body")
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            compiled = list(pool.map(audit.compile_one, units))
        members, diagnostics = [], []
        for result in compiled:
            address = Path(result.translation_unit).stem
            members.append(dict(address=address, compiled=int(result.return_code == 0),
                errors=sum(d.severity == "error" for d in result.diagnostics),
                warnings=sum(d.severity == "warning" for d in result.diagnostics)))
            for d in result.diagnostics:
                if d.kind == "compiler_driver_failure":
                    raise link.InventoryError("affected-library compiler infrastructure failure")
                diagnostics.append(compiler.diagnostic_row(repo, address, d))
        compiler.validate_results(members, diagnostics)
        results[phase] = members, diagnostics
        manifests[phase] = link.sha(generator.output / "source_manifest.json")
    report = stage / "affected-library-compiler-gate"
    report.mkdir()
    for phase, (members, diagnostics) in results.items():
        link.write_tsv(report / (phase + "_members.tsv"), ["address", "compiled", "errors", "warnings"], members)
        link.write_tsv(report / (phase + "_diagnostics.tsv"),
                       ["address", "severity", "kind", "message", "line", "column", "location"], diagnostics)
    failure = ""
    try:
        baseline = link.read_json(parent / "breakpoint_debt/summary.json")
        if versions != {baseline["compiler"]}:
            raise link.InventoryError("affected-library compiler differs from the accepted projection")
        accepted = link.read_tsv(parent / "breakpoint_debt/diagnostics.tsv")
        observed = [r for r in results["before"][1] if r["address"] in selected]
        if Counter(map(compiler.diagnostic_key, accepted)) != Counter(map(compiler.diagnostic_key, observed)):
            raise link.InventoryError("original library selection no longer reproduces its accepted diagnostic control")
        compiler.compiler_gate(results["before"][0], results["after"][0],
                               results["before"][1], results["after"][1])
    except link.InventoryError as exc:
        failure = str(exc)
    # Preserve complete diagnostics even when an individual gate rejects them.
    if not failure:
        try:
            for address in sorted(libraries):
                compiler.readability_gate(*[(stage / ("library-" + p + "-source/source") / (address + ".cpp")).read_text()
                                           for p in ("before", "after")])
            for name in ("recovered_types.hpp", "recovered_globals.hpp", "pseudocode_runtime.hpp"):
                if len({link.sha(stage / ("library-" + p + "-source/include/st") / name)
                        for p in ("before", "after")}) != 1:
                    raise link.InventoryError("affected-library physical/global/runtime declarations changed")
        except link.InventoryError as exc:
            failure = str(exc)
    summary = dict(status="failed" if failure else "passed", reason=failure, translation_units=len(libraries),
        source_manifests=manifests, compiler=next(iter(versions)),
        persistent_application=False, abi_accepted=False, windows_provider_accepted=False,
        trial_sha256=link.sha(stage / "trial/manifest.tsv"),
        coverage_sha256=link.sha(stage / "affected_compiler_coverage.json"),
        driver_producer_sha256=producer_digest(Path(__file__)),
        files={name: link.sha(report / name) for name in compiler.REPORTS})
    for phase, (members, _) in results.items():
        for kind in ("errors", "warnings"):
            summary[phase + "_" + kind] = sum(int(r[kind]) for r in members)
    link.write_json(report / "gate.json", summary)
    if failure:
        raise link.InventoryError(failure)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--resume-tools", type=Path,
        help="retained pre-fix tools tree; continue completed game controls without re-export/recompile")
    args = parser.parse_args()
    try:
        repo, parent, stage = args.repo.resolve(), args.scope.resolve(), args.stage.resolve()
        if args.resume_tools:
            full.private.local_stage(repo, stage)
            if (stage / "affected-library-compiler-gate/gate.json").exists():
                raise link.InventoryError("completed library gate cannot be silently replaced")
            binding = resume_binding(repo, stage, args.resume_tools)
            path = stage / "compiler_resume.json"
            if path.exists() and link.read_json(path) != binding:
                raise link.InventoryError("different compiler continuation already exists")
            link.write_json(path, binding)
        result = run(repo, parent, stage)
        print(f"Affected-library compiler controls: {result['translation_units']} complete TUs; not ABI/provider acceptance")
    except (link.InventoryError, ValueError, KeyError, OSError, RuntimeError) as exc:
        parser.exit(1, f"Affected-library compiler control rejected: {exc}\n")


if __name__ == "__main__":
    main()
