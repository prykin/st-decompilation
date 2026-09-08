#!/usr/bin/env python3
"""Replay completed parameter compiler controls without mutation or recompilation.

This is a read-only verifier, not a promoter. A passed result retains all
existing library debt and does not accept a public ABI or Windows provider.
"""
import argparse
from collections import Counter
from pathlib import Path

import st_library_parameter_compile as control
from sttool.snapshot import verified

link = control.link


def verify_libraries(repo, parent, stage, gate):
    report = stage / "affected-library-compiler-gate"
    if (gate.get("status") != "passed" or
            any(gate.get(k) is not False for k in
                ("persistent_application", "abi_accepted", "windows_provider_accepted")) or
            gate.get("trial_sha256") != link.sha(stage / "trial/manifest.tsv") or
            gate.get("coverage_sha256") != link.sha(stage / "affected_compiler_coverage.json") or
            gate.get("driver_producer_sha256") != control.producer_digest(Path(control.__file__))):
        raise link.InventoryError("missing, stale or overclaimed affected-library control")
    rows = link.read_tsv(stage / "affected_compiler_coverage.tsv")
    members = {r["address"]: r["family"] for r in rows if r["kind"] == "library"}
    selected = {r["address"] for r in rows if r["selected"] == "1"}
    if not members or gate.get("translation_units") != len(members):
        raise link.InventoryError("incomplete affected-library control coverage")
    control.compiler.verify_report(report, gate)
    expected_shared = dict(
        coverage_sha256=gate["coverage_sha256"],
        game_gate_sha256=link.sha(stage / "game_source_gate.json"),
        trial_sha256=gate["trial_sha256"],
        mutation_scope="exact sealed parameter proposals only; caller ownership retained")
    for phase in ("before", "after"):
        # Reconstruct/check the exact intermediate Facts input too; the source
        # manifest alone is not evidence for a copied machine/declaration view.
        control.phase_machine(parent, stage, phase)
        root = stage / ("library-" + phase + "-source")
        manifest = link.read_json(root / "source_manifest.json")
        phase_receipt = link.read_json(stage / "full-source" / phase /
                                       "recovery/ST.exe/export_receipt.json")
        payload = control.game.source_payload(root)
        actual = {Path(p).stem for p in payload if p.endswith(".cpp")}
        compiled = link.read_tsv(report / (phase + "_members.tsv"))
        if (gate["source_manifests"][phase] != link.sha(root / "source_manifest.json") or
                manifest.get("mode") != "shared_boundary_control" or manifest.get("abi_accepted") is not False or
                manifest.get("affected_library_members") != members or
                manifest.get("shared_boundary") != dict(expected_shared, phase=phase) or
                manifest.get("program_semantic_sha256") != phase_receipt["program_semantic_sha256"] or
                actual != set(members) or len(actual) != sum(p.endswith(".cpp") for p in payload) or
                {r["address"] for r in compiled} != set(members)):
            raise link.InventoryError("changed source phase, ownership or library compiler coverage")
    accepted = link.read_json(parent / "breakpoint_debt/summary.json")
    old = link.read_tsv(parent / "breakpoint_debt/diagnostics.tsv")
    observed = [r for r in link.read_tsv(report / "before_diagnostics.tsv") if r["address"] in selected]
    if (gate.get("compiler") != accepted["compiler"] or
            Counter(map(control.compiler.diagnostic_key, old)) !=
            Counter(map(control.compiler.diagnostic_key, observed))):
        raise link.InventoryError("original selection differs from its frozen compiler control")
    for address in sorted(members):
        control.compiler.readability_gate(*[
            (stage / ("library-" + phase + "-source/source") / (address + ".cpp")).read_text()
            for phase in ("before", "after")])
    for name in ("recovered_types.hpp", "recovered_globals.hpp", "pseudocode_runtime.hpp"):
        if len({link.sha(stage / ("library-" + p + "-source/include/st") / name)
                for p in ("before", "after")}) != 1:
            raise link.InventoryError("library physical/global/runtime declarations changed")
    return gate


@verified
def verify(repo, parent, stage):
    game_gate = control.verify_game(repo, parent, stage)
    gate = verify_libraries(repo, parent, stage,
        link.read_json(stage / "affected-library-compiler-gate/gate.json"))
    return dict(status="compiler_controls_verified", game_translation_units=game_gate["after"]["translation_units"],
        library_translation_units=gate["translation_units"], before_errors=gate["before_errors"],
        after_errors=gate["after_errors"], persistent_application=False, abi_accepted=False,
        windows_provider_accepted=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--stage", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = verify(args.repo.resolve(), args.scope.resolve(), args.stage.resolve())
        print(f"Parameter controls verified: {result['game_translation_units']} game / "
              f"{result['library_translation_units']} library TUs; not ABI/provider acceptance")
    except (link.InventoryError, KeyError, ValueError, OSError, RuntimeError) as exc:
        parser.exit(1, f"Parameter control rejected: {exc}\n")


if __name__ == "__main__":
    main()
