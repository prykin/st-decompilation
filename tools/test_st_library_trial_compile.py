import unittest
import tempfile
from pathlib import Path
import st_library_trial_compile as t
import st_link_surface as link

class TrialCompilerTests(unittest.TestCase):
    def test_diagnostic_locations_survive_trial_serialization(self):
        from types import SimpleNamespace
        import st_library_trial_compile as compiler
        diagnostic = SimpleNamespace(severity='error', kind='call_argument_type', message='bad /repo/value',
                                     line=71, column=35, location='/repo/functions/00001000/decomp.c')
        row = compiler.diagnostic_row(Path('/repo'), '00001000', diagnostic)
        self.assertEqual((row['line'], row['column']), (71, 35))
        self.assertEqual(row['location'], '<repo>/functions/00001000/decomp.c')
        self.assertEqual(row['message'], 'bad <repo>/value')

    def test_trial_adapter_cannot_replace_source_writer_methods(self):
        methods = {name for name, value in t.TrialSourceInputs.__dict__.items() if callable(value)}
        self.assertEqual(methods, {"__init__"})

    def test_equal_totals_do_not_hide_new_error_family(self):
        row = dict(address="00001000", errors=1, warnings=0)
        a = dict(address="00001000", severity="error", kind="argument_type", message="bad pointer")
        b = dict(a, kind="void_value", message="void consumed")
        with self.assertRaises(link.InventoryError):
            t.compiler_gate([row], [row], [a], [b])

    def test_one_improvement_does_not_pay_for_another_function_regression(self):
        before = [dict(address="00001000", errors=1, warnings=0), dict(address="00002000", errors=0, warnings=0)]
        after = [dict(before[0], errors=0), dict(before[1], errors=1)]
        with self.assertRaises(link.InventoryError):
            t.compiler_gate(before, after, [], [])

    def test_new_cast_tower_or_live_in_rejected(self):
        for body in ("p = (T *)f();", "undefined4 ****p;", "return extraout_EAX;"):
            with self.assertRaises(link.InventoryError):
                t.readability_gate("p = f();", body)

    def test_existing_debt_can_remain_but_not_grow(self):
        body = "undefined4 ****p; p = (T *)f();"
        t.readability_gate(body, body)
        row = dict(address="00001000", errors=1, warnings=1)
        t.compiler_gate([row], [dict(row, errors=0)], [], [])

    def test_summary_requires_exact_diagnostic_coverage(self):
        row = dict(address="00001000", compiled=0, errors=1, warnings=0)
        d = dict(address="00001000", severity="error", kind="argument_type", message="bad pointer")
        t.validate_results([row], [d])
        for rows, diagnostics in (([row], []), ([dict(row, compiled=1)], [d]),
                                  ([row, row], [d]), ([row], [dict(d, address="00002000")])):
            with self.assertRaises(link.InventoryError):
                t.validate_results(rows, diagnostics)

    def test_report_rejects_changed_files_and_recounted_totals(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for phase in ("before", "after"):
                link.write_tsv(root / (phase + "_members.tsv"), ["address", "compiled", "errors", "warnings"],
                    [dict(address="00001000", compiled=1, errors=0, warnings=0)])
                link.write_tsv(root / (phase + "_diagnostics.tsv"), ["address", "severity", "kind", "message"], [])
            summary = dict(translation_units=1, before_errors=0, after_errors=0, before_warnings=0, after_warnings=0,
                           files={name: link.sha(root / name) for name in t.REPORTS})
            t.verify_report(root, summary)
            with self.assertRaises(link.InventoryError):
                t.verify_report(root, dict(summary, translation_units=2))
            (root / "after_members.tsv").write_text("address\tcompiled\terrors\twarnings\n00001000\t1\t0\t1\n")
            with self.assertRaises(link.InventoryError):
                t.verify_report(root, summary)

    def test_new_diagnostic_with_fewer_errors_still_rejected(self):
        old = dict(address="00001000", errors=2, warnings=0)
        new = dict(old, errors=1)
        diagnostic = dict(address="00001000", severity="error", kind="void_value", message="void consumed")
        with self.assertRaises(link.InventoryError):
            t.compiler_gate([old], [new], [], [diagnostic])

    def test_java_promotion_hash_is_raw_and_python_identity_is_transitive(self):
        with tempfile.TemporaryDirectory() as directory:
            tools = Path(directory) / "tools"
            tools.mkdir()
            entry = tools / "entry.py"
            helper = tools / "helper.py"
            entry.write_text("from helper import value\n")
            helper.write_text("value = 1\n")
            first = t.compiler_driver_bindings(entry)
            self.assertEqual(first[0], link.digest(entry))
            helper.write_text("value = 2\n")
            second = t.compiler_driver_bindings(entry)
            self.assertEqual(first[0], second[0])
            self.assertNotEqual(first[1], second[1])

if __name__ == "__main__":
    unittest.main()
