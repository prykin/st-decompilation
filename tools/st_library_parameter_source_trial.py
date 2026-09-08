#!/usr/bin/env python3
"""Complete game controls for an already passing parameter-only rollback trial.

No private locals are synthesized to fit another trial schema. Reuse the
ordinary parameter gate, source writer, whole-corpus seal and compiler gate.
This is not a persistent applier or an affected-library acceptance receipt.
"""
import argparse
from pathlib import Path
import tempfile

import st_library_parameter_trial as parameters
import st_library_private_parameter_trial as private
import st_library_private_source_trial as source
import st_library_return_trial as trials
import st_link_surface as link
import st_library_affected_coverage as affected
from sttool.snapshot import verified

SCHEMA = "st-library-parameter-source-trial-v1"
TOOLS = parameters.TOOLS + ("tools/st_library_parameter_source_trial.py",
    "tools/st_library_parameter_compile.py", "tools/st_library_affected_coverage.py",
    "tools/st_library_private_source_trial.py", "tools/st_source_reuse.py",
    "scripts/STLibraryParameterSourceTrial.java", "scripts/STLibraryCorpusControl.java",
    "scripts/STLibrarySourceControl.java", "scripts/STDecompExport.java", "scripts/STExportRegressionGate.java")
FILES = ("proposals.tsv", "review.tsv", "functions.tsv", "proofs.json", "transports.tsv",
         "binding.tsv", "source_files.tsv", "source_binding.tsv")


def plan(repo, parent, output, control, *, check_resources=True):
    repo = repo.resolve()
    control = private.local_stage(repo, control)
    parameters.verify_trial(repo, parent, control / "plan", control / "trial")
    proposals = parameters.plan(repo, parent, output, parameters.plan_domain(control / "plan"))
    if not proposals or link.sha(output / "proposals.tsv") != link.sha(control / "plan/proposals.tsv"):
        raise link.InventoryError("source control differs from the passing parameter preflight")
    manifest = {r["key"]: r["value"] for r in link.read_tsv(control / "trial/manifest.tsv")}
    source.source_binding(repo, output, TOOLS, dict(
        parameter_control=control.relative_to(repo).as_posix(),
        parameter_control_sha256=link.sha(control / "trial/manifest.tsv"),
        expected_candidate_semantic_sha256=manifest["candidate_semantic_sha256"]))
    # Only the execution preflight allocates two fresh corpora. A logical
    # replay after those copies exist must not reserve them a second time.
    if check_resources:
        source.require_space(repo)
    return proposals


@verified
def verify_plan(repo, parent, output):
    binding = {r["key"]: r["value"] for r in link.read_tsv(output / "source_binding.tsv")}
    with tempfile.TemporaryDirectory(prefix="st-parameter-source-plan-") as tmp:
        expected = Path(tmp)
        proposals = plan(repo, parent, expected, repo / binding["parameter_control"], check_resources=False)
        for name in FILES:
            if link.sha(expected / name) != link.sha(output / name):
                raise link.InventoryError("parameter source plan no longer replays: " + name)
    return proposals


def verify_exports(repo, parent, output, candidate):
    verify_plan(repo, parent, output)
    structural = parameters.verify_trial(repo, parent, output, candidate)
    semantic = source.verify_phase_exports(output, candidate)
    binding = {r["key"]: r["value"] for r in link.read_tsv(output / "source_binding.tsv")}
    if semantic["after"] != binding["expected_candidate_semantic_sha256"]:
        raise link.InventoryError("full-source mutation differs from the exact passing preflight")
    affected.publish(parent, output, candidate)
    return structural, semantic


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("plan", "verify"))
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--neutral-control", type=Path)
    parser.add_argument("--trial", type=Path)
    args = parser.parse_args()
    try:
        repo, parent, output = args.repo.resolve(), args.scope.resolve(), args.plan.resolve()
        private.local_stage(repo, output)
        if args.mode == "plan":
            if args.neutral_control is None:
                raise ValueError("plan requires the passing --neutral-control")
            proposals = plan(repo, parent, output, args.neutral_control.resolve())
            print(f"Full-source parameter control planned: {len(proposals)} exact changes; rollback only")
        else:
            if args.trial is None:
                raise ValueError("verify requires --trial")
            candidate = private.local_stage(repo, args.trial)
            try:
                structural, semantic = verify_exports(repo, parent, output, candidate)
                compiled = source.compile_game_controls(repo, candidate.parent, semantic)
            except (link.InventoryError, ValueError, OSError, RuntimeError) as failure:
                link.write_json(candidate.parent / "game_source_gate.json", dict(schema=SCHEMA,
                    status="rejected", reason=str(failure), abi_accepted=False, persistent_application=False,
                    library_compiler_checked=False, trial_sha256=link.sha(candidate / "manifest.tsv")))
                raise
            link.write_json(candidate.parent / "game_source_gate.json", dict(schema=SCHEMA,
                status="game_controls_passed", abi_accepted=False, persistent_application=False,
                library_compiler_checked=False, trial_sha256=link.sha(candidate / "manifest.tsv"),
                structural=structural, **compiled))
            print("Whole-game controls passed; affected-library compilation and ABI acceptance remain required")
    except (link.InventoryError, ValueError, KeyError, OSError, RuntimeError) as exc:
        parser.exit(1, f"Parameter full-source trial rejected: {exc}\n")


if __name__ == "__main__":
    main()
