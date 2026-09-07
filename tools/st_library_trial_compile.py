#!/usr/bin/env python3
"""Compile two rollback-trial controls with the existing sole source writer.

This adapter chooses verified inputs for LibraryReferenceGenerator; it does
not implement a source writer, rewrite a type/expression, or commit a Program.
"""
from __future__ import annotations
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil

import st_compile_audit as compiler
import st_library_breakpoints as bp
import st_library_return_trial as trial_gate
import st_library_reference as reference
import st_link_surface as link
from st_source_tree import LibraryReferenceGenerator, SourceTreeGenerator
from sttool.producers import producer_digest
from sttool.snapshot import digest

REPORTS = ("before_members.tsv", "after_members.tsv", "before_diagnostics.tsv", "after_diagnostics.tsv")


def compiler_driver_bindings(path=Path(__file__)):
    """Identity understood by Java plus the transitive Python identity."""
    return digest(path), producer_digest(path)


class TrialSourceInputs(LibraryReferenceGenerator):
    """Same renderer, declarations and exact storage adapters as the control.

    Only selected function bodies may differ. An affected out-of-selection
    caller needs full game trial assembly and is deliberately rejected here.
    """
    def __init__(self, repo, parent, plan, trial, phase):
        if phase not in {"before", "after"}:
            raise link.InventoryError("unknown trial phase")
        if not trial.resolve().is_relative_to((repo / ".st-local").resolve()):
            raise link.InventoryError("trial sources must remain in ignored local staging")
        trial_gate.verify_trial(repo, parent, plan, trial)
        selected = {r["address"] for r in link.read_tsv(parent / "selection.tsv")}
        if selected != {r["address"] for r in link.read_tsv(plan / "functions.tsv")}:
            raise link.InventoryError("shared game caller requires full game trial assembly, not a partial library compile")
        super().__init__(repo, parent, breakpoints=True)
        # Source #line provenance must not contain mktemp names. These are
        # immutable, content-addressed machine inputs, not edited source files.
        inputs = repo / ".st-local/library-return-inputs" / link.sha(trial / "manifest.tsv") / phase
        expected = reference.file_hashes(trial / phase)
        if inputs.exists():
            reference.check_files(inputs, expected)
        else:
            inputs.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(trial / phase, inputs)
        self.library_body_root = inputs
        _, self.library_views = bp.replay(parent, trial / phase)
        self.output = inputs.parent / (phase + "-source")
        self.input_hashes["library/return_trial/binding.tsv"] = link.sha(plan / "binding.tsv")
        self.input_hashes["library/return_trial/manifest.tsv"] = link.sha(trial / "manifest.tsv")
        self.input_hashes["library/return_trial/driver.py"] = link.sha(Path(__file__))


class TrialCompiler(compiler.CompileAudit):
    def command(self, unit):
        return [s for s in super().command(unit) if s != "-Wno-writable-strings"]


def diagnostic_key(d):
    return d["address"], d["severity"], d["kind"], d["message"]


def diagnostic_row(repo, address, diagnostic):
    return dict(address=address, severity=diagnostic.severity, kind=diagnostic.kind,
                message=diagnostic.message.replace(str(repo), "<repo>"),
                line=diagnostic.line, column=diagnostic.column,
                location=diagnostic.location.replace(str(repo), "<repo>"))


def compiler_gate(before, after, old_diagnostics, new_diagnostics):
    old = {r["address"]: r for r in before}
    if len(old) != len(before) or len(after) != len(before) or {r["address"] for r in after} != set(old):
        raise link.InventoryError("trial compiler coverage changed")
    for row in after:
        if any(int(row[k]) > int(old[row["address"]][k]) for k in ("errors", "warnings")):
            raise link.InventoryError("per-address compiler regression: " + row["address"])
    new = Counter(map(diagnostic_key, new_diagnostics)) - Counter(map(diagnostic_key, old_diagnostics))
    if new:
        raise link.InventoryError("new trial diagnostic: " + str(dict(new)))


def readability_gate(before, after):
    old = SourceTreeGenerator._readability_metrics(before)
    new = SourceTreeGenerator._readability_metrics(after)
    growth = {k: (old.get(k, 0), n) for k, n in new.items() if n > old.get(k, 0)}
    if growth:
        raise link.InventoryError("trial source readability regression: " + str(growth))


