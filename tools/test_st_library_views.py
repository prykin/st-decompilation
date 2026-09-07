import copy
from collections import defaultdict
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

import st_library_views as views
import st_link_surface as link


class LibraryViewTests(unittest.TestCase):
    def facts(self):
        f = views.Facts.__new__(views.Facts)
        f.tokens, f.ops, f.raw_ops, f.slots = (defaultdict(list) for _ in range(4))
        f.ins, f.defs, f.types = {}, {}, {}
        return f

    def op(self, facts, opcode, output, args, anchor="00001010"):
        op = dict(function="00001000", anchor=anchor, opcode=opcode, output=output, args=args)
        facts.ops["00001000", anchor].append(op)
        if output:
            facts.defs["00001000", output] = op
        return op

    def token(self, text, **extra):
        return dict(text=text, anchor="00001010", opcode="PTRSUB", node="", field_offset="-1", **extra)

    def gap_fixture(self, store=False):
        f = self.facts()
        f.types = {"/int": dict(length="4"), "/Packed": dict(length="12")}
        body = "*(int *)&ptr->field_0x3" + (" = value;" if store else ";")
        f.tokens["00001000", 1] = [dict(text="ptr", anchor="00001010", node="register:4:4", type="/Packed *"),
                                  dict(text="field_0x3", anchor="00001010", field_offset="3")]
        f.ins["00001000", "00001010"] = dict(mnemonic="MOV")
        self.op(f, "PTRSUB", "unique:10:4", ["register:4:4", "const:3:4"])
        self.op(f, "CAST", "unique:11:4", ["unique:10:4"])
        self.op(f, "STORE" if store else "LOAD", "" if store else "register:0:4",
                ["const:1a1:4", "unique:11:4"] + (["register:0:4"] if store else []))
        f.raw_ops["00001000", "00001010"] = [" ---  STORE (const, 0x1a1, 4), (unique, 0x1, 4), (register, 0x0, 4)" if store else
                                               "(register, 0x0, 4) LOAD (const, 0x1a1, 4), (unique, 0x1, 4)"]
        return f, body

    def test_unaligned_read_is_exact_view_not_new_member(self):
        f, body = self.gap_fixture()
        r = views.storage_candidate(f, "00001000", body, views.GAP.search(body), False)
        self.assertEqual(r["status"], "apply")
        self.assertEqual(views.apply_body(body, [r]), "STLibraryRead<int, 0x3>(*ptr);")

    def test_unaligned_store_uses_write_proxy_not_assignment_to_cast(self):
        f, body = self.gap_fixture(True)
        r = views.storage_candidate(f, "00001000", body, views.GAP.search(body), False)
        self.assertEqual(r["status"], "apply")
        self.assertEqual(views.apply_body(body, [r]), "STLibraryView<int, 0x3>(*ptr) = value;")

    def test_reject_high_type_without_exact_raw_width(self):
        f, body = self.gap_fixture()
        f.raw_ops.clear()
        self.assertEqual(views.storage_candidate(f, "00001000", body, views.GAP.search(body), False)["status"], "review")

    def test_reject_different_machine_root(self):
        f, body = self.gap_fixture()
        f.defs["00001000", "unique:10:4"]["args"][0] = "register:8:4"
        self.assertEqual(views.storage_candidate(f, "00001000", body, views.GAP.search(body), False)["status"], "review")

    def test_reject_out_of_bounds_or_ambiguous_type_width(self):
        f, body = self.gap_fixture()
        for types in ({"/int": dict(length="4"), "/Packed": dict(length="6")},
                      {**f.types, "/foreign/int": dict(length="8")}):
            f.types = types
            self.assertEqual(views.storage_candidate(f, "00001000", body, views.GAP.search(body), False)["status"], "review")

    def test_compound_store_is_not_partially_rewritten(self):
        f, body = self.gap_fixture()
        body = body[:-1] + " += 1;"
        self.assertEqual(views.storage_candidate(f, "00001000", body, views.GAP.search(body), False)["status"], "review")

    def test_stack_phi_requires_all_inputs_at_same_subspan(self):
        f = self.facts()
        self.op(f, "MULTIEQUAL", "unique:1:4", ["stack:fffffffffffffff4:4@00001010:1", "stack:fffffffffffffff4:4@00001020:1"])
        self.assertTrue(f.stack_origin("00001000", "unique:1:4", 4, -12))
        f.defs["00001000", "unique:1:4"]["args"][1] = "stack:fffffffffffffff8:4@00001020:1"
        self.assertFalse(f.stack_origin("00001000", "unique:1:4", 4, -12))

    def test_recursive_phi_or_changed_width_cannot_anchor_itself(self):
        f = self.facts()
        self.op(f, "MULTIEQUAL", "unique:1:4", ["unique:1:4"])
        self.assertFalse(f.stack_origin("00001000", "unique:1:4", 4, -12))
        self.assertFalse(f.stack_origin("00001000", "stack:fffffffffffffff4:2", 4, -12))

    def test_comments_do_not_create_views(self):
        f = self.facts()
        rows, declarations = views.generate(f, {"00001000": '/* x._4_4_; swi(3); */\nchar *s = "swi(3)";'}, [])
        self.assertEqual(rows, [])
        self.assertEqual(declarations, {})

    def test_breakpoint_remains_review_not_abort_or_provider_stub(self):
        f = self.facts()
        f.tokens["00001000", 1] = [dict(text="swi", anchor="00001010")]
        f.ins["00001000", "00001010"] = dict(address="00001010", mnemonic="INT3", length="1")
        f.ins["00001000", "00001011"] = dict(address="00001011", mnemonic="MOV")
        rows, _ = views.generate(f, {"00001000": "p = swi(3); r = (*p)(); return r;"}, [])
        self.assertEqual(rows[0]["status"], "review")
        self.assertIn("00001011", rows[0]["reason"])
        self.assertEqual(rows[0]["replacement"], "")

    def test_stale_and_overlapping_edits_rejected(self):
        e = dict(start=0, end=3, original="abc", replacement="x", status="apply")
        with self.assertRaises(link.InventoryError):
            views.apply_body("abd", [e])
        with self.assertRaises(link.InventoryError):
            views.apply_body("abc", [e, e])

    def test_image_extent_not_inferred_from_label_name(self):
        f = self.facts()
        body = "call(&DAT_11223344);"
        f.tokens["00001000", 1] = [dict(text="DAT_11223344", anchor="00001010", opcode="PTRSUB")]
        image = dict(function="00001000", name="DAT_11223344", status="bounded_ascii", address="11223344",
                     length="3", text="%s", writable="true", anchor="00001008")
        rows, dec = views.generate(f, {"00001000": body}, [image])
        self.assertEqual(dec, {})
        self.op(f, "PTRSUB", "unique:1:4", ["const:0:4", "const:11223344:4"])
        rows, dec = views.generate(f, {"00001000": body}, [image])
        self.assertEqual(dec["DAT_11223344"]["length"], 3)
        self.assertEqual(views.apply_body(body, rows), "call(DAT_11223344);")
        self.assertEqual(views.generate(f, {"00001000": "call(&DAT_11223344 + 1);"}, [image])[1], {})

    def test_gate_cannot_trade_one_function_regression_for_total_gain(self):
        before = [dict(address=a, errors=e, warnings=0, listing_signature="int f()", decompiler_signature="int f()", signature_source="USER_DEFINED")
                  for a, e in (("00001000", 2), ("00002000", 0))]
        after = copy.deepcopy(before)
        after[0]["errors"], after[1]["errors"] = 0, 1
        with patch.object(link, "read_tsv", return_value=before):
            with self.assertRaises(link.InventoryError):
                views.regression_gate(Path("scope"), after, [])

    def test_gate_refuses_signature_change_even_with_zero_errors(self):
        row = dict(address="00001000", errors=0, warnings=0, listing_signature="int f()", decompiler_signature="int f()", signature_source="USER_DEFINED")
        after = dict(row, listing_signature="void *f()")
        with patch.object(link, "read_tsv", return_value=[row]):
            with self.assertRaises(link.InventoryError):
                views.regression_gate(Path("scope"), [after], [])

    def test_probe_can_expose_but_not_hide_warnings(self):
        row = dict(address="00001000", errors=1, warnings=0, listing_signature="int f()", decompiler_signature="int f()", signature_source="USER_DEFINED")
        error = dict(address="00001000", severity="error", kind="undeclared_identifier", message="missing image label")
        warning = dict(address="00001000", severity="warning", kind="other", message="writable strings")
        after = dict(row, errors=0, warnings=1)
        def read(path):
            return [row] if path.name == "members.tsv" else [error]
        with patch.object(link, "read_tsv", side_effect=read):
            result = views.regression_gate(Path("scope"), [after], [warning], [after], [warning])
            self.assertEqual(result["status"], "passed")
            self.assertEqual(result["newly_visible_probe_diagnostics"], 1)
            self.assertEqual(result["members"][0]["warnings"], 1)
            with self.assertRaises(link.InventoryError):
                views.regression_gate(Path("scope"), [after], [warning], [dict(after, warnings=0)], [])

    def test_probe_cannot_license_new_errors(self):
        row = dict(address="00001000", errors=1, warnings=0, listing_signature="int f()", decompiler_signature="int f()", signature_source="USER_DEFINED")
        old = dict(address="00001000", severity="error", kind="undeclared_identifier", message="missing image label")
        new = dict(old, kind="assignment_type", message="new pointer conflict")
        with patch.object(link, "read_tsv", side_effect=lambda p: [row] if p.name == "members.tsv" else [old]):
            with self.assertRaises(link.InventoryError):
                views.regression_gate(Path("scope"), [row], [new], [row], [new])

    def test_producer_only_baseline_rebind_requires_exact_payload(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            baseline, debt, source = (root / name for name in ("baseline", "debt", "source"))
            for path in (baseline, debt, source):
                path.mkdir()
            for name in views.BASELINE_REPORT_PAYLOADS:
                (baseline / name).write_text(name + "\n")
                (debt / name).write_text(name + "\n")
            link.write_json(baseline / "summary.json", {"binding": {"producer": "old"}, "errors": 3})
            link.write_json(debt / "summary.json", {"binding": {"producer": "new"}, "errors": 3})
            manifest = {key: key for key in views.BASELINE_SOURCE_KEYS}
            manifest["files"] = [{"path": "source/00001000.cpp", "sha256": "abc", "size": 3}]
            link.write_json(baseline / "source_manifest.json", manifest)
            link.write_json(source / "source_manifest.json", dict(manifest, generator_sha256="changed"))
            self.assertTrue(views.equivalent_compiler_baseline(baseline, debt, source))
            (debt / "diagnostics.tsv").write_text("new diagnostic\n")
            self.assertFalse(views.equivalent_compiler_baseline(baseline, debt, source))
            (debt / "diagnostics.tsv").write_text("diagnostics.tsv\n")
            changed = dict(manifest)
            changed["files"] = [{"path": "source/00001000.cpp", "sha256": "def", "size": 3}]
            link.write_json(source / "source_manifest.json", changed)
            self.assertFalse(views.equivalent_compiler_baseline(baseline, debt, source))
            link.write_json(source / "source_manifest.json", manifest)
            link.write_json(debt / "summary.json", {"binding": {"producer": "new"}, "errors": 4})
            self.assertFalse(views.equivalent_compiler_baseline(baseline, debt, source))


if __name__ == "__main__":
    unittest.main()
