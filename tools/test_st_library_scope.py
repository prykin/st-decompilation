import json
import tempfile
import unittest
from pathlib import Path

import st_link_surface as link
import st_library_scope as library
import test_st_link_surface as link_tests


class LibraryScopeTests(unittest.TestCase):
    def fixture(self, root):
        machine = link_tests.LinkSurfaceTests().fixture(root)
        for name in ("STLibraryScope.java", "STLibraryEvidenceAnalyzer.java"):
            (root / "scripts" / name).write_text("// fixture\n")
        inventory = root / "inventory"
        link.build(root, machine, inventory)
        plan = root / "plan"
        data = library.selection(root, inventory, ["DKW_TEST"])
        library.write_plan(data, plan)
        return inventory, plan

    def machine(self, root, plan):
        output = root / "evidence"
        output.mkdir()
        functions = [dict(address=r["address"], role=r["role"], name="f_" + r["address"],
                          symbol_source="USER_DEFINED", signature_source="USER_DEFINED", convention="__cdecl",
                          custom_storage="false", varargs="false", thunk="false", thunk_target="",
                          prototype="int f(void)", tags="LIBRARY_DKW_TEST" if r["address"] == "00001100" else "",
                          markers="STPrototypeApplier") for r in link.read_tsv(plan / "inspect_functions.tsv")]
        tables = {
            "functions.tsv": (list(functions[0]), functions),
            "slots.tsv": (["function", "kind", "ordinal", "name", "storage", "type", "length", "source", "first_use"],
                          [dict(function="00001100", kind="return", ordinal=-1, name="", storage="EAX:4", type="/int", length=4, source="USER_DEFINED", first_use=0)]),
            "instructions.tsv": (["function", "address", "length", "mnemonic", "instruction", "flow", "fallthrough", "targets"],
                                  [self.instruction(f["address"], "RET", "RETURN", "", function=f["address"]) for f in functions]),
            "types.tsv": (["path", "kind", "length", "archive", "archive_kind"],
                          [dict(path="/int", kind="IntegerDataType", length=4, archive="builtin", archive_kind="BUILT_IN")]),
            "components.tsv": (["path", "offset", "length", "name", "type"], []),
            "type_links.tsv": (["parent", "child", "role"], []),
            "type_details.tsv": (["path", "property", "value"], []),
            "globals.tsv": (["address", "name", "symbol_source", "type", "length"], []),
            "pcode.tsv": (["function", "address", "sequence", "pcode"], []),
            "references.tsv": (["function", "from", "to", "kind", "operand", "source"], []),
            "strings.tsv": (["function", "anchor", "address", "value"], []),
        }
        for name, (columns, rows) in tables.items():
            link.write_tsv(output / name, columns, rows)
        binding = {r["key"]: r["value"] for r in link.read_tsv(plan / "binding.tsv")}
        metadata = dict(schema="st-library-machine-v1", program_semantic_sha256=binding["program_semantic_sha256"],
                        scope_binding_sha256=link.sha(plan / "binding.tsv"),
                        analyzer_sha256=link.sha(root / "scripts/STLibraryEvidenceAnalyzer.java"),
                        scope_helper_sha256=link.sha(root / "scripts/STLibraryScope.java"),
                        **{name: link.sha(output / name) for name in library.MACHINE_FILES})
        link.write_tsv(output / "manifest.tsv", ["key", "value"], [dict(key=k, value=v) for k, v in sorted(metadata.items())])
        return output

    @staticmethod
    def instruction(at, text, flow, following, targets="", function="00001000"):
        return dict(function=function, address=at, length=1, mnemonic=text.split()[0], instruction=text,
                    flow=flow, fallthrough=following, targets=targets)

    def test_scope_uses_tags_and_entry_witness_not_directory_or_name(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            inventory, plan = self.fixture(root)
            rows = link.read_tsv(plan / "selection.tsv")
            self.assertEqual(rows, [dict(address="00001100", family="LIBRARY_DKW_TEST")])
            inspected = {r["address"]: r["role"] for r in link.read_tsv(plan / "inspect_functions.tsv")}
            self.assertEqual(inspected["00001000"], "boundary_read_only")
            scope = link.read_json(plan / "scope.json")
            self.assertFalse(scope["mutation_enabled"])
            self.assertFalse(scope["legacy_analyzers_enabled"])
            self.assertFalse(scope["artifact_roots_materialized"])
            library.verify_plan(root, inventory, plan)
            with self.assertRaises(link.InventoryError):
                library.selection(root, inventory, ["NOT_REAL"])

    def test_unsafe_family_paths_and_empty_selection_rejected(self):
        for value in ("../DKW", "/DKW", "LIBRARY_DKW/TEST", "LIBRARY_", "DKW-TEST"):
            with self.subTest(value=value), self.assertRaises(link.InventoryError):
                library.family_name(value)

    def test_output_cannot_overwrite_accepted_or_live_trees(self):
        root = Path("/fixture")
        for relative in ("src/ST.exe", "decomp/ST.exe", "ghidra", "proj", "bin", ".git",
                         "recovery/ST.exe/link_surface", "."):
            with self.subTest(relative=relative), self.assertRaises(link.InventoryError):
                library.require_safe_output(root, root / relative)
        library.require_safe_output(root, root / "recovery/ST.exe/libraries/DKW/TEST")
        library.require_safe_output(root, root / ".st-local/plan")

    def test_duplicate_families_are_canonical_and_sets_stable(self):
        root = Path("/repo")
        self.assertEqual(library.scope_path(root, ["DKW_TEST", "DKW_TEST"]),
                         root / "recovery/ST.exe/libraries/DKW/TEST")
        self.assertEqual(library.scope_path(root, ["DKW_TEST", "OURLIB_TEST"]),
                         library.scope_path(root, ["OURLIB_TEST", "DKW_TEST"]))

    def test_ambiguous_library_tags_never_expand_selection(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            inventory, _ = self.fixture(root)
            path = root / "decomp/ST.exe/functions.json"
            functions = link.read_json(path)
            functions[1]["tags"].append("LIBRARY_OURLIB_TEST")
            link.write_json(path, functions)
            sm = root / "src/ST.exe/source_manifest.json"
            source = link.read_json(sm)
            source["input_files"]["functions.json"] = link.sha(path)
            link.write_json(sm, source)
            link.build(root, root / "machine", inventory)
            with self.assertRaisesRegex(link.InventoryError, "no unambiguous"):
                library.selection(root, inventory, ["DKW_TEST", "OURLIB_TEST"])

    def test_no_recorded_path_does_not_select_family_members(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            inventory, _ = self.fixture(root)
            body = root / "src/ST.exe/test.cpp"
            body.write_text(body.read_text().replace("st::fn_00001100();", ""))
            sm = root / "src/ST.exe/source_manifest.json"
            source = link.read_json(sm)
            source["files"][0]["sha256"] = link.sha(body)
            link.write_json(sm, source)
            refs = root / "machine/references.tsv"
            rows = [r for r in link.read_tsv(refs) if r["to"] != "00001100"]
            link.write_tsv(refs, ["from", "to", "kind", "operand"], rows)
            mm = root / "machine/manifest.tsv"
            binding = link.read_tsv(mm)
            for r in binding:
                if r["key"] == "references.tsv":
                    r["value"] = link.sha(refs)
            link.write_tsv(mm, ["key", "value"], binding)
            link.build(root, root / "machine", inventory)
            with self.assertRaisesRegex(link.InventoryError, "no unambiguous"):
                library.selection(root, inventory, ["DKW_TEST"])

    def test_plan_tampering_and_stale_helper_fail_closed(self):
        for target in ("plan/selection.tsv", "plan/inspect_functions.tsv", "scripts/STLibraryScope.java"):
            with tempfile.TemporaryDirectory() as temp, self.subTest(target=target):
                root = Path(temp)
                inventory, plan = self.fixture(root)
                path = root / target
                path.write_text(path.read_text() + " ")
                with self.assertRaises(link.InventoryError):
                    library.verify_plan(root, inventory, plan)

    def test_cfg_ret_cleanup_is_not_caller_or_type_proof(self):
        rows = [self.instruction("00001000", "JZ 0x1002", "CONDITIONAL_JUMP", "00001001", "00001002"),
                self.instruction("00001001", "RET 0x8", "RETURN", ""),
                self.instruction("00001002", "RET 0x8", "RETURN", "")]
        facts = library.cfg_facts("00001000", rows)
        self.assertEqual(facts["cleanup_bytes"], 8)
        self.assertTrue(facts["complete"])
        rows[-1]["instruction"] = "RET 0x4"
        self.assertEqual(library.cfg_facts("00001000", rows)["cleanup_bytes"], "")

    def test_cfg_unknown_tails_computed_jumps_and_missing_instructions_stay_open(self):
        for text, flow, targets in (("JMP EAX", "COMPUTED_JUMP", "00001001"),
                                    ("JMP 0x2000", "UNCONDITIONAL_JUMP", "00002000")):
            rows = [self.instruction("00001000", text, flow, "", targets),
                    self.instruction("00001001", "RET", "RETURN", "")]
            facts = library.cfg_facts("00001000", rows)
            self.assertFalse(facts["complete"])
            self.assertEqual(facts["cleanup_bytes"], "")

    def test_no_tag_or_source_flag_can_validate_signature(self):
        functions = [dict(address="00001000", role="selected", name="Known", symbol_source="USER_DEFINED",
                          signature_source="USER_DEFINED", prototype="void Known(Foo*)", tags="RECOVERED_PROTOTYPE")]
        facts = {"00001000": dict(cleanup_bytes=4, return_sites="00001005")}
        strings = [dict(function="00001000", anchor="00001001", address="00002000", value="Known")]
        rows = library.shadow_rows(functions, [], strings, facts, [])
        signature = next(r for r in rows if r["target"] == "signature")
        self.assertEqual(signature["disposition"], "legacy_unproven")
        self.assertEqual(signature["trusted_for_abi"], 0)
        self.assertEqual(signature["protected"], 1)
        self.assertEqual(signature["comparison"], "partial_fact_only")

    def test_pe_name_identity_never_validates_function_signature(self):
        f = dict(address="EXTERNAL:00000001", role="boundary_read_only", name="KERNEL32.dll::X",
                 symbol_source="IMPORTED", signature_source="IMPORTED", prototype="void X()")
        imports = [dict(external_targets=f["address"], iat_address="00002000", library="KERNEL32.dll", name="X")]
        rows = library.shadow_rows([f], [], [], {}, imports)
        self.assertEqual(next(r for r in rows if r["target"] == "symbol")["disposition"], "independently_proved")
        self.assertTrue(all(r["trusted_for_abi"] == 0 for r in rows))

    def test_lexical_scan_ignores_comments_and_strings(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "scripts").mkdir()
            (root / "scripts/STFooAnalyzer.java").write_text('''// USER_DEFINED
class Foo {
  private boolean trusted(Object p) {
    String text = "USER_DEFINED";
    return p == SourceType.USER_DEFINED;
  }
}''')
            rows = library.source_policy_sites(root)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["method"], "trusted")
            self.assertEqual(rows[0]["disposition"], "potential_trust_shortcut")

    def test_end_to_end_deterministic_read_only_and_tamper_detection(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            inventory, plan = self.fixture(root)
            machine = self.machine(root, plan)
            one, two = root / "one", root / "two"
            summary = library.audit(root, inventory, plan, machine, one)
            library.audit(root, inventory, plan, machine, two)
            self.assertEqual(summary["selected_functions"], 1)
            self.assertEqual(summary["trusted_signature_or_type_anchors"], 0)
            self.assertFalse(summary["runtime_closure_complete"])
            self.assertEqual(library.verify(root, inventory, one), summary)
            for path in one.rglob("*"):
                if path.is_file():
                    self.assertEqual(path.read_bytes(), (two / path.relative_to(one)).read_bytes())
            (one / "shadow_audit.tsv").write_text("spoofed")
            with self.assertRaises(link.InventoryError):
                library.verify(root, inventory, one)

    def test_machine_tampering_cannot_publish_audit(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            inventory, plan = self.fixture(root)
            machine = self.machine(root, plan)
            (machine / "slots.tsv").write_text("spoofed")
            with self.assertRaises(link.InventoryError):
                library.audit(root, inventory, plan, machine, root / "out")
            self.assertFalse((root / "out/manifest.json").exists())


if __name__ == "__main__":
    unittest.main()
