from contextlib import ExitStack
import csv
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import st_library_parameter_compile as control


class AffectedCompilerTests(unittest.TestCase):
    def test_adapter_only_selects_inputs_and_preserves_each_library_owner(self):
        self.assertEqual({k for k, v in control.AffectedSourceInputs.__dict__.items() if callable(v)}, {"__init__"})
        with tempfile.TemporaryDirectory() as tmp, ExitStack() as mocks:
            repo = Path(tmp); stage = repo / ".st-local/control"; parent = repo / "scope"
            (stage / "trial/after").mkdir(parents=True)
            control.link.write_tsv(stage / "affected_compiler_coverage.tsv",
                ["address", "kind", "family", "selected"],
                [dict(address="00001000", kind="library", family="LIBRARY_A", selected=1),
                 dict(address="00002000", kind="library", family="LIBRARY_B", selected=0),
                 dict(address="00003000", kind="game", family="", selected=0)])
            for name in ("affected_compiler_coverage.json", "game_source_gate.json", "trial/manifest.tsv"):
                control.link.write_json(stage / name, {})
            control.link.write_json(stage / "trial/after/raw.json", {"fixture": "fresh after"})
            def initialize(self, *args, **kw):
                self.input_hashes = {}
                self.library_family = "LIBRARY_A"
                self.library_manifest = {"selected_addresses": ["00001000"]}
            mocks.enter_context(patch.object(control, "verify_game"))
            mocks.enter_context(patch.object(control.LibraryReferenceGenerator, "__init__", initialize))
            mocks.enter_context(patch.object(control, "phase_machine", return_value=parent))
            replay = mocks.enter_context(patch.object(control.bp, "replay", return_value=([], {"edits": []})))
            generator = control.AffectedSourceInputs(repo, parent, stage, "after")
            self.assertEqual(generator.library_membership, {"00001000": "LIBRARY_A", "00002000": "LIBRARY_B"})
            self.assertEqual(generator.library_manifest, {"selected_addresses": ["00001000"]})
            self.assertEqual(generator.corpus, stage / "full-source/after/decomp/ST.exe")
            self.assertEqual(generator.receipt_path, stage / "full-source/after/recovery/ST.exe/export_receipt.json")
            self.assertEqual(generator.library_family, "LIBRARY_A")
            replay.assert_called_once_with(parent, stage / "trial/after")
            self.assertEqual(control.reference.file_hashes(generator.library_body_root),
                             control.reference.file_hashes(stage / "trial/after"))

    def test_game_control_requires_bound_compiler_payloads_not_only_passed_text(self):
        with tempfile.TemporaryDirectory() as tmp, ExitStack() as mocks:
            repo = Path(tmp); stage = repo / ".st-local/control"
            (stage / "trial").mkdir(parents=True)
            control.link.write_json(stage / "trial/manifest.tsv", {})
            gate = dict(status="game_controls_passed", trial_sha256=control.link.sha(stage / "trial/manifest.tsv"),
                        source_manifests={}, compiler_files={})
            for phase in ("before", "after"):
                root = stage / ("game-" + phase + "-source")
                root.mkdir()
                control.link.write_json(root / "source_manifest.json", {})
                gate["source_manifests"][phase] = control.link.sha(root / "source_manifest.json")
                compiler = stage / ("game-" + phase + "-compiler")
                compiler.mkdir()
                stats = dict(errors=0, warnings=0, translation_units=1, passing_translation_units=1,
                             failing_translation_units=0)
                gate[phase] = stats
                control.link.write_json(compiler / "summary.json", dict(statistics=stats, compiler="fixture",
                    configuration=dict(warnings_included=True, error_limit_per_translation_unit=0),
                    source_manifest_sha256=gate["source_manifests"][phase], program_semantic_sha256=phase))
                (compiler / "issues.jsonl").write_text("")
                gate["compiler_files"][phase] = control.reference.file_hashes(compiler)
            control.link.write_json(stage / "game_source_gate.json", gate)
            mocks.enter_context(patch.object(control, "phase_exports", return_value=({}, dict(before="before", after="after"))))
            payload = mocks.enter_context(patch.object(control.game, "source_payload", return_value={"unit.cpp": "hash"}))
            self.assertEqual(control.verify_game(repo, repo / "scope", stage), gate)
            self.assertEqual(payload.call_count, 2)
            control.link.write_json(stage / "game-after-compiler/summary.json", {"errors": 1})
            with self.assertRaises(control.link.InventoryError):
                control.verify_game(repo, repo / "scope", stage)

    def test_unknown_phase_and_nonlocal_output_refuse_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            for stage, phase in ((repo / ".st-local/control", "maybe"), (repo / "tracked", "after")):
                with self.assertRaises((control.link.InventoryError, ValueError)):
                    control.AffectedSourceInputs(repo, repo / "scope", stage, phase)

    def test_continuation_allows_only_the_unfinished_compiler_leaf(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp).resolve(); stage = repo / ".st-local/control"
            before = repo / ".st-local/retained/tools"; after = repo / "tools"
            for root, version in ((before, 1), (after, 2)):
                root.mkdir(parents=True)
                (root / "st_library_parameter_compile.py").write_text(f"import helper\nVERSION = {version}\n")
                (root / "helper.py").write_text("UNCHANGED = True\n")
            for name in ("game_source_gate.json", "plan/source_binding.tsv", "trial/manifest.tsv"):
                path = stage / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_text("{}\n")
            result = control.resume_binding(repo, stage, before)
            self.assertNotEqual(result["baseline_driver_sha256"], result["candidate_driver_sha256"])
            (after / "helper.py").write_text("UNCHANGED = False\n")
            with self.assertRaisesRegex(control.link.InventoryError, "shared proof/source"):
                control.resume_binding(repo, stage, before)

    def test_phase_facts_keep_extra_caller_instructions_and_exact_parameter_domain(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp); parent = repo / "scope"; stage = repo / ".st-local/control"
            machine = parent / "boundary_audit/machine"; machine.mkdir(parents=True)
            for name in ("types.tsv", "components.tsv", "instructions.tsv", "pcode.tsv"):
                (machine / name).write_text("extra caller machine facts\n")
            functions = [dict(address=a, name="fn_" + a, prototype="old", signature_source="ANALYSIS", convention="__cdecl")
                         for a in ("00001000", "00002000")]
            control.link.write_tsv(machine / "functions.tsv", list(functions[0]), functions)
            slot = dict(function="00001000", kind="parameter", ordinal="0", name="param_1",
                        type="/int *", source="DEFAULT", storage="Stack[0x4]:4", length="4", first_use="0")
            control.link.write_tsv(machine / "slots.tsv", list(slot), [slot])
            (stage / "plan").mkdir(parents=True)
            control.link.write_tsv(stage / "plan/functions.tsv", ["address"], [dict(address=a["address"]) for a in functions])
            proposal = dict(function="00001000", ordinal="0", proposed_parameter_type="/void *",
                            **{"expected_parameter_" + k: slot[k] for k in ("name", "type", "source", "storage")})
            control.link.write_tsv(stage / "plan/proposals.tsv", list(proposal), [proposal])
            (stage / "trial/after").mkdir(parents=True)
            abi = [dict(function=f["address"], **{k: f[k] for k in ("name", "signature_source", "convention")},
                        prototype="after", parameters="param_1\t/void *\tStack[0x4]:4\tDEFAULT\t0") for f in functions]
            def write_abi():
                with (stage / "trial/after/abi.tsv").open("w", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=list(abi[0]), delimiter="\t")
                    writer.writeheader(); writer.writerows(abi)
            write_abi()
            root = control.phase_machine(parent, stage, "after")
            self.assertEqual((root / "machine/instructions.tsv").read_bytes(), (machine / "instructions.tsv").read_bytes())
            self.assertEqual(control.link.read_tsv(root / "machine/slots.tsv")[0]["type"], "/void *")
            self.assertEqual(len(control.link.read_tsv(root / "machine/functions.tsv")), 2)
            self.assertEqual(control.phase_machine(parent, stage, "after"), root)
            abi[0]["parameters"] = "param_1\t/void *\tStack[0x8]:4\tDEFAULT\t0"
            write_abi()
            with self.assertRaisesRegex(control.link.InventoryError, "unchanged-width"):
                control.phase_machine(parent, stage, "after")


if __name__ == "__main__":
    unittest.main()
