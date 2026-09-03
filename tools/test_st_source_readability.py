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

class SourceReadabilityTests(SourceTypeFixtures, unittest.TestCase):
    def test_duplicated_receiver_exact_cast_is_a_hard_regression(self) -> None:
        degraded = (
            "int f(STGameObjC *object) { return "
            "(*st::exact_indirect_callee<undefined4 (__thiscall *)"
            "(STGameObjC *)>(object->vtable[1].vfunc_24))(object); }"
        )
        with self.assertRaises(GenerationError):
            SourceTreeGenerator._reject_degraded_duplicated_receiver_calls(
                "0065DA50", degraded
            )

        adjusted = degraded.replace(")(object);", ")(object + 1);")
        SourceTreeGenerator._reject_degraded_duplicated_receiver_calls(
            "0065DA50", adjusted
        )

    def test_readability_regression_is_address_exact_and_blocking(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.previous_readability_by_address = {
            "00102030": {"generic_undefined_declaration": 1},
            "00102040": {"generic_undefined_declaration": 4},
        }
        generator.readability_by_address = {
            "00102030": {"generic_undefined_declaration": 2},
            "00102040": {"generic_undefined_declaration": 0},
        }
        with self.assertRaisesRegex(
            GenerationError,
            r"00102030:generic_undefined_declaration 1->2",
        ):
            generator._require_nonincreasing_source_readability()

    def test_readability_allows_one_receiver_cast_per_removed_stale_call(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.previous_readability_by_address = {
            "00102030": {"stale_address_member_call": 1}
        }
        generator.readability_by_address = {
            "00102030": {"pointer_boundary_cast": 1}
        }
        generator._require_nonincreasing_source_readability()
        generator.readability_by_address["00102030"]["pointer_boundary_cast"] = 2
        with self.assertRaises(GenerationError):
            generator._require_nonincreasing_source_readability()

    def test_readability_allows_receiver_cast_for_removed_raw_vtable_call(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.previous_readability_by_address = {
            "00102030": {"raw_duplicated_vtable_call": 1}
        }
        generator.readability_by_address = {
            "00102030": {"pointer_boundary_cast": 1}
        }
        generator._require_nonincreasing_source_readability()
        generator.readability_by_address["00102030"]["pointer_boundary_cast"] = 2
        with self.assertRaises(GenerationError):
            generator._require_nonincreasing_source_readability()

    def test_readability_allows_exact_callable_boundary_exchange(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.previous_readability_by_address = {
            "00102030": {"generic_undefined_declaration": 1},
            "00102040": {"pointer_boundary_cast": 2},
        }
        generator.readability_by_address = {
            "00102030": {},
            "00102040": {"pointer_boundary_cast": 3},
        }
        generator.neutral_callable_boundary_casts["00102040"] = 1
        generator._require_nonincreasing_source_readability()

        # An exact callable boundary cannot subsidize an unrelated second cast.
        generator.readability_by_address["00102040"]["pointer_boundary_cast"] = 4
        with self.assertRaises(GenerationError):
            generator._require_nonincreasing_source_readability()

        # Nor may the boundary move without a corresponding declaration gain.
        generator.readability_by_address["00102030"] = {
            "generic_undefined_declaration": 1
        }
        generator.readability_by_address["00102040"] = {
            "pointer_boundary_cast": 3
        }
        with self.assertRaises(GenerationError):
            generator._require_nonincreasing_source_readability()

    def test_readability_allows_one_exact_call_result_boundary(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.previous_readability_by_address = {
            "00102040": {"pointer_boundary_cast": 2},
        }
        generator.readability_by_address = {
            "00102040": {"pointer_boundary_cast": 3},
        }
        generator.exact_call_result_boundary_casts["00102040"] = 1
        generator._require_nonincreasing_source_readability()

        generator.readability_by_address["00102040"]["pointer_boundary_cast"] = 4
        with self.assertRaises(GenerationError):
            generator._require_nonincreasing_source_readability()

    def test_readability_allows_pointer_cast_for_materialized_narrow_slot(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.previous_readability_by_address = {"00102040": {}}
        generator.readability_by_address = {
            "00102040": {"pointer_boundary_cast": 1},
        }
        generator.promoted_slot_boundary_casts["00102040"] = 1
        generator._require_nonincreasing_source_readability()

        generator.readability_by_address["00102040"]["pointer_boundary_cast"] = 2
        with self.assertRaises(GenerationError):
            generator._require_nonincreasing_source_readability()

    def test_readability_allows_normalizing_existing_pointer_view_cast(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.previous_readability_by_address = {"00102040": {}}
        generator.readability_by_address = {
            "00102040": {"pointer_boundary_cast": 1},
        }
        generator.exact_existing_pointer_view_casts["00102040"] = 1
        generator._require_nonincreasing_source_readability()

        generator.readability_by_address["00102040"]["pointer_boundary_cast"] = 2
        with self.assertRaises(GenerationError):
            generator._require_nonincreasing_source_readability()

    def test_readability_metrics_ignore_comments_but_count_failures(self) -> None:
        metrics = SourceTreeGenerator._readability_metrics(
            "/* undefined4 ******ignored; */\n"
            "undefined4 ******ppppppuVar1;\n"
            "/* ST_PSEUDO[roundtrip_call_presentation_failure]: exact */\n"
        )
        self.assertEqual(metrics["generic_pointer_tower"], 1)
        self.assertEqual(metrics["presentation_failure"], 1)
        self.assertEqual(
            SourceTreeGenerator._readability_metrics(
                "int f(Owner *x) { return (*x->vtable[1].slot)(x); }"
            )["raw_duplicated_vtable_call"],
            1,
        )
        self.assertNotIn(
            "raw_duplicated_vtable_call",
            SourceTreeGenerator._readability_metrics(
                "int f(Base *x) { return (*x->vtable->slot)((Child *)x); }"
            ),
        )

    def test_readability_does_not_join_code_across_callsite_comment(self) -> None:
        body = (
            "int f(Owner *x) {\n"
            "  int value = (*x->vtable->first)(other);\n"
            "  /* ST_CALLSITE[00102030]: CALL dword ptr [EAX + 8] */\n"
            "  return (*x->vtable->second)(x);\n"
            "}\n"
        )
        metrics = SourceTreeGenerator._readability_metrics(body)
        self.assertEqual(metrics["raw_duplicated_vtable_call"], 1)

        false_join = body.replace(
            "return (*x->vtable->second)(x);",
            "return second_value;",
        )
        self.assertNotIn(
            "raw_duplicated_vtable_call",
            SourceTreeGenerator._readability_metrics(false_join),
        )

    def test_four_byte_record_literal_uses_storage_bit_cast(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        records = [{
            "path": "/WordRecord",
            "name": "WordRecord",
            "display_name": "WordRecord",
            "class": "StructureDB",
            "length": 4,
            "detail": {"components": [component(
                0, 0, 4, "word", "/undefined4"
            )]},
        }]
        generator.type_emitter = TypeEmitter(records, generator.issues)
        actual = generator._repair_exact_storage_casts(
            "00102030", {}, "void fn() { auto value = (WordRecord)0x1234; }\n"
        )
        self.assertIn(
            "st::storage_bit_cast<WordRecord>(static_cast<uint32_t>(0x1234))",
            actual,
        )

    def test_masked_string_initializer_retains_literal_boundary(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        function = {
            "address": "00102030",
            "parameters": [
                {"name": "text", "type": "char *"},
                {"name": "index", "type": "uint"},
            ],
        }
        body = (
            "void fn(char *text, uint index) {\n"
            "  text = \"entry\" + index;\n"
            "}\n"
        )
        actual = generator._repair_exact_pointer_boundaries(
            "00102030", function, body
        )
        self.assertIn(
            'text = st::mutable_c_string("entry" + index);', actual
        )

    def test_opaque_high_storage_becomes_explicit_audit_local(self) -> None:
        generator = SourceTreeGenerator(Path("."), Path("."), Path("out"), Path("receipt"))
        generator.type_emitter = TypeEmitter([], [])
        actual = generator._materialize_opaque_decompiler_storage(
            "00102020", {"parameters": []},
            "void fn() { fRam00000021 = 1.0; use(fRam00000021); }",
        )
        self.assertIn("float st_unresolved_fRam00000021{};", actual)
        self.assertNotIn(" use(fRam00000021)", actual)
