import unittest
from pathlib import Path
from unittest.mock import patch

from st_compile_audit import (
    CompileAudit,
    CompileResult,
    AuditError,
    Diagnostic,
    SCHEMA_VERSION,
    classify_value_domain,
    compare_regression_snapshot,
    regression_snapshot,
    require_comparable_baseline,
)


class CompileAuditCommandTests(unittest.TestCase):
    def test_incomparable_baseline_refuses_before_any_tu_compilation(self):
        audit = CompileAudit(Path("/tmp/source"), Path("/tmp/audit"), "clang++", 1, 64, True)
        audit.compiler_version = "clang version 18.1.3"
        current = dict(schema="st-source-compile-regression-baseline", schema_version=1,
                       compiler=audit.compiler_version, configuration=audit.configuration())
        variants = [dict(current, compiler="other compiler"), dict(current, schema_version=0),
                    dict(current, configuration=dict(current["configuration"], warnings_included=False)),
                    dict(current, configuration=dict(current["configuration"], error_limit_per_translation_unit=0))]
        for baseline in variants:
            with self.subTest(baseline=baseline), patch.object(audit, "validate", return_value=[Path("unit.cpp")]), \
                    patch.object(audit, "compile_one") as compile_one:
                with self.assertRaises(AuditError):
                    audit.run(baseline)
                compile_one.assert_not_called()

    def test_early_and_final_comparability_share_exact_configuration(self):
        summary = CompileRegressionTests.summary()
        snapshot = regression_snapshot(summary, [])
        self.assertIsNone(require_comparable_baseline(snapshot, summary))
        self.assertEqual(compare_regression_snapshot(snapshot, snapshot)["status"], "passed")

    def test_recovered_x86_source_uses_ilp32_data_model(self):
        audit = CompileAudit(
            source_tree=Path("/tmp/source-tree"),
            output=Path("/tmp/audit"),
            compiler="/usr/bin/clang++",
            jobs=1,
            error_limit=64,
            include_warnings=False,
        )

        command = audit.command(Path("/tmp/source-tree/source/unit.cpp"))

        self.assertEqual(4, SCHEMA_VERSION)
        self.assertIn("-m32", command)
        self.assertIn("-std=c++17", command)
        self.assertIn("-D_TIME_BITS=64", command)
        self.assertIn("-D_FILE_OFFSET_BITS=64", command)
        self.assertLess(command.index("-m32"), command.index("-fsyntax-only"))

    def test_q057_value_domains_do_not_replace_regression_kind(self):
        self.assertEqual(
            "pointer_float",
            classify_value_domain("C-style cast from 'uint *' to 'float' is not allowed"),
        )
        self.assertEqual(
            "pointer_switch",
            classify_value_domain(
                "statement requires expression of integer type ('undefined1 *' invalid)"
            ),
        )
        self.assertEqual(
            "void_value",
            classify_value_domain("cannot cast from type 'void' to pointer type 'uint *'"),
        )


class CompileRegressionTests(unittest.TestCase):
    @staticmethod
    def summary():
        return {
            "compiler": "clang version 18.1.3",
            "configuration": {
                "target_data_model": "ilp32",
                "pointer_width_bits": 32,
                "language": "c++17",
                "ms_extensions": True,
                "error_limit_per_translation_unit": 2,
                "warnings_included": False,
            },
            "source_manifest_sha256": "manifest",
            "input_manifest_sha256": "input",
            "program_semantic_sha256": "program",
        }

    @staticmethod
    def diagnostic(unit, kind, address="", message="problem", value_domain=""):
        return Diagnostic(
            translation_unit=unit,
            location=(
                f"decomp/ST.exe/functions/{address}/decomp.c"
                if address else unit
            ),
            line=10,
            column=2,
            severity="error",
            kind=kind,
            message=message,
            address=address,
            value_domain_family=value_domain,
        )

    def test_gate_rejects_address_family_growth_and_new_unaddressed_error(self):
        unit = "source/unit.cpp"
        baseline = regression_snapshot(self.summary(), [CompileResult(
            unit, 1, (self.diagnostic(unit, "call_arity", "00102030"),)
        )])
        current = regression_snapshot(self.summary(), [CompileResult(
            unit, 1, (
                self.diagnostic(unit, "call_arity", "00102030"),
                self.diagnostic(unit, "call_arity", "00102030"),
                self.diagnostic(unit, "undeclared_identifier", message="missing x"),
            )
        )])

        report = compare_regression_snapshot(baseline, current)

        self.assertEqual("failed", report["status"])
        kinds = {item["kind"] for item in report["regressions"]}
        self.assertIn("address_error_family_increased", kinds)
        self.assertIn("unaddressed_error_appeared", kinds)
        self.assertIn("translation_unit_newly_reached_error_limit", kinds)

    def test_gate_rejects_previously_passing_unit_and_accepts_improvement(self):
        unit = "source/unit.cpp"
        baseline = regression_snapshot(
            self.summary(), [CompileResult(unit, 0, ())]
        )
        failed = regression_snapshot(self.summary(), [CompileResult(
            unit, 1, (self.diagnostic(unit, "other", "00102030"),)
        )])
        improved = regression_snapshot(
            self.summary(), [CompileResult(unit, 0, ())]
        )

        self.assertEqual(
            "failed", compare_regression_snapshot(baseline, failed)["status"]
        )
        self.assertEqual(
            "passed", compare_regression_snapshot(baseline, improved)["status"]
        )

    def test_gate_ratchets_q057_value_domain_by_address(self):
        unit = "source/value.cpp"
        baseline = regression_snapshot(
            self.summary(), [CompileResult(unit, 0, ())]
        )
        current = regression_snapshot(self.summary(), [CompileResult(
            unit, 1, (self.diagnostic(
                unit, "other", "00605B60",
                "statement requires expression of integer type",
                "pointer_switch",
            ),)
        )])

        report = compare_regression_snapshot(baseline, current)

        self.assertEqual("failed", report["status"])
        self.assertTrue(any(
            item["kind"] == "address_value_domain_family_increased" and
            item["address"] == "00605B60" and
            item["family"] == "pointer_switch"
            for item in report["regressions"]
        ))

    def test_truncated_baseline_does_not_invent_new_address_families(self):
        unit = "source/large.cpp"
        baseline = regression_snapshot(self.summary(), [CompileResult(
            unit, 1, (
                self.diagnostic(unit, "old_family", "00102030"),
                self.diagnostic(unit, "diagnostic_limit", "00102030"),
            )
        )])
        current = regression_snapshot(self.summary(), [CompileResult(
            unit, 1, (self.diagnostic(unit, "exposed_family", "00102030"),)
        )])

        report = compare_regression_snapshot(baseline, current)

        self.assertEqual("passed", report["status"])


if __name__ == "__main__":
    unittest.main()
