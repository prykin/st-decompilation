from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import st_library_parameter_control as audit


class ParameterControlTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        self.stage = self.repo / ".st-local/control"
        self.parent = self.repo / "scope"
        self.report = self.stage / "affected-library-compiler-gate"
        self.report.mkdir(parents=True)
        (self.stage / "trial").mkdir()
        (self.parent / "breakpoint_debt").mkdir(parents=True)
        self.members = {"00001000": "LIBRARY_A", "00002000": "LIBRARY_B"}
        for name in ("trial/manifest.tsv", "affected_compiler_coverage.json", "game_source_gate.json"):
            audit.link.write_json(self.stage / name, {})
        audit.link.write_tsv(self.stage / "affected_compiler_coverage.tsv",
            ["address", "kind", "family", "selected"],
            [dict(address=a, kind="library", family=f, selected=int(a == "00001000"))
             for a, f in self.members.items()])
        self.gate = dict(status="passed", persistent_application=False, abi_accepted=False,
            windows_provider_accepted=False, translation_units=2, compiler="fixture",
            trial_sha256=audit.link.sha(self.stage / "trial/manifest.tsv"),
            coverage_sha256=audit.link.sha(self.stage / "affected_compiler_coverage.json"),
            driver_producer_sha256=audit.control.producer_digest(Path(audit.control.__file__)),
            source_manifests={}, files={})
        for phase in ("before", "after"):
            root = self.stage / ("library-" + phase + "-source")
            (root / "source").mkdir(parents=True)
            for address in self.members:
                (root / "source" / (address + ".cpp")).write_text("void body() {}\n")
            (root / "include/st").mkdir(parents=True)
            for name in ("recovered_types.hpp", "recovered_globals.hpp", "pseudocode_runtime.hpp"):
                (root / "include/st" / name).write_text("#pragma once\n")
            payload = audit.control.reference.file_hashes(root)
            audit.link.write_json(root / "source_manifest.json", dict(mode="shared_boundary_control",
                abi_accepted=False, affected_library_members=self.members, program_semantic_sha256=phase,
                shared_boundary=dict(phase=phase, trial_sha256=self.gate["trial_sha256"],
                    coverage_sha256=self.gate["coverage_sha256"],
                    game_gate_sha256=audit.link.sha(self.stage / "game_source_gate.json"),
                    mutation_scope="exact sealed parameter proposals only; caller ownership retained"),
                files=[dict(path=p, sha256=h) for p, h in payload.items()]))
            self.gate["source_manifests"][phase] = audit.link.sha(root / "source_manifest.json")
            (self.stage / "full-source" / phase / "recovery/ST.exe").mkdir(parents=True)
            audit.link.write_json(self.stage / "full-source" / phase / "recovery/ST.exe/export_receipt.json",
                                  dict(program_semantic_sha256=phase))
            audit.link.write_tsv(self.report / (phase + "_members.tsv"),
                ["address", "compiled", "errors", "warnings"],
                [dict(address=a, compiled=1, errors=0, warnings=0) for a in self.members])
            audit.link.write_tsv(self.report / (phase + "_diagnostics.tsv"),
                                ["address", "severity", "kind", "message"], [])
            self.gate[phase + "_errors"] = self.gate[phase + "_warnings"] = 0
        self.gate["files"] = {n: audit.link.sha(self.report / n) for n in audit.control.compiler.REPORTS}
        audit.link.write_json(self.parent / "breakpoint_debt/summary.json", dict(compiler="fixture"))
        audit.link.write_tsv(self.parent / "breakpoint_debt/diagnostics.tsv",
                            ["address", "severity", "kind", "message"], [])

    def verify(self, gate=None):
        # The phase projection has its own real-file contracts in the compiler
        # adapter tests; these fixtures exercise the downstream report ledger.
        with patch.object(audit.control, "phase_machine"):
            return audit.verify_libraries(self.repo, self.parent, self.stage, gate or self.gate)

    def test_complete_controls_replay_without_compiler_or_source_writer(self):
        with patch.object(audit.control.AffectedSourceInputs, "generate", side_effect=AssertionError), \
             patch.object(audit.control.compiler.TrialCompiler, "compile_one", side_effect=AssertionError):
            self.assertEqual(self.verify(), self.gate)

    def test_stale_overclaimed_or_failed_capsule_refuses(self):
        for key, value in (("status", "failed"), ("abi_accepted", True),
                ("persistent_application", True), ("windows_provider_accepted", True),
                ("driver_producer_sha256", "stale"), ("translation_units", 1)):
            with self.subTest(key=key):
                gate = dict(self.gate, **{key: value})
                with self.assertRaises(audit.link.InventoryError):
                    self.verify(gate)

    def test_changed_source_byte_refuses_even_with_untouched_passed_gate(self):
        (self.stage / "library-after-source/source/00002000.cpp").write_text("void changed() {}\n")
        with self.assertRaises(audit.link.InventoryError):
            self.verify()

    def test_rehashed_owner_and_program_changes_still_refuse(self):
        path = self.stage / "library-after-source/source_manifest.json"
        original = audit.link.read_json(path)
        for key, value in (("mode", "reference_only"), ("program_semantic_sha256", "before"),
                           ("affected_library_members", {"00001000": "LIBRARY_A"})):
            with self.subTest(key=key):
                changed = deepcopy(original)
                changed[key] = value
                audit.link.write_json(path, changed)
                self.gate["source_manifests"]["after"] = audit.link.sha(path)
                with self.assertRaises(audit.link.InventoryError):
                    self.verify()

    def test_diagnostic_tampering_and_missing_extra_caller_refuse(self):
        path = self.report / "after_members.tsv"
        audit.link.write_tsv(path, ["address", "compiled", "errors", "warnings"],
                            [dict(address="00001000", compiled=1, errors=0, warnings=0)])
        self.gate["files"]["after_members.tsv"] = audit.link.sha(path)
        with self.assertRaises(audit.link.InventoryError):
            self.verify()

    def test_rehashed_diagnostic_growth_is_not_a_new_baseline(self):
        audit.link.write_tsv(self.report / "after_members.tsv",
            ["address", "compiled", "errors", "warnings"],
            [dict(address=a, compiled=1, errors=0, warnings=int(a == "00002000")) for a in self.members])
        audit.link.write_tsv(self.report / "after_diagnostics.tsv",
            ["address", "severity", "kind", "message"],
            [dict(address="00002000", severity="warning", kind="other", message="new caller warning")])
        self.gate["files"] = {n: audit.link.sha(self.report / n) for n in audit.control.compiler.REPORTS}
        self.gate["after_warnings"] = 1
        with self.assertRaisesRegex(audit.link.InventoryError, "regression"):
            self.verify()


if __name__ == "__main__":
    unittest.main()
