#!/usr/bin/env python3
"""Focused regression tests for deterministic source-tree assembly views."""

from __future__ import annotations

import re
import unittest
from unittest.mock import patch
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

class SourceStorageTests(SourceTypeFixtures, unittest.TestCase):
    def test_code_mask_cache_is_exact_text_bounded_and_preserves_geometry(self):
        code_mask.cache_clear()
        self.addCleanup(code_mask.cache_clear)
        original = 'int value; /* text\r\n */ const char *s = "// \\\" x";\n'
        expected = code_mask.__wrapped__(original)
        self.assertEqual(code_mask(original), expected)
        self.assertEqual(code_mask(original), expected)
        self.assertEqual(code_mask.cache_info().hits, 1)
        changed = original.replace('int value', 'int changed')
        self.assertEqual(code_mask(changed), code_mask.__wrapped__(changed))
        for index in range(32):
            text = f'word_{index}; // comment\n'
            self.assertEqual(code_mask(text), code_mask.__wrapped__(text))
        self.assertEqual(code_mask.cache_info().currsize, 8)
        self.assertEqual(code_mask(original), expected)

    def test_global_word_search_filters_absent_names_but_preserves_aliases_and_zero_metric(self):
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        generator.type_emitter = TypeEmitter([], generator.issues)
        generator.global_display_types = {f"DAT_DEAD{i:04X}": "undefined4" for i in range(5000)}
        generator.global_display_types["DAT_00103040"] = "undefined4"
        body = "void fn() { (*_DAT_00103040)(7); }\n"
        classify = generator.type_emitter.display_machine_word_scalar
        with patch.object(generator.type_emitter, "display_machine_word_scalar", wraps=classify) as check:
            actual = generator._repair_raw_global_pointer_uses("00102030", {}, body)
        self.assertIn("(*st::storage_bit_cast<code *>(_DAT_00103040))(7)", actual)
        self.assertEqual(check.call_count, 1)
        self.assertEqual(generator.stats["global_pointer_storage_views"], 1)
        generator.stats.clear()
        empty = "void fn() {}\n"
        self.assertEqual(generator._repair_raw_global_pointer_uses("00102030", {}, empty), empty)
        self.assertIn("global_pointer_storage_views", generator.stats)
        self.assertEqual(generator.stats["global_pointer_storage_views"], 0)
        generator.stats.clear()
        generator.global_display_types = {"other": "float"}
        self.assertEqual(generator._repair_raw_global_pointer_uses("00102030", {}, empty), empty)
        self.assertNotIn("global_pointer_storage_views", generator.stats)

    def test_global_word_index_rechecks_in_place_mapping_and_nonidentifier_spellings(self):
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        generator.type_emitter = TypeEmitter([], generator.issues)
        generator.global_display_types = {"legacy$name": "undefined4", "unused": "float"}
        body = "void fn() { (*legacy$name)(); }\n"
        self.assertIn("storage_bit_cast<code *>", generator._repair_raw_global_pointer_uses("00102030", {}, body))
        generator.global_display_types["legacy$name"] = "float"
        self.assertEqual(generator._repair_raw_global_pointer_uses("00102030", {}, body), body)
        del generator.global_display_types["legacy$name"]
        generator.global_display_types["new$name"] = "undefined4"
        changed = body.replace("legacy$name", "new$name")
        self.assertIn("storage_bit_cast<code *>", generator._repair_raw_global_pointer_uses("00102030", {}, changed))

    def test_source_walker_materializes_nested_inline_array_gap_view(self) -> None:
        records = self.records() + [{
            "path": "/Child[2]",
            "name": "Child[2]",
            "display_name": "Child[2]",
            "class": "ArrayDB",
            "length": 8,
            "detail": {
                "element_type": "/Child",
                "element_count": 2,
                "element_length": 4,
            },
        }]
        owner = next(item for item in records if item["path"] == "/Owner")
        owner["length"] = 16
        owner["detail"]["components"].append(
            component(2, 8, 8, "children", "/Child[2]")
        )
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter(records, generator.issues)
        generator._observe_exact_nested_gap_fields(
            {"parameters": [{"name": "owner", "type": "Owner *"}]},
            "owner->children[index].field_0x3 = 1;",
        )
        header = generator.type_emitter.emit()
        self.assertIn("undefined1 field_0x3;", header)
        self.assertEqual(generator.stats["nested_gap_field_observations"], 1)

    def test_exact_name_rewrite_accepts_zero_padded_offset_spelling(self) -> None:
        records = self.records()
        child = next(item for item in records if item["path"] == "/Child")
        child["detail"]["components"][0]["field_name"] = "element"
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter(records, generator.issues)
        actual = generator._repair_exact_field_names(
            "00102030",
            {"parameters": [{"name": "child", "type": "Child *"}]},
            "value = child->field_0000;",
        )
        self.assertEqual(actual, "value = child->element;")

    def test_member_walk_falls_back_to_unique_record_without_pointer_db(self) -> None:
        records = [
            primitive("/int", "int", 4),
            {
                "path": "/Detached",
                "name": "Detached",
                "class": "StructureDB",
                "length": 4,
                "detail": {
                    "components": [component(0, 0, 4, "value", "/int")]
                },
            },
        ]
        emitter = TypeEmitter(records, [])
        self.assertEqual(
            emitter.display_member_type(
                "Detached *", "value", True, allow_name_fallback=True
            ),
            "int",
        )
        self.assertIsNone(
            emitter.display_member_type("Detached *", "value", True)
        )

    def test_folded_vfunc_spelling_registers_exact_member_wrapper(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("."), Path("receipt.json")
        )
        generator.type_emitter = TypeEmitter(self.records(), generator.issues)
        function = {
            "address": "00400000",
            "parameters": [{"name": "owner", "type": "Owner *"}],
            "comments": [
                "00400010 [eol] [STIndirectCallsiteApplier] exact slot 0x8; "
                "mode=dispatch; signature=__thiscall;/int;pointer:/Owner"
            ],
        }
        body = "int f(Owner *owner) { return owner->vfunc_8(); }"
        rewritten = generator._repair_exact_indirect_calls(
            "00400000", function, body
        )
        self.assertEqual(rewritten, body)
        declarations = generator.type_emitter.emit()
        self.assertIn("int vfunc_8();", declarations)
        self.assertIn("(vtable[2].method)(this)", declarations)

    def test_direct_leaf_rewrite_does_not_capture_member_dispatch(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("."), Path("receipt.json")
        )
        generator.type_emitter = TypeEmitter(self.records(), generator.issues)
        target = {
            "address": "00401000",
            "name": "method",
            "qualified_name": "Owner::method",
            "calling_convention": "__thiscall",
            "parameters": [
                {"name": "this", "type": "Owner *"},
                {"name": "value", "type": "int"},
            ],
            "return_type": "int",
        }
        function = {
            "address": "00402000",
            "name": "caller",
            "qualified_name": "caller",
            "calling_convention": "__cdecl",
            "parameters": [{"name": "owner", "type": "Owner *"}],
            "return_type": "int",
            "callees": ["00401000 Owner::method"],
            "referenced_globals": [],
        }
        generator.functions = [function, target]
        generator.function_by_address = {
            item["address"]: item for item in generator.functions
        }
        body = (
            "int caller(Owner *owner) {\n"
            "  int direct = Owner::method(owner, 1);\n"
            "  return owner->method(2) + direct;\n"
            "}\n"
        )
        rewritten = generator._transform_body(function, body)
        self.assertIn("st::fn_00401000(owner, 1)", rewritten)
        self.assertIn("owner->method(2)", rewritten)
        self.assertNotIn("owner->st::fn_00401000", rewritten)

    def test_byte_pointer_is_a_neutral_storage_view(self) -> None:
        records = self.records() + [
            primitive("/byte", "byte", 1),
            pointer("/byte *", "/byte"),
        ]
        emitter = TypeEmitter(records, [])
        self.assertEqual(emitter.display_pointer_kind("byte *"), "generic")
        self.assertEqual(
            emitter.display_member_type("Child", "field1_0x1", False),
            "undefined",
        )
        self.assertEqual(
            emitter.display_member_type("Child", "field_0x2", False),
            "undefined",
        )

    def test_exact_member_graph_recovers_nested_pointer_display(self) -> None:
        records = self.records() + [
            primitive("/void", "void", 1),
            pointer("/void *", "/void"),
            {
                "path": "/Payload",
                "name": "Payload",
                "display_name": "Payload",
                "class": "UnionDB",
                "length": 4,
                "detail": {"components": [
                    component(0, 0, 4, "ptr", "/void *")
                ]},
            },
            {
                "path": "/Envelope",
                "name": "Envelope",
                "display_name": "Envelope",
                "class": "StructureDB",
                "length": 4,
                "detail": {"components": [
                    component(0, 0, 4, "payload", "/Payload")
                ]},
            },
            pointer("/Envelope *", "/Envelope"),
        ]
        emitter = TypeEmitter(records, [])
        self.assertEqual(
            emitter.display_member_type("Envelope *", "payload", True),
            "Payload",
        )
        self.assertEqual(
            emitter.display_member_type("Payload", "ptr", False), "void *"
        )
        self.assertEqual(emitter.display_pointer_kind("code *"), "generic")

    def test_member_pointer_arithmetic_uses_member_not_owner_type(self) -> None:
        generator = SourceTreeGenerator.__new__(SourceTreeGenerator)
        generator.type_emitter = TypeEmitter(self.records(), [])
        generator.global_display_types = {}
        source = generator._boundary_expression(
            "owner->child + index", {"owner": "Owner *", "index": "int"}
        )
        self.assertIsNotNone(source)
        self.assertEqual(source.display_type, "Child *")
        self.assertEqual(source.kind, "concrete_pointer")
        self.assertIsNone(
            generator._boundary_replacement(
                "Child *", source, "owner->child + index"
            )
        )

    def test_member_array_arithmetic_decays_to_element_pointer(self) -> None:
        records = self.records() + [
            {
                "path": "/uint", "name": "uint",
                "class": "UnsignedIntegerDataType", "length": 4, "detail": {},
            },
            pointer("/uint *", "/uint"),
            {
                "path": "/uint[2]", "name": "uint[2]", "class": "ArrayDB",
                "length": 8,
                "detail": {
                    "element_type": "/uint", "element_count": 2,
                    "element_length": 4,
                },
            },
            {
                "path": "/ArrayOwner", "name": "ArrayOwner",
                "class": "StructureDB", "length": 8,
                "detail": {"components": [
                    component(0, 0, 8, "values", "/uint[2]")
                ]},
            },
            pointer("/ArrayOwner *", "/ArrayOwner"),
        ]
        generator = SourceTreeGenerator.__new__(SourceTreeGenerator)
        generator.type_emitter = TypeEmitter(records, [])
        generator.global_display_types = {}
        source = generator._boundary_expression(
            "owner->values + index", {"owner": "ArrayOwner *"}
        )
        self.assertIsNotNone(source)
        self.assertEqual(source.display_type, "uint *")
        self.assertEqual(source.kind, "concrete_pointer")
        grouped = generator._boundary_expression(
            "(owner->values + 1) + index", {"owner": "ArrayOwner *"}
        )
        self.assertIsNotNone(grouped)
        self.assertEqual(grouped.display_type, "uint *")

    def test_exact_storage_address_uses_plain_neutral_pointer_cast(self) -> None:
        generator = SourceTreeGenerator.__new__(SourceTreeGenerator)
        generator.type_emitter = TypeEmitter([], [])
        self.assertEqual(
            generator._boundary_replacement(
                "uint *",
                BoundaryValue(
                    "address of unresolved field", "generic_pointer", True
                ),
                "&record.field_0008",
            ),
            (
                "(uint *)&record.field_0008",
                "exact storage address address of unresolved field -> uint *",
            ),
        )

    def test_exact_storage_address_uses_ordinary_generic_pointer_cast(self) -> None:
        generator = SourceTreeGenerator.__new__(SourceTreeGenerator)
        generator.type_emitter = TypeEmitter([], [])
        self.assertEqual(
            generator._boundary_replacement(
                "undefined4 *",
                BoundaryValue("OwnerVTable **", "concrete_pointer", True),
                "&owner->vtable",
            ),
            (
                "(undefined4 *)&owner->vtable",
                "exact storage address OwnerVTable ** -> undefined4 *",
            ),
        )

    def test_raw_offset_resolves_to_existing_exact_member(self) -> None:
        emitter = TypeEmitter(self.records(), [])
        self.assertEqual(
            emitter.display_member_name_at_offset("Owner *", 4, True),
            "child",
        )
        self.assertIsNone(
            emitter.display_member_name_at_offset("Owner *", 3, True)
        )

    def test_exact_piece_comparison_is_not_retyped_through_its_operand(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        body = (
            "void fn() {\n"
            "  byte local_c[4];\n"
            "  if (STPiece<0,2>(local_c) != 0xffff) use();\n"
            "  if (STLiteralPiece<0,2>(local_c) == 0) use();\n"
            "  consume(STPiece<0,2>(local_c));\n"
            "  STPiece<1,1>(local_c) = 3;\n"
            "}\n"
        )
        actual = generator._repair_exact_storage_comparisons(
            "00102030", {"parameters": []}, body
        )
        self.assertEqual(actual, body)
        self.assertNotIn("STPiece<0,2>st::", actual)
        self.assertNotIn("STLiteralPiece<0,2>st::", actual)

    def test_pointer_float_storage_reuse_uses_bit_view(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        body = (
            "void fn(int *word, float value) {\n"
            "  value = (float)word;\n"
            "  word = (int *)value;\n"
            "}\n"
        )
        actual = generator._repair_pointer_float_storage_views(
            "00102030",
            {"parameters": [
                {"name": "word", "type": "int *"},
                {"name": "value", "type": "float"},
            ]},
            body,
        )
        self.assertIn("value = st::storage_bit_cast<float>(word);", actual)
        self.assertIn(
            "word = st::storage_bit_cast<int *>(value);",
            actual,
        )

    def test_float_expression_and_low_word_piece_recover_pointer_storage(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter(self.records(), generator.issues)
        body = (
            "void fn(Owner *owner, float delta, undefined4 aggregate) {\n"
            "  owner = (Owner *)(delta + delta);\n"
            "  owner = (Owner *)STPiece<0,4>(aggregate);\n"
            "}\n"
        )
        actual = generator._repair_pointer_float_storage_views(
            "00102030",
            {"parameters": [
                {"name": "owner", "type": "Owner *"},
                {"name": "delta", "type": "float"},
                {"name": "aggregate", "type": "undefined4"},
            ]},
            body,
        )
        self.assertIn(
            "owner = st::storage_bit_cast<Owner *>("
            "static_cast<float>(delta + delta));",
            actual,
        )
        self.assertIn(
            "owner = reinterpret_cast<Owner *>(static_cast<uintptr_t>("
            "static_cast<uint32_t>(STPiece<0,4>(aggregate))));",
            actual,
        )

    def test_known_pointer_global_array_assignment_keeps_pointer_type(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        generator.global_display_types["PTR_00103040"] = "char *"
        function = {
            "address": "00102030",
            "parameters": [{"name": "value", "type": "char *"}],
        }
        body = (
            "void fn(char *value) {\n"
            "  (&PTR_00103040)[7] = value;\n"
            "}\n"
        )
        actual = generator._repair_exact_pointer_boundaries(
            "00102030", function, body
        )
        self.assertEqual(body, actual)

    def test_grouped_storage_cast_does_not_detach_postfix_member_chain(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        records = [{
            "path": "/PackedWord",
            "name": "PackedWord",
            "display_name": "PackedWord",
            "class": "StructureDB",
            "length": 4,
            "detail": {"components": []},
        }]
        generator.type_emitter = TypeEmitter(records, generator.issues)
        body = (
            "void fn() {\n  PackedWord packed;\n"
            "  auto value = (uint)(packed).words.low;\n}\n"
        )
        actual = generator._repair_exact_storage_casts(
            "00102030", {"parameters": []}, body
        )
        self.assertIn("value = (uint)(packed).words.low;", actual)
        self.assertNotIn("storage_bit_cast<uint>(packed).words", actual)

    def test_unnamed_record_field_address_uses_exact_byte_offset(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        records = [{
            "path": "/Owner",
            "name": "Owner",
            "display_name": "Owner",
            "class": "StructureDB",
            "length": 32,
            "detail": {"components": [component(
                0, 0, 4, "head", "/undefined4"
            )]},
        }, pointer("/Owner *", "/Owner")]
        generator.type_emitter = TypeEmitter(records, generator.issues)
        actual = generator._repair_missing_field_addresses(
            "00102030", {
                "parameters": [{"name": "owner", "type": "Owner *"}]
            },
            "void fn(Owner *owner) {\n"
            "  owner = (Owner *)&owner->field_0x10;\n}\n",
        )
        self.assertIn(
            "reinterpret_cast<Owner *>("
            "reinterpret_cast<byte *>(owner) + 0x10)", actual
        )

    def test_partitioned_four_byte_record_assigns_as_exact_storage_word(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        records = [
            primitive("/undefined1", "undefined1", 1),
            primitive("/short", "short", 2),
            primitive("/undefined4", "undefined4", 4),
            {
                "path": "/PackedWord",
                "name": "PackedWord",
                "display_name": "PackedWord",
                "class": "StructureDB",
                "length": 4,
                "detail": {"components": [
                    component(0, 0, 1, "lo", "/undefined1"),
                    component(1, 1, 1, "hi", "/undefined1"),
                    component(2, 2, 2, "tail", "/short"),
                ]},
            },
        ]
        records[2]["class"] = "Undefined4DataType"
        generator.type_emitter = TypeEmitter(records, generator.issues)
        function = {"address": "00102030", "parameters": []}
        actual = generator._repair_exact_pointer_boundaries(
            "00102030", function,
            "void fn() {\n  undefined4 word;\n  PackedWord packed;\n"
            "  word = packed;\n}\n",
        )
        self.assertIn(
            "word = st::storage_bit_cast<undefined4>(packed);", actual
        )

    def test_explicit_stfield_pointer_assignment_uses_declared_view(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        function = {
            "address": "00102030",
            "parameters": [
                {"name": "owner", "type": "void *"},
                {"name": "bytes", "type": "byte *"},
            ],
        }
        body = (
            "void fn(void *owner, byte *bytes) {\n"
            "  STField<undefined4 *>(owner,0x20) = bytes;\n"
            "}\n"
        )
        actual = generator._repair_exact_pointer_boundaries(
            "00102030", function, body
        )
        self.assertIn(
            "STField<undefined4 *>(owner,0x20) = "
            "reinterpret_cast<undefined4 *>(bytes);",
            actual,
        )

    def test_unscoped_concat_piece_gets_exact_function_storage(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        body = (
            "void fn() {\n"
            "  if (condition) {\n"
            "    _local_2c = CONCAT22(high, low);\n"
            "  }\n"
            "  use(_local_2c);\n"
            "}\n"
        )
        actual = generator._materialize_unscoped_synthetic_words(
            "00102030", {"parameters": []}, body
        )
        self.assertIn("uint32_t _local_2c;", actual)
        self.assertIn("_local_2c = CONCAT22(high, low);", actual)

    def test_unscoped_concat_piece_removes_unsafe_auto_redeclaration(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        body = (
            "void fn() {\n"
            "  if (condition) goto done;\n"
            "  auto _local_10 = CONCAT31(high, low);\n"
            "done:\n"
            "  use(_local_10);\n"
            "}\n"
        )
        actual = generator._materialize_unscoped_synthetic_words(
            "00102030", {"parameters": []}, body
        )
        self.assertIn("uint32_t _local_10;", actual)
        self.assertIn("_local_10 = CONCAT31(high, low);", actual)
        self.assertNotIn("auto _local_10", actual)

    def test_raw_stack_addresses_share_exact_relative_arena(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        function = {"stack_frame_size": 0x20}
        body = (
            "void fn() {\n"
            "  use(&stack0xfffffff0);\n"
            "  copy(&stack0xffffffe0,&stack0xfffffff0);\n"
            "}\n"
        )
        actual = generator._materialize_raw_stack_arena(
            "00102030", function, body
        )
        self.assertIn("alignas(4) byte st_stack_frame[36];", actual)
        self.assertIn("use((st_stack_frame + 16));", actual)
        self.assertIn("copy((st_stack_frame + 0),(st_stack_frame + 16));", actual)
        self.assertNotIn("stack0x", actual)
        self.assertEqual(generator.stats["raw_stack_address_materializations"], 3)

    def test_message_arg_cast_selects_storage_facet(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        generator.type_emitter = TypeEmitter([], [])
        function = {
            "parameters": [
                {"name": "owner", "type": "Owner *"},
                {"name": "value", "type": "int"},
            ]
        }
        actual = generator._repair_message_arg_facets(
            "00102020", function,
            "arg0 = (STMessageArg)owner; arg1 = (STMessageArg)value;",
        )
        self.assertIn("st::message_arg_pointer(owner)", actual)
        self.assertIn("st::message_arg_i32(static_cast<int32_t>(value))", actual)
