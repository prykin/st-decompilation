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

class SourceCallsTests(SourceTypeFixtures, unittest.TestCase):
    def test_variadic_physical_vtable_slot_forwards_every_use_site_family(self) -> None:
        records = self.records()
        function = next(
            item for item in records if item["path"] == "/Owner_method"
        )
        function["detail"]["varargs"] = True

        emitter = TypeEmitter(records, [])
        header = emitter.emit()

        self.assertIn("template <typename... Args>", header)
        self.assertIn(
            "int method(int value, Args... st_varargs);", header
        )
        self.assertIn(
            "inline int Owner::method(int value, Args... st_varargs)", header
        )
        self.assertIn(
            "(vtable->method)(this, value, st_varargs...)", header
        )
        wrapper = emitter.member_wrappers_by_record_path["/Owner"][0]
        self.assertTrue(wrapper.variadic)

    def test_source_walker_materializes_explicit_cast_receiver_gap(self) -> None:
        records = [
            primitive("/undefined", "undefined", 1),
            {
                "path": "/Detached",
                "name": "Detached",
                "class": "StructureDB",
                "length": 12,
                "detail": {
                    "components": [
                        component(index, index, 1, "", "/undefined")
                        for index in range(12)
                    ]
                },
            },
        ]
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter(records, generator.issues)
        generator._observe_exact_nested_gap_fields(
            {"parameters": []},
            "value = *(uint *)&((Detached *)((int)raw + 4))->field_0x8;",
        )
        header = generator.type_emitter.emit()
        self.assertIn("undefined1 field_0x8;", header)
        self.assertEqual(
            generator.stats["cast_receiver_gap_field_observations"], 1
        )

    def test_exact_callsite_declaration_unwraps_wrapped_vtable_slot(self) -> None:
        records = self.records()
        # Make the physical record eight bytes so [1].method denotes slot 8.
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
                "mode=dispatch; signature=__thiscall;/int;pointer:/Owner"
            ],
        }
        body = "int f(Owner *owner) { return (*owner->vtable[1].method)(owner); }"
        rewritten = generator._repair_exact_indirect_calls(
            "00400000", function, body
        )
        self.assertIn("owner->vfunc_8()", rewritten)
        declarations = generator.type_emitter.emit()
        self.assertIn("int vfunc_8();", declarations)
        self.assertIn("inline int Owner::vfunc_8()", declarations)
        self.assertIn(
            "reinterpret_cast<int (__thiscall *)(Owner *)>"
            "(vtable[1].method)(this)",
            declarations,
        )
        self.assertEqual(generator.stats["exact_indirect_call_declarations"], 1)
        self.assertEqual(generator.stats["exact_indirect_member_calls"], 1)

    def test_exact_callsite_restores_omitted_thiscall_receiver(self) -> None:
        records = self.records()
        records.append(primitive("/void", "void", 1))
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
                "mode=dispatch; signature=__thiscall;/void;pointer:/Owner"
            ],
        }
        body = (
            "void f(Owner *owner) {\n"
            "  /* ST_CALLSITE[00400010]: exact machine call */\n"
            "  (*owner->vtable[1].method)();\n}"
        )
        rewritten = generator._repair_exact_indirect_calls(
            "00400000", function, body
        )
        self.assertIn("owner->vfunc_8();", rewritten)
        self.assertNotIn("(*owner->vtable", rewritten)

    def test_machine_callsite_slot_overrides_stale_rendered_vtable_geometry(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("."), Path("receipt.json")
        )
        generator.type_emitter = TypeEmitter(self.records(), generator.issues)
        self.assertEqual(
            generator.type_emitter.register_exact_indirect_member_wrapper(
                receiver_display="Owner *",
                slot=8,
                return_type="int",
                function_pointer_type="int (__thiscall *)(Owner *)",
                parameter_types=("Owner *",),
                callee_expression="vtable_slot_8",
            ),
            "vfunc_8",
        )
        generator.machine_callsite_slots["00400000"] = {"00400010": 8}
        function = {
            "address": "00400000",
            "parameters": [{"name": "owner", "type": "Owner *"}],
            "comments": [],
        }
        body = (
            "int f(Owner *owner) {\n"
            "  /* ST_CALLSITE[00400010]: CALL dword ptr [EAX + 0x8] */\n"
            "  return (*owner->vtable[1].method)(owner);\n}"
        )
        rewritten = generator._repair_exact_indirect_calls(
            "00400000", function, body
        )
        self.assertIn("return owner->vfunc_8();", rewritten)

    def test_machine_callsite_registers_bounded_generic_member_fallback(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("."), Path("receipt.json")
        )
        generator.type_emitter = TypeEmitter(self.records(), generator.issues)
        generator.machine_callsite_slots["00400000"] = {"00400010": 8}
        function = {
            "address": "00400000",
            "parameters": [{"name": "owner", "type": "Owner *"}],
            "comments": [],
        }
        body = (
            "int f(Owner *owner) {\n"
            "  /* ST_CALLSITE[00400010]: CALL dword ptr [EAX + 0x8] */\n"
            "  return (*owner->vtable[1].method)(owner, 7);\n}"
        )
        generator._repair_exact_indirect_calls(
            "00400000", function, body, register_only=True,
            register_machine_fallback=True,
        )
        rewritten = generator._repair_exact_indirect_calls(
            "00400000", function, body
        )
        self.assertIn("return owner->vfunc_8(7);", rewritten)
        header = generator.type_emitter.emit()
        self.assertIn("undefined4 vfunc_8(undefined4 arg_1);", header)
        self.assertIn(
            "reinterpret_cast<undefined4 (__thiscall *)(Owner *, undefined4)>",
            header,
        )

    def test_statement_only_void_pointer_slot_uses_structural_call_view(self) -> None:
        records = self.records() + [
            primitive("/void", "void", 1),
            pointer("/void *", "/void"),
        ]
        table = next(item for item in records if item["path"] == "/OwnerVTable")
        table["detail"]["components"][0]["type"] = "/void *"
        table["detail"]["components"][0]["field_name"] = "slot_00"
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("."), Path("receipt.json")
        )
        generator.type_emitter = TypeEmitter(records, generator.issues)
        generator.machine_callsite_slots["00400000"] = {"00400010": 0}
        function = {
            "address": "00400000",
            "parameters": [{"name": "owner", "type": "Owner *"}],
            "comments": [],
        }
        body = (
            "void f(Owner *owner) {\n"
            "  /* ST_CALLSITE[00400010]: CALL dword ptr [EAX] */\n"
            "  (*owner->vtable->slot_00)();\n}"
        )
        rewritten = generator._repair_exact_indirect_calls(
            "00400000", function, body
        )
        self.assertIn(
            "STStructuralVirtualCall<void>(owner, 0x0);", rewritten
        )

    def test_exact_machine_word_member_call_transports_pointer_argument(self) -> None:
        records = self.records() + [{
            "path": "/undefined4",
            "name": "undefined4",
            "class": "Undefined4DataType",
            "length": 4,
            "detail": {},
        }]
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("."), Path("receipt.json")
        )
        generator.type_emitter = TypeEmitter(records, generator.issues)
        function = {
            "address": "00400000",
            "parameters": [
                {"name": "owner", "type": "Owner *"},
                {"name": "child", "type": "Child *"},
            ],
            "comments": [
                "00400010 [eol] [STIndirectCallsiteApplier] exact slot 0x8; "
                "mode=machine-word; signature=__thiscall;/undefined4;"
                "pointer:/Owner;/undefined4"
            ],
        }
        body = (
            "undefined4 f(Owner *owner, Child *child) {\n"
            "  /* ST_CALLSITE[00400010]: CALL dword ptr [EAX + 8] */\n"
            "  return owner->slot_08(child);\n}"
        )
        rewritten = generator._repair_exact_indirect_calls(
            "00400000", function, body
        )
        self.assertIn(
            "owner->vfunc_8("
            "st::machine_word_boundary_cast<undefined4>(child))",
            rewritten,
        )
        self.assertEqual(
            generator.stats["exact_indirect_argument_boundaries"], 1
        )
        self.assertTrue(any(
            issue.kind == "exact_indirect_argument_boundary"
            for issue in generator.issues
        ))

    def test_machine_callsite_reuses_stronger_physical_member_wrapper(self) -> None:
        records = self.records()
        vtable = next(item for item in records if item["path"] == "/OwnerVTable")
        vtable["detail"]["components"][0]["field_name"] = "vfunc_0"
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("."), Path("receipt.json")
        )
        generator.type_emitter = TypeEmitter(records, generator.issues)
        generator.machine_callsite_slots["00400000"] = {"00400010": 0}
        function = {
            "address": "00400000",
            "parameters": [{"name": "owner", "type": "Owner *"}],
            "comments": [],
        }
        body = (
            "int f(Owner *owner) {\n"
            "  /* ST_CALLSITE[00400010]: CALL dword ptr [EAX] */\n"
            "  return (*owner->vtable->vfunc_0)(owner, 7);\n}"
        )
        rewritten = generator._repair_exact_indirect_calls(
            "00400000", function, body
        )
        self.assertIn("return owner->vfunc_0(7);", rewritten)
        self.assertNotIn("(*owner->vtable", rewritten)
        header = generator.type_emitter.emit()
        self.assertIn("int vfunc_0(int value);", header)
        self.assertNotIn("undefined4 vfunc_0", header)

    def test_receiver_exact_non_virtual_member_wrapper(self) -> None:
        emitter = TypeEmitter(self.records(), [])
        method_pointer = emitter.type_name("/Owner_method *")
        self.assertEqual(emitter.display_type_expression(method_pointer), method_pointer)
        self.assertEqual(
            emitter.display_function_parameters(method_pointer),
            ("Owner *", "int"),
        )
        header = emitter.emit()
        self.assertIn("int method(int value);", header)
        self.assertIn("inline int Owner::method(int value)", header)
        self.assertIn("return (vtable->method)(this, value);", header)
        self.assertNotIn("virtual int method", header)

    def test_proven_thiscall_owner_receives_source_member_declaration(self) -> None:
        issues = []
        emitter = TypeEmitter(self.records(), issues)
        emitter.prepare_source_member_wrappers([{
            "address": "00102030",
            "name": "Update",
            "qualified_name": "Owner::Update",
            "namespace": "Owner",
            "signature": "int __thiscall Update(Owner * this, int value)",
            "calling_convention": "__thiscall",
            "external": False,
            "thunk": False,
            "tags": [],
            "parameters": [
                {"name": "this", "type": "Owner *"},
                {"name": "value", "type": "int"},
            ],
        }])
        header = emitter.emit()
        self.assertIn("int Update(int value);", header)
        wrappers = emitter.source_member_wrappers_by_record_path["/Owner"]
        self.assertEqual(len(wrappers), 1)
        self.assertEqual(wrappers[0].address, "00102030")
        self.assertFalse(issues)

    def test_exact_call_result_marker_recovers_source_view(self) -> None:
        records = self.records() + [
            {
                "path": "/ExactView",
                "name": "ExactView",
                "class": "StructureDB",
                "length": 4,
                "detail": {"components": []},
            },
            pointer("/ExactView *", "/ExactView"),
        ]
        generator = SourceTreeGenerator.__new__(SourceTreeGenerator)
        generator.type_emitter = TypeEmitter(records, [])
        body = (
            "/* ST_CALLSITE[00102010]: CALL 0x00103000; "
            "direct=00103000 Producer; [STCallResultViewApplier] "
            "presentation_only; exact direct-call result=pointer:/ExactView; "
            "source view only */\n"
            "value = st::fn_00103000(arg);"
        )
        start = body.index("st::fn_")
        end = body.index(";", start)
        self.assertEqual(
            generator._exact_call_result_view(body, start, end),
            "ExactView *",
        )

    def test_exact_generic_call_result_keeps_established_storage_cast(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        generator.function_by_address = {
            "00103000": {
                "address": "00103000",
                "signature": "void * __stdcall Producer(uint size)",
                "calling_convention": "__stdcall",
                "parameters": [{"name": "size", "type": "uint"}],
                "varargs": False,
            }
        }
        function = {"address": "00102030", "parameters": []}
        body = (
            "void fn() {\n"
            "  undefined4 *local;\n"
            "  /* ST_CALLSITE[00102038]: CALL 0x00103000; "
            "direct=00103000 Producer; [STCallResultViewApplier] "
            "presentation_only; exact direct-call result=pointer:/undefined4; "
            "source view only */\n"
            "  local = st::fn_00103000(8);\n"
            "}\n"
        )
        actual = generator._repair_exact_pointer_boundaries(
            "00102030", function, body
        )
        self.assertIn("local = (undefined4 *)st::fn_00103000(8);", actual)
        self.assertNotIn("static_cast<undefined4 *>", actual)

    def test_exact_void_call_result_uses_instruction_local_callee_view(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        records = self.records() + [primitive("/uint", "uint", 4)]
        generator.type_emitter = TypeEmitter(records, generator.issues)
        generator.function_by_address = {
            "00103000": {
                "address": "00103000",
                "name": "Producer",
                "signature": "void __stdcall Producer(uint size)",
                "parameters": [{"name": "size", "type": "uint"}],
                "body_exported": True,
            }
        }
        generator.body_declarations = {
            "00103000": "void __stdcall fn_00103000(uint size)"
        }
        function = {"address": "00102030", "parameters": []}
        body = (
            "void fn() {\n"
            "  Owner *value;\n"
            "  /* ST_CALLSITE[00102038]: CALL 0x00103000; "
            "direct=00103000 Producer; [STCallResultViewApplier] "
            "readability_validated; exact direct-call result=pointer:/Owner; "
            "signature=__stdcall;pointer:/Owner;/uint */\n"
            "  value = st::fn_00103000(8);\n"
            "}\n"
        )
        actual = generator._repair_exact_pointer_boundaries(
            "00102030", function, body
        )
        self.assertIn(
            "value = st::exact_call_result_callee<"
            "Owner * (__stdcall *)(uint)>(&st::fn_00103000)(8);",
            actual,
        )

    def test_phantom_assignment_from_shared_void_call_is_discarded(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter(self.records(), generator.issues)
        generator.function_by_address = {
            "00103000": {
                "address": "00103000",
                "signature": "void __stdcall Release(int *value)",
                "parameters": [{"name": "value", "type": "int *"}],
                "body_exported": True,
            }
        }
        generator.body_declarations = {
            "00103000": "void __stdcall fn_00103000(int *value)"
        }
        actual = generator._repair_void_call_assignments(
            "00102030", {"parameters": []},
            "void fn(int *slot) {\n"
            "  undefined4 *result = nullptr;\n"
            "  result = (undefined4 *)st::fn_00103000(slot);\n}\n",
        )
        self.assertIn("  st::fn_00103000(slot);", actual)
        self.assertNotIn("result = (undefined4 *)", actual)

    def test_generated_callback_aliases_compare_by_exact_function_abi(self) -> None:
        records = self.records() + [
            pointer("/callback_a *", "/callback_a"),
            pointer("/callback_b *", "/callback_b"),
        ]
        for name in ("callback_a", "callback_b"):
            records.append({
                "path": "/" + name,
                "name": name,
                "class": "FunctionDefinitionDB",
                "length": 1,
                "detail": {
                    "return_type": "/int",
                    "calling_convention": "__cdecl",
                    "varargs": False,
                    "arguments": [{"name": "value", "type": "/int"}],
                },
            })
        emitter = TypeEmitter(records, [])
        self.assertTrue(
            emitter.display_cpp_equivalent("callback_a *", "callback_b *")
        )

    def test_unanimous_callback_uses_type_one_neutral_local_once(self) -> None:
        records = self.records() + [
            pointer("/callback_a *", "/callback_a"),
            pointer("/callback_b *", "/callback_b"),
        ]
        for name in ("callback_a", "callback_b"):
            records.append({
                "path": "/" + name,
                "name": name,
                "class": "FunctionDefinitionDB",
                "length": 1,
                "detail": {
                    "return_type": "/int",
                    "calling_convention": "__cdecl",
                    "varargs": False,
                    "arguments": [{"name": "value", "type": "/int"}],
                },
            })
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter(records, generator.issues)
        generator.function_by_address = {
            "00401000": {
                "address": "00401000",
                "parameters": [{"name": "callback", "type": "callback_a *"}],
                "varargs": False,
            },
            "00402000": {
                "address": "00402000",
                "parameters": [{"name": "callback", "type": "callback_b *"}],
                "varargs": False,
            },
        }
        function = {"address": "00403000", "parameters": []}
        body = (
            "void fn_00403000() {\n"
            "  code *callback;\n"
            "  st::fn_00401000(callback);\n"
            "  st::fn_00402000(callback);\n"
            "}\n"
        )
        actual = generator._materialize_callable_local_families(
            "00403000", function, body
        )
        declaration = re.search(
            r"(?m)^\s*(STFnType_callback_a_[0-9a-f]+ \*)\s*callback;", actual
        )
        self.assertIsNotNone(declaration)
        self.assertNotIn("code *callback;", actual)
        self.assertTrue(generator.type_emitter.display_cpp_equivalent(
            declaration.group(1), "callback_b *"
        ))
        self.assertEqual(
            generator.stats["callable_local_family_materializations"], 1
        )

    def test_machine_proven_neutral_callable_role_rewrites_only_parameter(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        function = {
            "address": "00102030",
            "parameters": [
                {"name": "this", "type": "Owner *"},
                {"name": "callback", "type": "undefined *"},
                {"name": "payload", "type": "undefined *"},
            ],
            "varargs": False,
        }
        generator.neutral_callable_parameters["00102030"].add(1)
        body = (
            "void __thiscall Owner::run(Owner *this, undefined *callback, "
            "undefined *payload) {\n"
            "  (*(code *)callback)(payload);\n}\n"
        )
        actual = generator._rewrite_neutral_callable_parameter_declarations(
            "00102030", function, body
        )
        self.assertIn("code *callback", actual)
        self.assertIn("undefined *payload", actual)
        self.assertEqual(
            generator._function_parameter_spec(function),
            (("Owner *", "code *", "undefined *"), False),
        )

    def test_transparent_thunk_uses_target_metadata_not_body_presentation(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        thunk = {
            "address": "00102030", "thunk": True,
            "thunk_target": "00102040 Owner::run",
            "signature": "undefined4 thunk_run(StaleReceiver * this)",
            "parameters": [{"name": "this", "type": "StaleReceiver *"}],
            "varargs": False,
        }
        target = {
            "address": "00102040", "thunk": False,
            "signature": "Owner * __thiscall run(Owner * this, int value)",
            "parameters": [
                {"name": "this", "type": "Owner *"},
                {"name": "value", "type": "int"},
            ],
            "varargs": False,
        }
        generator.function_by_address = {
            "00102030": thunk, "00102040": target,
        }
        generator.body_declarations["00102040"] = (
            "DifferentView * fn_00102040(DifferentView * st_this)"
        )
        self.assertEqual(
            generator._function_parameter_spec(thunk),
            (("Owner *", "int"), False),
        )
        self.assertEqual(generator._function_result_type(thunk), "Owner *")

    def test_stale_hidden_receiver_type_path_migrates_by_exact_address(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        records = [{
            "path": "/Recovered/HiddenThis/RecoveredReceiver_0064A970",
            "name": "RecoveredReceiver_0064A970",
            "display_name": "RecoveredReceiver_0064A970",
            "class": "StructureDB",
            "length": 8,
            "detail": {"components": []},
        }]
        generator.type_emitter = TypeEmitter(records, generator.issues)
        self.assertEqual(
            generator._serialized_type_expression(
                "pointer:/Recovered/HiddenThis/AnonReceiver_0064A970"
            ),
            "RecoveredReceiver_0064A970 *",
        )

    def test_pointer_float_storage_view_does_not_split_member_call(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter(self.records(), generator.issues)
        body = (
            "float fn(Owner *owner) {\n"
            "  return (float)owner->method(7);\n"
            "}\n"
        )
        actual = generator._repair_pointer_float_storage_views(
            "00102030",
            {"parameters": [{"name": "owner", "type": "Owner *"}]},
            body,
        )
        self.assertEqual(actual, body)

    def test_unresolved_global_callback_uses_exact_word_view(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        generator.global_display_types["DAT_00103040"] = "undefined4"
        actual = generator._repair_raw_global_pointer_uses(
            "00102030", {}, "void fn() { (*DAT_00103040)(7); }\n"
        )
        self.assertIn(
            "(*st::storage_bit_cast<code *>(DAT_00103040))(7)", actual
        )

    def test_stale_address_member_call_restores_explicit_this_argument(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter(self.records(), [])
        generator.function_by_address = {
            "00102030": {
                "address": "00102030",
                "calling_convention": "__thiscall",
                "parameters": [
                    {"name": "this", "type": "Owner *"},
                    {"name": "value", "type": "int"},
                ],
                "varargs": False,
            }
        }
        actual = generator._repair_stale_address_member_calls(
            "00400000",
            {"parameters": [{"name": "owner", "type": "Owner *"}]},
            "result = owner->st::fn_00102030(value);",
        )
        self.assertEqual(actual, "result = st::fn_00102030(owner,value);")
        self.assertEqual(generator.stats["stale_address_member_call_repairs"], 1)

    def test_exact_thiscall_receiver_transport_does_not_assert_inheritance(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter(self.records(), [])
        actual = generator._exact_receiver_transport_replacement(
            "Owner *", BoundaryValue("Child *", "concrete_pointer"), "child"
        )
        self.assertEqual(
            actual,
            (
                "st::pointer_boundary_cast<Owner *>(child)",
                "exact direct __thiscall ECX transport Child * -> Owner *",
            ),
        )

    def test_semantically_named_narrow_parameter_gets_machine_word_slot(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        function = {
            "parameters": [{
                "name": "objectId", "type": "char", "length": 1,
                "storage": "Stack[0x4]:1",
            }],
        }
        actual = generator._materialize_promoted_parameter_slots(
            "00102030", function,
            "int fn(char objectId) { return _objectId; }\n",
        )
        self.assertIn(
            "int _objectId = static_cast<int>(objectId);", actual
        )

    def test_callable_value_uses_unique_address_stable_thunk(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        generator.function_by_address = {
            "00102030": {"thunk": True, "thunk_target": "00102040 target"},
            "00102040": {"thunk": False, "thunk_target": ""},
        }
        generator.callable_addresses_by_spelling["Callback"].update(
            {"00102030", "00102040"}
        )
        actual = generator._repair_callable_symbol_values(
            "00102010", "void fn() { handler = Callback; }"
        )
        self.assertIn("handler = st::fn_00102030;", actual)

    def test_unique_ordinary_call_is_not_rewritten_without_call_relation(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        generator.function_by_address = {"00102030": {}}
        generator.callable_addresses_by_spelling["NamedCall"].add("00102030")
        body = "void fn() { NamedCall(value); }"
        self.assertEqual(
            body, generator._repair_callable_symbol_values("00102010", body)
        )

    def test_sanitized_callable_call_uses_address_stable_symbol(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        generator.function_by_address = {"00102030": {}}
        generator.callable_addresses_by_spelling["FID_conflict__remove"].add(
            "00102030"
        )
        generator.sanitized_callable_spellings.add("FID_conflict__remove")
        actual = generator._repair_callable_symbol_values(
            "00102010", "void fn() { FID_conflict__remove(value); }"
        )
        self.assertIn("st::fn_00102030(value)", actual)

    def test_overload_is_resolved_only_by_unique_exported_arity(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        generator.function_by_address = {
            "00102030": {"parameters": [{}, {}]},
            "00102040": {"parameters": [{}, {}, {}, {}, {}]},
        }
        body = "PushTV(player, 0); PushTV(player, 0, 0, player, value);"
        actual, count, unresolved = generator._rewrite_ambiguous_calls(
            body, {"PushTV": {"00102030", "00102040"}}
        )
        self.assertEqual(count, 2)
        self.assertFalse(unresolved)
        self.assertEqual(
            actual,
            "st::fn_00102030(player, 0); "
            "st::fn_00102040(player, 0, 0, player, value);",
        )

    def test_equal_arity_overload_is_resolved_by_exact_direct_callsite(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        generator.function_by_address = {
            "00102030": {"parameters": [{}, {}]},
            "00102040": {"parameters": [{}, {}]},
        }
        generator.relations_by_caller["00102020"] = [{
            "call_site": "00102024",
            "direct": "00102040 Owner::PushTV",
        }]
        body = (
            "/* ST_CALLSITE[00102024]: CALL 00102040; direct=00102040 Owner::PushTV */\n"
            "Owner::PushTV(player, value);"
        )
        actual, count, unresolved = generator._rewrite_ambiguous_calls(
            body,
            {"Owner::PushTV": {"00102030", "00102040"}},
            address="00102020",
        )
        self.assertEqual(count, 1)
        self.assertFalse(unresolved)
        self.assertIn("st::fn_00102040(player, value)", actual)

    def test_call_arity_ignores_nested_and_template_commas(self) -> None:
        masked = "call(STPiece<3, 1>(value), nested(a, b), last)"
        open_paren = masked.index("(")
        self.assertEqual(call_argument_count(masked, open_paren), (3, len(masked) - 1))