def validate_results(members, diagnostics):
    addresses = {r["address"] for r in members}
    if len(addresses) != len(members) or not members:
        raise link.InventoryError("duplicate or empty compiler coverage")
    counts = Counter()
    for d in diagnostics:
        if d["address"] not in addresses or d["severity"] not in {"error", "warning"}:
            raise link.InventoryError("unaccounted compiler diagnostic")
        counts[d["address"], d["severity"]] += 1
    for r in members:
        errors, warnings = int(r["errors"]), int(r["warnings"])
        if (errors != counts[r["address"], "error"] or warnings != counts[r["address"], "warning"] or
            int(r["compiled"]) != int(errors == 0)):
            raise link.InventoryError("compiler summary differs from diagnostics: " + r["address"])


def verify_report(report, summary):
    if summary.get("files") != {name: link.sha(report / name) for name in REPORTS}:
        raise link.InventoryError("changed compiler report artifacts")
    rows = [link.read_tsv(report / name) for name in REPORTS]
    for phase, members, diagnostics in (("before", rows[0], rows[2]), ("after", rows[1], rows[3])):
        validate_results(members, diagnostics)
        if (len(members) != summary["translation_units"] or
            any(sum(int(r[k]) for r in members) != summary[phase + "_" + k] for k in ("errors", "warnings"))):
            raise link.InventoryError("changed compiler summary")
    compiler_gate(*rows)


def run(repo, parent, plan, trial, jobs):
    results, manifests, versions, sources = {}, {}, set(), {}
    for phase in ("before", "after"):
        generator = TrialSourceInputs(repo, parent, plan, trial, phase)
        generator.generate()  # tools/st_source_tree.py remains the only source writer.
        sources[phase] = generator.output
        audit = TrialCompiler(generator.output, trial.parent / (phase + "-compiler"), "clang++", jobs, 0, True)
        units = audit.validate()
        versions.add(audit.compiler_version)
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
                    raise link.InventoryError("trial compiler infrastructure failed")
                diagnostics.append(diagnostic_row(repo, address, d))
        results[phase] = members, diagnostics
        manifests[phase] = link.sha(generator.output / "source_manifest.json")
    report = trial.parent / "compiler-gate"
    report.mkdir(exist_ok=True)
    for phase, (members, diagnostics) in results.items():
        link.write_tsv(report / (phase + "_members.tsv"), ["address", "compiled", "errors", "warnings"], members)
        link.write_tsv(report / (phase + "_diagnostics.tsv"), ["address", "severity", "kind", "message", "line", "column", "location"], diagnostics)
    failure = ""
    try:
        for members, diagnostics in results.values():
            validate_results(members, diagnostics)
        if len(versions) != 1:
            raise link.InventoryError("compiler changed between controls")
        base = link.read_json(parent / "breakpoint_debt/summary.json")
        if next(iter(versions)) != base["compiler"]:
            raise link.InventoryError("trial compiler differs from accepted projection control")
        baseline = link.read_tsv(parent / "breakpoint_debt/diagnostics.tsv")
        if Counter(map(diagnostic_key, baseline)) != Counter(map(diagnostic_key, results["before"][1])):
            raise link.InventoryError("fresh compiler control differs from accepted projection diagnostics")
        compiler_gate(results["before"][0], results["after"][0], results["before"][1], results["after"][1])
        for row in results["before"][0]:
            a = row["address"]
            readability_gate((sources["before"] / "source" / (a + ".cpp")).read_text(),
                             (sources["after"] / "source" / (a + ".cpp")).read_text())
        for name in ("recovered_types.hpp", "recovered_globals.hpp", "pseudocode_runtime.hpp"):
            if link.sha(sources["before"] / "include/st" / name) != link.sha(sources["after"] / "include/st" / name):
                raise link.InventoryError("trial changed physical/global/runtime source declarations")
    except link.InventoryError as exc:
        failure = str(exc)
    summary = dict(status="failed" if failure else "passed", reason=failure,
        persistent_application=False, abi_accepted=False, compiler=next(iter(versions)),
        translation_units=len(results["after"][0]),
        before_errors=sum(r["errors"] for r in results["before"][0]),
        after_errors=sum(r["errors"] for r in results["after"][0]),
        before_warnings=sum(r["warnings"] for r in results["before"][0]),
        after_warnings=sum(r["warnings"] for r in results["after"][0]),
        source_manifests=manifests, trial_sha256=link.sha(trial / "manifest.tsv"),
        tool_sha256=link.sha(Path(__file__)), files={name: link.sha(report / name) for name in REPORTS})
    link.write_json(report / "gate.json", summary)
    if failure:
        raise link.InventoryError(failure)
    return summary


