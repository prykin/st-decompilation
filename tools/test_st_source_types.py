#!/usr/bin/env python3
"""Focused regression tests for deterministic source-tree assembly views."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from st_source_tree import (
    ADDRESS_CODED_GLOBAL_RE,
    ADDRESS_TAKEN_LABEL_RE,
    ADDRESS_CODED_FUNCTION_RE,
    BoundaryValue,
    GenerationError,
    OPAQUE_IMAGE_TOKEN_RE,
    QUALIFIED_ADDRESS_SYMBOL_RE,
    SourceTreeGenerator,
    TypeEmitter,
    call_argument_count,
    call_argument_spans,
    code_mask,
    exact_exref_global_rewrites,
    global_alias_for_token,
    rewrite_address_taken_globals,
    rewrite_exact_identifiers,
    statement_expression_end,
)


from st_source_test_fixtures import SourceTypeFixtures, primitive, pointer, component

class SourceTypesTests(SourceTypeFixtures, unittest.TestCase):
    def test_exact_nested_and_indexed_gap_views(self) -> None:
        emitter = TypeEmitter(self.records(), [])
        emitter.observe_field_accesses(
            "Owner *owner; owner->child->field_0x1; "
            "Child values[2]; values[1].field_0x2;"
        )
        header = emitter.emit()
        self.assertIn("undefined1 field_0x1;", header)
        self.assertIn("undefined1 field_0x2;", header)
        self.assertNotIn("undefined1 field_0x0;", header)
        self.assertEqual(emitter.materialized_gap_fields, 2)

    def test_source_walker_materializes_parenthesized_subobject_gap_view(self) -> None:
        records = self.records()
        owner = next(item for item in records if item["path"] == "/Owner")
        owner["detail"]["components"][1] = component(
            1, 4, 4, "child", "/Child"
        )
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter(records, generator.issues)
        generator._observe_exact_nested_gap_fields(
            {"parameters": [{"name": "owner", "type": "Owner *"}]},
            "*(uint *)&(owner->child).field_0x3 = 1;",
        )
        header = generator.type_emitter.emit()
        self.assertIn("undefined1 field_0x3;", header)

    def test_auto_pointer_cast_is_an_exact_declared_type(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter(self.records(), generator.issues)
        actual = generator._declared_types(
            {"parameters": []},
            "auto cursor = (Child *)0x5;\nuse(cursor);",
        )
        self.assertEqual(actual["cursor"], "Child *")

    def test_commuted_byte_subscript_restores_pointer_index_order(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        function = {
            "parameters": [{"name": "stream", "type": "char *"}],
        }
        body = (
            "void fn(char *stream) {\n"
            "  undefined4 offset;\n"
            "  if (offset[(int)stream] != 4) use();\n"
            "}\n"
        )
        actual = generator._repair_commuted_byte_subscripts(
            "00102030", function, body
        )
        self.assertIn(
            "stream[st::machine_word_boundary_cast<uint>(offset)]", actual
        )
        self.assertEqual(generator.stats["commuted_byte_subscript_repairs"], 1)

    def test_commuted_nonbyte_pointer_subscript_is_preserved(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        function = {
            "parameters": [{"name": "words", "type": "int *"}],
        }
        body = (
            "void fn(int *words) {\n"
            "  undefined4 offset;\n"
            "  use(offset[(int)words]);\n"
            "}\n"
        )
        self.assertEqual(
            generator._repair_commuted_byte_subscripts(
                "00102030", function, body
            ),
            body,
        )

    def test_folded_wrapper_is_reused_for_alternate_raw_slot_spelling(self) -> None:
        records = self.records()
        table = next(item for item in records if item["path"] == "/OwnerVTable")
        table["length"] = 8
        table["detail"]["components"].append(
            component(1, 4, 4, "padding", "/int")
        )
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("."), Path("receipt.json")
        )
        generator.type_emitter = TypeEmitter(records, generator.issues)
        function = {
            "address": "00400000",
            "parameters": [{"name": "owner", "type": "Owner *"}],
            "comments": [
                "00400010 [eol] [STIndirectCallsiteApplier] exact slot 0x8; "
                "mode=dispatch; signature=__thiscall;/int;pointer:/Owner",
                "00400020 [eol] [STIndirectCallsiteApplier] exact slot 0x8; "
                "mode=dispatch; signature=__thiscall;/int;pointer:/Owner",
            ],
        }
        body = (
            "int f(Owner *owner) {\n"
            "  int value = owner->vfunc_8();\n"
            "  /* ST_CALLSITE[00400020]: exact machine call */\n"
            "  return value + (*owner->vtable[1].method)(owner);\n}"
        )
        rewritten = generator._repair_exact_indirect_calls(
            "00400000", function, body
        )
        self.assertIn("return value + owner->vfunc_8();", rewritten)
        self.assertNotIn("exact_indirect_callee", rewritten)

    def test_generic_declaration_metric_is_independent_of_parameter_wrapping(self) -> None:
        one_line = (
            "void f(int first, undefined *left, int middle, "
            "undefined *right);\n"
        )
        wrapped = (
            "void f(int first, undefined *left, int middle,\n"
            "       undefined *right);\n"
        )
        self.assertEqual(
            SourceTreeGenerator._readability_metrics(one_line),
            SourceTreeGenerator._readability_metrics(wrapped),
        )
        self.assertEqual(
            SourceTreeGenerator._readability_metrics(one_line)
                ["generic_undefined_declaration"],
            2,
        )

    def test_semantic_anchor_wins_same_leaf_name_collision(self) -> None:
        records = self.records() + [
            {
                "path": "/SubmarineTitans/Recovered/Owner",
                "name": "Owner",
                "class": "StructureDB",
                "length": 4,
                "description": "legacy recovered view",
                "detail": {"components": [
                    component(0, 0, 4, "unknown_00", "/int")
                ]},
            }
        ]
        for record in records:
            if record["path"] == "/Owner":
                record["description"] = "[ST_SEMANTIC_ANCHOR] canonical identity"
        issues = []
        emitter = TypeEmitter(records, issues)
        self.assertEqual(
            emitter.canonical_path["/SubmarineTitans/Recovered/Owner"],
            "/Owner",
        )
        self.assertIn("/SubmarineTitans/Recovered/Owner", emitter.skipped_paths)
        self.assertTrue(any(issue.kind == "type_name_collision" for issue in issues))

    def test_image_object_rename_preserves_same_named_type_uses(self) -> None:
        source = (
            "Table *local; *(Table **)target = &Table; "
            "STField<Table *>(owner, 4) = &Table.field;"
        )
        rewritten, count = rewrite_address_taken_globals(
            source, {"Table": "st_global_00102030"}
        )
        self.assertEqual(count, 2)
        self.assertIn("Table *local", rewritten)
        self.assertIn("*(Table **)target", rewritten)
        self.assertIn("STField<Table *>", rewritten)
        self.assertIn("&st_global_00102030;", rewritten)
        self.assertIn("&st_global_00102030.field", rewritten)

    def test_null_pointer_to_machine_word_uses_plain_zero(self) -> None:
        records = self.records() + [
            primitive("/undefined4", "undefined4", 4),
        ]
        records[-1]["class"] = "Undefined4DataType"
        generator = SourceTreeGenerator.__new__(SourceTreeGenerator)
        generator.type_emitter = TypeEmitter(records, [])
        self.assertEqual(
            generator._boundary_replacement(
                "undefined4", BoundaryValue("nullptr", "null_pointer"), "nullptr"
            ),
            ("0", "nullptr -> zero word"),
        )

    def test_body_pointer_refines_only_generic_metadata_parameter(self) -> None:
        function = {
            "address": "00102030",
            "parameters": [
                {"name": "param_1", "type": "undefined4"},
                {"name": "param_2", "type": "int"},
            ],
        }
        body = (
            "void st::fn_00102030(Owner *param_1, int *param_2)\n\n"
            "{\n  return;\n}\n"
        )
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter(self.records(), generator.issues)
        declared = generator._declared_types(function, body)
        self.assertEqual(declared["param_1"], "Owner *")
        self.assertEqual(declared["param_2"], "int")

    def test_ghidra_byte_and_undefined_pointer_alias_widths(self) -> None:
        records = self.records() + [
            primitive("/byte", "byte", 1),
            primitive("/undefined1", "undefined1", 1),
            primitive("/char", "char", 1),
            pointer("/byte *", "/byte"),
            pointer("/undefined1 *", "/undefined1"),
            pointer("/char *", "/char"),
        ]
        records[-6]["class"] = "ByteDataType"
        records[-5]["class"] = "Undefined1DataType"
        records[-4]["class"] = "CharDataType"
        emitter = TypeEmitter(records, [])
        self.assertEqual(emitter.display_integer_pointer_width("byte *"), 1)
        self.assertEqual(emitter.display_integer_pointer_width("undefined1 *"), 1)
        self.assertEqual(emitter.display_integer_pointer_width("char *"), 1)

    def test_void_alias_uses_ordinary_object_pointer_conversion(self) -> None:
        records = self.records() + [
            primitive("/void", "void", 1),
            pointer("/void *", "/void"),
            {
                "path": "/LPVOID",
                "name": "LPVOID",
                "display_name": "LPVOID",
                "class": "TypedefDB",
                "length": 4,
                "detail": {"base_type": "/void *"},
            },
        ]
        generator = SourceTreeGenerator.__new__(SourceTreeGenerator)
        generator.type_emitter = TypeEmitter(records, [])
        self.assertTrue(generator.type_emitter.display_is_void_pointer("LPVOID"))
        self.assertIsNone(
            generator._boundary_replacement(
                "LPVOID", BoundaryValue("Owner *", "concrete_pointer"), "owner"
            )
        )
        self.assertEqual(
            generator._boundary_replacement(
                "Owner *", BoundaryValue("LPVOID", "generic_pointer"), "storage"
            ),
            (
                "static_cast<Owner *>(storage)",
                "void storage pointer -> Owner *",
            ),
        )
        self.assertEqual(
            generator._boundary_replacement(
                "undefined4 *", BoundaryValue("LPVOID", "generic_pointer"),
                "storage",
            ),
            (
                "(undefined4 *)storage",
                "void storage pointer -> undefined4 *",
            ),
        )

    def test_existing_pointer_cast_is_retargeted_without_helper(self) -> None:
        generator = SourceTreeGenerator.__new__(SourceTreeGenerator)
        generator.type_emitter = TypeEmitter([], [])
        self.assertEqual(
            generator._boundary_replacement(
                "byte *", BoundaryValue("uint *", "concrete_pointer"),
                "(uint *)cursor",
            ),
            (
                "(byte *)cursor",
                "retarget explicit pointer cast uint * -> byte *",
            ),
        )

    def test_equivalent_outer_pointer_cast_uses_explicit_cpp_view(self) -> None:
        generator = SourceTreeGenerator.__new__(SourceTreeGenerator)
        generator.type_emitter = TypeEmitter(self.records(), [])
        self.assertEqual(
            generator._equivalent_outer_pointer_cast(
                "Owner *", "(Owner *)child", {"child": "Child *"}
            ),
            (
                "reinterpret_cast<Owner *>(child)",
                "explicit pointer view Child * -> Owner *",
            ),
        )
        self.assertIsNone(generator._equivalent_outer_pointer_cast(
            "Owner *", "(Owner *)index", {"index": "int"}
        ))

    def test_grid_object_pointer_view_keeps_exact_pointer_domain(self) -> None:
        generator = SourceTreeGenerator.__new__(SourceTreeGenerator)
        generator.type_emitter = TypeEmitter(self.records(), [])
        self.assertEqual(
            generator._equivalent_outer_pointer_cast(
                "Owner *",
                "(Owner *)STGridAt3D(grid, x, y, z).objects[0]",
                {},
            ),
            (
                "reinterpret_cast<Owner *>(STGridAt3D(grid, x, y, z).objects[0])",
                "explicit pointer view STWorldObject * -> Owner *",
            ),
        )

    def test_default_external_return_uses_full_eax_for_exact_pointer_view(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        records = self.records()
        generator.type_emitter = TypeEmitter(records, generator.issues)
        generator.function_by_address = {
            "00103000": {
                "address": "00103000",
                "name": "Producer",
                "signature": "undefined __cdecl Producer(uint size)",
                "parameters": [{"name": "size", "type": "uint"}],
                "body_exported": False,
            }
        }
        generator.body_declarations = {}
        function = {"address": "00102030", "parameters": []}
        body = (
            "void fn() {\n"
            "  Owner *value;\n"
            "  /* ST_CALLSITE[00102038]: CALL 0x00103000; "
            "direct=00103000 Producer; [STCallResultViewApplier] "
            "presentation_only; exact direct-call result=pointer:/Owner; "
            "source view only */\n"
            "  value = st::fn_00103000(8);\n"
            "}\n"
        )
        actual = generator._repair_exact_pointer_boundaries(
            "00102030", function, body
        )
        self.assertIn(
            "value = st::pointer_boundary_cast<Owner *>("
            "st::fn_00103000(8));",
            actual,
        )
        self.assertEqual(
            generator._function_result_type(generator.function_by_address["00103000"]),
            "undefined4",
        )

    def test_generated_anonymous_view_accepts_equal_exact_record(self) -> None:
        records = self.records()
        next(item for item in records if item["path"] == "/int")["class"] = (
            "IntegerDataType"
        )
        records += [
            {
                "path": "/undefined4", "name": "undefined4",
                "class": "Undefined4DataType", "length": 4, "detail": {},
            },
            {
                "path": "/Recovered/Element",
                "name": "Element",
                "display_name": "Element",
                "class": "StructureDB",
                "length": 8,
                "description": "[STDArrayElementApplier] generated",
                "detail": {"components": [
                    component(0, 0, 4, "value", "/int"),
                    component(1, 4, 4, "child", "/Child *"),
                ]},
            },
            {
                "path": "/Recovered/PointerShapes/AnonShape_00102030_ABCD",
                "name": "AnonShape_00102030_ABCD",
                "display_name": "AnonShape_00102030_ABCD",
                "class": "StructureDB",
                "length": 8,
                "description": "[STPointerShapeApplier] generated",
                "detail": {"components": [
                    component(0, 0, 4, "field_0000", "/undefined4"),
                    component(1, 4, 4, "field_0004", "/Owner *"),
                ]},
            },
            pointer("/Element *", "/Recovered/Element"),
            pointer(
                "/AnonView *",
                "/Recovered/PointerShapes/AnonShape_00102030_ABCD",
            ),
        ]
        emitter = TypeEmitter(records, [])
        self.assertTrue(emitter.display_generated_record_view_compatible(
            "Element *", "AnonView *"
        ))
        self.assertFalse(emitter.display_generated_record_view_compatible(
            "AnonView *", "Element *"
        ))

    def test_casted_dereference_comparison_keeps_complete_operand(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        body = (
            "void fn(int *cursor, uint *word) {\n"
            "  if (cursor < (uint)*word) use();\n"
            "  if ((char *)0x9 == word) use();\n"
            "}\n"
        )
        actual = generator._repair_exact_storage_comparisons(
            "00102030",
            {"parameters": [
                {"name": "cursor", "type": "int *"},
                {"name": "word", "type": "uint *"},
            ]},
            body,
        )
        self.assertIn(
            "st::machine_word_boundary_cast<uint>(cursor) < (uint)*word",
            actual,
        )
        self.assertIn(
            "st::machine_word_boundary_cast<uint>((char *)0x9) == "
            "st::machine_word_boundary_cast<uint>(word)",
            actual,
        )

    def test_pointer_published_to_global_gets_dereference_only_view(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        generator.global_display_types["DAT_00103040"] = "undefined4"
        body = (
            "void fn(uint **source) {\n"
            "  DAT_00103040 = nullptr;\n"
            "  DAT_00103040 = *(uint **)source;\n"
            "  uint value = *DAT_00103040;\n"
            "}\n"
        )
        actual = generator._repair_raw_global_pointer_uses(
            "00102030", {"parameters": [
                {"name": "source", "type": "uint **"},
            ]}, body
        )
        self.assertIn(
            "uint value = *st::storage_bit_cast<uint *>(DAT_00103040);",
            actual,
        )
        self.assertIn("DAT_00103040 = *(uint **)source;", actual)

    def test_casted_pointer_dereference_comparison_keeps_whole_operand(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        generator.global_display_types["DAT_00103040"] = "undefined4"
        body = (
            "void fn(int *words) {\n"
            "  if (*(uint **)(words[1] + 0xc4) <= DAT_00103040) use();\n"
            "}\n"
        )
        actual = generator._repair_exact_storage_comparisons(
            "00102030", {"parameters": [
                {"name": "words", "type": "int *"},
            ]}, body
        )
        self.assertIn(
            "st::machine_word_boundary_cast<undefined4>("
            "*(uint **)(words[1] + 0xc4)) <= DAT_00103040",
            actual,
        )

    def test_cancelled_unary_negation_does_not_become_decrement(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        actual = generator._repair_cancelled_unary_negation(
            "00102030", "float fn() { return --(left * right); }\n"
        )
        self.assertIn("return (left * right);", actual)

    def test_multiline_casted_lvalue_keeps_its_declared_pointee(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        function = {
            "address": "00102030",
            "parameters": [{"name": "index", "type": "int"}],
        }
        body = (
            "void fn(int index) {\n"
            "  uint local;\n"
            "  byte storage[32];\n"
            "  *(uint **)((int)storage +\n"
            "             index * 4 + 8) = &local;\n"
            "}\n"
        )
        actual = generator._repair_exact_pointer_boundaries(
            "00102030", function, body
        )
        self.assertIn("index * 4 + 8) = &local;", actual)
        self.assertNotIn("machine_word_boundary_cast", actual)

    def test_address_coded_function_survives_qualified_line_wrap(self) -> None:
        spelling = "SubmarineTitans::Recovered::\n  sub_00102030"
        match = ADDRESS_CODED_FUNCTION_RE.search(spelling)
        self.assertIsNotNone(match)
        self.assertEqual(
            re.sub(r"\s+", "", match.group(0)),
            "SubmarineTitans::Recovered::sub_00102030",
        )

    def test_stale_qualifier_is_removed_after_address_rewrite(self) -> None:
        spelling = (
            "SubmarineTitans::Recovered::HiddenThis::AnonReceiver_00660180::\n"
            "    st::fn_00660180(param_1)"
        )
        actual, count = QUALIFIED_ADDRESS_SYMBOL_RE.subn(
            lambda match: match.group(1), spelling
        )
        self.assertEqual(count, 1)
        self.assertEqual(actual, "st::fn_00660180(param_1)")

    def test_stale_line_wrapped_qualifier_allows_space_before_scope(self) -> None:
        spelling = (
            "SubmarineTitans::Recovered::HiddenThis::AnonReceiver_0064A970\n"
            "    ::st::fn_004016B8(receiver)"
        )
        actual, count = QUALIFIED_ADDRESS_SYMBOL_RE.subn(
            lambda match: match.group(1), spelling
        )
        self.assertEqual(count, 1)
        self.assertEqual(actual, "st::fn_004016B8(receiver)")

    def test_machine_word_nullptr_becomes_zero_but_pointer_null_stays(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter(self.records(), [])
        body = (
            "void fn(undefined4 word, Owner *owner) {\n"
            "  if (word != nullptr) word = nullptr;\n"
            "  if (owner != nullptr) use(owner);\n"
            "}\n"
        )
        actual = generator._repair_machine_word_null_literals(
            "00102030",
            {"parameters": [
                {"name": "word", "type": "undefined4"},
                {"name": "owner", "type": "Owner *"},
            ]},
            body,
        )
        self.assertIn("if (word != 0) word = 0;", actual)
        self.assertIn("if (owner != nullptr)", actual)

    def test_invalid_ghidra_global_spelling_gets_stable_address_alias(self) -> None:
        source = "pcVar = &CHAR___007c3b5c;"
        match = ADDRESS_CODED_GLOBAL_RE.search(source)
        self.assertIsNotNone(match)
        item = {"address": "007C3B5C", "name": "CHAR_ _007c3b5c"}
        self.assertEqual(
            global_alias_for_token(match.group("name"), match.group("address"), item),
            "st_global_007C3B5C",
        )
        self.assertIsNone(global_alias_for_token(
            "DAT_007C3B5C", "007C3B5C",
            {"address": "007C3B5C", "name": "DAT_007C3B5C"},
        ))

    def test_qualified_ghidra_global_leaf_gets_stable_address_alias(self) -> None:
        item = {
            "address": "0044D1D0",
            "name": "switchD_0044d04b::switchdataD_0044d1d0",
        }
        self.assertEqual(
            "st_global_0044D1D0",
            global_alias_for_token(
                "switchdataD_0044d1d0", "0044D1D0", item
            ),
        )

    def test_only_address_taken_external_label_matches(self) -> None:
        source = "handler = &LAB_0072d964; goto LAB_0072d964;"
        matches = list(ADDRESS_TAKEN_LABEL_RE.finditer(source))
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].group(2).upper(), "0072D964")

    def test_read_first_narrow_parameter_gets_machine_word_slot(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        function = {
            "parameters": [{
                "name": "param_1", "type": "short", "length": 2,
                "storage": "Stack[0x4]:2",
            }],
        }
        body = (
            "int fn(short param_1) {\n"
            "  if (_param_1 < 0x19b) return _param_1;\n"
            "  return 0;\n"
            "}\n"
        )
        actual = generator._materialize_promoted_parameter_slots(
            "00102030", function, body
        )
        self.assertIn(
            "int _param_1 = static_cast<int>(param_1);", actual
        )
        self.assertEqual(
            generator.stats["promoted_parameter_slot_materializations"], 1
        )

    def test_full_width_parameter_does_not_get_synthetic_slot(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        function = {
            "parameters": [{
                "name": "param_1", "type": "int", "length": 4,
                "storage": "Stack[0x4]:4",
            }],
        }
        body = "int fn(int param_1) { return _param_1; }\n"
        self.assertEqual(
            generator._materialize_promoted_parameter_slots(
                "00102030", function, body
            ),
            body,
        )

    def test_unsigned_short_parameter_promotes_to_signed_int_slot(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        function = {
            "parameters": [{
                "name": "param_1", "type": "ushort", "length": 2,
                "storage": "Stack[0x4]:2",
            }],
        }
        body = "int fn(ushort param_1) { return _param_1; }\n"
        actual = generator._materialize_promoted_parameter_slots(
            "00102030", function, body
        )
        self.assertIn("int _param_1 = static_cast<int>(param_1);", actual)
        self.assertNotIn("uint _param_1", actual)

    def test_label_is_not_mistaken_for_synthetic_slot_declaration(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        function = {
            "parameters": [{
                "name": "param_1", "type": "short", "length": 2,
                "storage": "Stack[0x4]:2",
            }],
        }
        body = (
            "int fn(short param_1) {\n"
            "LAB_00102040:\n"
            "  _param_1 = (int)param_1;\n"
            "  return _param_1;\n"
            "}\n"
        )
        actual = generator._materialize_promoted_parameter_slots(
            "00102030", function, body
        )
        self.assertIn("int _param_1 = static_cast<int>(param_1);", actual)

    def test_exact_address_coded_global_is_declared_without_reference_list(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        record = {
            "address": "0044D1D4", "name": "PTR_caseD_3_0044d1d4",
            "type": "undefined4 *",
        }
        generator.global_by_address = {"0044D1D4": record}
        names = generator._used_global_names(
            {"referenced_globals": []},
            "void fn() { use(PTR_caseD_3_0044d1d4); }",
        )
        self.assertIn("PTR_caseD_3_0044d1d4", names)

    def test_constructor_spelling_does_not_replace_record_declaration(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        generator.type_emitter = TypeEmitter([{
            "path": "/Owner", "name": "Owner", "class": "StructureDB",
            "length": 4, "detail": {"components": []},
        }], [])
        generator.function_by_address = {"00102030": {}}
        generator.callable_addresses_by_spelling["Owner"].add("00102030")
        body = "void fn(Owner *owner) { Owner *copy = owner; }"
        self.assertEqual(
            body, generator._repair_callable_symbol_values("00102010", body)
        )
