"""Exact source boundaries rules, extracted without policy changes."""
from __future__ import annotations
import re
from typing import Any, Mapping

from .common import *

from .types import TypeEmitter

class BoundariesPasses:
    @staticmethod
    def _signature_result_type(function: Mapping[str, Any]) -> str | None:
        signature = re.sub(
            r"\s+", " ", str(function.get("signature") or "")
        ).strip()
        signature = re.sub(r"^noreturn\s+", "", signature)
        match = re.match(
            r"^(?P<result>.+?)\s+(?:__(?:thiscall|stdcall|cdecl|fastcall)\s+)?"
            r"(?:(?:[A-Za-z_][A-Za-z0-9_]*)::)*~?[A-Za-z_][A-Za-z0-9_@]*\s*\(",
            signature,
        )
        return match.group("result").strip() if match else None


    @staticmethod
    def _signature_parameter_types(signature: str) -> tuple[str, ...] | None:
        """Extract display types from one unambiguous exported signature."""
        parsed = BoundariesPasses._signature_parameter_spec(signature)
        return None if parsed is None else parsed[0]


    @staticmethod
    def _signature_parameter_spec(
        signature: str,
    ) -> tuple[tuple[str, ...], bool] | None:
        """Extract fixed parameter types and the variadic bit from a signature."""
        compact = re.sub(r"\s+", " ", signature).strip()
        name = re.search(r"~?[A-Za-z_][A-Za-z0-9_@]*\s*(?=\()", compact)
        if name is None:
            return None
        marker = "fn_00000000"
        rewritten = compact[:name.start()] + marker + compact[name.end():]
        declarations = TypeEmitter._body_parameters(rewritten, "00000000")
        if declarations is None:
            return None
        variadic = bool(declarations and declarations[-1].strip() == "...")
        if any(item.strip() == "..." for item in declarations[:-1]):
            return None
        result: list[str] = []
        for declaration in declarations[:-1] if variadic else declarations:
            named = TypeEmitter._declaration_name(declaration)
            if named is None:
                return None
            _, span = named
            type_text = (declaration[:span[0]] + declaration[span[1]:]).strip()
            if not type_text:
                return None
            result.append(re.sub(r"\s+", " ", type_text))
        return tuple(result), variadic


    def _function_parameter_spec(
        self, function: Mapping[str, Any]
    ) -> tuple[tuple[str, ...], bool]:
        address = str(function["address"]).upper()
        declaration = self.body_declarations.get(address)
        if declaration:
            parsed = self._signature_parameter_spec(declaration)
            if parsed is not None:
                parameters, variadic = parsed
                roles = self.neutral_callable_parameters.get(address, set())
                if roles:
                    parameters = tuple(
                        "code *" if index in roles else display
                        for index, display in enumerate(parameters)
                    )
                return parameters, variadic
        function = self._thunk_signature_owner(function)
        parameters, variadic = (
            tuple(str(item.get("type") or "") for item in function.get("parameters", ())),
            bool(function.get("varargs")),
        )
        roles = self.neutral_callable_parameters.get(address, set())
        if roles:
            parameters = tuple(
                "code *" if index in roles else display
                for index, display in enumerate(parameters)
            )
        return parameters, variadic


    def _thunk_signature_owner(
        self, function: Mapping[str, Any]
    ) -> Mapping[str, Any]:
        """Return the final metadata ABI owner of a transparent thunk.

        This intentionally does not consult the target's rendered body
        declaration: that declaration may contain address-local presentation
        types which are stronger than the physical thunk ABI.  The exported
        target metadata is the same layer used for the thunk declaration.
        """
        current = function
        seen: set[str] = set()
        while current.get("thunk"):
            address = str(current.get("address") or "").upper()
            if not address or address in seen:
                break
            seen.add(address)
            target_match = re.match(
                r"([0-9A-Fa-f]{8})\b",
                str(current.get("thunk_target") or ""),
            )
            if target_match is None:
                break
            target = self.function_by_address.get(target_match.group(1).upper())
            if target is None:
                break
            current = target
        return current


    def _declared_types(
        self, function: Mapping[str, Any], body: str
    ) -> dict[str, str]:
        result: dict[str, str] = {}
        for parameter in function.get("parameters", ()):
            name = str(parameter.get("name") or "")
            display = str(parameter.get("type") or "")
            if name and display:
                result[name] = display
        # Export presentation can refine a generic Listing word to an exact
        # pointer without mutating the Program ABI (for example a proven local
        # receiver boundary).  Use that body declaration only to type the same
        # named parameter while assembling C++; never replace a concrete scalar,
        # pointer, imported declaration, or parameter name from metadata.
        address = str(function.get("address") or "").upper()
        brace = body.find("{")
        body_parameters = None if not address or brace < 0 else \
            TypeEmitter._body_parameters(body[:brace], address)
        if body_parameters is not None:
            for item in body_parameters:
                named = TypeEmitter._declaration_name(item)
                if named is None:
                    continue
                name, span = named
                display = re.sub(
                    r"\s+", " ", (item[:span[0]] + item[span[1]:]).strip()
                )
                if (result.get(name) in {"undefined4", "undefined"} and
                        "*" in display):
                    result[name] = display
        masked = code_mask(body)
        declaration = re.compile(
            r"(?m)^[ \t]*(?:alignas\s*\([^\n)]*\)\s*)?"
            r"(?P<base>(?:const\s+)?[A-Za-z_][A-Za-z0-9_:]*)"
            r"[ \t]+(?P<stars>\*+)?[ \t]*(?P<name>[A-Za-z_][A-Za-z0-9_]*)"
            r"(?P<array>[ \t]*\[[^\]\n]+\])?[ \t]*(?:;|=)"
        )
        for match in declaration.finditer(masked):
            base = match.group("base")
            name = match.group("name")
            if base in DECLARATION_NON_TYPES or base == name:
                continue
            stars = match.group("stars") or ""
            candidate = base + (" " + stars if stars else "")
            # Line-wrapped arithmetic such as ``local_34 * local_34;``
            # is lexically indistinguishable from a declaration unless the
            # leading token is validated against the exported type graph.
            # Accept only actual source types; otherwise a scalar expression
            # can poison every later boundary decision in the function.
            if self.type_emitter is not None and \
                    self.type_emitter.display_type_expression(candidate) is None:
                continue
            # An array identifier decays to its element pointer at a call or
            # assignment boundary.  Pointer-to-array cases retain an explicit
            # '&' and are handled as address-storage evidence below.
            if match.group("array"):
                stars += "*"
            result[name] = base + (" " + stars if stars else "")
        # Exporter-owned lifetime splits deliberately use ``auto`` so they do
        # not restate an ABI parameter type.  When the initializer starts with
        # one exact ordinary pointer cast, C++ itself fixes that local's type;
        # retain the same fact for the datatype-graph walker.  Expressions,
        # arithmetic and non-pointer casts remain outside this small parser.
        auto_pointer = re.compile(
            r"(?m)^[ \t]*auto[ \t]+(?P<name>[A-Za-z_][A-Za-z0-9_]*)"
            r"[ \t]*=[ \t]*\([ \t]*"
            r"(?P<base>(?:const\s+)?[A-Za-z_][A-Za-z0-9_:]*)"
            r"[ \t]*(?P<stars>\*+)[ \t]*\)"
        )
        for match in auto_pointer.finditer(masked):
            result[match.group("name")] = (
                match.group("base") + " " + match.group("stars")
            )
        auto_cpp_pointer = re.compile(
            r"(?m)^[ \t]*auto[ \t]+(?P<name>[A-Za-z_][A-Za-z0-9_]*)"
            r"[ \t]*=[ \t]*(?:reinterpret|static)_cast[ \t]*<[ \t]*"
            r"(?P<base>(?:const\s+)?[A-Za-z_][A-Za-z0-9_:]*)"
            r"[ \t]*(?P<stars>\*+)[ \t]*>\s*\("
        )
        for match in auto_cpp_pointer.finditer(masked):
            result[match.group("name")] = (
                match.group("base") + " " + match.group("stars")
            )
        return result


    @staticmethod
    def _matching_delimiter(text: str, start: int, opening: str, closing: str) -> int | None:
        if start >= len(text) or text[start] != opening:
            return None
        depth = 0
        for index in range(start, len(text)):
            if text[index] == opening:
                depth += 1
            elif text[index] == closing:
                depth -= 1
                if depth == 0:
                    return index
        return None


    @staticmethod
    def _matching_open_delimiter(
        text: str, end: int, opening: str, closing: str
    ) -> int | None:
        if end < 0 or end >= len(text) or text[end] != closing:
            return None
        depth = 0
        for index in range(end, -1, -1):
            if text[index] == closing:
                depth += 1
            elif text[index] == opening:
                depth -= 1
                if depth == 0:
                    return index
        return None


    def _apply_display_postfix(
        self, display: str, suffix: str, allow_record_name_fallback: bool = False
    ) -> str | None:
        """Apply a simple C postfix chain to an already known display type."""
        assert self.type_emitter is not None
        index = 0
        while index < len(suffix):
            while index < len(suffix) and suffix[index].isspace():
                index += 1
            if index >= len(suffix):
                return display
            pointer_access = False
            if suffix.startswith("->", index):
                pointer_access = True
                index += 2
            elif suffix[index] == ".":
                index += 1
            elif suffix[index] == "[":
                closing = self._matching_delimiter(suffix, index, "[", "]")
                if closing is None:
                    return None
                display = self.type_emitter.display_element_type(display) or ""
                if not display:
                    return None
                index = closing + 1
                continue
            else:
                return None
            while index < len(suffix) and suffix[index].isspace():
                index += 1
            member = re.match(r"[A-Za-z_][A-Za-z0-9_]*", suffix[index:])
            if member is None:
                return None
            display = self.type_emitter.display_member_type(
                display, member.group(0), pointer_access,
                allow_record_name_fallback,
            ) or ""
            if not display:
                return None
            index += member.end()
        return display


    def _simple_expression_display(
        self, expression: str, declared_types: Mapping[str, str],
        allow_record_name_fallback: bool = False,
    ) -> str | None:
        """Type an exact identifier/deref/member/index expression.

        The parser deliberately has no arithmetic, implicit casts, or ownership
        guesses.  It only walks the already exported datatype graph, which makes
        it suitable for C-to-C++ boundary repair but not a substitute for Ghidra
        type recovery.
        """
        assert self.type_emitter is not None
        text = expression.strip()
        if not text:
            return None
        st_field = re.fullmatch(
            r"STField\s*<\s*(?P<type>[^>]+)\s*>\s*\(.+\)",
            text,
            re.DOTALL,
        )
        if st_field is not None:
            # STField is emitted only from an exact width/address projection;
            # its template argument is already the complete C++ lvalue type.
            return re.sub(r"\s+", " ", st_field.group("type")).strip()
        c_cast = re.match(
            r"^\(\s*(?P<type>(?:const\s+)?[A-Za-z_]"
            r"[A-Za-z0-9_:]*(?:\s*\*+)?)\s*\)",
            text,
        )
        if c_cast is not None and text[c_cast.end():].strip():
            # A C cast fixes the type of the complete following unary
            # expression.  We need not infer the operand to walk a surrounding
            # member chain such as ``((in_addr *)&storage)->S_un``; the cast is
            # already an explicit, address-local view emitted by Ghidra.
            operand = text[c_cast.end():].strip()
            simple_unary = re.fullmatch(
                r"[&*]*\s*[A-Za-z_][A-Za-z0-9_]*"
                r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*|"
                r"\[[^\]\r\n]+\])*",
                operand,
            )
            display = re.sub(r"\s+", " ", c_cast.group("type")).strip()
            if (simple_unary is not None and
                    self.type_emitter.display_type_expression(display) is not None):
                return display
        if text.startswith("*"):
            operand = text[1:].strip()
            cast = re.match(
                r"^\(\s*((?:const\s+)?[A-Za-z_][A-Za-z0-9_:]*\s*\*+)\s*\)",
                operand,
            )
            if cast is not None and operand[cast.end():].strip():
                return self.type_emitter.display_pointee_type(
                    re.sub(r"\s+", " ", cast.group(1)).strip()
                )
            display = self._simple_expression_display(
                operand, declared_types, allow_record_name_fallback
            )
            return None if display is None else \
                self.type_emitter.display_pointee_type(display)
        if text.startswith("("):
            closing = self._matching_delimiter(text, 0, "(", ")")
            if closing is None:
                return None
            if closing == len(text) - 1:
                return self._simple_expression_display(
                    text[1:closing], declared_types, allow_record_name_fallback
                )
            suffix = text[closing + 1:]
            if not re.match(r"\s*(?:\.|->|\[)", suffix):
                return None
            display = self._simple_expression_display(
                text[1:closing], declared_types, allow_record_name_fallback
            )
            return None if display is None else \
                self._apply_display_postfix(
                    display, suffix, allow_record_name_fallback
                )
        base = re.match(r"[A-Za-z_][A-Za-z0-9_]*", text)
        if base is None:
            return None
        name = base.group(0)
        display = declared_types.get(name) or getattr(
            self, "global_display_types", {}
        ).get(name)
        if not display and name.startswith("_DAT_"):
            display = getattr(self, "global_display_types", {}).get(name[1:])
        if not display and re.fullmatch(r"_DAT_[0-9A-Fa-f]{8}", name):
            # Overlapping image aliases are declared by the source assembler
            # as one neutral machine word even when they have no standalone
            # globals.jsonl datum.  Retain exactly that emitted declaration at
            # value boundaries; the alias conveys no pointer or record type.
            display = "undefined4"
        if not display:
            return None
        return self._apply_display_postfix(
            display, text[base.end():], allow_record_name_fallback
        )


    def _boundary_value_for_display(self, display: str) -> BoundaryValue:
        assert self.type_emitter is not None
        decayed = self.type_emitter.display_array_decay_type(display)
        if decayed:
            pointer_kind = self.type_emitter.display_pointer_kind(decayed)
            if pointer_kind:
                return BoundaryValue(decayed, pointer_kind + "_pointer")
        pointer_kind = self.type_emitter.display_pointer_kind(display)
        if pointer_kind:
            return BoundaryValue(display, pointer_kind + "_pointer")
        if self.type_emitter.display_machine_word_scalar(display):
            return BoundaryValue(display, "generic_word")
        storage_member = self.type_emitter.display_machine_word_member(display)
        if storage_member:
            return BoundaryValue(
                display, "four_byte_record", storage_member=storage_member
            )
        # A four-byte record can be a complete packed partition (for example
        # byte, byte, short) rather than one named dword member.  It is still
        # one exact x86 storage word at an assignment boundary.  Keep the
        # nominal record type and let the boundary emitter use a bit-preserving
        # copy; selecting one contained field would discard bytes.
        if self.type_emitter.display_record_length(display) == 4:
            return BoundaryValue(display, "four_byte_record")
        return BoundaryValue(display, "scalar")


    def _boundary_expression(
        self, expression: str, declared_types: Mapping[str, str]
    ) -> BoundaryValue | None:
        assert self.type_emitter is not None
        compact = expression.strip()
        # Ghidra frequently wraps address arithmetic in one or more redundant
        # whole-expression parentheses.  They carry no type information, but
        # leaving them in place hides an otherwise exact leading cast from the
        # boundary classifier (for example ``((byte *)offset + delta)``).
        while compact.startswith("("):
            closing = self._matching_delimiter(compact, 0, "(", ")")
            if closing != len(compact) - 1:
                break
            compact = compact[1:closing].strip()
        if compact == "nullptr":
            return BoundaryValue("nullptr", "null_pointer")
        if re.fullmatch(r"-?(?:0x[0-9A-Fa-f]+|[0-9]+)", compact):
            # An unsuffixed x86 integer literal participates in the ordinary
            # promoted machine-word domain.  Recording that here lets the
            # comparison pass expose a pointer/scalar lifetime boundary
            # instead of leaving invalid C++ or inventing a pointer type.
            return BoundaryValue("int", "generic_word")
        if re.fullmatch(r"st::fn_[0-9A-F]{8}", compact):
            return BoundaryValue("function address", "concrete_pointer", True)
        piece = re.fullmatch(
            r"ST(?:Literal)?Piece\s*<\s*\d+\s*,\s*(?P<width>\d+)\s*>"
            r"\s*\(.+\)",
            compact,
            re.DOTALL,
        )
        if piece is not None:
            width = int(piece.group("width"))
            display = {
                1: "undefined1", 2: "undefined2", 4: "undefined4",
                8: "undefined8",
            }.get(width)
            if display is not None:
                return self._boundary_value_for_display(display)
        if re.fullmatch(r'"(?:\\.|[^"\\])*"', compact, re.DOTALL):
            return BoundaryValue("const char *", "const_char_pointer", True)
        if re.fullmatch(
                r'"(?:\\.|[^"\\])*"\s*[+-]\s*.+', compact, re.DOTALL):
            return BoundaryValue("const char *", "const_char_pointer", True)
        helper = re.match(
            r"^(?:st::(?:pointer_boundary_cast|machine_word_boundary_cast|storage_bit_cast)|"
            r"STPointerBoundaryCast)"
            r"\s*<\s*([^>]+)\s*>\s*\(", compact
        )
        if helper:
            parsed = call_argument_count(compact, compact.find("(", helper.start()))
            if parsed is not None and not compact[parsed[1] + 1:].strip():
                return self._boundary_value_for_display(helper.group(1).strip())
        if re.match(r"^st::mutable_c_string\s*\(", compact):
            parsed = call_argument_count(compact, compact.find("("))
            if parsed is not None and not compact[parsed[1] + 1:].strip():
                return BoundaryValue("char *", "concrete_pointer")
        # STGridAt3D is emitted only after the exporter has proven the exact
        # world-grid aggregate.  Its objects[] member therefore retains the
        # declared STWorldObject pointer domain even though the expression
        # contains a helper call which the generic simple-expression parser
        # intentionally refuses.  This lets an already explicit Ghidra
        # ``(RecoveredRecord *)`` consumer view become ordinary C++ pointer
        # syntax without inventing either endpoint.
        if re.fullmatch(
                r"STGridAt3D\s*\([^;]+\)\s*\.\s*objects\s*"
                r"\[[^\]\r\n]+\]", compact, re.DOTALL):
            return BoundaryValue("STWorldObject *", "concrete_pointer")
        indexed_address = re.fullmatch(
            r"\(\s*&\s*(?P<base>[A-Za-z_][A-Za-z0-9_]*"
            r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*)*)\s*\)"
            r"\s*\[[^\]\n]+\]",
            compact,
            re.DOTALL,
        )
        if indexed_address:
            base = indexed_address.group("base")
            display = self._simple_expression_display(base, declared_types)
            if display:
                return self._boundary_value_for_display(display)
            if re.fullmatch(r"_?(?:DAT|PTR)_[0-9A-Fa-f]{8}", base):
                return BoundaryValue("indexed image word", "generic_word", True)
        exact_display = self._simple_expression_display(compact, declared_types)
        if exact_display:
            return self._boundary_value_for_display(exact_display)
        # One exact pointer-plus-word expression still has pointer storage in
        # the decompiler even when the pointer local is a compiler-reused loop
        # word.  Keep this deliberately to one top-level +/- operation: it is
        # enough to classify the representation for a comparison, but it does
        # not claim an array element type or simplify general arithmetic.
        binary = re.fullmatch(
            r"(?P<left>[A-Za-z_][A-Za-z0-9_]*)\s*(?P<op>[+-])\s*"
            r"(?P<right>[A-Za-z_][A-Za-z0-9_]*|-?(?:0x[0-9A-Fa-f]+|[0-9]+))",
            compact,
        )
        if binary:
            left = self._boundary_expression(binary.group("left"), declared_types)
            right_text = binary.group("right")
            right = (
                BoundaryValue("int", "generic_word")
                if re.fullmatch(r"-?(?:0x[0-9A-Fa-f]+|[0-9]+)", right_text)
                else self._boundary_expression(right_text, declared_types)
            )
            if left is not None and right is not None:
                left_pointer = left.kind.endswith("_pointer")
                right_pointer = right.kind.endswith("_pointer")
                left_word = self.type_emitter.display_machine_word_scalar(
                    left.display_type
                )
                right_word = self.type_emitter.display_machine_word_scalar(
                    right.display_type
                )
                if left_pointer and right_word:
                    return BoundaryValue(left.display_type, left.kind)
                if (binary.group("op") == "+" and right_pointer and left_word):
                    return BoundaryValue(right.display_type, right.kind)
        address = re.fullmatch(r"&\s*(.+)", compact, re.DOTALL)
        if address:
            value = address.group(1).strip()
            exact_display = self._simple_expression_display(value, declared_types)
            if exact_display:
                source = exact_display + " *"
                kind = self.type_emitter.display_pointer_kind(source) or "concrete"
                return BoundaryValue(source, kind + "_pointer", True)
            based = re.fullmatch(
                r"(?P<base>[A-Za-z_][A-Za-z0-9_]*"
                r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*|\[[^\]\n]+\])*)"
                r"(?P<tail>\s*[+-].+)",
                value,
                re.DOTALL,
            )
            if based and self._safe_boundary_arithmetic_tail(based.group("tail")):
                base_display = self._simple_expression_display(
                    based.group("base"), declared_types
                )
                if base_display:
                    source = base_display + " *"
                    kind = self.type_emitter.display_pointer_kind(source) or "concrete"
                    return BoundaryValue(source, kind + "_pointer", True)
                if re.fullmatch(
                        r"(?:_?(?:DAT|PTR)_[0-9A-Fa-f]{8}|st_global_[0-9A-Fa-f]{8})",
                        based.group("base")):
                    return BoundaryValue(
                        "address inside unresolved image datum", "generic_pointer", True
                    )
            named = re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", value)
            named_type = None if named is None else (
                declared_types.get(named.group(0)) or
                self.global_display_types.get(named.group(0))
            )
            if named_type:
                source = named_type + " *"
                kind = self.type_emitter.display_pointer_kind(source) or "concrete"
                return BoundaryValue(source, kind + "_pointer", True)
            if named and re.fullmatch(
                    r"(?:_?(?:DAT|PTR)_[0-9A-Fa-f]{8}|st_image_[0-9A-F]{8}|"
                    r"st_global_[0-9A-Fa-f]{8}|stack0x[0-9A-Fa-f]+)",
                    named.group(0)):
                return BoundaryValue(
                    "address of unresolved image datum", "generic_pointer", True
                )
            field = re.fullmatch(
                r"(?:[A-Za-z_][A-Za-z0-9_]*|\([^()]+\))\s*->\s*"
                r"field_(?:0x)?[0-9A-Fa-f]+",
                value,
            )
            if field:
                return BoundaryValue(
                    "address of unresolved field", "generic_pointer", True
                )
            st_field = re.fullmatch(r"STField\s*<\s*([^>]+)\s*>\s*\(.+\)", value,
                re.DOTALL)
            if st_field:
                source = st_field.group(1).strip() + " *"
                kind = self.type_emitter.display_pointer_kind(source) or "concrete"
                return BoundaryValue(source, kind + "_pointer", True)
        if compact.startswith("("):
            closing = self._matching_delimiter(compact, 0, "(", ")")
            if (closing is not None and closing < len(compact) - 1 and
                    self._safe_boundary_arithmetic_tail(compact[closing + 1:])):
                grouped = self._boundary_expression(
                    compact[1:closing], declared_types
                )
                if grouped is not None and (
                        grouped.kind.endswith("_pointer") or
                        grouped.kind == "generic_word"):
                    return grouped
        cast = re.match(
            r"^\(\s*((?:const\s+)?[A-Za-z_][A-Za-z0-9_:]*"
            r"(?:[ \t]*\*+)?)\s*\)",
            compact,
        )
        if cast:
            display = cast.group(1)
            kind = self.type_emitter.display_pointer_kind(display)
            if kind:
                return BoundaryValue(display, kind + "_pointer")
            if self.type_emitter.display_machine_word_scalar(display):
                return BoundaryValue(display, "generic_word")
            if self.type_emitter.display_storage_length(display) is not None:
                return BoundaryValue(display, "scalar")
        field = re.match(
            r"^STField\s*<\s*([^>]+)\s*>",
            compact,
        )
        if field:
            display = field.group(1).strip()
            pointer_kind = self.type_emitter.display_pointer_kind(display)
            if pointer_kind:
                return BoundaryValue(display, pointer_kind + "_pointer")
            if re.sub(r"\s+", "", display) == "undefined4":
                return BoundaryValue(display, "generic_word")
        call = re.match(r"^st::fn_([0-9A-F]{8})\s*\(", compact)
        if call:
            parsed = call_argument_count(compact, compact.find("(", call.start()))
            if parsed is None or compact[parsed[1] + 1:].strip():
                return None
            target = self.function_by_address.get(call.group(1))
            if target is None:
                return None
            result_type = self._function_result_type(target)
            if result_type:
                pointer_kind = self.type_emitter.display_pointer_kind(result_type)
                if pointer_kind:
                    return BoundaryValue(result_type, pointer_kind + "_pointer")
                if self.type_emitter.display_machine_word_scalar(result_type):
                    return BoundaryValue(result_type, "generic_word")
        unresolved_member = re.fullmatch(
            r".+->field_(?:0x)?[0-9A-Fa-f]+", compact, re.DOTALL
        )
        if unresolved_member:
            return BoundaryValue("unresolved field word", "generic_word")
        arithmetic = re.match(
            r"^(?P<base>[A-Za-z_][A-Za-z0-9_]*"
            r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*)*)"
            r"(?P<tail>[ \t]*[+\-*/%<>&|^].+)$",
            compact,
            re.DOTALL,
        )
        if arithmetic and self._safe_boundary_arithmetic_tail(
                arithmetic.group("tail")):
            base = arithmetic.group("base")
            # The arithmetic root is the complete typed member chain, not its
            # first identifier.  Treating ``object->bytes + index`` as
            # arithmetic on ``object`` manufactured a false Owner * -> byte *
            # boundary and hundreds of noisy pointer_boundary_cast helpers.
            display = self._simple_expression_display(
                base, declared_types, allow_record_name_fallback=True
            )
            if display:
                value = self._boundary_value_for_display(display)
                if value.kind.endswith("_pointer"):
                    return value
                # Arithmetic rooted in any target-width machine word is still
                # a machine-word value.  Exporter recovery deliberately spells
                # proven scalar lifetimes as uint rather than undefined4; do
                # not lose the exact scalar-to-pointer transport boundary just
                # because that readability repair succeeded.
                if self.type_emitter.display_machine_word_scalar(display):
                    return BoundaryValue(display, "generic_word")
        return None


    @staticmethod
    def _safe_boundary_arithmetic_tail(tail: str) -> bool:
        """Accept expression-only address arithmetic, including indexes.

        Calls, member-call syntax, commas, conditionals and assignments remain
        excluded.  Brackets and dots are needed for exact array-index terms
        such as ``base + index[1] * 4`` which Ghidra commonly emits.
        """
        normalized = re.sub(
            r"STField\s*<[^>]+>\s*\([^()]*\)", "st_field", tail
        )
        if not re.fullmatch(r"[\s+\-*/%<>&|^~().\[\]0-9A-Za-z_]+", normalized):
            return False
        return re.search(
            r"\b[A-Za-z_][A-Za-z0-9_]*\s*\(", normalized
        ) is None


    def _boundary_replacement(
        self, target_display: str, source: BoundaryValue,
        expression: str
    ) -> tuple[str, str] | None:
        assert self.type_emitter is not None
        target_pointer = self.type_emitter.display_pointer_kind(target_display)
        target_word = self.type_emitter.display_machine_word_scalar(target_display)
        target_type = self.type_emitter.display_type_expression(target_display)
        if target_type is None:
            return None
        normalized_target = re.sub(r"\s+", "", target_display)
        normalized_source = re.sub(r"\s+", "", source.display_type)
        if target_pointer:
            if source.kind == "null_pointer":
                return None
            if not source.kind.endswith("_pointer") and source.kind != "generic_word":
                source_width = self.type_emitter.display_integer_scalar_width(
                    source.display_type
                )
                source_storage = self.type_emitter.display_storage_length(
                    source.display_type
                )
                if source_width is not None and source_width <= 4:
                    return (
                        f"reinterpret_cast<{target_type}>(static_cast<uintptr_t>"
                        f"({expression}))",
                        f"integer address word {source.display_type} -> "
                        f"{target_display}",
                    )
                if source_storage == 4:
                    return (
                        f"reinterpret_cast<{target_type}>(static_cast<uintptr_t>("
                        f"st::storage_bit_cast<uint32_t>({expression})))",
                        f"four-byte storage {source.display_type} -> "
                        f"{target_display}",
                    )
                return None
            # Every object pointer converts to void * implicitly in C++ just as
            # it does in the decompiler's C dialect.  Emitting a helper there
            # adds noise without solving a language-boundary incompatibility.
            if self.type_emitter.display_is_void_pointer(target_display) and \
                    source.kind.endswith("_pointer"):
                return None
            if normalized_target == "char*" and \
                    source.kind == "const_char_pointer":
                return (
                    f"st::mutable_c_string({expression})",
                    "const char * -> char *",
                )
            if source.display_type == "function address":
                return (
                    f"st::function_address_boundary_cast<{target_type}>"
                    f"({expression})",
                    f"exact address-stable function value -> {target_display}",
                )
            if (normalized_target == normalized_source or
                    self.type_emitter.display_cpp_equivalent(
                        target_display, source.display_type)):
                return None
            # A neutral void receiver reaching one independently recovered object type is an
            # ordinary C++ void-pointer conversion.  Keep it visible as language syntax rather
            # than wrapping a readable constructor/base-initializer call in a project helper.
            if (source.kind.endswith("_pointer") and
                    self.type_emitter.display_is_void_pointer(
                        source.display_type)):
                if target_pointer != "concrete":
                    return (
                        f"({target_type}){expression}",
                        f"void storage pointer -> {target_display}",
                    )
                return (
                    f"static_cast<{target_type}>({expression})",
                    f"void storage pointer -> {target_display}",
                )
            # Ghidra has already made this representation boundary explicit.
            # When the recovered producer/consumer type changes, retarget the
            # outer C pointer cast instead of wrapping it in a second project-
            # specific helper.  Every object-pointer reinterpretation preserves
            # the same address; the target prototype remains authoritative.
            outer_cast = re.fullmatch(
                r"\(\s*(?:const\s+)?[A-Za-z_][A-Za-z0-9_:]*"
                r"(?:[ \t]*\*+)\s*\)\s*(?P<operand>.+)",
                expression.strip(),
                re.DOTALL,
            )
            if outer_cast:
                return (
                    f"({target_type}){outer_cast.group('operand').strip()}",
                    f"retarget explicit pointer cast {source.display_type} -> "
                    f"{target_display}",
                )
            # An address-of expression is already an exact storage address.  A
            # generic byte/word pointer view needs only the ordinary source cast;
            # pointer_boundary_cast would add no proof and can explode once a
            # large byte-buffer function loses a false anonymous-record type.
            if source.address_storage and (
                    target_pointer == "generic" or
                    self.type_emitter.display_is_neutral_storage_pointer(
                        target_display)):
                return (
                    f"({target_type}){expression.strip()}",
                    f"exact storage address {source.display_type} -> "
                    f"{target_display}",
                )
            target_integer_width = \
                self.type_emitter.display_integer_pointer_width(target_display)
            source_integer_width = \
                self.type_emitter.display_integer_pointer_width(source.display_type)
            if (target_integer_width is not None and
                    target_integer_width == source_integer_width):
                return (
                    f"reinterpret_cast<{target_type}>({expression})",
                    f"equal-width integer storage {source.display_type} -> "
                    f"{target_display}",
                )
            # Two already typed object-storage pointers carry the same x86
            # address even when their recovered record views differ.  Keep the
            # discrepancy explicit at this one assignment/call boundary; do
            # not merge either datatype or invent an inheritance relation.
            if (source.kind in {"concrete_pointer", "generic_pointer"} and
                    target_pointer in {"concrete", "generic"}):
                return (
                    f"reinterpret_cast<{target_type}>({expression})",
                    f"object storage view {source.display_type} -> "
                    f"{target_display}",
                )
            zero_member = self.type_emitter.display_zero_member_for_pointer_conversion(
                source.display_type, target_display
            )
            if zero_member:
                return (
                    f"&({expression})->{zero_member}",
                    f"{source.display_type} offset-zero member {zero_member} -> "
                    f"{target_display}",
                )
            if self.type_emitter.display_generated_record_view_compatible(
                    source.display_type, target_display):
                return (
                    f"st::pointer_boundary_cast<{target_type}>({expression})",
                    f"exact generated record view {source.display_type} -> "
                    f"{target_display}",
                )
            source_generic = source.kind in {"generic_pointer", "generic_word"}
            if not (source_generic or target_pointer == "generic" or
                    source.address_storage):
                return None
            return (
                f"st::pointer_boundary_cast<{target_type}>({expression})",
                f"{source.display_type} -> {target_display}",
            )
        if target_word and source.kind == "null_pointer":
            # A null pointer converted to a machine word is exactly the integer
            # constant zero.  Keeping the neutral Ghidra typedef in a cast only
            # leaks recovery scaffolding into otherwise ordinary source.
            return ("0", "nullptr -> zero word")
        if target_word and source.kind.endswith("_pointer"):
            return (
                f"st::machine_word_boundary_cast<{target_type}>({expression})",
                f"{source.display_type} -> {target_display}",
            )
        if target_word and source.kind == "four_byte_record":
            if not source.storage_member:
                return (
                    f"st::storage_bit_cast<{target_type}>({expression})",
                    f"four-byte packed {source.display_type} -> {target_display}",
                )
            member_suffix = re.compile(
                rf"(?:->|\.){re.escape(source.storage_member)}\s*$"
            )
            if member_suffix.search(expression.strip()):
                # The decompiler already selected the exact scalar facet of
                # this four-byte union/record.  Its nominal High type can still
                # be the enclosing record, but adding a cast to undefined4 is
                # neither necessary C++ nor useful recovered information.
                return None
            return (
                f"(({expression}).{source.storage_member})",
                f"four-byte {source.display_type} -> {target_display}",
            )
        target_integer_width = self.type_emitter.display_integer_scalar_width(
            target_display
        )
        source_record_length = self.type_emitter.display_record_length(
            source.display_type
        )
        if (target_integer_width is not None and
                source_record_length is not None and
                source_record_length >= target_integer_width and
                not source.kind.endswith("_pointer")):
            # A call boundary can consume the low machine word of a wider
            # packed record even though Ghidra's C printer spells the complete
            # record value.  Preserve exactly those little-endian bytes; this
            # is a per-use storage projection, not a semantic field claim.
            piece = (
                f"STPiece<0,{target_integer_width}>({expression})"
            )
            replacement = piece if re.fullmatch(
                rf"(?:undefined{target_integer_width}|u?int"
                rf"{target_integer_width * 8}_t)", normalized_target
            ) else f"static_cast<{target_type}>({piece})"
            return (
                replacement,
                f"low {target_integer_width}-byte storage of "
                f"{source.display_type} -> {target_display}",
            )
        if (target_integer_width in {1, 2} and
                source.kind.endswith("_pointer")):
            word = f"st::machine_word_boundary_cast<uint>({expression})"
            narrowed = (
                f"({target_type})({word})"
                if re.fullmatch(r"undefined(?:[12])?", normalized_target)
                else f"static_cast<{target_type}>({word})"
            )
            return (
                narrowed,
                f"pointer word {source.display_type} -> narrow {target_display}",
            )
        target_storage = self.type_emitter.display_storage_length(target_display)
        if target_storage == 4 and source.kind.endswith("_pointer"):
            return (
                f"st::storage_bit_cast<{target_type}>({expression})",
                f"pointer bits {source.display_type} -> four-byte {target_display}",
            )
        return None


    def _equivalent_outer_pointer_cast(
        self,
        target_display: str,
        expression: str,
        declared_types: Mapping[str, str],
    ) -> tuple[str, str] | None:
        """Normalize one already-explicit Ghidra pointer-view cast.

        A stronger callee or local type can make Ghidra change an old
        pointer-to-integer transport into ``(Target *)pointer``.  Leaving that
        C-style cast in generated C++ is both noisy and easy to mistake for a
        newly inferred conversion.  When the outer cast is exactly the proven
        destination type and the operand is independently pointer-shaped,
        retain the boundary as ordinary C++ ``reinterpret_cast`` syntax.  This
        never turns a scalar into a pointer and never chooses a target type.
        """
        assert self.type_emitter is not None
        target_pointer = self.type_emitter.display_pointer_kind(target_display)
        target_type = self.type_emitter.display_type_expression(target_display)
        if target_pointer is None or target_type is None:
            return None
        outer = re.fullmatch(
            r"\s*\(\s*(?P<cast>(?:const\s+)?[A-Za-z_]"
            r"[A-Za-z0-9_:<> ]*\s*\*+)\s*\)\s*(?P<operand>.+?)\s*",
            expression,
            re.DOTALL,
        )
        if outer is None:
            return None
        cast_display = re.sub(r"\s+", " ", outer.group("cast")).strip()
        if not (
            re.sub(r"\s+", "", cast_display) ==
                re.sub(r"\s+", "", target_display) or
            self.type_emitter.display_cpp_equivalent(
                cast_display, target_display
            )
        ):
            return None
        operand = outer.group("operand").strip()
        source = self._boundary_expression(operand, declared_types)
        if source is None or not source.kind.endswith("_pointer"):
            return None
        if (source.kind == "const_char_pointer" and
                not re.sub(r"\s+", "", target_display).startswith("const")):
            return (
                f"st::pointer_boundary_cast<{target_type}>({operand})",
                f"explicit pointer view {source.display_type} -> "
                f"{target_display}",
            )
        return (
            f"reinterpret_cast<{target_type}>({operand})",
            f"explicit pointer view {source.display_type} -> {target_display}",
        )


    def _repair_exact_storage_comparisons(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
    ) -> str:
        """Make exact x86 pointer/word tests legal without changing recovery.

        Ghidra legitimately reuses a 32-bit storage word for pointer and scalar
        lifetimes.  C accepts several comparisons and switches which C++
        rejects, even though the x86 operation tests the same four bits.  This
        pass is deliberately limited to simple, independently typed operands:
        it does not infer a pointee, merge records, or hide arithmetic.  The
        generated helper documents the one address-local representation
        boundary while the audit row keeps the unresolved lifetime visible.
        """
        assert self.type_emitter is not None
        declared = self._declared_types(function, body)
        simple_operand = (
            r"[A-Za-z_][A-Za-z0-9_]*"
            r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*|\[[^\]\r\n]+\])*"
        )
        # Keep the cast together with the value it qualifies.  Treating only
        # ``(uint)`` as the right operand in ``ptr < (uint)*word`` left the
        # actual dereference outside the comparison and made the exact x86
        # word boundary invisible.  This grammar is intentionally limited to
        # one ordinary C cast followed by dereferences and one postfix-only
        # value (or an integer literal); arbitrary parenthesized arithmetic is
        # still rejected below.
        casted_operand = (
            r"\(\s*(?:const\s+)?[A-Za-z_][A-Za-z0-9_:]*"
            r"(?:[ \t]*\*+)?\s*\)[ \t]*\**[ \t]*"
            rf"(?:\([^(),;\r\n]+\)|{simple_operand}|"
            rf"-?(?:0x[0-9A-Fa-f]+|[0-9]+))"
        )
        arithmetic_operand = (
            rf"{simple_operand}[ \t]*[+-][ \t]*"
            rf"(?:{simple_operand}|-?(?:0x[0-9A-Fa-f]+|[0-9]+))"
        )
        piece_operand = (
            rf"ST(?:Literal)?Piece[ \t]*<[ \t]*\d+[ \t]*,[ \t]*\d+"
            rf"[ \t]*>[ \t]*\([ \t]*{simple_operand}[ \t]*\)"
        )
        dereferenced_casted_operand = rf"\*[ \t]*{casted_operand}"
        operand = (
            rf"(?:{piece_operand}|{dereferenced_casted_operand}|{casted_operand}|"
            rf"{arithmetic_operand}|&[ \t]*{simple_operand}|"
            rf"\([^(),;\r\n]+\)|-?(?:0x[0-9A-Fa-f]+|[0-9]+)|"
            rf"{simple_operand})"
        )
        comparison = re.compile(
            rf"(?<![A-Za-z0-9_>.)\]*&])(?P<left>{operand})"
            rf"(?P<space1>[ \t]*)(?P<op>==|!=|<=|>=|<|>)"
            rf"(?P<space2>[ \t]*)(?P<right>{operand})"
            rf"(?![A-Za-z0-9_(.\[])",
        )
        edits: list[tuple[int, int, str, str]] = []
        masked = code_mask(body)
        for match in comparison.finditer(masked):
            if (match.group("op") == ">" and re.search(
                    r"\bST(?:Literal)?Piece\s*<\s*\d+\s*,\s*\d+\s*$",
                    masked[max(0, match.start("op") - 96):match.start("op")],
                )):
                # The closing angle bracket in STPiece<offset,width>(value)
                # is template syntax, not an x86 comparison.  Treating it as
                # ``width > value`` used to splice a boundary cast between
                # the helper name and its argument across hundreds of sites.
                continue
            left_text = body[match.start("left"):match.end("left")]
            right_text = body[match.start("right"):match.end("right")]
            left = self._boundary_expression(left_text, declared)
            right = self._boundary_expression(right_text, declared)
            if left is None or right is None:
                continue
            left_pointer = (
                left.kind.endswith("_pointer") and left.kind != "null_pointer"
            )
            right_pointer = (
                right.kind.endswith("_pointer") and right.kind != "null_pointer"
            )
            left_word = self.type_emitter.display_machine_word_scalar(
                left.display_type
            )
            right_word = self.type_emitter.display_machine_word_scalar(
                right.display_type
            )
            replacement_left = left_text
            replacement_right = right_text
            detail = ""
            if left_pointer and right_word:
                converted = self._boundary_replacement(
                    right.display_type, left, left_text
                )
                if converted is None:
                    continue
                replacement_left, transition = converted
                detail = f"comparison left: {transition}"
            elif right_pointer and left_word:
                converted = self._boundary_replacement(
                    left.display_type, right, right_text
                )
                if converted is None:
                    continue
                replacement_right, transition = converted
                detail = f"comparison right: {transition}"
            elif left_pointer and right_pointer:
                left_kind = self.type_emitter.display_pointer_kind(
                    left.display_type
                )
                right_kind = self.type_emitter.display_pointer_kind(
                    right.display_type
                )
                exact_left = self._simple_expression_display(
                    left_text, declared
                )
                exact_right = self._simple_expression_display(
                    right_text, declared
                )
                if (exact_left is not None and exact_right is not None and
                        self.type_emitter.display_cpp_equivalent(
                            left.display_type, right.display_type)):
                    continue
                replacement_left = (
                    f"st::machine_word_boundary_cast<uint>({left_text})"
                )
                replacement_right = (
                    f"st::machine_word_boundary_cast<uint>({right_text})"
                )
                detail = (
                    "comparison: distinct pointer storage views -> common x86 word"
                )
            else:
                continue
            replacement = (
                replacement_left + match.group("space1") + match.group("op") +
                match.group("space2") + replacement_right
            )
            edits.append((match.start(), match.end(), replacement, detail))

        for start, end, replacement, detail in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
            self.issues.append(Issue(
                "exact_storage_comparison_boundary", detail, address
            ))
        self.stats["exact_storage_comparison_boundaries"] += len(edits)

        # A pointer-valued Listing lifetime in a switch is the same machine
        # boundary, but there is no second operand from which to derive a word
        # type.  x86 switch selectors are 32-bit here; use the fixed-width
        # corpus word rather than guessing signedness.
        declared = self._declared_types(function, body)
        switch_pattern = re.compile(
            rf"\bswitch(?P<prefix>[ \t]*\([ \t]*)"
            rf"(?P<value>{operand})(?P<suffix>[ \t]*\))"
        )
        switch_edits: list[tuple[int, int, str, str]] = []
        for match in switch_pattern.finditer(code_mask(body)):
            value_text = body[match.start("value"):match.end("value")]
            value = self._boundary_expression(value_text, declared)
            if value is None or not value.kind.endswith("_pointer"):
                continue
            replacement = (
                "st::machine_word_boundary_cast<uint>(" + value_text + ")"
            )
            switch_edits.append((
                match.start("value"), match.end("value"), replacement,
                f"switch selector: {value.display_type} -> uint",
            ))
        for start, end, replacement, detail in sorted(switch_edits, reverse=True):
            body = body[:start] + replacement + body[end:]
            self.issues.append(Issue(
                "exact_pointer_switch_boundary", detail, address
            ))
        self.stats["exact_pointer_switch_boundaries"] += len(switch_edits)
        return body


    def _function_result_type(self, function: Mapping[str, Any]) -> str | None:
        address = str(function.get("address") or "").upper()
        declaration = self.body_declarations.get(address)
        if declaration:
            result = self._signature_result_type({"signature": declaration})
            if result:
                return result
        owner = self._thunk_signature_owner(function)
        result = self._signature_result_type(owner)
        # Ghidra's bare DefaultDataType is rendered as ``undefined`` but is not
        # evidence for an AL-sized return.  At an excluded/external x86
        # boundary the only source-safe transport is the complete EAX word;
        # genuinely proven narrow returns are concrete byte/char/undefined1.
        if (result == "undefined" and not owner.get("body_exported")):
            return "undefined4"
        return result


    @staticmethod
    def _boundary_local_view(expression: str) -> tuple[str, str] | None:
        """Return the exact local root and value under whole-value casts.

        The local-lifetime ledger proves a machine call operand, not arbitrary
        source arithmetic.  Consequently this helper accepts only a bare local
        optionally wrapped in redundant parentheses, an ordinary C-style cast,
        or one of the generator's value-preserving boundary helpers.  The sole
        indexed form is ``local[0]``: in C that is the exact same storage root,
        and Ghidra commonly emits it after merging one machine word into a
        temporary array.  Nonzero indexing, member access, dereference,
        arithmetic, and calls are deliberately rejected because the proposal
        carries no source-level byte offset for them.
        """
        current = expression.strip()
        for _ in range(8):
            if IDENTIFIER_RE.fullmatch(current):
                return current, current
            first_element = re.fullmatch(
                r"([A-Za-z_][A-Za-z0-9_]*)\s*\[\s*0\s*\]", current
            )
            if first_element is not None:
                return first_element.group(1), current
            if current.startswith("("):
                closing = BoundariesPasses._matching_delimiter(
                    current, 0, "(", ")"
                )
                if closing == len(current) - 1:
                    current = current[1:closing].strip()
                    continue
                cast = re.match(
                    r"^\(\s*(?:const\s+|volatile\s+)*"
                    r"[A-Za-z_][A-Za-z0-9_:]*(?:\s*\*+)?\s*\)\s*(.+)$",
                    current,
                    re.DOTALL,
                )
                if cast is not None:
                    current = cast.group(1).strip()
                    continue
            helper = re.match(
                r"^(?:st::(?:pointer_boundary_cast|machine_word_boundary_cast|"
                r"storage_bit_cast)|reinterpret_cast|static_cast)\s*<[^<>]+>\s*\(",
                current,
            )
            if helper is not None:
                opening = current.find("(", helper.start())
                parsed = call_argument_spans(
                    code_mask(current), opening, current
                )
                if (parsed is not None and len(parsed[0]) == 1 and
                        not current[parsed[1] + 1:].strip()):
                    start, end = parsed[0][0]
                    current = current[start:end].strip()
                    continue
            return None
        return None


    @staticmethod
    def _bare_boundary_identifier(expression: str) -> str | None:
        """Compatibility wrapper for callers interested only in the root."""
        view = BoundariesPasses._boundary_local_view(expression)
        return None if view is None else view[0]


    def _proposal_display_type(self, path: str) -> str:
        """Render one proposal datatype path without creating semantic facts."""
        assert self.type_emitter is not None
        pointers = 0
        current = path
        while current.startswith("pointer:"):
            pointers += 1
            current = current[len("pointer:"):]
        display = self.type_emitter.type_name(current)
        return display + " *" * pointers


    def _repair_exact_pointer_boundaries(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
    ) -> str:
        """Make exact C pointer conversions explicit at proven C++ boundaries.

        This is deliberately not a type-inference fallback.  The source must be
        a neutral pointer view and the destination must already be a concrete
        exported pointer type.  Direct calls use the address-authoritative
        callee prototype; assignments are limited to a declared local and an
        entire neutral-pointer expression.  Each edit is retained in the source
        audit so it cannot masquerade as a recovered database fact.
        """
        assert self.type_emitter is not None
        declared_types = self._declared_types(function, body)
        direct_call = re.compile(r"\bst::fn_([0-9A-F]{8})\s*\(")
        external_call = re.compile(r"\bst::(external_[A-Za-z0-9_]+)\s*\(")
        indirect_call = re.compile(
            r"\(\s*\*\s*(?P<callee>[A-Za-z_][A-Za-z0-9_]*"
            r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*|\[[^\]\n]+\])*)"
            r"\s*\)\s*\("
        )
        for _ in range(4):
            masked = code_mask(body)
            edits: list[tuple[int, int, str, str]] = []

            for match in direct_call.finditer(masked):
                target = self.function_by_address.get(match.group(1))
                if target is None:
                    continue
                open_paren = masked.find("(", match.start(), match.end())
                parsed = call_argument_spans(masked, open_paren, body)
                if parsed is None:
                    continue
                spans, _ = parsed
                parameters, variadic = self._function_parameter_spec(target)
                if len(spans) < len(parameters) or (
                        not variadic and len(spans) != len(parameters)):
                    continue
                for ordinal, ((start, end), target_display) in enumerate(
                    zip(spans, parameters), 1
                ):
                    source = self._boundary_expression(
                        body[start:end], declared_types
                    )
                    if source is None:
                        continue
                    converted = self._boundary_replacement(
                        target_display, source, body[start:end]
                    )
                    if converted is None:
                        converted = self._equivalent_outer_pointer_cast(
                            target_display, body[start:end], declared_types
                        )
                    if converted is not None:
                        replacement, transition = converted
                        neutral_callable_boundary = (
                            ordinal - 1 in self.neutral_callable_parameters.get(
                                match.group(1), set()
                            ) and
                            self._generic_callable_storage_type(
                                source.display_type
                            ) and
                            re.sub(r"\s+", "", target_display) == "code*"
                        )
                        edits.append((start, end, replacement,
                            f"call {match.group(1)} argument {ordinal}: {transition}",
                            neutral_callable_boundary))

            for match in external_call.finditer(masked):
                parameters = self.external_parameter_types.get(match.group(1))
                if parameters is None:
                    continue
                open_paren = masked.find("(", match.start(), match.end())
                parsed = call_argument_spans(masked, open_paren, body)
                if parsed is None:
                    continue
                spans, _ = parsed
                variadic = match.group(1) in self.external_variadic
                if len(spans) < len(parameters) or (
                        not variadic and len(spans) != len(parameters)):
                    continue
                for ordinal, ((start, end), target_display) in enumerate(
                    zip(spans, parameters), 1
                ):
                    source = self._boundary_expression(
                        body[start:end], declared_types
                    )
                    if source is None:
                        continue
                    converted = self._boundary_replacement(
                        target_display, source, body[start:end]
                    )
                    if converted is None:
                        converted = self._equivalent_outer_pointer_cast(
                            target_display, body[start:end], declared_types
                        )
                    if converted is not None:
                        replacement, transition = converted
                        edits.append((start, end, replacement,
                            f"external {match.group(1)} argument {ordinal}: {transition}",
                            False))

            for match in indirect_call.finditer(masked):
                callee = match.group("callee")
                callee_display = self._simple_expression_display(
                    callee, declared_types
                )
                if callee_display is None:
                    continue
                parameters = self.type_emitter.display_function_parameters(
                    callee_display
                )
                if parameters is None:
                    continue
                open_paren = masked.rfind("(", match.start(), match.end())
                parsed = call_argument_spans(masked, open_paren, body)
                if parsed is None:
                    continue
                spans, _ = parsed
                if len(spans) != len(parameters):
                    continue
                for ordinal, ((start, end), target_display) in enumerate(
                    zip(spans, parameters), 1
                ):
                    source = self._boundary_expression(
                        body[start:end], declared_types
                    )
                    if source is None:
                        continue
                    converted = self._boundary_replacement(
                        target_display, source, body[start:end]
                    )
                    if converted is None:
                        converted = self._equivalent_outer_pointer_cast(
                            target_display, body[start:end], declared_types
                        )
                    if converted is not None:
                        replacement, transition = converted
                        edits.append((start, end, replacement,
                            f"indirect {callee} argument {ordinal}: {transition}",
                            False))

            # Prefer the innermost boundary when nested calls overlap, then
            # rescan the updated body.  The helper's result type is recognized
            # above, so a later pass can safely repair the enclosing argument.
            selected: list[tuple[int, int, str, str, bool]] = []
            for edit in sorted(edits, key=lambda item: (item[1] - item[0], item[0])):
                if any(edit[0] < old[1] and edit[1] > old[0] for old in selected):
                    continue
                selected.append(edit)
            if not selected:
                break
            for start, end, replacement, detail, neutral_callable in sorted(
                    selected, reverse=True):
                body = body[:start] + replacement + body[end:]
                self.issues.append(Issue(
                    "exact_pointer_boundary_cast", detail, address
                ))
                if "explicit pointer view " in detail:
                    self.exact_existing_pointer_view_casts[address] += 1
                if neutral_callable:
                    self.neutral_callable_boundary_casts[address] += 1
            self.stats["exact_pointer_boundary_casts"] += len(selected)

        masked = code_mask(body)
        edits = []

        assignment_patterns = (
            re.compile(r"(?m)^[ \t]*(?P<lhs>[^=\n]+?)[ \t]*=[ \t]*(?!=)"),
            re.compile(
                # A member/index lvalue may live inside a comma expression or
                # condition, so the line-oriented matcher above cannot safely
                # own it.  Keep this grammar deliberately postfix-only: no
                # arithmetic, calls, casts, or dereference expressions.
                r"(?<![A-Za-z0-9_*&.>\])])(?P<lhs>"
                r"[A-Za-z_][A-Za-z0-9_]*"
                r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*|\[[^\]\n]+\])+"
                r")[ \t]*=[ \t]*(?!=)"
            ),
            re.compile(
                # Ghidra's unresolved writable global arrays are commonly
                # rendered as ``(&DAT_address)[index]``.  The image word is a
                # real 32-bit destination even though no semantic element type
                # has yet been recovered.
                r"(?P<lhs>\(\s*&\s*_?(?:DAT|PTR)_[0-9A-Fa-f]{8}\s*\)"
                r"\s*\[[^\]\n]+\])[ \t]*=[ \t]*(?!=)"
            ),
            re.compile(
                r"(?P<lhs>\(\s*&\s*[A-Za-z_][A-Za-z0-9_]*"
                r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*)*\s*\)"
                r"\s*\[[^\]\n]+\])[ \t]*=[ \t]*(?!=)"
            ),
            re.compile(
                # Do not begin inside a casted dereference such as
                # `*(undefined4 *)local = ...`.  The closing parenthesis is as
                # significant here as `*`, `->`, and `]`: accepting `local`
                # as the complete lvalue would convert the storage word as if
                # the local itself were the destination.
                r"(?<![A-Za-z0-9_*&.>\])])(?P<lhs>[A-Za-z_][A-Za-z0-9_]*)"
                r"[ \t]*=[ \t]*(?!=)"
            ),
        )
        claimed_assignments: set[tuple[int, int]] = set()
        for pattern_index, assignment in enumerate(assignment_patterns):
            for match in assignment.finditer(masked):
                lhs = match.group("lhs").strip()
                # The line-oriented form exists for complex lvalues, but it
                # must never consume a comparison and reinterpret the final
                # ``=`` of ``!=``/``<=``/``>=`` as an assignment.  This is
                # especially important for comma expressions whose final
                # operand compares a recovered pointer with ``nullptr``.
                if (re.search(r"(?:==|!=|<=|>=)", lhs) or
                        lhs.endswith(("!", "<", ">")) or
                        re.search(r"\b(?:if|while|for|switch)\s*\(", lhs)):
                    continue
                target_display = self._simple_expression_display(
                    lhs, declared_types, allow_record_name_fallback=True
                )
                if not target_display and pattern_index == 2:
                    global_name = re.search(
                        r"_?(?:DAT|PTR)_[0-9A-Fa-f]{8}", lhs
                    )
                    if global_name is not None:
                        target_display = self.global_display_types.get(
                            global_name.group(0)
                        )
                    if not target_display:
                        target_display = "undefined4"
                if not target_display and pattern_index == 3:
                    target_value = self._boundary_expression(lhs, declared_types)
                    if target_value is not None and target_value.kind == "generic_word":
                        target_display = target_value.display_type
                if (not target_display and re.fullmatch(
                        r"_?(?:DAT|PTR)_[0-9A-Fa-f]{8}", lhs)):
                    target_display = "undefined4"
                if not target_display:
                    continue
                equal = masked.rfind("=", match.start(), match.end())
                if equal < 0:
                    continue
                start = equal + 1
                while start < len(body) and body[start].isspace():
                    start += 1
                end = statement_expression_end(masked, start)
                if end is None or (start, end) in claimed_assignments:
                    continue
                exact_result = self._exact_call_result_view(body, start, end)
                source = self._boundary_expression(body[start:end], declared_types)
                if source is None and exact_result is not None:
                    direct = re.match(
                        r"^st::fn_(?P<target>[0-9A-F]{8})\s*\(",
                        body[start:end].strip(),
                    )
                    target = None if direct is None else \
                        self.function_by_address.get(direct.group("target"))
                    actual_result = None if target is None else \
                        self._function_result_type(target)
                    if (actual_result and actual_result != "void" and
                            (self.type_emitter.display_integer_scalar_width(
                                actual_result) is not None or
                             self.type_emitter.display_storage_length(
                                actual_result) is not None)):
                        source = BoundaryValue(actual_result, "scalar")
                if source is None and exact_result is None:
                    continue
                # The two new embedded-lvalue forms exist only to make a
                # pointer stored in an independently known machine word legal
                # C++.  Applying the full boundary lattice here would rewrite
                # ordinary scalar/union assignments which were already valid,
                # and can even match a member nested inside a casted outer
                # dereference.  Broader line/local assignments retain their
                # established behavior above.
                if pattern_index in {1, 2, 3} and (source is None or not (
                        self.type_emitter.display_machine_word_scalar(
                            target_display
                        ) and source.kind.endswith("_pointer"))):
                    continue
                if exact_result is not None:
                    target_type = self.type_emitter.display_type_expression(
                        target_display
                    )
                    target_pointer = self.type_emitter.display_pointer_kind(
                        target_display
                    )
                    exact_matches_target = (
                        re.sub(r"\s+", "", exact_result) ==
                            re.sub(r"\s+", "", target_display) or
                        self.type_emitter.display_cpp_equivalent(
                            exact_result, target_display
                        )
                    )
                    actual_matches_target = source is not None and (
                        re.sub(r"\s+", "", source.display_type) ==
                            re.sub(r"\s+", "", target_display) or
                        self.type_emitter.display_cpp_equivalent(
                            source.display_type, target_display
                        )
                    )
                    if (target_type is not None and target_pointer and
                            exact_matches_target and not actual_matches_target):
                        expression = body[start:end].strip()
                        if source is None:
                            replacement = self._exact_call_result_expression(
                                body, start, end
                            )
                            if replacement is None:
                                continue
                        elif (source.kind.endswith("_pointer") and
                                self.type_emitter.display_is_void_pointer(
                                    source.display_type)):
                            # Preserve the established generic-storage spelling.
                            # ``static_cast<undefinedN *>`` exposes recovery
                            # scaffolding and is a readability regression; the
                            # exact call-result marker still records why this
                            # one C boundary is required.
                            if target_pointer == "generic":
                                replacement = f"({target_type}){expression}"
                            else:
                                replacement = f"static_cast<{target_type}>({expression})"
                        else:
                            replacement = (
                                f"st::pointer_boundary_cast<{target_type}>"
                                f"({expression})"
                            )
                        edits.append((start, end,
                            replacement,
                            f"assignment {lhs}: exact call-result view "
                            f"{source.display_type if source is not None else 'void'} "
                            f"-> {target_display}"))
                        claimed_assignments.add((start, end))
                        continue
                if source is None:
                    continue
                converted = self._boundary_replacement(
                    target_display, source, body[start:end]
                )
                if converted is None:
                    converted = self._equivalent_outer_pointer_cast(
                        target_display, body[start:end], declared_types
                    )
                if converted is None:
                    continue
                replacement, transition = converted
                detail = f"assignment {lhs}: {transition}"
                edits.append((start, end, replacement, detail))
                if source.address_storage:
                    self.exact_address_storage_boundary_casts[address] += 1
                claimed_assignments.add((start, end))

        for start, end, replacement, detail in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
            self.issues.append(Issue(
                "exact_pointer_boundary_cast", detail, address
            ))
            if "explicit pointer view " in detail:
                self.exact_existing_pointer_view_casts[address] += 1
        self.stats["exact_pointer_boundary_casts"] += len(edits)

        declaration = self.body_declarations.get(address)
        return_display = None if not declaration else self._signature_result_type(
            {"signature": declaration}
        )
        if return_display:
            masked = code_mask(body)
            return_edits: list[tuple[int, int, str, str]] = []
            for match in re.finditer(r"\breturn\s+(?!;)", masked):
                start = match.end()
                end = statement_expression_end(masked, start)
                if end is None:
                    continue
                source = self._boundary_expression(body[start:end], declared_types)
                if source is None:
                    continue
                converted = self._boundary_replacement(
                    return_display, source, body[start:end]
                )
                if converted is None:
                    continue
                replacement, transition = converted
                return_edits.append((start, end, replacement,
                    f"return: {transition}"))
            for start, end, replacement, detail in sorted(return_edits, reverse=True):
                body = body[:start] + replacement + body[end:]
                self.issues.append(Issue(
                    "exact_pointer_boundary_cast", detail, address
                ))
            self.stats["exact_pointer_boundary_casts"] += len(return_edits)
        # Every durable STCallResultViewApplier marker denotes an exact,
        # address-local machine result view.  Older revisions added the
        # auxiliary ``readability_validated`` token only after a targeted
        # migration run, while the normal fixed-point applier deliberately
        # emits the same proof without that token.  Requiring the auxiliary
        # spelling made a freshly accepted full proposal look like an
        # unrelated new cast in the generated source.  Count the actual proof
        # payload instead; the budget remains confined to this one function
        # and to helper casts directly wrapped around a recovered direct call.
        validated_call_results = len(re.findall(
            r"\[STCallResultViewApplier\][^\r\n]*"
            r"\bexact direct-call result=pointer:",
            body,
        ))
        rendered_call_result_boundaries = len(re.findall(
            r"\bst::pointer_boundary_cast\s*<[^;\r\n>]+\*\s*>\s*\(\s*"
            r"st::fn_[0-9A-F]{8}\s*\(",
            code_mask(body),
        )) + len(re.findall(
            r"\bst::exact_call_result_callee\s*<[^;\r\n]+?>\s*\(\s*"
            r"&st::fn_[0-9A-F]{8}\s*\)\s*\(",
            code_mask(body),
        )) + len(re.findall(
            r"\(\s*[A-Za-z_][A-Za-z0-9_:<> ]*\s*\*+\s*\)\s*"
            r"st::fn_[0-9A-F]{8}\s*\(",
            code_mask(body),
        ))
        if validated_call_results and rendered_call_result_boundaries:
            self.exact_call_result_boundary_casts[address] = min(
                validated_call_results, rendered_call_result_boundaries
            )
        return body


    def _exact_receiver_transport_replacement(
        self, target_display: str, source: BoundaryValue, expression: str
    ) -> tuple[str, str] | None:
        """Express one concrete direct ``__thiscall`` ECX type boundary.

        A direct machine call proves that the unadjusted expression was loaded
        into ECX, but it does not prove inheritance or merge the two concrete
        record identities.  When source assembly exposes a stronger mismatch,
        retain it as an explicit compatibility cast solely at that address-
        stable receiver boundary.  Ordinary arguments never receive this
        exception.
        """
        assert self.type_emitter is not None
        if not source.kind.endswith("_pointer"):
            return None
        if self.type_emitter.display_pointer_kind(target_display) is None:
            return None
        target_type = self.type_emitter.display_type_expression(target_display)
        if target_type is None:
            return None
        if re.sub(r"\s+", "", target_display) == re.sub(
                r"\s+", "", source.display_type):
            return None
        return (
            f"st::pointer_boundary_cast<{target_type}>({expression})",
            f"exact direct __thiscall ECX transport {source.display_type} -> "
            f"{target_display}",
        )