def promotion(repo, parent, plan, trial):
    """Recheck the complete passed candidate; produce no address allow-list."""
    trial_gate.verify_trial(repo, parent, plan, trial)
    report = trial.parent / "compiler-gate"
    summary = link.read_json(report / "gate.json")
    if (summary.get("status") != "passed" or summary.get("persistent_application") is not False or
        summary.get("trial_sha256") != link.sha(trial / "manifest.tsv") or
        summary.get("tool_sha256") != link.sha(Path(__file__))):
        raise link.InventoryError("no current passed compiler/readability candidate")
    verify_report(report, summary)
    baseline = link.read_tsv(parent / "breakpoint_debt/diagnostics.tsv")
    if Counter(map(diagnostic_key, baseline)) != Counter(map(diagnostic_key, link.read_tsv(report / "before_diagnostics.tsv"))):
        raise link.InventoryError("changed accepted compiler control")
    base = repo / ".st-local/library-return-inputs" / link.sha(trial / "manifest.tsv")
    bound = [report / "gate.json", *(report / name for name in REPORTS), trial / "manifest.tsv"]
    bound += list(plan.glob("*.tsv"))
    for phase in ("before", "after"):
        source = base / (phase + "-source")
        if link.sha(source / "source_manifest.json") != summary["source_manifests"][phase]:
            raise link.InventoryError("changed compiled source manifest")
        manifest = link.read_json(source / "source_manifest.json")
        reference.check_files(source, {r["path"]: r["sha256"] for r in manifest["files"]},
                              ("source_manifest.json", ".st-generated-source-tree.json"))
        bound += [source / "source_manifest.json", *(source / r["path"] for r in manifest["files"])]
    for r in link.read_tsv(plan / "functions.tsv"):
        a = r["address"]
        readability_gate((base / "before-source/source" / (a + ".cpp")).read_text(),
                         (base / "after-source/source" / (a + ".cpp")).read_text())
    # Bind the exact compiled files and reports, not just a 'passed' status.
    files = {str(p.resolve().relative_to(repo.resolve())): link.sha(p) for p in bound}
    index = trial.parent / "promotion_files.tsv"
    link.write_tsv(index, ["path", "sha256"], [dict(path=p, sha256=h) for p, h in sorted(files.items())])
    driver_file, driver_producer = compiler_driver_bindings()
    values = dict(schema="st-library-return-promotion-v1", status="passed", plan_sha256=link.sha(plan / "binding.tsv"),
        trial_sha256=link.sha(trial / "manifest.tsv"), compiler_gate_sha256=link.sha(report / "gate.json"),
        compiler_driver_sha256=driver_file, compiler_driver_producer_sha256=driver_producer,
        files_sha256=link.sha(index))
    link.write_tsv(trial.parent / "promotion.tsv", ["key", "value"], [dict(key=k, value=v) for k, v in sorted(values.items())])
    return values


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--scope", type=Path, required=True)
    p.add_argument("--plan", type=Path, required=True)
    p.add_argument("--trial", type=Path, required=True)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--promote", action="store_true", help="reverify the passed trial for exact guarded application; does not modify Ghidra")
    a = p.parse_args()
    try:
        if a.jobs < 1:
            raise ValueError("jobs must be positive")
        print(promotion(a.repo, a.scope, a.plan, a.trial) if a.promote else run(a.repo, a.scope, a.plan, a.trial, a.jobs))
    except (link.InventoryError, OSError, ValueError, KeyError) as exc:
        p.exit(1, f"Trial compiler gate rejected: {exc}\n")


if __name__ == "__main__":
    main()
