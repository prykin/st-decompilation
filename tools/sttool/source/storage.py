"""Exact source storage rules, extracted without policy changes."""
from __future__ import annotations
import re
from collections import Counter, defaultdict
from typing import Any, Mapping

from .common import *

from .boundaries import BoundariesPasses

class StoragePasses:
    def _repair_split_qualified_address_symbols(
        self, address: str, body: str
    ) -> str:
        """Remove a stale qualifier split from ``st::fn_ADDRESS`` by a comment.

        The exporter places an exact ``ST_CALLSITE`` comment immediately before
        a direct callee.  If Ghidra line-wrapped a recovered qualified name
        between namespace components, the ordinary token rewrite sees the leaf
        and can leave ``Owner:: /* comment */ st::fn_ADDRESS`` behind.  Masking
        comments exposes that impossible C++ token sequence.  Blank only the
        qualifier tokens at their exact offsets so the evidence comment and
        line geometry remain intact.
        """
        masked = code_mask(body)
        characters = list(body)
        repairs = 0
        for match in QUALIFIED_ADDRESS_SYMBOL_RE.finditer(masked):
            prefix_start = match.start()
            prefix_end = match.start(1)
            changed = False
            for token in re.finditer(
                    r"[A-Za-z_][A-Za-z0-9_]*|::",
                    masked[prefix_start:prefix_end]):
                start = prefix_start + token.start()
                end = prefix_start + token.end()
                for index in range(start, end):
                    characters[index] = " "
                changed = True
            if changed:
                repairs += 1
        if repairs:
            self.issues.append(Issue(
                "split_qualified_address_symbol_repair",
                f"removed {repairs} stale qualifier prefix(es) across exact callsite comments",
                address,
            ))
            self.stats["split_qualified_address_symbol_repairs"] += repairs
        return "".join(characters)


    def _repair_machine_word_null_literals(
        self, address: str, function: Mapping[str, Any], body: str
    ) -> str:
        """Spell a null literal as integer zero at an exact scalar boundary.

        Ghidra's C printer can retain ``(T *)0`` presentation after the High
        variable has converged to a 32-bit transport scalar.  The exporter then
        normalizes the literal to ``nullptr``, which is intentionally not
        implicitly convertible to C++ integers.  Replace only the literal next
        to a datatype-graph-proven machine word (or an exporter fallback
        ``_DAT_ADDRESS`` word); real pointer comparisons remain untouched.
        """
        assert self.type_emitter is not None
        declared_types = self._declared_types(function, body)

        def is_word(expression: str) -> bool:
            compact = expression.strip()
            display = self._simple_expression_display(compact, declared_types)
            if display and self.type_emitter.display_machine_word_scalar(display):
                return True
            # Overlapping symbols prefixed `_DAT_` are absent from the central
            # global index and emitted as the generator's exact generic word
            # fallback.  PTR/image-address spellings are deliberately excluded.
            return re.fullmatch(r"_DAT_[0-9A-Fa-f]{8}", compact) is not None

        expression = (
            r"[A-Za-z_][A-Za-z0-9_]*"
            r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*|\[[^\]\n]+\])*"
        )
        patterns = (
            re.compile(
                rf"(?P<expr>{expression})\s*(?:==|!=)\s*(?P<null>nullptr)"
            ),
            re.compile(
                rf"(?P<null>nullptr)\s*(?:==|!=)\s*(?P<expr>{expression})"
            ),
            re.compile(
                rf"(?<![A-Za-z0-9_])(?P<expr>{expression})\s*=(?!=)\s*"
                rf"(?P<null>nullptr)\s*;"
            ),
        )
        masked = code_mask(body)
        edits: list[tuple[int, int, str, str]] = []
        claimed: set[tuple[int, int]] = set()
        for pattern in patterns:
            for match in pattern.finditer(masked):
                span = match.span("null")
                if span in claimed:
                    continue
                value = body[match.start("expr"):match.end("expr")]
                if not is_word(value):
                    continue
                edits.append((span[0], span[1], "0", value.strip()))
                claimed.add(span)
        for start, end, replacement, value in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
            self.issues.append(Issue(
                "machine_word_null_literal", f"{value}: nullptr -> integer zero",
                address,
            ))
        self.stats["machine_word_null_literal_repairs"] += len(edits)
        return body


    def _repair_exact_field_names(
        self, address: str, function: Mapping[str, Any], body: str
    ) -> str:
        """Replace raw offset labels with already exported exact member names."""
        assert self.type_emitter is not None
        for _ in range(4):
            declared_types = self._declared_types(function, body)
            masked = code_mask(body)
            pattern = re.compile(
                r"(?P<base>[A-Za-z_][A-Za-z0-9_]*"
                r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*|\[[^\]\n]+\])*)"
                r"(?P<op>->|\.)(?P<field>field_(?:0x)?"
                r"(?P<offset>[0-9A-Fa-f]+))"
            )
            edits: list[tuple[int, int, str, str, bool]] = []
            for match in pattern.finditer(masked):
                display = self._simple_expression_display(
                    body[match.start("base"):match.end("base")], declared_types
                )
                if not display:
                    continue
                member = self.type_emitter.display_member_name_at_offset(
                    display, int(match.group("offset"), 16),
                    match.group("op") == "->",
                )
                if not member or member == match.group("field"):
                    continue
                edits.append((match.start("field"), match.end("field"), member,
                    f"{display}{match.group('op')}{match.group('field')} -> {member}"))
            if not edits:
                break
            for start, end, replacement, detail in sorted(edits, reverse=True):
                body = body[:start] + replacement + body[end:]
                self.issues.append(Issue("exact_field_name_rewrite", detail, address))
            self.stats["exact_field_name_rewrites"] += len(edits)
            # A by-value subobject is often parenthesized by Ghidra before the
            # final member access: ``(this->aggregate).field_0x18``.  Resolve
            # only the same simple postfix chain accepted above; the enclosing
            # parentheses add no new type evidence.
            masked = code_mask(body)
            parenthesized = re.compile(
                r"\((?P<base>[A-Za-z_][A-Za-z0-9_]*"
                r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*|\[[^\]\n]+\])*)\)"
                r"(?P<op>->|\.)(?P<field>field_(?:0x)?"
                r"(?P<offset>[0-9A-Fa-f]+))"
            )
            edits = []
            for match in parenthesized.finditer(masked):
                display = self._simple_expression_display(
                    body[match.start("base"):match.end("base")], declared_types
                )
                if not display:
                    continue
                member = self.type_emitter.display_member_name_at_offset(
                    display, int(match.group("offset"), 16),
                    match.group("op") == "->",
                )
                if not member or member == match.group("field"):
                    continue
                edits.append((match.start("field"), match.end("field"), member,
                    f"({display}){match.group('op')}{match.group('field')} -> "
                    f"{member}"))
            for start, end, replacement, detail in sorted(edits, reverse=True):
                body = body[:start] + replacement + body[end:]
                self.issues.append(Issue("exact_field_name_rewrite", detail, address))
            self.stats["exact_field_name_rewrites"] += len(edits)
        return body


    def _repair_missing_field_addresses(
        self, address: str, function: Mapping[str, Any], body: str
    ) -> str:
        """Spell an unnamed in-record byte address without a fake member.

        Pointer-shape records intentionally emit gaps as byte arrays rather
        than one member at every observed cursor position.  Ghidra can still
        render ``&record->field_0xNN`` for an address strictly inside such a
        gap.  Once the base record and its exact extent are known, byte
        arithmetic is the faithful C++ spelling; inventing a member would turn
        a transient cursor into persistent layout evidence.
        """
        assert self.type_emitter is not None
        if "field_" not in body or "&" not in body:
            return body
        declared = self._declared_types(function, body)
        pattern = re.compile(
            r"(?m)^[ \t]*(?P<lhs>[A-Za-z_][A-Za-z0-9_]*)[ \t]*=[ \t]*"
            r"(?P<rhs>\(\s*(?P<target>(?:const\s+)?[A-Za-z_]"
            r"[A-Za-z0-9_:<>]*\s*\*+)\s*\)\s*&\s*"
            r"(?P<base>(?P=lhs))\s*->\s*field_(?:0x)?"
            r"(?P<offset>[0-9A-Fa-f]+))"
        )
        edits: list[tuple[int, int, str, str]] = []
        for match in pattern.finditer(code_mask(body)):
            base = body[match.start("base"):match.end("base")]
            display = self._simple_expression_display(
                base, declared, allow_record_name_fallback=True
            )
            target = body[match.start("target"):match.end("target")].strip()
            if (display and not
                    self.type_emitter.display_cpp_equivalent(target, display)):
                continue
            display = display or target
            offset = int(match.group("offset"), 16)
            record_display = (
                self.type_emitter.display_pointee_type(display) or display
            )
            extent = self.type_emitter.display_record_length(record_display)
            if extent is None or offset < 0 or offset >= extent:
                continue
            if self.type_emitter.display_member_name_at_offset(
                    display, offset, True):
                continue
            replacement = (
                f"reinterpret_cast<{target}>("
                f"reinterpret_cast<byte *>({base}) + 0x{offset:X})"
            )
            edits.append((
                match.start("rhs"), match.end("rhs"), replacement,
                f"{display} unnamed byte address +0x{offset:X}",
            ))
        for start, end, replacement, detail in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
            self.issues.append(Issue(
                "unnamed_record_byte_address", detail, address
            ))
        self.stats["unnamed_record_byte_addresses"] += len(edits)
        return body


    def _observe_exact_nested_gap_fields(
        self, function: Mapping[str, Any], body: str
    ) -> None:
        """Retain exact byte views reached through a complete typed postfix chain.

        This complements ``TypeEmitter.observe_field_accesses`` for expressions
        such as ``this->records[index].field_0x5`` and
        ``(this->aggregate).field_0x21d``.  The same datatype-graph walker used
        by boundary repair must resolve the base.  The emitter then independently
        verifies that the target is one exact unnamed byte before changing the
        generated declaration.
        """
        assert self.type_emitter is not None
        declared_types = self._declared_types(function, body)
        masked = code_mask(body)
        pattern = re.compile(
            r"(?P<base>[A-Za-z_][A-Za-z0-9_]*"
            r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*|\[[^\]\n]+\])*)"
            r"(?P<op>->|\.)field_(?:0x)?(?P<offset>[0-9A-Fa-f]+)"
        )
        for match in pattern.finditer(masked):
            display = self._simple_expression_display(
                body[match.start("base"):match.end("base")], declared_types,
                allow_record_name_fallback=True,
            )
            if not display:
                continue
            if self.type_emitter.require_exact_gap_field(
                display, int(match.group("offset"), 16),
                match.group("op") == "->",
            ):
                self.stats["nested_gap_field_observations"] += 1
        parenthesized = re.compile(
            r"\((?P<base>[A-Za-z_][A-Za-z0-9_]*"
            r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*|\[[^\]\n]+\])*)\)"
            r"(?P<op>->|\.)field_(?:0x)?(?P<offset>[0-9A-Fa-f]+)"
        )
        for match in parenthesized.finditer(masked):
            display = self._simple_expression_display(
                body[match.start("base"):match.end("base")], declared_types,
                allow_record_name_fallback=True,
            )
            if not display:
                continue
            if self.type_emitter.require_exact_gap_field(
                display, int(match.group("offset"), 16),
                match.group("op") == "->",
            ):
                self.stats["nested_gap_field_observations"] += 1

        # Explicit receiver casts such as
        # ``((DDXContext *)*param)->field_0x8`` already state the complete
        # physical record type, but the value expression inside the cast can
        # contain arbitrary pointer arithmetic and is intentionally outside the
        # ordinary postfix walker.  Balance the outer parentheses, accept only
        # one leading ordinary pointer cast, and retain an exact one-byte gap
        # view from that literal type.  The pointee expression contributes no
        # ownership or layout evidence.
        cast_member = re.compile(
            r"->field_(?:0x)?(?P<offset>[0-9A-Fa-f]+)"
        )
        cast_prefix = re.compile(
            r"^\(\s*\(\s*"
            r"(?P<base>(?:const\s+)?[A-Za-z_][A-Za-z0-9_:]*)"
            r"\s*(?P<stars>\*+)\s*\)\s*.+\)$",
            re.DOTALL,
        )
        for match in cast_member.finditer(masked):
            cursor = match.start() - 1
            while cursor >= 0 and masked[cursor].isspace():
                cursor -= 1
            if cursor < 0 or masked[cursor] != ")":
                continue
            opening = self._matching_open_delimiter(masked, cursor, "(", ")")
            if opening is None:
                continue
            cast = cast_prefix.fullmatch(masked[opening:cursor + 1])
            if cast is None:
                continue
            display = cast.group("base") + " " + cast.group("stars")
            if self.type_emitter.require_exact_gap_field(
                display, int(match.group("offset"), 16), True
            ):
                self.stats["cast_receiver_gap_field_observations"] += 1


    def _serialized_type_expression(self, specification: str) -> str | None:
        """Render one applier fingerprint type without guessing a display alias."""
        assert self.type_emitter is not None
        pointer_depth = 0
        while specification.startswith("pointer:"):
            pointer_depth += 1
            specification = specification[len("pointer:"):]
        if not specification.startswith("/"):
            return None
        record = self.type_emitter.by_path.get(specification)
        # Hidden-this records used to be published as AnonReceiver_ADDRESS and
        # were later identity-preservingly promoted to
        # RecoveredReceiver_ADDRESS. Existing exact callsite comments retain
        # the older serialized path by design. Resolve only that deterministic
        # same-address lifecycle rename; arbitrary missing paths stay missing.
        if record is None:
            migrated = re.fullmatch(
                r"(?P<prefix>.*/HiddenThis/)AnonReceiver_(?P<address>[0-9A-Fa-f]+)",
                specification,
            )
            if migrated is not None:
                candidate = (
                    migrated.group("prefix") + "RecoveredReceiver_" +
                    migrated.group("address").upper()
                )
                if candidate in self.type_emitter.by_path:
                    specification = candidate
                    record = self.type_emitter.by_path[candidate]
        if record is None:
            return None
        result = self.type_emitter.type_name(specification)
        return result + (" *" * pointer_depth)


    def _repair_commuted_byte_subscripts(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
    ) -> str:
        """Restore pointer/index order for an exact byte-address addition.

        x86 p-code represents ``bytePointer + byteOffset`` as commutative
        INT_ADD.  With a reused Listing local Ghidra can print the equivalent
        but ill-formed ``offset[(int)bytePointer]``.  Swapping the operands is
        exact only for a one-byte pointee; the helper retains the target's
        32-bit machine-word interpretation under a 64-bit host compiler.
        """
        assert self.type_emitter is not None
        declared = self._declared_types(function, body)
        pattern = re.compile(
            r"\b(?P<base>[A-Za-z_][A-Za-z0-9_]*)\s*"
            r"\[\s*\(\s*(?:int|uint|undefined4)\s*\)\s*"
            r"(?P<pointer>[A-Za-z_][A-Za-z0-9_]*)\s*\]"
        )
        edits: list[tuple[int, int, str]] = []
        for match in pattern.finditer(code_mask(body)):
            base = match.group("base")
            pointer = match.group("pointer")
            pointer_display = declared.get(pointer)
            base_display = declared.get(base)
            if not pointer_display or not base_display:
                continue
            pointee = self.type_emitter.display_pointee_type(pointer_display)
            if re.sub(r"\s+", "", pointee or "") not in {
                    "char", "byte", "uchar", "undefined", "undefined1"}:
                continue
            if not (
                self.type_emitter.display_machine_word_scalar(base_display) or
                self.type_emitter.display_pointer_kind(base_display) is not None
            ):
                continue
            replacement = (
                f"{pointer}[st::machine_word_boundary_cast<uint>({base})]"
            )
            edits.append((match.start(), match.end(), replacement))
            self.issues.append(Issue(
                "commuted_byte_subscript",
                f"{base}[(int){pointer}] -> exact byte-pointer plus machine-word offset",
                address,
            ))
        for start, end, replacement in reversed(edits):
            body = body[:start] + replacement + body[end:]
        if edits:
            self.stats["commuted_byte_subscript_repairs"] += len(edits)
        return body


    def _repair_grid_index_boundaries(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
    ) -> str:
        """Keep pointer-typed SSA lifetimes out of the grid helper template.

        ``STGridAt3D`` is an exact affine-address presentation helper whose
        three coordinates are x86 machine-word values.  A Listing local may
        nevertheless retain an unrelated pointer type from another lifetime;
        passing that value directly defers the error into the shared template
        and loses the stable function address.  Apply the ordinary exact
        pointer-to-word boundary at the callsite and nowhere else.
        """
        declared = self._declared_types(function, body)
        pattern = re.compile(r"\bSTGridAt3D\s*\(")
        masked = code_mask(body)
        edits: list[tuple[int, int, str, str]] = []
        for match in pattern.finditer(masked):
            opening = masked.find("(", match.start(), match.end())
            parsed = call_argument_spans(masked, opening, body)
            if parsed is None:
                continue
            spans, _ = parsed
            if len(spans) != 4:
                continue
            for ordinal, (start, end) in enumerate(spans[1:], 1):
                source = self._boundary_expression(body[start:end], declared)
                if source is None or not source.kind.endswith("_pointer"):
                    continue
                converted = self._boundary_replacement(
                    "int", source, body[start:end]
                )
                if converted is None:
                    continue
                replacement, transition = converted
                edits.append((
                    start, end, replacement,
                    f"coordinate {ordinal}: {transition}",
                ))
        for start, end, replacement, detail in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
            self.issues.append(Issue(
                "grid_index_word_boundary", detail, address
            ))
        self.stats["grid_index_word_boundaries"] += len(edits)
        return body


    def _repair_message_arg_facets(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
    ) -> str:
        """Replace invalid C union casts with one exact STMessageArg facet.

        STMessageArg is a four-byte discriminator-dependent union.  C permits
        scalar-to-union casts which C++ rejects, but selecting the physical
        pointer, signed-word, or unsigned/raw-word member is source-compatible
        and does not claim one meaning for every message ID.
        """
        assert self.type_emitter is not None
        declared = self._declared_types(function, body)
        pattern = re.compile(
            r"\(\s*STMessageArg\s*\)\s*"
            r"(?P<expression>"
            r"(?:nullptr|-?0x[0-9A-Fa-f]+|-?[0-9]+|"
            r"[A-Za-z_][A-Za-z0-9_]*)"
            r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*|\[[^\]\r\n]+\])*)"
        )
        repairs: Counter[str] = Counter()

        def replacement(match: re.Match[str]) -> str:
            expression = match.group("expression")
            source = self._boundary_expression(expression, declared)
            if source is not None and source.kind.endswith("_pointer"):
                repairs["ptr"] += 1
                return f"st::message_arg_pointer({expression})"
            display = "" if source is None else re.sub(
                r"\s+", "", source.display_type
            ).lower()
            if (re.fullmatch(r"(?:signed)?(?:char|short|int|long|longlong)", display) or
                    re.fullmatch(r"int(?:8|16|32)_t", display) or
                    expression.startswith("-")):
                repairs["i32"] += 1
                return (
                    "st::message_arg_i32(static_cast<int32_t>(" +
                    expression + "))"
                )
            repairs["u32"] += 1
            return (
                "st::message_arg_u32(static_cast<uint32_t>(" +
                expression + "))"
            )

        rewritten, count = pattern.subn(replacement, body)
        if count:
            detail = ", ".join(
                f"{facet}={repairs[facet]}" for facet in sorted(repairs)
            )
            self.issues.append(Issue(
                "message_arg_exact_facet",
                f"{count} scalar/pointer union construction(s): {detail}",
                address,
            ))
        self.stats["message_arg_exact_facets"] += count
        return rewritten


    def _repair_message_arg_pointer_views(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
    ) -> str:
        """Select the pointer facet when a message word is dereferenced.

        ``STMessageArg`` deliberately remains an ID-dependent four-byte union.
        Ghidra can copy it through the integer facet and later print
        ``*arg.i32`` or ``*(T *)(arg.u32 + offset)``.  The dereference itself is
        exact evidence that this one use consumes the pointer facet; it is not
        evidence that every message with the same envelope carries a pointer.
        """
        assert self.type_emitter is not None
        declared = self._declared_types(function, body)
        expression = (
            r"[A-Za-z_][A-Za-z0-9_]*"
            r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*|\[[^\]\r\n]+\])*"
        )
        edits: list[tuple[int, int, str, str]] = []
        offset_view = re.compile(
            rf"\*\s*\(\s*(?P<target>(?:const\s+)?[A-Za-z_]"
            rf"[A-Za-z0-9_:]*(?:\s*\*+)?)\s*\)\s*\(\s*"
            rf"(?P<arg>{expression})\.u32\s*\+\s*"
            rf"(?P<offset>-?(?:0x[0-9A-Fa-f]+|[0-9]+))\s*\)"
        )
        for match in offset_view.finditer(code_mask(body)):
            arg = body[match.start("arg"):match.end("arg")]
            if self._simple_expression_display(arg, declared) != "STMessageArg":
                continue
            target_display = re.sub(
                r"\s+", " ", match.group("target")
            ).strip()
            value_display = self.type_emitter.display_pointee_type(target_display)
            target_type = self.type_emitter.display_type_expression(target_display)
            if value_display is None or target_type is None:
                continue
            offset = match.group("offset")
            edits.append((
                match.start(), match.end(),
                f"*reinterpret_cast<{target_type}>("
                f"reinterpret_cast<byte *>({arg}.ptr) + {offset})",
                f"{arg}.u32+{offset} dereferenced through STMessageArg.ptr",
            ))

        direct = re.compile(
            rf"\*\s*(?P<arg>{expression})\.i32\b"
        )
        for match in direct.finditer(code_mask(body)):
            if any(match.start() < old_end and match.end() > old_start
                   for old_start, old_end, _, _ in edits):
                continue
            arg = body[match.start("arg"):match.end("arg")]
            if self._simple_expression_display(arg, declared) != "STMessageArg":
                continue
            edits.append((
                match.start(), match.end(),
                f"*static_cast<int *>({arg}.ptr)",
                f"{arg}.i32 dereferenced through STMessageArg.ptr",
            ))
        for start, end, replacement, detail in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
            self.issues.append(Issue(
                "message_arg_pointer_view", detail, address
            ))
        self.stats["message_arg_pointer_views"] += len(edits)
        return body


    def _repair_exact_storage_casts(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
    ) -> str:
        """Translate C aggregate casts into explicit equal-width storage views.

        Ghidra emits C casts both for a four-byte union facet and for equal-size
        POD records such as the Winsock ``in_addr`` transport.  Neither form is
        a C++ conversion.  The datatype graph already proves both exact widths,
        so select a named scalar member when one exists, otherwise use a
        byte-preserving bit copy.  This is source assembly only and never merges
        the two recovered datatype identities.
        """
        assert self.type_emitter is not None
        declared = self._declared_types(function, body)
        operand = (
            r"[A-Za-z_][A-Za-z0-9_]*"
            r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*|\[[^\]\r\n]+\])*"
        )
        grouped_operand = (
            r"\([^(),;\r\n]+\)"
            r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*|\[[^\]\r\n]+\])+"
        )
        pattern = re.compile(
            rf"\(\s*(?P<target>(?:const\s+)?[A-Za-z_]"
            rf"[A-Za-z0-9_:]*)\s*\)\s*(?P<value>{grouped_operand}|{operand}|"
            rf"-?(?:0x[0-9A-Fa-f]+|[0-9]+))"
        )
        edits: list[tuple[int, int, str, str]] = []
        for match in pattern.finditer(code_mask(body)):
            target = match.group("target").strip()
            value_text = body[match.start("value"):match.end("value")]
            target_type = self.type_emitter.display_type_expression(target)
            if target_type is None:
                continue
            if re.fullmatch(r"-?(?:0x[0-9A-Fa-f]+|[0-9]+)", value_text):
                target_length = self.type_emitter.display_record_length(target)
                literal_storage = {
                    1: "uint8_t", 2: "uint16_t", 4: "uint32_t",
                    8: "uint64_t",
                }.get(target_length or 0)
                if literal_storage is not None:
                    edits.append((
                        match.start(), match.end(),
                        f"st::storage_bit_cast<{target_type}>("
                        f"static_cast<{literal_storage}>({value_text}))",
                        f"{target_length}-byte literal storage -> {target}",
                    ))
                continue
            source_display = self._simple_expression_display(
                value_text, declared, allow_record_name_fallback=True
            )
            if source_display is None:
                continue
            source = self._boundary_value_for_display(source_display)
            if source.kind == "four_byte_record" and \
                    self.type_emitter.display_machine_word_scalar(target):
                member = f"({value_text}).{source.storage_member}"
                replacement = member if re.fullmatch(
                    r"(?:undefined4|dword|uint|uint32_t)",
                    re.sub(r"\s+", "", target_type),
                ) else f"static_cast<{target_type}>({member})"
                edits.append((
                    match.start(), match.end(), replacement,
                    f"{source_display}.{source.storage_member} -> {target}",
                ))
                continue
            target_length = self.type_emitter.display_record_length(target)
            source_length = self.type_emitter.display_storage_length(source_display)
            if (target_length is None or source_length is None or
                    target_length <= 0 or target_length != source_length or
                    self.type_emitter.display_pointer_kind(source_display) is not None):
                continue
            replacement = (
                f"st::storage_bit_cast<{target_type}>({value_text})"
            )
            edits.append((
                match.start(), match.end(), replacement,
                f"equal-width POD storage {source_display} -> {target}",
            ))
        masked = code_mask(body)
        grouped_cast = re.compile(
            r"\(\s*(?P<target>(?:const\s+)?[A-Za-z_]"
            r"[A-Za-z0-9_:]*)\s*\)\s*(?P<open>\()"
        )
        for match in grouped_cast.finditer(masked):
            opening = match.start("open")
            closing = self._matching_delimiter(masked, opening, "(", ")")
            if closing is None:
                continue
            # In ``(uint)(record).member`` the postfix member belongs to the
            # complete cast operand.  Consume that exact postfix chain so the
            # storage helper wraps the member value, never the enclosing
            # record.  This also covers nested Winsock aggregate facets which
            # are too rich for the intentionally small first-pass regex.
            value_end = closing + 1
            postfix = re.match(
                r"(?:[ \t]*(?:(?:\.|->)[ \t]*"
                r"[A-Za-z_][A-Za-z0-9_]*|\[[^\]\r\n]+\]))*",
                masked[value_end:],
            )
            if postfix is not None:
                value_end += postfix.end()
            if any(match.start() < old_end and value_end > old_start
                    for old_start, old_end, _, _ in edits):
                continue
            target = match.group("target").strip()
            target_type = self.type_emitter.display_type_expression(target)
            target_length = self.type_emitter.display_record_length(target)
            target_scalar_width = self.type_emitter.display_integer_scalar_width(
                target
            )
            if (target_type is None or
                    target_length != 4 and target_scalar_width != 4):
                continue
            value_text = body[opening:value_end].strip()
            render_value = value_text
            while render_value.startswith("("):
                render_closing = self._matching_delimiter(
                    render_value, 0, "(", ")"
                )
                if render_closing != len(render_value) - 1:
                    break
                render_value = render_value[1:render_closing].strip()
            source_display = self._simple_expression_display(
                value_text, declared, allow_record_name_fallback=True
            )
            source = (
                self._boundary_value_for_display(source_display)
                if source_display is not None else
                self._boundary_expression(value_text, declared)
            )
            if source is None:
                # Ghidra's explicit cast to one exact four-byte record is
                # sufficient to identify the destination representation even
                # when a nested CONCAT/arithmetic expression is too rich for
                # the deliberately small boundary parser.  Restrict this
                # fallback to side-effect-free scalar syntax so a call,
                # assignment, comma expression, or conditional is never
                # hidden inside a storage helper.
                safe_value = code_mask(value_text)
                calls = re.findall(
                    r"\b([A-Za-z_][A-Za-z0-9_]*)\s*\(", safe_value
                )
                safe_calls = all(
                    re.fullmatch(r"CONCAT[1-8][1-8]", name)
                    for name in calls
                )
                if (target_length == 4 and
                        safe_calls and
                        re.fullmatch(
                            r"[\s,+\-*/%<>&|^~().\[\]0-9A-Za-z_]+",
                            safe_value,
                        ) and
                        not re.search(r"(?<![=!<>])=(?!=)", safe_value)):
                    edits.append((
                        match.start(), value_end,
                        f"st::storage_bit_cast<{target_type}>("
                        f"static_cast<uint32_t>({render_value}))",
                        f"four-byte arithmetic storage -> {target}",
                    ))
                continue
            if source.kind.endswith("_pointer"):
                continue
            if source.kind == "four_byte_record" and target_scalar_width == 4:
                edits.append((
                    match.start(), value_end,
                    f"st::storage_bit_cast<{target_type}>({render_value})",
                    f"four-byte POD storage {source.display_type} -> {target}",
                ))
                continue
            source_record_length = self.type_emitter.display_record_length(
                source.display_type
            )
            if (target_length is not None and
                    source_record_length == target_length and
                    not source.kind.endswith("_pointer")):
                edits.append((
                    match.start(), value_end,
                    f"st::storage_bit_cast<{target_type}>({render_value})",
                    f"equal-width POD storage {source.display_type} -> {target}",
                ))
                continue
            if (target_scalar_width == 4 and
                    source_record_length is not None and
                    source_record_length > target_scalar_width):
                # Ghidra's C printer uses ``(uint32_t)(record)`` for the low
                # machine word of a wider packed local.  C++ cannot convert a
                # record to an integer, and bit-casting the complete record is
                # impossible when its extent is larger than the destination.
                # Preserve the exact little-endian storage operation instead
                # of guessing a semantic member or truncating the datatype.
                edits.append((
                    match.start(), value_end,
                    f"static_cast<{target_type}>(STPiece<0,4>({render_value}))",
                    f"low four-byte POD view {source.display_type} -> {target}",
                ))
                continue
            source_width = self.type_emitter.display_integer_scalar_width(
                source.display_type
            )
            if source_width is None or source_width > 4:
                continue
            replacement = (
                f"st::storage_bit_cast<{target_type}>("
                f"static_cast<uint32_t>({render_value}))"
            )
            edits.append((
                match.start(), value_end, replacement,
                f"four-byte arithmetic storage {source.display_type} -> {target}",
            ))
        for start, end, replacement, detail in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
            self.issues.append(Issue(
                "exact_storage_bit_cast", detail, address
            ))
        self.stats["exact_storage_bit_casts"] += len(edits)
        return body


    def _repair_cancelled_unary_negation(self, address: str, body: str) -> str:
        """Fold Ghidra's ``--(rvalue)`` spelling for two x87 FCHS operations.

        Prefix decrement is impossible on an arithmetic rvalue in both C and
        C++.  In this corpus the only emitted instances are the decompiler's
        tokenization of two consecutive unary negations.  Require a complete
        parenthesized expression with an arithmetic operator so a real
        ``--(lvalue)`` can never be touched.
        """
        masked = code_mask(body)
        edits: list[tuple[int, int]] = []
        for match in re.finditer(r"--(?P<open>\()", masked):
            opening = match.start("open")
            closing = self._matching_delimiter(masked, opening, "(", ")")
            if closing is None:
                continue
            expression = masked[opening + 1:closing]
            if not re.search(r"[+\-*/]", expression):
                continue
            edits.append((match.start(), opening))
        for start, end in reversed(edits):
            body = body[:start] + body[end:]
            self.issues.append(Issue(
                "cancelled_unary_negation", "two unary negations cancel", address
            ))
        self.stats["cancelled_unary_negations"] += len(edits)
        return body


    def _repair_raw_global_pointer_uses(
        self, address: str, function: Mapping[str, Any], body: str
    ) -> str:
        """Make unresolved four-byte global pointer storage expressible.

        This does not promote the global in Ghidra.  It is an exact ILP32
        storage view at the use site and leaves the address in the stable audit
        queue until producer/consumer evidence proves a persistent pointee.
        """
        assert self.type_emitter is not None
        # This is only a lexical index, not a type-result cache. Recheck the
        # complete mapping so even an in-place same-size edit invalidates it;
        # dict equality runs in C instead of scanning 100k+ names through each
        # function body. Unusual non-identifier spellings retain literal search.
        cached = getattr(self, "_global_pointer_search_index", None)
        if cached is None or cached[0] != self.global_display_types:
            snapshot = dict(self.global_display_types)
            cached = (snapshot, tuple(name for name in snapshot
                                      if not IDENTIFIER_RE.fullmatch(name)))
            self._global_pointer_search_index = cached
        tokens = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", body))
        tokens.update(name[1:] for name in tuple(tokens) if name.startswith("_DAT_"))
        present = self.global_display_types.keys() & tokens
        present.update(name for name in cached[1] if name in body)
        generic_globals = {
            name: self.global_display_types[name] for name in sorted(present)
            if self.type_emitter.display_machine_word_scalar(self.global_display_types[name])
        }
        # Ghidra prefixes one underscore when a label overlaps another image
        # datum.  It is still the same exported machine-word storage identity.
        for name, display in tuple(generic_globals.items()):
            if name.startswith("DAT_"):
                generic_globals.setdefault("_" + name, display)
        if not generic_globals:
            # Preserve the old zero-valued metric even when this particular
            # body contains none of the image's generic global words.
            if any(self.type_emitter.display_machine_word_scalar(display)
                   for display in self.global_display_types.values()):
                self.stats["global_pointer_storage_views"] += 0
            return body
        names = "|".join(sorted(map(re.escape, generic_globals), key=len,
                                  reverse=True))
        masked = code_mask(body)
        edits: list[tuple[int, int, str, str]] = []
        callback = re.compile(
            rf"\(\s*\*\s*(?P<name>{names})\s*\)(?=\s*\()"
        )
        for match in callback.finditer(masked):
            name = match.group("name")
            edits.append((
                match.start(), match.end(),
                f"(*st::storage_bit_cast<code *>({name}))",
                f"callback stored in unresolved global {name}",
            ))

        # A neutral global word can have one exact consumer-local pointer view
        # even while the corpus lacks enough producer/caller evidence to mutate
        # the Program datum.  Recover that view only from an assignment into an
        # already declared pointer local.  Every such assignment in this body
        # must agree; the view remains use-site-only and therefore cannot merge
        # records or assert a public global type.
        declared = self._declared_types(function, body)
        candidate_views: dict[str, set[str]] = defaultdict(set)
        assignment = re.compile(
            rf"(?m)^\s*(?P<local>[A-Za-z_][A-Za-z0-9_]*)\s*=\s*"
            rf"(?P<global>{names})\b"
            rf"(?P<tail>\s*[+-]\s*[^;\r\n]+)?\s*;"
        )
        for match in assignment.finditer(masked):
            display = declared.get(match.group("local"))
            if not display or self.type_emitter.display_pointer_kind(display) is None:
                continue
            if self.type_emitter.display_is_void_pointer(display):
                continue
            if self.type_emitter.display_type_expression(display) is None:
                continue
            candidate_views[match.group("global")].add(display)

        global_assignment = re.compile(
            rf"(?m)^\s*(?P<global>{names})\s*=\s*"
            rf"(?P<rhs>[^;\r\n]+)\s*;"
        )
        for match in global_assignment.finditer(masked):
            rhs = body[match.start("rhs"):match.end("rhs")].strip()
            source = self._boundary_expression(rhs, declared)
            if (source is None or source.kind == "null_pointer" or
                    not source.kind.endswith("_pointer")):
                continue
            if self.type_emitter.display_is_void_pointer(source.display_type):
                continue
            if self.type_emitter.display_type_expression(
                    source.display_type) is None:
                continue
            candidate_views[match.group("global")].add(source.display_type)

        for name, displays in sorted(candidate_views.items()):
            if len(displays) != 1:
                continue
            display = next(iter(displays))
            type_expression = self.type_emitter.display_type_expression(display)
            if type_expression is None:
                continue
            view = f"st::storage_bit_cast<{type_expression}>({name})"
            claimed: list[tuple[int, int, str]] = []

            field_projection = re.compile(
                rf"\*\s*\(\s*(?P<cast>(?:const\s+)?[A-Za-z_]"
                rf"[A-Za-z0-9_:]*(?:\s*\*+)?)\s*\)\s*&\s*"
                rf"{re.escape(name)}\s*->\s*field_(?:0x)?"
                rf"(?P<offset>[0-9A-Fa-f]+)"
            )
            for match in field_projection.finditer(masked):
                value_display = self.type_emitter.display_pointee_type(
                    re.sub(r"\s+", " ", match.group("cast")).strip()
                )
                value_type = None if value_display is None else \
                    self.type_emitter.display_type_expression(value_display)
                if value_type is None:
                    continue
                claimed.append((
                    match.start(), match.end(),
                    f"STField<{value_type}>({view},0x{int(match.group('offset'), 16):X})",
                ))
            use_patterns = (
                re.compile(
                    rf"\b{re.escape(name)}\b(?=\s*->\s*"
                    rf"(?P<member>[A-Za-z_][A-Za-z0-9_]*))"
                ),
                re.compile(rf"(?P<star>\*)\s*{re.escape(name)}\b"),
            )
            for index, use_pattern in enumerate(use_patterns):
                for match in use_pattern.finditer(masked):
                    start, end = match.span()
                    if any(start < old_end and end > old_start
                           for old_start, old_end, _ in claimed):
                        continue
                    if index == 0:
                        member = match.group("member")
                        if self.type_emitter.display_member_type(
                                display, member, True, False) is None:
                            continue
                        replacement = view
                    else:
                        # Preserve the unary dereference outside the inserted
                        # pointer view.  Multiplication is excluded because the
                        # token immediately following '*' is an exact global
                        # identifier and this pass runs only after declarations.
                        replacement = "*" + view
                    claimed.append((start, end, replacement))
            for start, end, replacement in claimed:
                edits.append((
                    start, end, replacement,
                    f"unique consumer-local {display} view of {name}",
                ))
        for start, end, replacement, detail in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
            self.issues.append(Issue("global_pointer_storage_view", detail, address))
        self.stats["global_pointer_storage_views"] += len(edits)
        return body


    def _repair_exact_return_boundaries(
        self, address: str, function: Mapping[str, Any], body: str
    ) -> str:
        """Apply the same exact storage conversion to a return boundary."""
        target_display = self._function_result_type(function)
        if not target_display or target_display == "void":
            return body
        declared = self._declared_types(function, body)
        masked = code_mask(body)
        pattern = re.compile(r"\breturn[ \t]+(?P<value>[^;\r\n]+)(?P<semi>;)")
        edits: list[tuple[int, int, str, str]] = []
        for match in pattern.finditer(masked):
            expression = body[match.start("value"):match.end("value")]
            source = self._boundary_expression(expression, declared)
            if source is None:
                continue
            converted = self._boundary_replacement(
                target_display, source, expression
            )
            if converted is None:
                continue
            replacement, transition = converted
            edits.append((match.start("value"), match.end("value"), replacement,
                          f"return: {transition}"))
        for start, end, replacement, detail in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
            self.issues.append(Issue("exact_return_boundary", detail, address))
        self.stats["exact_return_boundaries"] += len(edits)
        return body


    def _repair_pointer_float_storage_views(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
    ) -> str:
        """Expose exact 32-bit pointer/float SSA storage reuse to C++.

        Ghidra can keep one Listing local pointer-typed after the compiler has
        reused the same four bytes as an x87 ``float`` value (or conversely).
        C accepted the resulting casts as representation conversions; C++ does
        not.  A byte-preserving four-byte view is the only fact available here:
        it neither changes the Program datatype nor claims a numeric
        pointer/float conversion.
        """
        assert self.type_emitter is not None
        declared = self._declared_types(function, body)
        simple = (
            r"[A-Za-z_][A-Za-z0-9_]*"
            r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*|\[[^\]\r\n]+\])*"
        )
        masked = code_mask(body)
        edits: list[tuple[int, int, str, str]] = []

        pointer_to_float = re.compile(
            rf"\(\s*float\s*\)\s*(?P<value>{simple})"
        )
        for match in pointer_to_float.finditer(masked):
            if masked[match.end():].lstrip().startswith("("):
                continue
            value_text = body[match.start("value"):match.end("value")]
            value = self._boundary_expression(value_text, declared)
            if value is None or not value.kind.endswith("_pointer"):
                continue
            edits.append((
                match.start(), match.end(),
                f"st::storage_bit_cast<float>({value_text})",
                f"pointer bits {value.display_type} -> float",
            ))

        float_to_pointer = re.compile(
            rf"\(\s*(?P<target>(?:const\s+)?[A-Za-z_]"
            rf"[A-Za-z0-9_:]*\s*\*+)\s*\)\s*(?P<value>{simple})"
        )
        for match in float_to_pointer.finditer(masked):
            if any(match.start() < end and match.end() > start
                    for start, end, _, _ in edits):
                continue
            value_text = body[match.start("value"):match.end("value")]
            value_display = self._simple_expression_display(
                value_text, declared, allow_record_name_fallback=True
            )
            if re.sub(r"\s+", "", value_display or "") != "float":
                continue
            target = match.group("target").strip()
            target_type = self.type_emitter.display_type_expression(target)
            if target_type is None or self.type_emitter.display_pointer_kind(
                    target) is None:
                continue
            edits.append((
                match.start(), match.end(),
                f"st::storage_bit_cast<{target_type}>({value_text})",
                f"float bits -> pointer storage {target}",
            ))

        # A complete parenthesized float expression may occupy the same four
        # physical bytes as a later pointer lifetime.  The simple matcher above
        # deliberately cannot consume arithmetic.  Accept it only when every
        # identifier/member leaf is independently typed as float and the
        # expression contains no call, assignment, comma, or conditional.
        pointer_cast = re.compile(
            r"\(\s*(?P<target>(?:const\s+)?[A-Za-z_]"
            r"[A-Za-z0-9_:]*\s*\*+)\s*\)\s*\("
        )
        for match in pointer_cast.finditer(masked):
            if any(match.start() < end and match.end() > start
                    for start, end, _, _ in edits):
                continue
            opening = masked.rfind("(", match.start(), match.end())
            closing = self._matching_delimiter(masked, opening, "(", ")")
            if closing is None:
                continue
            expression = body[opening + 1:closing].strip()
            if not re.fullmatch(r"[\s+\-*/().0-9A-Za-z_>]+", expression) or \
                    re.search(r"\b[A-Za-z_][A-Za-z0-9_]*\s*\(", expression):
                continue
            leaves = re.findall(
                r"[A-Za-z_][A-Za-z0-9_]*"
                r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*)*",
                expression,
            )
            if not leaves:
                continue
            displays = [
                self._simple_expression_display(
                    leaf, declared, allow_record_name_fallback=True
                )
                for leaf in leaves
            ]
            if any(re.sub(r"\s+", "", display or "") not in
                   {"float", "double", "float10"} for display in displays):
                continue
            target = match.group("target").strip()
            target_type = self.type_emitter.display_type_expression(target)
            if target_type is None or self.type_emitter.display_pointer_kind(
                    target) is None:
                continue
            edits.append((
                match.start(), closing + 1,
                f"st::storage_bit_cast<{target_type}>(static_cast<float>("
                f"{expression}))",
                f"four-byte floating expression -> pointer storage {target}",
            ))

        # STPiece<0,4> is the exact little-endian four-byte view of an
        # overlapping aggregate.  Its proxy is not itself a pointer and a C
        # cast therefore fails in C++; first materialize the proven word, then
        # expose the address-valued lifetime.  Other offsets/widths stay raw.
        piece_to_pointer = re.compile(
            r"\(\s*(?P<target>(?:const\s+)?[A-Za-z_]"
            r"[A-Za-z0-9_:]*\s*\*+)\s*\)\s*"
            r"(?P<piece>STPiece\s*<\s*0\s*,\s*4\s*>\s*\([^;\r\n]+?\))"
        )
        for match in piece_to_pointer.finditer(masked):
            if any(match.start() < end and match.end() > start
                    for start, end, _, _ in edits):
                continue
            target = match.group("target").strip()
            target_type = self.type_emitter.display_type_expression(target)
            if target_type is None or self.type_emitter.display_pointer_kind(
                    target) is None:
                continue
            piece = body[match.start("piece"):match.end("piece")]
            edits.append((
                match.start(), match.end(),
                f"reinterpret_cast<{target_type}>(static_cast<uintptr_t>("
                f"static_cast<uint32_t>({piece})))",
                f"exact low-word aggregate piece -> pointer storage {target}",
            ))

        for start, end, replacement, detail in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
            self.issues.append(Issue(
                "exact_pointer_float_storage_view", detail, address
            ))
        self.stats["exact_pointer_float_storage_views"] += len(edits)
        return body


    def _materialize_opaque_decompiler_storage(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
    ) -> str:
        """Make unresolved High/p-code storage explicit instead of undeclared.

        Low-address ``uRam``/``pARam`` tokens, ``unique0x`` and synthetic
        register names are not recovered globals.  They describe storage which
        Ghidra could not attach to a Listing symbol.  A deterministic local
        keeps the source parseable while an audit row preserves the unresolved
        recovery obligation; no owner or semantic field is invented.
        """
        masked = code_mask(body)
        declared = self._declared_types(function, body)
        names = sorted({
            match.group("name")
            for match in OPAQUE_DECOMPILER_STORAGE_RE.finditer(masked)
            if match.group("name") not in declared
        })
        if not names:
            return body
        replacements: dict[str, str] = {
            name: safe_identifier("st_unresolved_" + name, "storage")
            for name in names
        }
        declarations: list[str] = []
        for name in names:
            display = ""
            assignment = re.compile(
                rf"(?m)^\s*(?P<lhs>[A-Za-z_][A-Za-z0-9_]*"
                rf"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*)*)\s*=\s*"
                rf"{re.escape(name)}\s*;"
            )
            candidates = {
                self._simple_expression_display(
                    match.group("lhs"), declared, allow_record_name_fallback=True
                ) or ""
                for match in assignment.finditer(masked)
            } - {""}
            pointer_candidates = {
                candidate for candidate in candidates
                if self.type_emitter.display_pointer_kind(candidate) is not None
            }
            if len(pointer_candidates) == 1:
                display = next(iter(pointer_candidates))
            elif name.startswith(("puRam", "ppuRam")):
                display = "undefined4 *"
            elif name.startswith("p"):
                display = "void *"
            elif name.startswith("fRam"):
                display = "float"
            elif name.startswith("unique"):
                rhs = re.search(
                    rf"(?m)^\s*{re.escape(name)}\s*=\s*(?P<rhs>[^;]+);",
                    masked,
                )
                display = (
                    "float" if rhs and re.search(
                        r"\b(?:float|double|fVar|DAT_008074(?:20|24))\b",
                        rhs.group("rhs"),
                    ) else "undefined4"
                )
            else:
                display = "undefined4"
            declarations.append(
                f"  {display} {replacements[name]}{{}};\n"
            )
            self.issues.append(Issue(
                "opaque_decompiler_storage",
                f"{name} -> {replacements[name]}: unresolved {display} storage view",
                address,
            ))

        def rewrite(piece: str) -> str:
            return OPAQUE_DECOMPILER_STORAGE_RE.sub(
                lambda match: replacements.get(
                    match.group("name"), match.group("name")
                ),
                piece,
            )

        body = transform_code(body, rewrite)
        opening = code_mask(body).find("{")
        if opening < 0:
            return body
        body = body[:opening + 1] + "\n" + "".join(declarations) + body[opening + 1:]
        self.stats["opaque_decompiler_storage_materializations"] += len(names)
        return body


    def _repair_exact_machine_lifetime_call_views(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
    ) -> str:
        """Expose exact unpersistable call-argument lifetimes per use.

        ``STLocalLifetimeAnalyzer`` can prove the type consumed by one CALL
        operand even when Ghidra cannot attach a distinct HighSymbol to that
        SSA lifetime.  This source-only view is allowed only when the complete
        address-stable proposal family and the complete generated call family
        agree.  It never types a whole local and never infers a semantic class.
        """
        rows = self.local_lifetime_call_views.get(address, ())
        if not rows:
            return body

        grouped: dict[tuple[str, int, str], list[dict[str, str]]] = defaultdict(list)
        for row in rows:
            grouped[(
                str(row["direct_target_address"]).upper(),
                int(row["anchor_operand"]),
                str(row["proposed_type"]),
            )].append(row)

        masked = code_mask(body)
        declared_types = self._declared_types(function, body)
        edits: list[tuple[int, int, str, str]] = []
        for (target, operand, proposed), family in sorted(grouped.items()):
            anchors = {
                f"{str(row['anchor_address']).upper()}:t{row['anchor_time']}"
                for row in family
            }
            names = {str(row["original_name"]) for row in family}
            current_types = {str(row["expected_current_type"]) for row in family}
            current_displays = {
                re.sub(r"\s+", "", self._proposal_display_type(value))
                for value in current_types
            }
            exact_candidates: list[tuple[int, int, str, str, bool]] = []
            typed_candidates: list[tuple[int, int, str, str, bool]] = []
            proposed_candidates: list[tuple[int, int, str, str, bool]] = []
            proposed_display = re.sub(
                r"\s+", "", self._proposal_display_type(proposed)
            )
            call_pattern = re.compile(rf"\bst::fn_{re.escape(target)}\s*\(")
            for match in call_pattern.finditer(masked):
                opening = masked.find("(", match.start(), match.end())
                parsed = call_argument_spans(masked, opening, body)
                if parsed is None or operand >= len(parsed[0]):
                    continue
                start, end = parsed[0][operand]
                view = self._boundary_local_view(body[start:end])
                if view is None:
                    continue
                name, value = view
                declared = re.sub(
                    r"\s+", "", declared_types.get(name, "")
                )
                if name in names:
                    exact_candidates.append(
                        (start, end, name, value, declared == proposed_display)
                    )
                elif declared in current_displays:
                    typed_candidates.append(
                        (start, end, name, value, declared == proposed_display)
                    )
                elif declared == proposed_display:
                    # The accepted decompile may already have separated the
                    # post-definition lifetime into a correctly typed source
                    # local even though the corresponding HighSymbol still
                    # carries the entry domain.  A complete closed call family
                    # is sufficient to record that exact source view; do not
                    # add a redundant cast or mutate the persistent local.
                    proposed_candidates.append(
                        (start, end, name, value, True)
                    )

            candidates = (
                exact_candidates or typed_candidates or proposed_candidates
            )

            # Source order is not machine identity.  Accept only a closed set:
            # every unique p-code CALL anchor has exactly one corresponding
            # generated call argument, and there are no extra candidates.
            if len(candidates) != len(anchors) or not candidates:
                continue
            display = self._proposal_display_type(proposed)
            proposed_pointer = proposed.startswith("pointer:")
            floating_view = (
                proposed in {"/float", "/double", "/float10"} or
                any(value in {"/float", "/double", "/float10"}
                    for value in current_types)
            )
            replacements: list[tuple[int, int, str]] = []
            for start, end, name, value, already_proposed in candidates:
                if already_proposed:
                    replacement = body[start:end]
                elif proposed_pointer:
                    replacement = f"st::storage_bit_cast<{display}>({value})"
                elif floating_view:
                    replacement = f"st::storage_bit_cast<{display}>({value})"
                else:
                    replacement = (
                        f"st::machine_word_boundary_cast<{display}>({value})"
                    )
                replacements.append((start, end, replacement))
            detail = (
                f"anchors={','.join(sorted(anchors))}; target={target}; "
                f"operand={operand}; locals={','.join(sorted(names))}; "
                f"transition={','.join(sorted(current_types))} -> {proposed}"
            )
            for start, end, replacement in replacements:
                edits.append((start, end, replacement, detail))

        claimed: list[tuple[int, int]] = []
        for start, end, _replacement, _detail in sorted(edits):
            if any(start < prior_end and prior_start < end
                   for prior_start, prior_end in claimed):
                raise GenerationError(
                    f"{address}: overlapping exact machine-lifetime call views"
                )
            claimed.append((start, end))
        for start, end, replacement, detail in sorted(edits, reverse=True):
            if body[start:end] != replacement:
                body = body[:start] + replacement + body[end:]
            self.issues.append(Issue(
                "exact_machine_lifetime_call_view", detail, address
            ))
        self.stats["exact_machine_lifetime_call_views"] += len(edits)
        return body


    def _repair_pcode_intrinsics(self, address: str, body: str) -> str:
        """Route Ghidra's CPUID p-code spellings through one declared boundary."""
        pattern = re.compile(r"\bcpuid_[A-Za-z0-9_]+_info(?=\s*\()")
        rewritten, count = pattern.subn("st::pcode_cpuid_info", body)
        if count:
            self.issues.append(Issue(
                "pcode_intrinsic_boundary",
                f"{count} CPUID p-code intrinsic call(s) require runtime implementation",
                address,
            ))
        self.stats["pcode_intrinsic_boundaries"] += count
        return rewritten


    def _materialize_tagged_lifetimes(self, address: str, body: str) -> str:
        """Declare Ghidra synthetic stack lifetimes with proven lexical scope.

        `_param_N`/`_local_N` are Ghidra spellings for the post-write half of a
        reused physical stack slot.  They have no declaration in the emitted
        body.  Turning their first exact assignment into `auto` is
        type-neutral and preserves its RHS type, but is safe only when every use
        remains in the same lexical block and no later switch label can jump
        over the initializer.  The synthetic spelling plus an assignment as the
        first occurrence is sufficient machine-derived evidence; an adjacent
        exporter presentation comment is useful provenance but not required.
        """
        if not re.search(r"\b_(?:param|local)_[0-9A-Fa-f]+\b", code_only(body)):
            return body
        lines = body.splitlines(keepends=True)
        masked = code_mask(body).splitlines(keepends=True)
        depths: list[int] = []
        depth = 0
        for line in masked:
            depths.append(depth)
            depth += line.count("{") - line.count("}")
        assignment = re.compile(
            r"^(?P<indent>\s*)(?P<name>_(?:param|local)_[0-9A-Fa-f]+)\s*=(?!=)"
        )
        replacements: list[tuple[int, str]] = []
        claimed: set[str] = set()
        for index, line in enumerate(masked):
            match = assignment.match(line)
            if match is None or match.group("name") in claimed:
                continue
            name = match.group("name")
            token = re.compile(rf"\b{re.escape(name)}\b")
            if any(token.search(item) for item in masked[:index]):
                continue
            start_depth = depths[index]
            end = len(lines)
            running = start_depth
            for cursor in range(index, len(lines)):
                running += masked[cursor].count("{") - masked[cursor].count("}")
                if running < start_depth:
                    end = cursor
                    break
            if any(token.search(item) for item in masked[end:]):
                continue
            if any(
                depths[cursor] == start_depth and
                re.match(r"\s*(?:case\b|default\s*:)", masked[cursor])
                for cursor in range(index + 1, end)
            ):
                continue
            replacements.append((index, name))
            claimed.add(name)
        for index, name in replacements:
            lines[index] = re.sub(
                rf"^(\s*){re.escape(name)}\s*=(?!=)",
                rf"\1auto {name} =", lines[index], count=1,
            )
        self.stats["tagged_lifetime_materializations"] += len(replacements)
        if re.search(r"\b_(?:param|local)_[0-9A-Fa-f]+\b", code_only(body)) and not replacements:
            self.issues.append(Issue(
                "tagged_lifetime_scope_unresolved",
                "no synthetic lifetime satisfied exact lexical-scope proof",
                address,
            ))
        return "".join(lines)


    def _function_machine_signature(
        self, function: Mapping[str, Any]
    ) -> tuple[str, int, tuple[int, ...], bool] | None:
        assert self.type_emitter is not None
        result = self._function_result_type(function)
        if result is None:
            return None
        return_width = (
            0 if re.sub(r"\s+", "", result) == "void" else
            self.type_emitter.display_storage_length(result)
        )
        parameters, variadic = self._function_parameter_spec(function)
        widths = tuple(
            self.type_emitter.display_storage_length(item) for item in parameters
        )
        if return_width is None or any(width is None for width in widths):
            return None
        convention = str(function.get("calling_convention") or "")
        convention = "" if convention == "unknown" else convention
        return convention, int(return_width), tuple(
            int(width) for width in widths
        ), variadic


    def _materialize_machine_word_output_lifetimes(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
    ) -> str:
        """Split a full-word output from the narrower source stack object.

        Ghidra renders the post-write High value as ``_name`` when a neutral
        utility output overwrites a narrow formal or a small stack-piece
        aggregate.  The synthetic full-word read is independent evidence for
        four bytes of storage; the producer itself supplies no semantic
        pointee type.  Retain that distinction with one uint32_t output slot,
        redirect only the exact producer argument, and leave every unrelated
        use of the original source object intact.
        """
        masked = code_mask(body)
        declared = self._declared_types(function, body)
        direct_call = re.compile(r"\bst::fn_([0-9A-F]{8})\s*\(")
        edits: list[tuple[int, int, str]] = []
        names: set[str] = set()
        for call in direct_call.finditer(masked):
            producer = self.function_by_address.get(call.group(1))
            if producer is None or "RECOVERED_UTILITY_SEMANTICS" not in set(
                    producer.get("tags", ())):
                continue
            parameters = tuple(producer.get("parameters", ()))
            opening = masked.find("(", call.start(), call.end())
            parsed = call_argument_spans(masked, opening, body)
            if parsed is None:
                continue
            spans, close = parsed
            if len(spans) != len(parameters):
                continue
            for (start, end), parameter in zip(spans, parameters):
                parameter_type = re.sub(
                    r"\s+", "", str(parameter.get("type") or "")
                )
                parameter_name = str(parameter.get("name") or "")
                if (parameter_type not in {"void*", "undefined*", "byte*"} or
                        not re.match(
                            r"(?i)^(?:out|result|destination|dest)",
                            parameter_name,
                        )):
                    continue
                argument = body[start:end].strip()
                output = re.fullmatch(
                    r"&?\s*([A-Za-z_][A-Za-z0-9_]*)", argument
                )
                if output is None:
                    continue
                original = output.group(1)
                synthetic = "_" + original
                if original not in declared or synthetic in declared:
                    continue
                token = re.compile(rf"\b{re.escape(synthetic)}\b")
                occurrences = list(token.finditer(masked))
                if not occurrences or any(item.start() < close for item in occurrences):
                    continue
                original_token = re.compile(rf"\b{re.escape(original)}\b")
                if any(item.start() >= close for item in original_token.finditer(masked)):
                    continue
                names.add(synthetic)
                edits.append((start, end, "&" + synthetic))
        if not names:
            return body
        for start, end, replacement in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
        opening = code_mask(body).find("{")
        if opening < 0:
            return body
        declarations = "".join(
            f"  uint32_t {name};\n" for name in sorted(names)
        )
        body = body[:opening + 1] + "\n" + declarations + body[opening + 1:]
        for name in sorted(names):
            self.issues.append(Issue(
                "machine_word_output_lifetime",
                f"{name}: exact full-word utility output storage",
                address,
            ))
        self.stats["machine_word_output_lifetimes"] += len(names)
        return body


    def _refine_exact_auto_output_storage(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
    ) -> str:
        """Replace a stack-split ``auto`` with its exact output word type.

        The exporter uses ``auto name = scalar`` when it can split a reused
        stack lifetime but cannot state the later value domain.  If every
        address-of use of that local is the same fixed parameter of an exact
        direct callee, the pointee type is independent ABI evidence for the
        physical output storage.  Limit this to scalar pointees whose target
        width equals the x86 stack word; concrete object semantics are not
        inferred here.
        """
        assert self.type_emitter is not None
        declaration = re.compile(
            r"(?m)^(?P<indent>[ \t]*)auto[ \t]+"
            r"(?P<name>[A-Za-z_][A-Za-z0-9_]*)[ \t]*=[ \t]*"
            r"(?P<rhs>[^;\r\n]+);[ \t]*"
            r"/\* compiler stack-slot lifetime split \*/"
        )
        matches = list(declaration.finditer(body))
        if not matches:
            return body
        masked = code_mask(body)
        direct_call = re.compile(r"\bst::fn_([0-9A-F]{8})\s*\(")
        address_uses: dict[str, list[str]] = defaultdict(list)
        all_address_spans: dict[str, set[tuple[int, int]]] = defaultdict(set)
        for call in direct_call.finditer(masked):
            target = self.function_by_address.get(call.group(1))
            if target is None:
                continue
            opening = masked.find("(", call.start(), call.end())
            parsed = call_argument_spans(masked, opening, body)
            if parsed is None:
                continue
            spans, _ = parsed
            parameters, variadic = self._function_parameter_spec(target)
            if len(spans) < len(parameters) or (
                    not variadic and len(spans) != len(parameters)):
                continue
            for (start, end), target_display in zip(spans, parameters):
                argument = body[start:end].strip()
                output = re.fullmatch(r"&\s*([A-Za-z_][A-Za-z0-9_]*)", argument)
                if output is None:
                    continue
                name = output.group(1)
                address_uses[name].append(target_display)
                all_address_spans[name].add((start, end))

        edits: list[tuple[int, int, str, str]] = []
        for match in matches:
            name = match.group("name")
            targets = address_uses.get(name, ())
            if not targets:
                continue
            every_address = {
                item.span()
                for item in re.finditer(rf"&\s*\b{re.escape(name)}\b", masked)
            }
            if every_address != all_address_spans.get(name, set()):
                continue
            pointees = {
                self.type_emitter.display_pointee_type(item) for item in targets
            }
            if None in pointees or len(pointees) != 1:
                continue
            pointee = next(iter(pointees))
            assert pointee is not None
            if (self.type_emitter.display_pointer_kind(pointee) is not None or
                    self.type_emitter.display_storage_length(pointee) != 4):
                continue
            compact_pointee = re.sub(r"\s+", "", pointee)
            if compact_pointee in {"undefined4", "uint", "dword", "DWORD"}:
                type_expression = "uint32_t"
            elif compact_pointee == "int":
                type_expression = "int"
            elif compact_pointee == "int32_t":
                type_expression = "int32_t"
            else:
                type_expression = self.type_emitter.display_type_expression(pointee)
            if type_expression is None:
                continue
            edits.append((
                match.start(), match.end(),
                f"{match.group('indent')}{type_expression} {name} = "
                f"{match.group('rhs')}; /* compiler stack-slot lifetime split */",
                f"{name}: unanimous exact output pointee {pointee}",
            ))
        for start, end, replacement, detail in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
            self.issues.append(Issue(
                "exact_auto_output_storage", detail, address
            ))
        self.stats["exact_auto_output_storage_refinements"] += len(edits)
        return body


    def _materialize_promoted_parameter_slots(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
    ) -> str:
        """Declare Ghidra's full incoming slot for a narrow ABI parameter.

        A 32-bit x86 caller allocates a machine-word stack slot even when the
        recovered source parameter is ``char`` or ``short``.  Ghidra names a
        full-width SSA view of that same slot ``_param_N``.  Replacing it with
        the narrow formal would lose the caller's integer promotion; leaving it
        undeclared makes the generated source ill-formed.  After the stronger
        exact-output lifetime repair has had first refusal, materialize only a
        remaining narrow, stack-backed formal as its C integer promotion.

        This is an ABI presentation boundary, not new semantic type evidence:
        pointer parameters, machine-width formals, synthetic locals, and names
        without an exact exported parameter ordinal are deliberately ignored.
        """
        masked = code_mask(body)
        declared_types = self._declared_types(function, body)
        declarations: list[str] = []
        claimed: set[str] = set()
        for parameter in function.get("parameters", ()):
            name = str(parameter.get("name") or "")
            synthetic = "_" + name
            if not IDENTIFIER_RE.fullmatch(name) or not re.search(
                    rf"\b{re.escape(synthetic)}\b", masked):
                continue
            if (synthetic in declared_types or re.search(
                    rf"(?m)^[ \t]*auto[ \t]+{re.escape(synthetic)}"
                    rf"[ \t]*(?:=|;)", masked)):
                # The stronger lifetime splitter already proved a new value
                # domain and exact lexical scope.  Reintroducing the incoming
                # promoted slot would redeclare that same synthetic spelling.
                continue
            storage = str(parameter.get("storage") or "")
            length = int(parameter.get("length") or 0)
            display = re.sub(r"\s+", "", str(parameter.get("type") or ""))
            if not storage.startswith("Stack[") or length not in {1, 2} or "*" in display:
                continue
            # Under the target's 32-bit MSVC integer promotions, every 8- and
            # 16-bit integer domain (including unsigned short) fits in int.
            promoted = "int"
            declarations.append(
                f"  {promoted} {synthetic} = static_cast<{promoted}>({name});\n"
            )
            claimed.add(synthetic)
            self.issues.append(Issue(
                "promoted_parameter_slot_materialization",
                f"{synthetic}: {display or '<unknown>'}[{length}] -> {promoted} x86 stack slot",
                address,
            ))
        if not declarations:
            return body
        slot_address_rewrites = 0
        for parameter_name in sorted(claimed):
            original = parameter_name[1:]
            pattern = re.compile(
                rf"\(\s*(?:int|uint|dword|DWORD|undefined4|int32_t|uint32_t)"
                rf"\s*\*\s*\)\s*&\s*{re.escape(original)}\b"
                rf"(?!\s*(?:->|\.|\[))"
            )

            def replace_slot_address(piece: str, *, _pattern: re.Pattern[str] = pattern,
                    _synthetic: str = parameter_name) -> str:
                nonlocal slot_address_rewrites
                piece, count = _pattern.subn(f"&{_synthetic}", piece)
                slot_address_rewrites += count
                return piece

            body = transform_code(body, replace_slot_address)
        if slot_address_rewrites:
            self.stats["promoted_parameter_slot_address_repairs"] += \
                slot_address_rewrites
            self.promoted_slot_boundary_casts[address] += slot_address_rewrites
            self.issues.append(Issue(
                "promoted_parameter_slot_address_repair",
                f"{slot_address_rewrites} exact machine-word output address(es) "
                "redirected from narrow formal storage to the materialized x86 slot",
                address,
            ))
        opening = code_mask(body).find("{")
        if opening < 0:
            return body
        insertion = opening + 1
        materialized = "\n" + "".join(declarations)
        self.stats["promoted_parameter_slot_materializations"] += len(claimed)
        return body[:insertion] + materialized + body[insertion:]


    def _materialize_unscoped_synthetic_words(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
    ) -> str:
        """Give exact storage to synthetic pieces which cannot be block locals.

        Ghidra can emit ``_local_N = CONCATxy(...)`` for a physical stack word
        whose constituent pieces have separate High variables.  The assignment
        may be conditional while later uses occur outside that lexical block,
        so changing the first assignment to ``auto`` would be invalid C++.
        Hoist only a width proven independently by every simple assignment's
        complete CONCAT width (or by the exact 32-bit replacement helper).

        The exporter also owns ``int scalar_NAME = ...`` split markers.  Older
        cached bodies occasionally placed that declaration in a nested block
        even though later scalar uses survived outside it.  Hoisting the trivial
        uninitialized ``int`` declaration and retaining the assignment repairs
        scope without changing the recovered value domain.
        """
        declarations: list[str] = []
        scalar_declaration = re.compile(
            r"(?m)^(?P<indent>[ \t]*)int[ \t]+"
            r"(?P<name>scalar_[A-Za-z_][A-Za-z0-9_]*)[ \t]*=[ \t]*"
            r"(?P<rhs>[^;\r\n]+);"
            r"(?P<marker>[ \t]*/\* split integer lifetime from "
            r"pointer-typed SSA storage \*/)?"
        )
        scalar_names: list[str] = []

        def hoist_scalar(match: re.Match[str]) -> str:
            name = match.group("name")
            if name not in scalar_names:
                scalar_names.append(name)
            marker = match.group("marker") or ""
            return (
                f"{match.group('indent')}{name} = {match.group('rhs')};"
                f"{marker}"
            )

        body = scalar_declaration.sub(hoist_scalar, body)
        declarations.extend(f"  int {name};\n" for name in scalar_names)

        # A later exact stack-slot lifetime may be introduced after an early
        # switch/goto target.  C++ rejects a jump across the initialized
        # ``auto`` even though the decompiler's C control flow is valid.  For
        # an integer literal initializer the x86 promoted domain is exact, so
        # hoist only the uninitialized storage and retain the assignment at its
        # original dominance point.  Richer initializers remain untouched
        # until their machine lifetime has an independently expressible type.
        after_write = re.compile(
            r"(?m)^(?P<indent>[ \t]*)auto[ \t]+"
            r"(?P<name>[A-Za-z_][A-Za-z0-9_]*_after_write)[ \t]*=[ \t]*"
            r"(?P<rhs>-?(?:0x[0-9A-Fa-f]+|[0-9]+));[ \t]*"
            r"/\* compiler stack-slot lifetime split \*/"
        )
        after_write_names: list[str] = []

        def hoist_after_write(match: re.Match[str]) -> str:
            name = match.group("name")
            if name not in after_write_names:
                after_write_names.append(name)
            return (
                f"{match.group('indent')}{name} = {match.group('rhs')}; "
                "/* compiler stack-slot lifetime split */"
            )

        body = after_write.sub(hoist_after_write, body)
        declarations.extend(f"  int {name};\n" for name in after_write_names)

        masked = code_mask(body)
        declared = self._declared_types(function, body)
        tokens = sorted(set(re.findall(
            r"\b_(?:local|param)_[0-9A-Fa-f]+\b", masked
        )))
        exact_types = {
            1: "uint8_t", 2: "uint16_t", 4: "uint32_t", 8: "uint64_t",
        }
        materialized: list[str] = []
        for name in tokens:
            if name in declared:
                continue
            assignment = re.compile(
                rf"(?m)^\s*(?:auto\s+)?{re.escape(name)}\s*=\s*"
                rf"(?P<rhs>[^;\r\n]+);"
            )
            widths: set[int] = set()
            for match in assignment.finditer(masked):
                rhs = match.group("rhs").strip()
                concat = re.match(r"CONCAT(?P<high>[1-8])(?P<low>[1-8])\s*\(", rhs)
                if concat:
                    widths.add(int(concat.group("high")) + int(concat.group("low")))
                elif re.match(r"STReplace(?:LowWord|ByteAt)\s*\(", rhs):
                    widths.add(4)
                else:
                    cast = re.match(r"\(\s*(?:u?int|undefined)([1248])\s*\)", rhs)
                    widths.add(int(cast.group(1)) if cast else 0)
            if len(widths) != 1 or 0 in widths:
                continue
            width = next(iter(widths))
            storage_type = exact_types.get(width)
            if storage_type is None:
                continue
            declarations.append(f"  {storage_type} {name};\n")
            materialized.append(name)
            self.issues.append(Issue(
                "synthetic_piece_storage_materialization",
                f"{name}: exact {width}-byte assignment width",
                address,
            ))

        for name in materialized:
            body = re.sub(
                rf"(?m)^(?P<indent>[ \t]*)auto[ \t]+"
                rf"{re.escape(name)}[ \t]*=",
                rf"\g<indent>{name} =",
                body,
            )

        if not declarations:
            return body
        opening = code_mask(body).find("{")
        if opening < 0:
            return body
        self.stats["hoisted_scalar_lifetimes"] += len(scalar_names)
        self.stats["hoisted_stack_slot_lifetimes"] += len(after_write_names)
        self.stats["synthetic_piece_storage_materializations"] += len(materialized)
        insertion = opening + 1
        return body[:insertion] + "\n" + "".join(declarations) + body[insertion:]


    def _materialize_raw_stack_arena(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
    ) -> str:
        """Give unresolved EBP-relative addresses one exact local byte arena.

        ``&stack0xfffffff0`` is Ghidra's address of an unnamed stack byte at
        EBP-0x10.  Such names are not C declarations.  One aligned byte arena
        preserves every relative offset without pretending that the overlapping
        bytes form a recovered struct or initialized object.  The exported
        frame size supplies the lower bound; explicitly referenced positive
        incoming offsets extend the arena when necessary.
        """
        pattern = re.compile(r"&\s*stack0x([0-9A-Fa-f]{8})\b")
        masked = code_mask(body)
        matches = list(pattern.finditer(masked))
        if not matches:
            return body

        def signed_offset(value: str) -> int:
            raw = int(value, 16)
            return raw - 0x100000000 if raw & 0x80000000 else raw

        offsets = [signed_offset(match.group(1)) for match in matches]
        frame_size = max(0, int(function.get("stack_frame_size") or 0))
        lower = min(offsets + [-frame_size, 0])
        upper = max(offsets + [0]) + 4
        lower &= ~3
        upper = (upper + 3) & ~3
        size = upper - lower
        if size <= 0 or size > 1024 * 1024:
            self.issues.append(Issue(
                "raw_stack_arena_unresolved",
                f"refused implausible EBP-relative arena [{lower}, {upper})",
                address,
            ))
            return body

        def replacement(match: re.Match[str]) -> str:
            offset = signed_offset(match.group(1))
            return f"(st_stack_frame + {offset - lower})"

        rewritten = transform_code(body, lambda piece: pattern.sub(replacement, piece))
        opening = code_mask(rewritten).find("{")
        if opening < 0:
            return body
        declaration = f"\n  alignas(4) byte st_stack_frame[{size}];\n"
        rewritten = rewritten[:opening + 1] + declaration + rewritten[opening + 1:]
        self.stats["raw_stack_arena_functions"] += 1
        self.stats["raw_stack_address_materializations"] += len(matches)
        self.issues.append(Issue(
            "raw_stack_arena_materialization",
            f"{len(matches)} address use(s), exact EBP span [{lower}, {upper})",
            address,
        ))
        return rewritten


    def _repair_scalarized_word_arrays(
        self, address: str, function: Mapping[str, Any], body: str
    ) -> str:
        """Restore a four-byte scalar lifetime misrendered as a byte array.

        A High-variable pointer use can make Ghidra display one ordinary dword
        stack slot as ``byte local[4]`` even though the same lifetime receives
        whole-word scalar assignments.  C accepts a few array-cast spellings
        which C++ rejects.  Scalarize only when a complete array-typed
        assignment proves the conflict, there is no indexed element use, and
        every remaining read is explicitly cast or addressed.  Pointer casts
        then receive ``&local`` so the machine stack address is preserved.
        """
        masked = code_mask(body)
        declaration = re.compile(
            r"(?m)^(?P<indent>[ \t]*)(?:byte|undefined1)[ \t]+"
            r"(?P<name>[A-Za-z_][A-Za-z0-9_]*)[ \t]*\[[ \t]*4[ \t]*\]"
            r"[ \t]*;"
        )
        edits: list[tuple[int, int, str]] = []
        repaired: list[str] = []
        for item in declaration.finditer(masked):
            name = item.group("name")
            if re.search(rf"\b{re.escape(name)}\s*\[", masked[item.end():]):
                continue
            assignment = re.compile(
                rf"(?m)^(?P<indent>[ \t]*)(?P<lhs>{re.escape(name)})"
                rf"[ \t]*=[ \t]*"
                rf"\(\s*(?:byte|undefined1)\s*\[\s*4\s*\]\s*\)"
                rf"(?P<value>[^;\r\n]+);"
            )
            assignments = list(assignment.finditer(masked))
            if not assignments:
                continue
            pointer_cast = re.compile(
                rf"\(\s*(?P<type>(?:const\s+)?[A-Za-z_]"
                rf"[A-Za-z0-9_:<>]*\s*\*+)\s*\)\s*{re.escape(name)}\b"
            )
            pointer_casts = list(pointer_cast.finditer(masked))
            covered: list[tuple[int, int]] = [(item.start("name"), item.end("name"))]
            covered.extend(
                (match.start("lhs"), match.end("lhs"))
                for match in assignments
            )
            covered.extend(
                (match.end() - len(name), match.end())
                for match in pointer_casts
            )
            for match in re.finditer(
                    rf"(?:\(\s*[A-Za-z_][A-Za-z0-9_:<>]*\s*\)|&)\s*"
                    rf"(?P<name>{re.escape(name)})\b", masked):
                covered.append((match.start("name"), match.end("name")))
            occurrences = list(re.finditer(rf"\b{re.escape(name)}\b", masked))
            if any(not any(start <= match.start() and match.end() <= end
                           for start, end in covered)
                    for match in occurrences):
                continue
            edits.append((
                item.start(), item.end(),
                f"{item.group('indent')}uint {name};",
            ))
            for match in assignments:
                value = body[match.start("value"):match.end("value")]
                edits.append((
                    match.start(), match.end(),
                    f"{match.group('indent')}{name} = {value};",
                ))
            for match in pointer_casts:
                pointer_type = body[match.start("type"):match.end("type")]
                edits.append((
                    match.start(), match.end(),
                    f"({pointer_type})&{name}",
                ))
            repaired.append(name)
        for start, end, replacement in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
        for name in repaired:
            self.issues.append(Issue(
                "scalarized_word_array",
                f"{name}: exact four-byte scalar assignment and address uses",
                address,
            ))
        self.stats["scalarized_word_arrays"] += len(repaired)
        return body


    def _repair_scalarized_record_indices(
        self, address: str, function: Mapping[str, Any], body: str
    ) -> str:
        """Recover a retained scalar-pointer index after record retyping.

        Ghidra can type a former ``int *`` DArray element local as the complete
        recovered record without rebuilding an older ``local[1]`` p-code
        expression.  It then prints the mechanically impossible
        ``(char)local[1]``: C++ scales by the record extent, while the machine
        operation still uses the width of the exact offset-zero scalar member.
        Accept only that impossible aggregate-to-scalar cast, one unanimous
        offset-zero scalar width, and an in-record unnamed destination span.
        The result is an explicit little-endian storage piece, not a new field
        name or an assertion that the record is a scalar array.
        """
        assert self.type_emitter is not None
        declared = self._declared_types(function, body)
        pattern = re.compile(
            r"\(\s*(?P<target>(?:u?char|byte|undefined[1248]|"
            r"u?short|u?int|u?int(?:8|16|32|64)_t))\s*\)\s*"
            r"(?P<base>[A-Za-z_][A-Za-z0-9_]*)\s*"
            r"\[\s*(?P<index>[1-9][0-9]*)\s*\]"
        )
        edits: list[tuple[int, int, str, str]] = []
        for match in pattern.finditer(code_mask(body)):
            base_display = declared.get(match.group("base"))
            pointee = None if base_display is None else \
                self.type_emitter.display_pointee_type(base_display)
            extent = None if pointee is None else \
                self.type_emitter.display_record_length(pointee)
            if extent is None or extent <= 0:
                continue
            zero_name = self.type_emitter.display_member_name_at_offset(
                base_display, 0, True
            )
            zero_display = None if zero_name is None else \
                self.type_emitter.display_member_type(
                    base_display, zero_name, True, False
                )
            stride = None if zero_display is None else \
                self.type_emitter.display_integer_scalar_width(zero_display)
            width = self.type_emitter.display_integer_scalar_width(
                match.group("target")
            )
            if stride is None or width is None or stride <= 0 or width <= 0:
                continue
            offset = int(match.group("index")) * stride
            if offset + width > extent:
                continue
            if self.type_emitter.display_member_name_at_offset(
                    base_display, offset, True) is not None:
                continue
            target_type = self.type_emitter.display_type_expression(
                match.group("target")
            )
            if target_type is None:
                continue
            piece = f"STPiece<{offset},{width}>(*{match.group('base')})"
            replacement = piece if re.fullmatch(
                rf"undefined{width}", re.sub(r"\s+", "", target_type)
            ) else f"static_cast<{target_type}>({piece})"
            edits.append((
                match.start(), match.end(), replacement,
                f"{match.group('base')} scalar stride {stride} -> "
                f"record byte span +0x{offset:X}/{width}",
            ))
        for start, end, replacement, detail in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
            self.issues.append(Issue(
                "scalarized_record_index_view", detail, address
            ))
        self.stats["scalarized_record_index_views"] += len(edits)
        return body


    def _materialize_exact_output_lifetimes(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
    ) -> str:
        """Split an undeclared post-write stack lifetime at an exact output call.

        Ghidra sometimes reuses a narrow incoming stack parameter as storage for
        a later pointer-sized output and renders the second SSA lifetime as
        ``_param_N`` without a declaration.  Source assembly may split it only
        when a recovered utility explicitly identifies a neutral output
        parameter, the original lifetime is dead afterwards, and every typed
        consumer (or the function return) unanimously proves one concrete
        pointer type.  This preserves the machine stack alias without guessing
        an element type from the producer itself.
        """
        assert self.type_emitter is not None
        declared_types = self._declared_types(function, body)
        direct_call = re.compile(r"\bst::fn_([0-9A-F]{8})\s*\(")

        for _ in range(8):
            masked = code_mask(body)
            applied = False
            for producer_match in direct_call.finditer(masked):
                producer = self.function_by_address.get(producer_match.group(1))
                if producer is None or "RECOVERED_UTILITY_SEMANTICS" not in set(
                        producer.get("tags", ())):
                    continue
                producer_parameters = tuple(producer.get("parameters", ()))
                open_paren = masked.find(
                    "(", producer_match.start(), producer_match.end()
                )
                parsed = call_argument_spans(masked, open_paren, body)
                if parsed is None:
                    continue
                spans, call_close = parsed
                if len(spans) != len(producer_parameters):
                    continue

                for ordinal, ((argument_start, argument_end), parameter) in enumerate(
                        zip(spans, producer_parameters), 1):
                    parameter_type = re.sub(
                        r"\s+", "", str(parameter.get("type") or "")
                    )
                    parameter_name = str(parameter.get("name") or "")
                    if parameter_type not in {"void*", "undefined*", "byte*"} or \
                            not re.match(
                                r"(?i)^(?:out|result|destination|dest)",
                                parameter_name,
                            ):
                        continue
                    argument = body[argument_start:argument_end].strip()
                    output = re.fullmatch(
                        r"&\s*([A-Za-z_][A-Za-z0-9_]*)", argument
                    )
                    if output is None:
                        continue
                    original = output.group(1)
                    synthetic = "_" + original
                    if original not in declared_types or synthetic in declared_types:
                        continue

                    block = self._enclosing_block(masked, producer_match.start())
                    if block is None:
                        continue
                    block_start, block_end = block
                    token = re.compile(rf"\b{re.escape(synthetic)}\b")
                    occurrences = list(token.finditer(masked, block_start, block_end))
                    if not occurrences or any(
                            item.start() < call_close for item in occurrences):
                        continue
                    original_token = re.compile(rf"\b{re.escape(original)}\b")
                    if any(item.start() >= argument_end for item in
                            original_token.finditer(masked, block_start, block_end)):
                        continue

                    concrete_types: set[str] = set()
                    allowed: list[tuple[int, int]] = []
                    valid = True
                    for consumer_match in direct_call.finditer(
                            masked, call_close + 1, block_end):
                        consumer = self.function_by_address.get(
                            consumer_match.group(1)
                        )
                        if consumer is None:
                            continue
                        consumer_open = masked.find(
                            "(", consumer_match.start(), consumer_match.end()
                        )
                        consumer_args = call_argument_spans(
                            masked, consumer_open, body
                        )
                        if consumer_args is None:
                            continue
                        consumer_spans, _ = consumer_args
                        parameter_types, variadic = self._function_parameter_spec(
                            consumer
                        )
                        if len(consumer_spans) < len(parameter_types) or (
                                not variadic and
                                len(consumer_spans) != len(parameter_types)):
                            continue
                        for (start, end), target_display in zip(
                                consumer_spans, parameter_types):
                            if body[start:end].strip() != synthetic:
                                continue
                            pointer_kind = self.type_emitter.display_pointer_kind(
                                target_display
                            )
                            if pointer_kind is None:
                                valid = False
                                break
                            if pointer_kind == "concrete":
                                concrete_types.add(target_display)
                            allowed.append((start, end))
                        if not valid:
                            break
                    if not valid:
                        continue

                    return_display = self._function_result_type(function)
                    for return_match in re.finditer(
                            rf"\breturn\s+({re.escape(synthetic)})\s*;",
                            masked[call_close + 1:block_end]):
                        start = call_close + 1 + return_match.start(1)
                        end = call_close + 1 + return_match.end(1)
                        if return_display is None or \
                                self.type_emitter.display_pointer_kind(
                                    return_display) is None:
                            valid = False
                            break
                        if self.type_emitter.display_pointer_kind(
                                return_display) == "concrete":
                            concrete_types.add(return_display)
                        allowed.append((start, end))
                    if not valid or len(concrete_types) != 1:
                        continue

                    null_compare = re.compile(
                        rf"(?:\b{re.escape(synthetic)}\b\s*(?:==|!=)\s*nullptr|"
                        rf"nullptr\s*(?:==|!=)\s*\b{re.escape(synthetic)}\b)"
                    )
                    allowed.extend(
                        (item.start(), item.end())
                        for item in null_compare.finditer(
                            masked, call_close + 1, block_end
                        )
                    )
                    if any(not any(start <= item.start() and item.end() <= end
                                   for start, end in allowed)
                           for item in occurrences):
                        continue

                    display = next(iter(concrete_types))
                    declaration_type = self.type_emitter.display_type_expression(
                        display
                    )
                    if declaration_type is None:
                        continue
                    line_start = body.rfind("\n", 0, producer_match.start()) + 1
                    if body[line_start:producer_match.start()].strip():
                        continue
                    indent = body[line_start:producer_match.start()]
                    replacement_argument = "&" + synthetic
                    declaration = (
                        f"{indent}{declaration_type} {synthetic} = nullptr;\n"
                    )
                    body = (
                        body[:line_start] + declaration +
                        body[line_start:argument_start] + replacement_argument +
                        body[argument_end:]
                    )
                    self.issues.append(Issue(
                        "exact_output_lifetime_materialization",
                        f"call {producer_match.group(1)} argument {ordinal}: "
                        f"{original} -> {synthetic} as {display}",
                        address,
                    ))
                    self.stats["exact_output_lifetime_materializations"] += 1
                    declared_types[synthetic] = display
                    applied = True
                    break
                if applied:
                    break
            if not applied:
                break
        return body


    @staticmethod
    def _enclosing_block(masked: str, position: int) -> tuple[int, int] | None:
        stack: list[int] = []
        for index, value in enumerate(masked[:position]):
            if value == "{":
                stack.append(index)
            elif value == "}" and stack:
                stack.pop()
        if not stack:
            return None
        opening = stack[-1]
        closing = BoundariesPasses._matching_delimiter(
            masked, opening, "{", "}"
        )
        return None if closing is None else (opening + 1, closing)
