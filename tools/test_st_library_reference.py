import json
import tempfile
import unittest
from collections import Counter, defaultdict
from pathlib import Path
from unittest.mock import patch

import st_library_reference as reference
import st_link_surface as link
import st_source_tree as source


class LibraryReferenceTests(unittest.TestCase):
    def fixture(self, root):
        plan, raw = root / "scope", root / "raw"
        plan.mkdir()
        raw.mkdir()
        (root / "scripts").mkdir()
        for name in ("STLibraryBodyExport.java", "STLibraryScope.java", "STLibraryViewFacts.java"):
            (root / "scripts" / name).write_text("// test\n")
        (plan / "manifest.json").write_text('{}\n')
        link.write_tsv(plan / "selection.tsv", ["address", "family"],
                       [dict(address="00001100", family="LIBRARY_DKW_TEST")])
        rows = [dict(address="00001100", family="LIBRARY_DKW_TEST", name="run", signature_source="USER_DEFINED",
                     listing_signature="void run(void)", decompiler_signature="void run(void)",
                     decompiler_message="", trust="reference_only")]
        link.write_tsv(raw / "functions.tsv", list(rows[0]), rows)
        (raw / "functions/00001100").mkdir(parents=True)
        (raw / "functions/00001100/decomp.c").write_text("void run(void) { return; }\n")
        (raw / "functions/00001100/disasm.txt").write_text("00001100 RET\n")
        binding = dict(program_semantic_sha256="a" * 64)
        roots = dict(decomp=root / "decomp/ST.exe/libraries/DKW/TEST", source=root / "src/ST.exe/libraries/DKW/TEST")
        for name in ("tokens.tsv", "high_ops.tsv", "image_spans.tsv"):
            (raw / name).write_text('"function"\n')
        metadata = dict(schema="st-library-body-machine-v2", program_semantic_sha256=binding["program_semantic_sha256"],
            scope_manifest_sha256=link.sha(plan / "manifest.json"), exporter_sha256=link.sha(root / "scripts/STLibraryBodyExport.java"),
            scope_helper_sha256=link.sha(root / "scripts/STLibraryScope.java"), profile=reference.PROFILE,
            view_facts_sha256=link.sha(root / "scripts/STLibraryViewFacts.java"),
            **reference.file_hashes(raw))
        link.write_tsv(raw / "manifest.tsv", ["key", "value"], [dict(key=k, value=v) for k, v in sorted(metadata.items())])
        return plan, raw, ("LIBRARY_DKW_TEST", roots, binding)

    def test_publish_is_deterministic_and_does_not_accept_abi(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            plan, raw, ctx = self.fixture(root)
            with patch.object(reference, "context", return_value=ctx):
                a = reference.publish(root, plan, raw)
                before = reference.file_hashes(ctx[1]["decomp"])
                b = reference.publish(root, plan, raw)
                self.assertEqual(a, b)
                self.assertEqual(before, reference.file_hashes(ctx[1]["decomp"]))
                self.assertFalse(reference.verify(root, plan)["abi_accepted"])
                self.assertFalse(ctx[1]["source"].exists())

    def test_tampered_body_or_extra_manifest_entry_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            plan, raw, ctx = self.fixture(root)
            with patch.object(reference, "context", return_value=ctx):
                reference.publish(root, plan, raw)
                (ctx[1]["decomp"] / "rogue.cpp").write_text("void extra() {}")
                with self.assertRaises(link.InventoryError):
                    reference.verify(root, plan)
                (raw / "functions/00001100/decomp.c").write_text("changed")
                with self.assertRaises(link.InventoryError):
                    reference.publish(root, plan, raw)

    def test_scope_coverage_and_tags_fail_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            plan, raw, ctx = self.fixture(root)
            with patch.object(reference, "context", return_value=ctx):
                for rows in ([], [dict(address="00001100", family="LIBRARY_FOREIGN")],
                             [dict(address="00001200", family="LIBRARY_DKW_TEST")]):
                    link.write_tsv(plan / "selection.tsv", ["address", "family"], rows)
                    with self.assertRaises(link.InventoryError):
                        reference.publish(root, plan, raw)

    def test_refuses_unowned_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            plan, raw, ctx = self.fixture(root)
            ctx[1]["decomp"].mkdir(parents=True)
            sentinel = ctx[1]["decomp"] / "user.txt"
            sentinel.write_text("preserve")
            with patch.object(reference, "context", return_value=ctx):
                with self.assertRaises(link.InventoryError):
                    reference.publish(root, plan, raw)
            self.assertEqual(sentinel.read_text(), "preserve")

    def test_symlinks_and_escaping_inventory_paths_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "x").write_text("x")
            (root / "alias").symlink_to(root / "x")
            with self.assertRaises(link.InventoryError):
                reference.file_hashes(root)
            with self.assertRaises(link.InventoryError):
                reference.check_files(root, {"../escape": "a"})

    def test_abi_text_difference_is_review_not_automatic_type_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            plan = Path(temp)
            (plan / "machine").mkdir()
            fact = dict(function="00001100", complete="True", return_sites="00001110", cleanup_bytes="4", unresolved_exits="")
            link.write_tsv(plan / "machine_facts.tsv", list(fact), [fact])
            slot = dict(function="00001100", kind="return", type="/undefined4", storage="EAX:4", name="return")
            link.write_tsv(plan / "machine/slots.tsv", list(slot), [slot])
            body = dict(address="00001100", name="Owner::run", signature_source="USER_DEFINED",
                        listing_signature="undefined4 run(void)", decompiler_signature="int Owner::run(void);", decompiler_message="")
            result = reference.abi_debt(plan, [body])[0]
            self.assertEqual(result["status"], "review")
            self.assertEqual(result["signature_text_differs"], 1)
            self.assertIn("does not establish", result["reason"])
            body["decompiler_signature"] = "undefined4 Owner::run(void);"
            self.assertEqual(reference.abi_debt(plan, [body])[0]["signature_text_differs"], 0)

    def test_debt_classification_does_not_depend_on_game_addresses(self):
        self.assertEqual(reference.debt_layer("undeclared_identifier", "use of undeclared identifier 'swi'"), "pseudocode_intrinsic_assembly")
        self.assertEqual(reference.debt_layer("undeclared_identifier", "use of undeclared identifier 'DAT_11223344'"), "image_symbol_declaration")
        self.assertEqual(reference.debt_layer("missing_record_member", "no member named '_4_4_' in 'T'"), "pseudocode_piece_assembly")
        self.assertEqual(reference.debt_layer("assignment_type", "bad assignment"), "value_domain_review")

    def generator(self):
        generator = source.LibraryReferenceGenerator.__new__(source.LibraryReferenceGenerator)
        generator.string_by_address = {}
        generator.global_type_collisions = {}
        generator.callable_addresses_by_spelling = defaultdict(set)
        generator.stats = Counter()
        generator.type_emitter = None
        generator.function_by_address = {
            "00002000": dict(address="00002000", qualified_name="Lib::take", name="take")}
        return generator

    def test_reference_keeps_type_conflicts_instead_of_adding_casts(self):
        generator = self.generator()
        f = dict(address="00001000", qualified_name="Lib::run", name="run", callees=["00002000 Lib::take"])
        body = "void Lib::run(int value) { Lib::take(value); }"
        with patch.object(generator, "_repair_exact_pointer_boundaries", side_effect=AssertionError("must not run")):
            transformed = generator._reference_body(f, body)
        self.assertEqual(transformed, "void st::fn_00001000(int value) { st::fn_00002000(value); }")
        self.assertNotIn("cast", transformed)

    def test_ambiguous_name_and_member_calls_are_not_guessed(self):
        generator = self.generator()
        generator.function_by_address["00003000"] = dict(address="00003000", qualified_name="Other::take", name="take")
        f = dict(address="00001000", qualified_name="run", name="run",
                 callees=["00002000 Lib::take", "00003000 Other::take"])
        result = generator._reference_body(f, "void run() { take(1); p->take(2); Lib::take(3); }")
        self.assertIn("take(1)", result)
        self.assertIn("p->take(2)", result)
        self.assertIn("st::fn_00002000(3)", result)

    def test_constructor_name_does_not_replace_record_type(self):
        from types import SimpleNamespace
        generator = self.generator()
        generator.type_emitter = SimpleNamespace(paths_by_display_name={"Owner": {"/Owner"}})
        generator.callable_addresses_by_spelling["Owner"].add("00002000")
        f = dict(address="00001000", qualified_name="run", name="run", callees=[])
        result = generator._reference_body(f, "Owner *run(Owner *p) { Owner *q = (Owner *)p; return q; }")
        self.assertEqual(result, "Owner *st::fn_00001000(Owner *p) { Owner *q = (Owner *)p; return q; }")

    def test_reference_cannot_redirect_to_application_output(self):
        args = source.parse_args(["--library-reference", "/scope", "--output", "/app"])
        self.assertEqual(args.library_reference, "/scope")
        with tempfile.TemporaryDirectory() as temp:
            (Path(temp) / "AGENTS.md").write_text("test")
            self.assertEqual(source.main(["--repo", temp, "--library-reference", "/scope", "--output", "/app"]), 2)

    def test_application_promotion_preserves_independent_library_tree(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            output, stage = root / "src/ST.exe", root / "stage"
            library = output / "libraries/A/B"
            library.mkdir(parents=True)
            (output / source.MARKER).write_text("{}")
            (library / "source_manifest.json").write_text("independent")
            stage.mkdir()
            (stage / "source_manifest.json").write_text("application")
            generator = source.SourceTreeGenerator(root, root / "decomp", output, root / "receipt")
            generator._promote(stage)
            self.assertEqual((library / "source_manifest.json").read_text(), "independent")
            self.assertEqual((output / "source_manifest.json").read_text(), "application")


if __name__ == "__main__":
    unittest.main()
