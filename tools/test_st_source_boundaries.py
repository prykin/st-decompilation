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

class SourceBoundariesTests(SourceTypeFixtures, unittest.TestCase):
    def test_pointer_typed_grid_coordinate_uses_machine_word_boundary(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        function = {
            "parameters": [
                {"name": "grid", "type": "Grid *"},
                {"name": "reused", "type": "short *"},
            ]
        }
        body = (
            "void fn(Grid *grid, short *reused) {\n"
            "  use(STGridAt3D(*grid, reused, 2, 3));\n"
            "}\n"
        )
        actual = generator._repair_grid_index_boundaries(
            "00102030", function, body
        )
        self.assertIn(
            "STGridAt3D(*grid, "
            "st::machine_word_boundary_cast<int>(reused), 2, 3)",
            actual,
        )
        self.assertEqual(generator.stats["grid_index_word_boundaries"], 1)

    def test_exact_callsite_uses_independent_receiver_wrapper_at_boundary(self) -> None:
        records = self.records()
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("."), Path("receipt.json")
        )
        generator.type_emitter = TypeEmitter(records, generator.issues)
        self.assertEqual(
            generator.type_emitter.register_exact_indirect_member_wrapper(
                receiver_display="Child *",
                slot=8,
                return_type="int",
                function_pointer_type="int (__thiscall *)(Child *)",
                parameter_types=("Child *",),
                callee_expression="vtable_slot_8",
            ),
            "vfunc_8",
        )
        function = {
            "address": "00400000",
            "parameters": [{"name": "owner", "type": "Owner *"}],
            "comments": [
                "00400010 [eol] [STIndirectCallsiteApplier] exact slot 0x8; "
                "mode=dispatch; signature=__thiscall;/int;pointer:/Child"
            ],
        }
        body = (
            "int f(Owner *owner) {\n"
            "  /* ST_CALLSITE[00400010]: exact machine call */\n"
            "  return (*owner->vtable[1].method)(owner);\n}"
        )
        rewritten = generator._repair_exact_indirect_calls(
            "00400000", function, body
        )
        self.assertIn(
            "st::pointer_boundary_cast<Child *>(owner)->vfunc_8()",
            rewritten,
        )
        self.assertNotIn("exact_indirect_callee", rewritten)

    def test_folded_physical_member_uses_exact_word_boundary(self) -> None:
        records = self.records()
        records.append({
            "path": "/undefined4", "name": "undefined4",
            "class": "Undefined4DataType", "length": 4, "detail": {},
        })
        function_type = next(
            item for item in records if item["path"] == "/Owner_method"
        )
        function_type["detail"]["arguments"][1]["type"] = "/undefined4"
        table = next(item for item in records if item["path"] == "/OwnerVTable")
        table["detail"]["components"][0]["field_name"] = "slot_00"
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("."), Path("receipt.json")
        )
        generator.type_emitter = TypeEmitter(records, generator.issues)
        function = {
            "parameters": [
                {"name": "owner", "type": "Owner *"},
                {"name": "child", "type": "Child *"},
            ]
        }

        rewritten = generator._repair_physical_member_call_boundaries(
            "00400000", function,
            "int f(Owner *owner, Child *child) { "
            "return owner->slot_00(child); }",
        )

        self.assertIn(
            "owner->slot_00(st::machine_word_boundary_cast<undefined4>(child))",
            rewritten,
        )
        self.assertEqual(
            generator.stats["physical_member_argument_boundaries"], 1
        )

    def test_source_member_uses_exported_body_boundary(self) -> None:
        emitter = TypeEmitter(self.records(), [])
        function = {
            "address": "00102040",
            "name": "Load",
            "qualified_name": "Owner::Load",
            "namespace": "Owner",
            "signature": "undefined __thiscall Load(Owner * this, undefined4 value)",
            "calling_convention": "__thiscall",
            "external": False,
            "thunk": False,
            "tags": [],
            "parameters": [
                {"name": "this", "type": "Owner *"},
                {"name": "value", "type": "undefined4"},
            ],
        }
        emitter.prepare_source_member_wrappers(
            [function],
            {"00102040": "void __thiscall fn_00102040(Owner *st_this, int *value)"},
        )
        wrapper = emitter.source_member_wrappers_by_record_path["/Owner"][0]
        self.assertEqual(wrapper.return_type, "void")
        self.assertEqual(wrapper.parameters, ("int *value",))
        self.assertEqual(wrapper.argument_names, ("value",))

    def test_exact_display_array_declaration_is_not_scalarized(self) -> None:
        records = self.records()
        records.append({
            "path": "/int[5]",
            "name": "int[5]",
            "display_name": "int[5]",
            "class": "ArrayDB",
            "length": 20,
            "detail": {
                "element_type": "/int",
                "element_count": 5,
                "element_length": 4,
            },
        })
        emitter = TypeEmitter(records, [])
        self.assertEqual(
            emitter.display_declaration("int[5]", "g_offsets"),
            "int g_offsets[5]",
        )
        self.assertEqual(emitter.display_array_decay_type("int[5]"), "int *")

    def test_offset_zero_member_is_an_exact_pointer_boundary(self) -> None:
        records = self.records() + [
            {
                "path": "/OutputRecord",
                "name": "OutputRecord",
                "class": "StructureDB",
                "length": 8,
                "detail": {"components": [
                    component(0, 0, 4, "count", "/int"),
                    component(1, 4, 4, "value", "/int"),
                ]},
            },
            pointer("/OutputRecord *", "/OutputRecord"),
        ]
        emitter = TypeEmitter(records, [])
        self.assertEqual(
            emitter.display_zero_member_for_pointer_conversion(
                "OutputRecord *", "int *"
            ),
            "count",
        )

    def test_exact_four_byte_typedef_is_machine_word_scalar(self) -> None:
        records = self.records()
        next(item for item in records if item["path"] == "/int")["class"] = (
            "IntegerDataType"
        )
        records += [
            {
                "path": "/uint", "name": "uint",
                "class": "UnsignedIntegerDataType", "length": 4, "detail": {},
            },
            {
                "path": "/api/HANDLE32",
                "name": "HANDLE32",
                "display_name": "HANDLE32",
                "class": "TypedefDB",
                "length": 4,
                "detail": {"base_type": "/uint"},
            },
        ]
        emitter = TypeEmitter(records, [])
        self.assertTrue(emitter.display_machine_word_scalar("int"))
        self.assertTrue(emitter.display_machine_word_scalar("HANDLE32"))
        self.assertFalse(emitter.display_machine_word_scalar("Owner *"))

    def test_machine_word_arithmetic_retains_scalar_pointer_boundary(self) -> None:
        generator = SourceTreeGenerator.__new__(SourceTreeGenerator)
        generator.type_emitter = TypeEmitter([], [])
        source = generator._boundary_expression(
            "offset + delta", {"offset": "uint", "delta": "short"}
        )
        self.assertIsNotNone(source)
        self.assertEqual(source.kind, "generic_word")
        self.assertEqual(
            generator._boundary_replacement(
                "byte *", source, "offset + delta"
            ),
            (
                "st::pointer_boundary_cast<byte *>(offset + delta)",
                "uint -> byte *",
            ),
        )
        legacy_pointer = generator._boundary_expression(
            "STPointerBoundaryCast<uint *>(producer())", {}
        )
        self.assertIsNotNone(legacy_pointer)
        self.assertEqual(legacy_pointer.display_type, "uint *")
        wrapped_pointer = generator._boundary_expression(
            "((byte *)offset + delta)",
            {"offset": "uint", "delta": "short"},
        )
        self.assertIsNotNone(wrapped_pointer)
        self.assertTrue(wrapped_pointer.kind.endswith("_pointer"))
        pointer_arithmetic = generator._boundary_expression(
            "cursor + delta", {"cursor": "byte *", "delta": "short"}
        )
        self.assertIsNotNone(pointer_arithmetic)
        self.assertFalse(pointer_arithmetic.address_storage)
        self.assertEqual(
            generator._boundary_replacement(
                "uint", wrapped_pointer, "((byte *)offset + delta)"
            ),
            (
                "st::machine_word_boundary_cast<uint>(((byte *)offset + delta))",
                "byte * -> uint",
            ),
        )

    def test_runtime_scalar_alias_pointers_need_no_boundary_cast(self) -> None:
        generator = SourceTreeGenerator.__new__(SourceTreeGenerator)
        generator.type_emitter = TypeEmitter([], [])
        self.assertTrue(
            generator.type_emitter.display_cpp_equivalent("uint *", "dword *")
        )
        self.assertTrue(
            generator.type_emitter.display_cpp_equivalent(
                "undefined4 *", "uint *"
            )
        )
        self.assertFalse(
            generator.type_emitter.display_cpp_equivalent(
                "undefined4 *", "DWORD *"
            )
        )
        self.assertIsNone(
            generator._boundary_replacement(
                "uint *", BoundaryValue("dword *", "concrete_pointer"),
                "&descriptor.flags",
            )
        )
        self.assertFalse(
            generator.type_emitter.display_cpp_equivalent("uint *", "short *")
        )

    def test_equal_width_integer_pointer_uses_storage_boundary(self) -> None:
        generator = SourceTreeGenerator.__new__(SourceTreeGenerator)
        generator.type_emitter = TypeEmitter([], [])
        self.assertEqual(
            generator._boundary_replacement(
                "int *", BoundaryValue("uint *", "concrete_pointer"), "cursor"
            ),
            (
                "reinterpret_cast<int *>(cursor)",
                "equal-width integer storage uint * -> int *",
            ),
        )
        self.assertEqual(
            generator._boundary_replacement(
                "byte", BoundaryValue("byte *", "concrete_pointer"),
                "value",
            ),
            (
                "static_cast<byte>(st::machine_word_boundary_cast<uint>(value))",
                "pointer word byte * -> narrow byte",
            ),
        )
        self.assertEqual(
            generator._boundary_replacement(
                "undefined1", BoundaryValue("byte *", "concrete_pointer"),
                "value",
            ),
            (
                "(undefined1)(st::machine_word_boundary_cast<uint>(value))",
                "pointer word byte * -> narrow undefined1",
            ),
        )
        self.assertEqual(
            generator._boundary_replacement(
                "byte *", BoundaryValue("undefined1", "scalar"),
                "value",
            ),
            (
                "reinterpret_cast<byte *>(static_cast<uintptr_t>(value))",
                "integer address word undefined1 -> byte *",
            ),
        )
        self.assertEqual(
            generator._boundary_replacement(
                "Owner *", BoundaryValue("Child *", "concrete_pointer"),
                "child",
            ),
            (
                "reinterpret_cast<Owner *>(child)",
                "object storage view Child * -> Owner *",
            ),
        )
        self.assertEqual(
            generator._boundary_replacement(
                "undefined4 *",
                BoundaryValue("DWORD *", "concrete_pointer", True),
                "&value",
            ),
            (
                "(undefined4 *)&value",
                "exact storage address DWORD * -> undefined4 *",
            ),
        )

    def test_equivalent_outer_pointer_cast_preserves_const_removal_boundary(self) -> None:
        generator = SourceTreeGenerator.__new__(SourceTreeGenerator)
        generator.type_emitter = TypeEmitter(self.records(), [])
        self.assertEqual(
            generator._equivalent_outer_pointer_cast(
                "byte *", '(byte *)"payload"', {}
            ),
            (
                'st::pointer_boundary_cast<byte *>("payload")',
                "explicit pointer view const char * -> byte *",
            ),
        )

    def test_mixed_callback_local_splits_only_closed_case_lifetimes(self) -> None:
        records = self.records() + [
            pointer("/callback_a *", "/callback_a"),
            pointer("/callback_b *", "/callback_b"),
        ]
        for name, argument in (("callback_a", "/int"), ("callback_b", "/Child *")):
            records.append({
                "path": "/" + name,
                "name": name,
                "class": "FunctionDefinitionDB",
                "length": 1,
                "detail": {
                    "return_type": "/int",
                    "calling_convention": "__cdecl",
                    "varargs": False,
                    "arguments": [{"name": "value", "type": argument}],
                },
            })
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter(records, generator.issues)
        generator.function_by_address = {
            "00401000": {
                "address": "00401000",
                "signature": "void use_a(callback_a * callback)",
                "calling_convention": "__cdecl",
                "parameters": [{"name": "callback", "type": "callback_a *"}],
                "varargs": False,
            },
            "00402000": {
                "address": "00402000",
                "signature": "void use_b(callback_b * callback)",
                "calling_convention": "__cdecl",
                "parameters": [{"name": "callback", "type": "callback_b *"}],
                "varargs": False,
            },
            "00403000": {
                "address": "00403000",
                "signature": "int __cdecl target_a(int value)",
                "calling_convention": "__cdecl",
                "parameters": [{"name": "value", "type": "int"}],
                "varargs": False,
            },
            "00404000": {
                "address": "00404000",
                "signature": "int __cdecl target_b(Child * value)",
                "calling_convention": "__cdecl",
                "parameters": [{"name": "value", "type": "Child *"}],
                "varargs": False,
            },
        }
        function = {"address": "00405000", "parameters": []}
        body = (
            "void fn_00405000(int selector) {\n"
            "  code *callback;\n"
            "  switch (selector) {\n"
            "  case 1:\n"
            "    callback = st::fn_00403000;\n"
            "    st::fn_00401000(callback);\n"
            "    break;\n"
            "  case 2:\n"
            "    callback = st::fn_00404000;\n"
            "    st::fn_00402000(callback);\n"
            "    break;\n"
            "  }\n"
            "}\n"
        )
        actual = generator._materialize_callable_local_families(
            "00405000", function, body
        )
        self.assertIn("code *callback;", actual)
        self.assertEqual(len(re.findall(
            r"\bcallback_callback_[0-9a-f]{8}\b", actual
        )), 6)
        self.assertNotIn("fn_00401000(callback)", actual)
        self.assertNotIn("fn_00402000(callback)", actual)
        self.assertNotIn("callback = st::fn_", actual)

    def test_pointer_word_comparison_and_switch_use_exact_machine_boundary(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        body = (
            "void fn() {\n"
            "  byte *cursor;\n"
            "  uint word;\n"
            "  if (cursor == word) use();\n"
            "  if (*cursor <= word) use();\n"
            "  switch (cursor) { default: break; }\n"
            "}\n"
        )
        actual = generator._repair_exact_storage_comparisons(
            "00102030", {"parameters": []}, body
        )
        self.assertIn(
            "st::machine_word_boundary_cast<uint>(cursor) == word", actual
        )
        self.assertIn(
            "switch (st::machine_word_boundary_cast<uint>(cursor))", actual
        )
        self.assertIn("if (*cursor <= word)", actual)
        self.assertEqual(
            generator.stats["exact_storage_comparison_boundaries"], 1
        )
        self.assertEqual(generator.stats["exact_pointer_switch_boundaries"], 1)

    def test_parenthesized_stack_address_comparison_uses_machine_boundary(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        body = (
            "void fn() {\n"
            "  alignas(4) byte st_stack_frame[128];\n"
            "  if ((st_stack_frame + 96) != &DAT_0000000c) use();\n"
            "}\n"
        )
        actual = generator._repair_exact_storage_comparisons(
            "00102030", {"parameters": []}, body
        )
        self.assertIn(
            "st::machine_word_boundary_cast<uint>((st_stack_frame + 96)) != "
            "st::machine_word_boundary_cast<uint>(&DAT_0000000c)",
            actual,
        )

    def test_pointer_plus_word_comparison_uses_complete_machine_boundary(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        body = (
            "void fn() {\n"
            "  byte *cursor;\n"
            "  int delta;\n"
            "  if (cursor + delta < (byte *)0x2) use();\n"
            "}\n"
        )
        actual = generator._repair_exact_storage_comparisons(
            "00102030", {"parameters": []}, body
        )
        self.assertIn(
            "st::machine_word_boundary_cast<uint>(cursor + delta) < "
            "st::machine_word_boundary_cast<uint>((byte *)0x2)",
            actual,
        )

    def test_pointer_boundary_assignment_scan_does_not_consume_null_comparison(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter(self.records(), generator.issues)
        function = {
            "address": "00102030",
            "parameters": [{"name": "owner", "type": "Owner *"}],
        }
        body = (
            "void fn(Owner *owner) {\n"
            "  if ((consume(7),\n"
            "       owner != nullptr)) use(owner);\n"
            "}\n"
        )
        actual = generator._repair_exact_pointer_boundaries(
            "00102030", function, body
        )
        self.assertIn("owner != nullptr", actual)
        self.assertNotIn("machine_word_boundary_cast", actual)
        self.assertNotIn("static_cast<", actual)

    def test_unresolved_global_array_assignment_keeps_machine_word_boundary(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        function = {
            "address": "00102030",
            "parameters": [{"name": "value", "type": "uint *"}],
        }
        body = (
            "void fn(uint *value) {\n"
            "  (&DAT_00103040)[7] = value;\n"
            "}\n"
        )
        actual = generator._repair_exact_pointer_boundaries(
            "00102030", function, body
        )
        self.assertIn(
            "(&DAT_00103040)[7] = "
            "st::machine_word_boundary_cast<undefined4>(value);",
            actual,
        )

    def test_grouped_four_byte_record_to_scalar_uses_storage_bit_cast(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        records = [
            primitive("/undefined1", "undefined1", 1),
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
                    component(2, 2, 2, "tail", "/undefined2"),
                ]},
            },
        ]
        records[1]["class"] = "Undefined4DataType"
        generator.type_emitter = TypeEmitter(records, generator.issues)
        actual = generator._repair_exact_storage_casts(
            "00102030", {"parameters": []},
            "void fn() {\n  PackedWord packed;\n"
            "  auto value = (uint32_t)(packed);\n}\n",
        )
        self.assertIn(
            "value = st::storage_bit_cast<uint32_t>(packed);", actual
        )

    def test_grouped_wider_record_to_scalar_uses_exact_low_piece(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        records = [
            primitive("/undefined1", "undefined1", 1),
            primitive("/undefined2", "undefined2", 2),
            {
                "path": "/PackedSix",
                "name": "PackedSix",
                "display_name": "PackedSix",
                "class": "StructureDB",
                "length": 6,
                "detail": {"components": [
                    component(0, 0, 1, "", "/undefined1"),
                    component(1, 1, 1, "", "/undefined1"),
                    component(2, 2, 1, "", "/undefined1"),
                    component(3, 3, 1, "", "/undefined1"),
                    component(4, 4, 2, "tail", "/undefined2"),
                ]},
            },
        ]
        generator.type_emitter = TypeEmitter(records, generator.issues)
        actual = generator._repair_exact_storage_casts(
            "00102030", {"parameters": []},
            "void fn() {\n  PackedSix packed;\n"
            "  auto value = (uint32_t)(packed);\n}\n",
        )
        self.assertIn(
            "value = static_cast<uint32_t>(STPiece<0,4>(packed));", actual
        )

    def test_four_byte_byte_array_with_scalar_lifetime_is_scalarized(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        body = (
            "void fn() {\n"
            "  byte local_24[4];\n"
            "  local_24 = (undefined1 [4])(4 - value);\n"
            "  consume((Owner *)local_24, (short)local_24);\n"
            "}\n"
        )
        actual = generator._repair_scalarized_word_arrays(
            "00102030", {"parameters": []}, body
        )
        self.assertIn("uint local_24;", actual)
        self.assertIn("local_24 = (4 - value);", actual)
        self.assertIn("consume((Owner *)&local_24, (short)local_24);", actual)

    def test_nested_member_assignment_keeps_machine_word_boundary(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        records = [
            {
                "path": "/Owner",
                "name": "Owner",
                "display_name": "Owner",
                "class": "StructureDB",
                "length": 4,
                "detail": {"components": [component(
                    0, 0, 4, "word", "/undefined4"
                )]},
            },
            pointer("/Owner *", "/Owner"),
        ]
        generator.type_emitter = TypeEmitter(records, generator.issues)
        function = {
            "address": "00102030",
            "parameters": [
                {"name": "owner", "type": "Owner *"},
                {"name": "value", "type": "uint *"},
            ],
        }
        body = (
            "void fn(Owner *owner, uint *value) {\n"
            "  if ((owner->word = value, owner != nullptr)) use();\n"
            "}\n"
        )
        actual = generator._repair_exact_pointer_boundaries(
            "00102030", function, body
        )
        self.assertIn(
            "owner->word = st::machine_word_boundary_cast<undefined4>(value)",
            actual,
        )
        self.assertIn("owner != nullptr", actual)

    def test_tagged_synthetic_lifetime_is_declared_from_exact_rhs(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        body = (
            "void fn() {\n"
            "  /* ST_PSEUDO[stack_slot_reuse]: exact */\n"
            "  _param_3 = value * 2;\n"
            "  _param_3 = _param_3 - 1;\n"
            "}\n"
        )
        actual = generator._materialize_tagged_lifetimes("00102030", body)
        self.assertIn("auto _param_3 = value * 2;", actual)
        self.assertEqual(generator.stats["tagged_lifetime_materializations"], 1)

    def test_untagged_synthetic_lifetime_first_assignment_is_exact(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        body = (
            "void fn(short param_1) {\n"
            "  _param_1 = (Node *)(uint)(ushort)param_1;\n"
            "  if (_param_1 != nullptr) use(_param_1);\n"
            "}\n"
        )
        actual = generator._materialize_tagged_lifetimes("00102030", body)
        self.assertIn("auto _param_1 = (Node *)(uint)(ushort)param_1;", actual)
        self.assertEqual(generator.stats["tagged_lifetime_materializations"], 1)

    def test_tagged_lifetime_crossing_switch_label_stays_audit_only(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        body = (
            "void fn(int tag) {\n"
            "  switch (tag) {\n"
            "  case 1:\n"
            "    /* ST_PSEUDO[stack_slot_reuse]: exact */\n"
            "    _local_8 = tag;\n"
            "  case 2:\n"
            "    use(_local_8);\n"
            "  }\n"
            "}\n"
        )
        actual = generator._materialize_tagged_lifetimes("00102030", body)
        self.assertNotIn("auto _local_8", actual)

    def test_exporter_scalar_split_is_hoisted_without_retyping(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        body = (
            "void fn() {\n"
            "  if (condition) {\n"
            "    int scalar_pointer = value * 4; "
            "/* split integer lifetime from pointer-typed SSA storage */\n"
            "  }\n"
            "  use(scalar_pointer);\n"
            "}\n"
        )
        actual = generator._materialize_unscoped_synthetic_words(
            "00102030", {"parameters": []}, body
        )
        self.assertIn("int scalar_pointer;", actual)
        self.assertIn("scalar_pointer = value * 4;", actual)
        self.assertNotIn("int scalar_pointer = value", actual)

    def test_narrow_parameter_output_uses_materialized_machine_word_slot(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        function = {
            "parameters": [{
                "name": "param_1", "type": "char", "length": 1,
                "storage": "Stack[0x4]:1",
            }],
        }
        body = (
            "int fn(char param_1) {\n"
            "  output((int *)&param_1);\n"
            "  return consume(_param_1);\n"
            "}\n"
        )
        actual = generator._materialize_promoted_parameter_slots(
            "00102030", function, body
        )
        self.assertIn("int _param_1 = static_cast<int>(param_1);", actual)
        self.assertIn("output(&_param_1);", actual)
        self.assertNotIn("(int *)&param_1", actual)
        self.assertEqual(
            generator.stats["promoted_parameter_slot_address_repairs"], 1
        )

    def test_split_lifetime_owns_synthetic_parameter_before_promotion(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        function = {
            "parameters": [{
                "name": "param_1", "type": "short", "length": 2,
                "storage": "Stack[0x4]:2",
            }],
        }
        body = "int fn(short param_1) {\n  auto _param_1 = 5;\n  return _param_1;\n}\n"
        self.assertEqual(
            generator._materialize_promoted_parameter_slots(
                "00102030", function, body
            ),
            body,
        )

    def test_stack_split_auto_uses_unanimous_exact_output_word(self) -> None:
        records = [
            primitive("/undefined4", "undefined4", 4),
            pointer("/undefined4 *", "/undefined4"),
        ]
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        generator.type_emitter = TypeEmitter(records, generator.issues)
        generator.function_by_address = {
            "00102040": {
                "address": "00102040",
                "parameters": [{"name": "output", "type": "undefined4 *"}],
            }
        }
        body = (
            "void fn() {\n"
            "  auto value_after_write = 0; /* compiler stack-slot lifetime split */\n"
            "  st::fn_00102040(&value_after_write);\n"
            "  use(value_after_write);\n"
            "}\n"
        )
        actual = generator._refine_exact_auto_output_storage(
            "00102030", {"parameters": []}, body
        )
        self.assertIn("uint32_t value_after_write = 0;", actual)

    def test_exact_utility_output_splits_dead_stack_parameter_lifetime(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        generator.type_emitter = TypeEmitter([], [])
        generator.function_by_address = {
            "00102030": {
                "address": "00102030",
                "tags": ["RECOVERED_UTILITY_SEMANTICS"],
                "parameters": [
                    {"name": "array", "type": "DArrayTy *"},
                    {"name": "index", "type": "uint"},
                    {"name": "outElement", "type": "void *"},
                ],
                "signature": (
                    "int __fastcall DArrayGetElement(DArrayTy * array, "
                    "uint index, void * outElement)"
                ),
            },
            "00102040": {
                "address": "00102040",
                "tags": [],
                "parameters": [
                    {"name": "this", "type": "STGroupBoatC *"},
                    {"name": "mode", "type": "char"},
                ],
                "signature": (
                    "void __thiscall UseBoat(STGroupBoatC * this, char mode)"
                ),
            },
        }
        function = {
            "address": "00102020",
            "signature": "void __stdcall owner(char param_1)",
            "parameters": [{"name": "param_1", "type": "char"}],
        }
        body = (
            "void st::fn_00102020(char param_1) {\n"
            "  if (ready) {\n"
            "    st::fn_00102030(array,index,&param_1);\n"
            "    if (_param_1 != nullptr) {\n"
            "      st::fn_00102040(_param_1,1);\n"
            "    }\n"
            "  }\n"
            "}\n"
        )
        actual = generator._materialize_exact_output_lifetimes(
            "00102020", function, body
        )
        self.assertIn("STGroupBoatC * _param_1 = nullptr;", actual)
        self.assertIn("st::fn_00102030(array,index,&_param_1);", actual)
        self.assertEqual(
            generator.stats["exact_output_lifetime_materializations"], 1
        )

    def test_neutral_utility_output_materializes_full_machine_word(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        generator.type_emitter = TypeEmitter([], [])
        generator.function_by_address = {
            "00102030": {
                "address": "00102030",
                "tags": ["RECOVERED_UTILITY_SEMANTICS"],
                "parameters": [
                    {"name": "array", "type": "DArrayTy *"},
                    {"name": "index", "type": "uint"},
                    {"name": "outElement", "type": "void *"},
                ],
            },
        }
        function = {
            "parameters": [{
                "name": "objectId", "type": "char", "length": 1,
                "storage": "Stack[0x4]:1",
            }],
        }
        body = (
            "int fn(char objectId) {\n"
            "  st::fn_00102030(array,index,&objectId);\n"
            "  return _objectId;\n"
            "}\n"
        )
        actual = generator._materialize_machine_word_output_lifetimes(
            "00102020", function, body
        )
        self.assertIn("uint32_t _objectId;", actual)
        self.assertIn("st::fn_00102030(array,index,&_objectId);", actual)

    def test_address_stable_function_value_uses_dedicated_boundary(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        generator.type_emitter = TypeEmitter([], [])
        replacement = generator._boundary_replacement(
            "char *",
            BoundaryValue("function address", "concrete_pointer", True),
            "st::fn_00102030",
        )
        self.assertIsNotNone(replacement)
        self.assertIn("function_address_boundary_cast", replacement[0])

    def test_exact_utility_output_uses_concrete_function_return_type(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        generator.type_emitter = TypeEmitter([], [])
        generator.function_by_address = {
            "00102030": {
                "address": "00102030",
                "tags": ["RECOVERED_UTILITY_SEMANTICS"],
                "parameters": [
                    {"name": "array", "type": "DArrayTy *"},
                    {"name": "index", "type": "uint"},
                    {"name": "outElement", "type": "void *"},
                ],
            },
        }
        function = {
            "address": "00102020",
            "signature": "STGroupBoatC * __stdcall owner(char param_1)",
            "parameters": [{"name": "param_1", "type": "char"}],
        }
        body = (
            "STGroupBoatC * st::fn_00102020(char param_1) {\n"
            "  st::fn_00102030(array,index,&param_1);\n"
            "  return _param_1;\n"
            "}\n"
        )
        actual = generator._materialize_exact_output_lifetimes(
            "00102020", function, body
        )
        self.assertIn("STGroupBoatC * _param_1 = nullptr;", actual)
        self.assertIn("st::fn_00102030(array,index,&_param_1);", actual)
