import json
import tempfile
import unittest
from pathlib import Path

import st_link_surface as link


class LinkSurfaceTests(unittest.TestCase):
    def test_empty_final_tsv_column_is_lossless_and_has_no_trailing_whitespace(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "rows.tsv"
            link.write_tsv(path, ["a", "b"], [{"a": "quoted \"value\"", "b": ""}])
            self.assertEqual(link.read_tsv(path), [{"a": "quoted \"value\"", "b": ""}])
            self.assertTrue(all(line == line.rstrip() for line in path.read_text().splitlines()))

    def test_discontiguous_function_and_interior_data(self):
        spans = link.Intervals([(0x10, 0x14, "fn:a"), (0x20, 0x25, "fn:a"),
                                (0x30, 0x37, "data:b")])
        self.assertEqual(spans.owner("00000022"), "fn:a")
        self.assertEqual(spans.owner("00000034"), "data:b")
        self.assertIsNone(spans.owner("00000028"))
        self.assertIsNone(spans.owner("EXTERNAL:00000001"))
        with self.assertRaises(link.InventoryError):
            link.Intervals([(0, 2, "a"), (2, 3, "b")])

    def test_fixed_point_keeps_thunks_data_callbacks_and_cycles(self):
        edges = [("entry", "thunk"), ("thunk", "lib"), ("lib", "table"),
                 ("table", "callback"), ("callback", "lib"), ("other", "dead")]
        got = link.closure(["entry"], edges)
        self.assertEqual(set(got), {"entry", "thunk", "lib", "table", "callback"})
        self.assertEqual(got["callback"], ("table", 4))
        self.assertEqual(got, link.closure(["entry"], reversed(edges)))

    def test_bare_name_and_user_defined_do_not_prove_library(self):
        function = dict(qualified_name="Library::MSVCRT::malloc", source="USER_DEFINED")
        self.assertEqual(link.classify_function(function)[0], "game_body")
        function["tags"] = ["LIBRARY", "LIBRARY_MSVCRT"]
        self.assertEqual(link.classify_function(function)[0], "crt_startup_rtti_eh")
        function["thunk"] = True
        self.assertEqual(link.classify_function(function)[0], "thunk_alias")
        self.assertEqual(link.classify_function(function)[2], ["LIBRARY_MSVCRT"])

    def test_lexical_strings_and_comments_cannot_add_symbol_edges(self):
        source = '''fn_00000010(); /* fn_00000020 */
          "fn_00000030"; R"xx(fn_00000040)xx"; // fn_00000050
          external_00000001();'''
        masked = link.mask_cpp(source)
        self.assertIn("fn_00000010", masked)
        self.assertIn("external_00000001", masked)
        for suffix in (20, 30, 40, 50):
            self.assertNotIn(f"fn_000000{suffix}", masked)
        self.assertEqual(len(source), len(masked))

    def test_import_call_is_closed_only_with_exact_fixed_iat_operand(self):
        ranges = link.Intervals([(0x1000, 0x1010, "fn:00001000")])
        slots = {"00002000": {"external_targets": "EXTERNAL:00000001"}}
        row = dict(kind="COMPUTED_CALL", known_targets="EXTERNAL:00000001",
                   instruction="CALL dword ptr [0x2000]")
        self.assertTrue(link.closed_computed_flow(row, "fn:00001000", ranges, slots))
        row["instruction"] = "CALL dword ptr [EAX + 0x2000]"
        self.assertFalse(link.closed_computed_flow(row, "fn:00001000", ranges, slots))
        row.update(instruction="CALL dword ptr [0x2000]", known_targets="EXTERNAL:00000002")
        self.assertFalse(link.closed_computed_flow(row, "fn:00001000", ranges, slots))
        row.update(kind="COMPUTED_JUMP", known_targets="00001004|00001008")
        self.assertTrue(link.closed_computed_flow(row, "fn:00001000", ranges, slots))
        row["kind"] = "COMPUTED_CALL"
        self.assertFalse(link.closed_computed_flow(row, "fn:00001000", ranges, slots))

    def test_object_symbol_identity_does_not_guess_overloaded_or_foreign_names(self):
        self.assertEqual(link.object_symbol_identity("st::fn_1234ABCD(int)", {}), "fn:1234ABCD")
        self.assertEqual(link.object_symbol_identity("st::external_00000001()", {}), "external:EXTERNAL:00000001")
        self.assertEqual(link.object_symbol_identity("shared", {"shared": {"data:a", "data:b"}}), "")
        self.assertEqual(link.object_symbol_identity("foreign::fn_1234ABCD()", {}), "")

    def fixture(self, root):
        corpus = root / "decomp/ST.exe"
        source = root / "src/ST.exe"
        recovery = root / "recovery/ST.exe"
        machine = root / "machine"
        for p in (corpus, source, recovery, machine, root / "scripts"):
            p.mkdir(parents=True)
        script = root / "scripts/STLinkSurfaceAnalyzer.java"
        script.write_text("// test analyzer\n")
        f = lambda addr, **kw: dict(address=addr, qualified_name="f_" + addr,
                                    tags=[], library=False, thunk=False, thunk_target="",
                                    body_exported=True, **kw)
        functions = [f("00001000"), f("00001100")]
        functions[1].update(library=True, tags=["LIBRARY_DKW_TEST"], body_exported=False)
        data = {
            "manifest.json": {}, "program.json": {"sha256": "image"},
            "functions.json": functions, "imports.json": [], "exports.json": [],
            "memory_map.json": [dict(name=".text", start="00001000", end="00001FFF", execute=True, write=False),
                                dict(name=".data", start="00002000", end="00002FFF", execute=False, write=True)],
        }
        for name in link.CORPUS_FILES:
            (corpus / name).write_text(json.dumps(data.get(name, [])) if name.endswith(".json") else "")
        body = source / "test.cpp"
        body.write_text('#line 1 "decomp/ST.exe/functions/00001000/decomp.c"\nvoid st::fn_00001000() { st::fn_00001100(); }\n')
        link.write_json(source / "source_manifest.json", dict(
            program_semantic_sha256="program", input_manifest_sha256=link.sha(corpus / "manifest.json"),
            input_files={"functions.json": link.sha(corpus / "functions.json")},
            files=[dict(path="test.cpp", sha256=link.sha(body))]))
        link.write_json(recovery / "export_receipt.json", dict(status="passed", program_semantic_sha256="program",
                        current_manifest_sha256=link.sha(corpus / "manifest.json")))
        tables = {
            "function_ranges.tsv": (["function", "start", "end"], [dict(function="00001000", start="00001000", end="0000100F"), dict(function="00001100", start="00001100", end="0000110F")]),
            "data_ranges.tsv": (["address", "length", "type"], [dict(address="00002000", length=4, type="pointer")]),
            "references.tsv": (["from", "to", "kind", "operand"], [dict(zip(["from", "to", "kind", "operand"], r)) for r in [("00001000", "00002000", "DATA", "0"), ("00002000", "00001100", "DATA", "0")]]),
            "computed_flows.tsv": (["function", "address", "kind", "known_targets", "instruction"], [dict(function="00001100", address="00001105", kind="COMPUTED_CALL", known_targets="", instruction="CALL EAX")]),
            "roots.tsv": (["address", "role", "evidence"], [dict(address="00001000", role="pe_entry", evidence="PE")]),
            "imports.tsv": (["external", "associated_address", "library", "name", "kind"], []),
            "pe_imports.tsv": (["iat_address", "library", "name", "external_targets"], []),
            "indexed_data.tsv": (["address", "data", "operand"], []),
            "relocations.tsv": (["address", "target", "type", "mapped"], []),
        }
        for name, (columns, rows) in tables.items():
            link.write_tsv(machine / name, columns, rows)
        manifest = dict(schema="st-link-machine-v1", program_semantic_sha256="program", executable_sha256="image",
                        analyzer_sha256=link.sha(script), **{n: link.sha(machine / n) for n in link.MACHINE_FILES})
        link.write_tsv(machine / "manifest.tsv", ["key", "value"], [dict(key=k, value=v) for k, v in manifest.items()])
        return machine

    def test_end_to_end_deterministic_and_frontier_is_not_dead_code(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            machine = self.fixture(root)
            first, second = root / "first", root / "second"
            summary = link.build(root, machine, first)
            link.build(root, machine, second)
            self.assertEqual(summary["required_excluded_library_bodies"], 1)
            self.assertEqual(summary["closure_frontiers"], {"computed_flow": 1})
            self.assertEqual(summary["proven_unreachable_symbols"], 0)
            self.assertFalse(summary["closure_is_runtime_complete"])
            for file in first.rglob("*"):
                if file.is_file():
                    self.assertEqual(file.read_bytes(), (second / file.relative_to(first)).read_bytes())
            symbols = {r["id"]: r for r in link.read_tsv(first / "symbols.tsv")}
            self.assertEqual(symbols["fn:00001100"]["library_tags"], "LIBRARY_DKW_TEST")
            self.assertIn("callback", symbols["fn:00001100"]["roles"])
            self.assertEqual(link.verify_inventory(root, first), summary)
            (first / "symbols.tsv").write_text("tampered")
            with self.assertRaises(link.InventoryError):
                link.verify_inventory(root, first)

    def test_mutated_source_receipt_machine_and_analyzer_fail_closed(self):
        for victim in ("src/ST.exe/test.cpp", "scripts/STLinkSurfaceAnalyzer.java", "machine/references.tsv",
                       "decomp/ST.exe/functions.json"):
            with self.subTest(victim=victim), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                machine = self.fixture(root)
                path = root / victim
                path.write_text(path.read_text() + " ")
                with self.assertRaises(link.InventoryError):
                    link.build(root, machine, root / "out")
                self.assertFalse((root / "out/manifest.json").exists())
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            machine = self.fixture(root)
            path = root / "recovery/ST.exe/export_receipt.json"
            value = json.loads(path.read_text())
            value["status"] = "incomplete"
            link.write_json(path, value)
            with self.assertRaises(link.InventoryError):
                link.build(root, machine, root / "out")

    def test_table_type_name_is_not_a_global_value_edge(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            machine = self.fixture(root)
            symbols = root / "decomp/ST.exe/symbols.jsonl"
            symbols.write_text(json.dumps(dict(address="00002100", type="Label", external=False,
                                               name="RecordVTable", qualified_name="RecordVTable")) + "\n")
            body = root / "src/ST.exe/test.cpp"
            body.write_text(body.read_text().replace("{ st::", "{ RecordVTable* p; st::"))
            sm = root / "src/ST.exe/source_manifest.json"
            value = link.read_json(sm)
            value["files"][0]["sha256"] = link.sha(body)
            link.write_json(sm, value)
            link.build(root, machine, root / "out")
            rows = {r["id"]: r for r in link.read_tsv(root / "out/symbols.tsv")}
            self.assertEqual(rows["image:00002100"]["closure"], "not_observed")

    def test_object_union_and_diagnostics_remain_distinct_from_runtime_closure(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            machine = self.fixture(root)
            objects = root / "objects"
            objects.mkdir()
            (root / "tools").mkdir()
            for name in ("st_object_surface.py", "st_compile_audit.py"):
                (root / "tools" / name).write_text("# fixture\n")
            link.write_tsv(objects / "symbols.tsv", ["translation_unit", "symbol", "demangled", "kind"], [
                dict(translation_unit="test.cpp", symbol="memmove", demangled="memmove", kind="U"),
                dict(translation_unit="test.cpp", symbol="target", demangled="st::fn_00001100()", kind="U"),
                dict(translation_unit="else.cpp", symbol="target", demangled="st::fn_00001100()", kind="T")])
            link.write_tsv(objects / "units.tsv", ["translation_unit", "return_code", "diagnostics"], [
                dict(translation_unit="test.cpp", return_code=0, diagnostics="decomp/ST.exe/functions/00001000/decomp.c:4:2: warning: sample [-Wsample]")])
            link.write_json(objects / "manifest.json", dict(schema="st-object-surface-v1", translation_units=1, passed=1,
                compiler="fixture", target="ELF32 fixture", source_manifest_sha256=link.sha(root / "src/ST.exe/source_manifest.json"),
                generator_sha256=link.sha(root / "tools/st_object_surface.py"),
                tsv_writer_sha256=link.tsv_writer_sha256(),
                compiler_audit_sha256=link.sha(root / "tools/st_compile_audit.py"),
                files={name: link.sha(objects / name) for name in ("symbols.tsv", "units.tsv")}))
            summary = link.build(root, machine, root / "out", objects)
            self.assertEqual(summary["object_probe"]["unresolved_after_object_union"], 1)
            self.assertEqual(summary["object_probe"]["resolved_by_other_objects"], 1)
            self.assertEqual(summary["object_probe"]["warning_count"], 1)
            rows = link.read_tsv(root / "out/object_surface.tsv")
            self.assertEqual(rows[0]["id"], "support:memmove")
            self.assertEqual(rows[0]["closure"], "object_union_only")
            self.assertEqual(link.verify_inventory(root, root / "out"), summary)


if __name__ == "__main__":
    unittest.main()
