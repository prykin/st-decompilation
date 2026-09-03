#!/usr/bin/env python3
"""Focused regression tests for deterministic source-tree assembly views."""

from __future__ import annotations

import re
import unittest
from pathlib import Path
from st_source_test_fixtures import primitive, pointer, component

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


class SourceTreeCallParsingTests(unittest.TestCase):
    def test_malformed_referenced_string_name_uses_exact_address_literal(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.string_by_address = {
            "007ABA78": {"value": '"STBoatC::ReleaseLoad data.lload<=0"'}
        }
        body = "check(s_STBoatC__ReleaseLoad_data_lload<_007aba78);"
        actual = generator._rewrite_referenced_string_literals(
            {"referenced_strings": ["007ABA78 broken = literal"]}, body
        )
        self.assertEqual(
            actual, 'check("STBoatC::ReleaseLoad data.lload<=0");'
        )

    def test_invalid_referenced_global_name_uses_exact_address_alias(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        record = {
            "address": "007C94CC", "name": "CHAR_>_007c94cc", "type": "char"
        }
        generator.global_by_address = {"007C94CC": record}
        actual = generator._rewrite_referenced_invalid_globals(
            {"referenced_globals": ["007C94CC CHAR_>_007c94cc = '>'"]},
            "char *value = &CHAR_>_007c94cc;",
        )
        self.assertEqual(actual, "char *value = &st_global_007C94CC;")
        self.assertIs(generator.global_alias_records["st_global_007C94CC"], record)

    def test_only_image_range_opaque_tokens_are_candidates(self) -> None:
        self.assertEqual(
            OPAQUE_IMAGE_TOKEN_RE.search("uRam00807440").group("address"),
            "00807440",
        )
        self.assertEqual(
            OPAQUE_IMAGE_TOKEN_RE.search("uRam00000004").group("address"),
            "00000004",
        )

    def test_address_coded_callee_accepts_linebreak_before_scope_operator(self) -> None:
        match = ADDRESS_CODED_FUNCTION_RE.search(
            "Owner::Nested\n    ::sub_00402020(receiver)"
        )
        self.assertIsNotNone(match)
        self.assertEqual(
            re.sub(r"\s+", "", match.group(0)),
            "Owner::Nested::sub_00402020",
        )

    def test_address_coded_member_wrapper_is_not_a_direct_call(self) -> None:
        self.assertIsNone(
            ADDRESS_CODED_FUNCTION_RE.search(
                "receiver->sub_00402020(argument)"
            )
        )

    def test_unique_exref_uses_exact_referenced_pointer_global(self) -> None:
        replacements = exact_exref_global_rewrites([
            "0085C118 PTR_sizeHelp_0085c118 = 0045d28c",
            "00858DF8 g_currentExceptionFrame = 00000000",
        ])
        self.assertEqual(
            replacements,
            {"sizeHelp_exref": "PTR_sizeHelp_0085c118"},
        )
        rewritten, count = rewrite_exact_identifiers(
            "if (*(int *)sizeHelp_exref != 0) return sizeHelp_exref;",
            replacements,
        )
        self.assertEqual(count, 2)
        self.assertNotIn("sizeHelp_exref", rewritten)
        self.assertIn("PTR_sizeHelp_0085c118", rewritten)

    def test_ambiguous_exref_is_not_rewritten(self) -> None:
        replacements = exact_exref_global_rewrites([
            "0085C118 PTR_sizeHelp_0085c118 = 0045d28c",
            "0085C120 PTR_sizeHelp_0085c120 = 0045d290",
        ])
        self.assertNotIn("sizeHelp_exref", replacements)

    def test_argument_spans_preserve_nested_expressions(self) -> None:
        text = "fn(one, nested(two, three), value[index + 1])"
        parsed = call_argument_spans(text, text.index("("))
        self.assertIsNotNone(parsed)
        spans, close = parsed
        self.assertEqual([text[start:end] for start, end in spans], [
            "one", "nested(two, three)", "value[index + 1]",
        ])
        self.assertEqual(close, len(text) - 1)
        self.assertEqual(call_argument_count(text, text.index("(")), (3, close))

    def test_argument_spans_use_unmasked_literals_for_geometry(self) -> None:
        source = "fn(first, '-', \"text\", last)"
        masked = code_mask(source)
        parsed = call_argument_spans(masked, masked.index("("), source)
        self.assertIsNotNone(parsed)
        spans, _ = parsed
        self.assertEqual([source[start:end] for start, end in spans], [
            "first", "'-'", '"text"', "last",
        ])

    def test_return_statement_does_not_overwrite_local_pointer_type(self) -> None:
        body = (
            "void f() {\n  byte *payload;\n  short *words;\n"
            "  payload = allocate();\n  return payload;\n}\n"
        )
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        declared = generator._declared_types({"parameters": []}, body)
        self.assertEqual(declared["payload"], "byte *")
        self.assertEqual(declared["words"], "short *")

    def test_line_wrapped_multiplication_is_not_a_declaration(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        declared = generator._declared_types(
            {"parameters": []},
            "void f() {\n  uint local_34;\n  value = left +\n"
            "          local_34 * local_34;\n}\n",
        )
        self.assertEqual(declared["local_34"], "uint")

    def test_cpp_cast_auto_pointer_is_available_to_field_walker(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        records = [{
            "path": "/Owner", "name": "Owner", "display_name": "Owner",
            "class": "StructureDB", "length": 4,
            "detail": {"components": []},
        }, pointer("/Owner *", "/Owner")]
        generator.type_emitter = TypeEmitter(records, generator.issues)
        declared = generator._declared_types(
            {"parameters": []},
            "void f(int *storage) {\n"
            "  auto cursor = reinterpret_cast<Owner *>(storage);\n"
            "  use(cursor->value);\n}\n",
        )
        self.assertEqual(declared["cursor"], "Owner *")

    def test_external_signature_parameter_types_are_exact(self) -> None:
        self.assertEqual(
            SourceTreeGenerator._signature_parameter_types(
                "void __thiscall ~Owner(Owner * this, char * text)"
            ),
            ("Owner *", "char *"),
        )

    def test_variadic_signature_keeps_fixed_parameter_boundary(self) -> None:
        self.assertEqual(
            SourceTreeGenerator._signature_parameter_spec(
                "int __cdecl format(char * buffer, char * text, ...)"
            ),
            (("char *", "char *"), True),
        )

    def test_inline_assignment_expression_stops_at_comma(self) -> None:
        text = "if ((value = nested(one, two), value != nullptr)) {"
        start = text.index("=", text.index("value")) + 1
        end = statement_expression_end(text, start)
        self.assertEqual(text[start:end].strip(), "nested(one, two)")

    def test_inline_assignment_pattern_rejects_casted_dereference(self) -> None:
        pattern = re.compile(
            r"(?<![A-Za-z0-9_*&.>\])])(?P<lhs>[A-Za-z_][A-Za-z0-9_]*)"
            r"[ \t]*=[ \t]*(?!=)"
        )
        self.assertIsNone(pattern.search("*(undefined4 *)destination = source;"))
        self.assertEqual(
            pattern.search("if ((destination = source) != 0)").group("lhs"),
            "destination",
        )

    def test_split_qualified_address_prefix_keeps_callsite_comment(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("out"), Path("receipt")
        )
        body = (
            "Owner::Nested::\n"
            "/* ST_CALLSITE[00401010]: exact direct call */\n"
            "st::fn_00402020(receiver);"
        )
        self.assertEqual(
            generator._readability_metrics(body).get(
                "dangling_qualified_address_prefix"
            ),
            1,
        )
        actual = generator._repair_split_qualified_address_symbols(
            "00403030", body
        )
        self.assertNotIn("Owner", actual)
        self.assertNotIn("Nested", actual)
        self.assertIn("ST_CALLSITE[00401010]", actual)
        self.assertIn("st::fn_00402020(receiver)", actual)
        self.assertNotIn(
            "dangling_qualified_address_prefix",
            generator._readability_metrics(actual),
        )

    def test_library_declaration_marks_excluded_implementation(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("."), Path("receipt.json")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        generator.functions = [{
            "address": "0075FEE0",
            "name": "FUN_0075fee0",
            "qualified_name": "Library::DKW::JPG::FUN_0075fee0",
            "signature": (
                "void __stdcall FUN_0075fee0(int param_1, int param_2)"
            ),
            "parameters": [],
            "library": True,
            "body_exported": False,
        }]
        header = generator._emit_function_declarations()
        self.assertIn(
            "// 0075FEE0 Library::DKW::JPG::FUN_0075fee0 "
            "[statically linked library; implementation excluded]",
            header,
        )
        self.assertIn(
            "void __stdcall fn_0075FEE0(int param_1, int param_2);",
            header,
        )

    def test_thunk_declaration_uses_exact_target_abi_and_weak_external_fallback(self) -> None:
        generator = SourceTreeGenerator(
            Path("."), Path("."), Path("."), Path("receipt.json")
        )
        generator.type_emitter = TypeEmitter([], generator.issues)
        target = {
            "address": "00102040", "name": "target",
            "qualified_name": "target",
            "signature": "int __stdcall target(int value)",
            "parameters": [{"name": "value", "type": "int"}],
            "parameter_count": 1, "library": False,
            "body_exported": True, "thunk": False,
        }
        thunk = {
            "address": "00102030", "name": "thunk_target",
            "qualified_name": "thunk_target",
            "signature": "undefined thunk_target(void)",
            "parameters": [], "parameter_count": 0, "library": False,
            "body_exported": False, "thunk": True,
            "thunk_target": "00102040 target",
        }
        imported = {
            "address": "00102050", "name": "Imported",
            "qualified_name": "DLL::Imported",
            "signature": "undefined Imported(void)",
            "parameters": [], "parameter_count": 0, "library": False,
            "body_exported": False, "thunk": True,
            "thunk_target": "EXTERNAL:00000010 Imported",
        }
        generator.functions = [thunk, target, imported]
        generator.function_by_address = {
            item["address"]: item for item in generator.functions
        }
        header = generator._emit_function_declarations()
        self.assertIn("int __stdcall fn_00102030(int value);", header)
        self.assertIn("undefined4 fn_00102050(...);", header)
