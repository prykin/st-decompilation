"""Exact source calls rules, extracted without policy changes."""
from __future__ import annotations
import hashlib
import re
from collections import defaultdict
from typing import Any, Mapping, Sequence

from .common import *

from .types import TypeEmitter

class CallsPasses:
    @staticmethod
    def _generic_callable_storage_type(display: str) -> bool:
        compact = re.sub(r"\s+", "", display)
        return compact in {
            "void*", "code*", "byte*", "uchar*", "undefined*",
            "undefined1*", "undefined2*", "undefined3*", "undefined4*",
            "undefined5*", "undefined6*", "undefined8*",
        }


    def _preload_neutral_callable_parameter_roles(self) -> None:
        """Recover a source-level callable role without inventing its ABI.

        A generic data pointer which is the exact operand of a machine-marked
        indirect CALL is at least executable storage.  When target ABI
        consensus is insufficient for a Ghidra FunctionDefinition, retaining
        ``undefined *`` in the generated declaration creates data/function
        pointer casts at every caller.  ``code *`` records only the proven role;
        it deliberately remains variadic and does not claim an argument or
        return type.
        """
        for function in self.functions:
            if not function.get("body_exported"):
                continue
            address = str(function["address"]).upper()
            path = self.corpus / "functions" / address / "decomp.c"
            body = path.read_text(encoding="utf-8")
            masked = code_mask(body)
            markers = [
                (match.start(), match.end())
                for match in EXACT_CALLSITE_MARKER_RE.finditer(body)
            ]
            if not markers:
                continue
            for ordinal, parameter in enumerate(function.get("parameters", ())):
                name = str(parameter.get("name") or "")
                if (not IDENTIFIER_RE.fullmatch(name) or
                        not self._generic_callable_storage_type(
                            str(parameter.get("type") or ""))):
                    continue
                call = re.compile(
                    r"\(\s*\*\s*\(\s*code\s*\*\s*\)\s*" +
                    re.escape(name) + r"\s*\)\s*\("
                )
                for use in call.finditer(masked):
                    marker = next((item for item in reversed(markers)
                        if item[1] <= use.start() and
                        use.start() - item[1] <= 4096 and
                        ";" not in masked[item[1]:use.start()]), None)
                    if marker is None:
                        continue
                    self.neutral_callable_parameters[address].add(ordinal)
                    break

        # A callable callee-side role is useful at a source boundary only when
        # every exact direct caller already supplies executable storage (or
        # null).  Otherwise changing the declaration merely moves an unresolved
        # data/function collision into every caller as a new cast.  Validate the
        # full address-authoritative direct-call set before propagating thunks.
        for address, roles in list(self.neutral_callable_parameters.items()):
            function = self.function_by_address.get(address)
            if function is None:
                del self.neutral_callable_parameters[address]
                continue
            retained = {
                ordinal for ordinal in roles
                if self._neutral_callable_role_has_compatible_callers(
                    address, ordinal
                )
            }
            if retained:
                self.neutral_callable_parameters[address] = retained
            else:
                del self.neutral_callable_parameters[address]

        # Thunks preserve the exact argument word at the same ordinal.  Carry
        # only the neutral callable role through that address-stable chain; a
        # concrete FunctionDefinition still comes exclusively from the Ghidra
        # analyzer/applier pair.
        changed = True
        while changed:
            changed = False
            for function in self.functions:
                if not function.get("thunk"):
                    continue
                address = str(function["address"]).upper()
                target, _ = split_address_label(str(function.get("thunk_target") or ""))
                roles = self.neutral_callable_parameters.get(target)
                if not roles:
                    continue
                parameters = tuple(function.get("parameters", ()))
                for ordinal in roles:
                    if (ordinal >= len(parameters) or
                            not self._generic_callable_storage_type(
                                str(parameters[ordinal].get("type") or ""))):
                        continue
                    if ordinal not in self.neutral_callable_parameters[address]:
                        self.neutral_callable_parameters[address].add(ordinal)
                        changed = True
        self.stats["neutral_callable_parameter_roles"] = sum(
            len(items) for items in self.neutral_callable_parameters.values()
        )


    def _neutral_callable_role_has_compatible_callers(
        self, target_address: str, ordinal: int
    ) -> bool:
        relations = [
            relation for relation in self.call_relations
            if split_address_label(str(
                relation.get("resolved_target") or relation.get("direct") or ""
            ))[0] == target_address
        ]
        if not relations:
            return False
        body_cache: dict[str, tuple[str, str, Mapping[str, str]]] = {}
        for relation in relations:
            caller_address, _ = split_address_label(str(relation.get("caller") or ""))
            caller = self.function_by_address.get(caller_address)
            if caller is None or not caller.get("body_exported"):
                return False
            cached = body_cache.get(caller_address)
            if cached is None:
                path = self.corpus / "functions" / caller_address / "decomp.c"
                body = path.read_text(encoding="utf-8")
                cached = (body, code_mask(body), self._declared_types(caller, body))
                body_cache[caller_address] = cached
            body, masked, declared = cached
            site = str(relation.get("call_site") or "").split(" ", 1)[0].upper()
            marker = re.search(
                rf"ST_CALLSITE\[{re.escape(site)}\]", body
            )
            if marker is None:
                return False
            open_paren = masked.find("(", marker.end())
            semicolon = masked.find(";", marker.end())
            if open_paren < 0 or (semicolon >= 0 and open_paren > semicolon):
                return False
            parsed = call_argument_spans(masked, open_paren, body)
            if parsed is None:
                return False
            spans, _ = parsed
            if ordinal >= len(spans):
                return False
            start, end = spans[ordinal]
            expression = body[start:end].strip()
            if expression in {"0", "nullptr"}:
                continue
            if re.match(r"^\(\s*code\s*\*\s*\)", expression):
                continue
            if re.fullmatch(
                r"&?(?:(?:[A-Za-z_][A-Za-z0-9_]*)::)*"
                r"(?:thunk_)?FUN_[0-9A-Fa-f]{8}", expression
            ):
                continue
            name = re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", expression)
            if name is None or not self._generic_callable_storage_type(
                    declared.get(name.group(0), "")):
                return False
        return True


    def _rewrite_neutral_callable_parameter_declarations(
        self, address: str, function: Mapping[str, Any], body: str
    ) -> str:
        roles = self.neutral_callable_parameters.get(address.upper())
        if not roles:
            return body
        opening = code_mask(body).find("{")
        head_end = len(body) if opening < 0 else opening
        head = body[:head_end]
        for ordinal in sorted(roles):
            parameters = tuple(function.get("parameters", ()))
            if ordinal >= len(parameters):
                continue
            name = str(parameters[ordinal].get("name") or "")
            if not IDENTIFIER_RE.fullmatch(name):
                continue
            pattern = re.compile(
                r"\b(?:void|code|byte|uchar|undefined(?:1|2|3|4|5|6|8)?)"
                r"\s*\*\s*" + re.escape(name) + r"\b"
            )
            head, _ = pattern.subn(f"code *{name}", head, count=1)
        return head + body[head_end:]


    def _preload_exact_indirect_member_wrappers(self) -> None:
        """Register every exact owner/physical-slot wrapper before body rewriting.

        Function address order must not decide whether a duplicated-receiver call is
        readable.  This pass consumes only exported per-call override ABIs and the
        current concrete receiver declaration; later calls may reuse the result only
        through the conflict-aware owner/slot lookup.
        """
        bodies: list[tuple[str, Mapping[str, Any], str]] = []
        for function in self.functions:
            if not function.get("body_exported"):
                continue
            address = str(function["address"]).upper()
            path = self.corpus / "functions" / address / "decomp.c"
            if not path.is_file():
                raise GenerationError(f"missing exported body {path}")
            bodies.append((address, function, path.read_text(encoding="utf-8")))
        # Strong per-instruction and physical-table ABIs always register first.
        # Machine-word source fallbacks may then reuse them, but can never win
        # merely because their function sorted earlier by address.
        for address, function, body in bodies:
            self._repair_exact_indirect_calls(
                address, function, body, register_only=True
            )
        for address, function, body in bodies:
            self._repair_exact_indirect_calls(
                address, function, body, register_only=True,
                register_machine_fallback=True,
            )


    def _repair_stale_address_member_calls(
        self, address: str, function: Mapping[str, Any], body: str
    ) -> str:
        """Restore the explicit receiver of an address-stable free ABI call.

        Address-authoritative direct-call rewriting can replace a recovered
        method leaf while retaining Ghidra's member-call receiver.  Generated
        implementations deliberately live as free ``st::fn_ADDRESS`` symbols,
        so ``receiver->st::fn_ADDRESS(args)`` is invalid and obscures the real
        x86 ABI.  Move the exact receiver into argument zero only for an
        exported ``__thiscall`` target whose full fixed arity agrees.
        """
        masked = code_mask(body)
        declared_types = self._declared_types(function, body)
        edits: list[tuple[int, int, str, str]] = []
        for match in STALE_ADDRESS_MEMBER_CALL_RE.finditer(masked):
            target = self.function_by_address.get(match.group("address"))
            if target is None or target.get("calling_convention") != "__thiscall":
                continue
            parameter_types, variadic = self._function_parameter_spec(target)
            if not parameter_types:
                continue
            opening = masked.rfind("(", match.start(), match.end())
            parsed = call_argument_spans(masked, opening, body)
            if parsed is None:
                continue
            spans, closing = parsed
            if ((not variadic and len(spans) + 1 != len(parameter_types)) or
                    (variadic and len(spans) + 1 < len(parameter_types))):
                continue
            receiver = body[match.start("receiver"):match.end("receiver")]
            receiver_expression = receiver
            source = self._boundary_expression(receiver, declared_types)
            if source is not None:
                converted = self._exact_receiver_transport_replacement(
                    parameter_types[0], source, receiver
                )
                if converted is not None:
                    receiver_expression = converted[0]
            arguments = [receiver_expression]
            arguments.extend(body[start:end] for start, end in spans)
            replacement = (
                body[match.start("callee"):match.end("callee")] +
                "(" + ",".join(arguments) + ")"
            )
            edits.append((
                match.start(), closing + 1, replacement,
                f"{receiver}->{match.group('callee')} -> explicit this argument",
            ))
        for start, end, replacement, detail in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
            self.issues.append(Issue(
                "stale_address_member_call_repair", detail, address
            ))
        self.stats["stale_address_member_call_repairs"] += len(edits)
        return body


    def _exact_call_result_evidence(
        self, body: str, start: int, end: int
    ) -> tuple[str, str] | None:
        """Return one exact direct-call result and function-pointer ABI.

        The exporter keeps the address-authoritative ST_CALLSITE marker directly
        before the statement.  Ghidra may deliberately retain the transport
        return ABI because installing the concrete High override would merge an
        unrelated local lifetime.  At the C++ boundary the same exact proof is
        sufficient for one explicit cast around that direct call, but for no
        other expression.
        """
        compact = body[start:end].strip()
        call = re.match(r"^st::fn_(?P<target>[0-9A-F]{8})\s*\(", compact)
        if call is None:
            return None
        parsed = call_argument_count(compact, compact.find("(", call.start()))
        if parsed is None or compact[parsed[1] + 1:].strip():
            return None
        prefix = body[max(0, start - 8192):start]
        marker_start = prefix.rfind("/* ST_CALLSITE[")
        if marker_start < 0:
            return None
        marker_end = prefix.find("*/", marker_start)
        if marker_end < 0:
            return None
        marker = prefix[marker_start:marker_end + 2]
        if "[STCallResultViewApplier]" not in marker:
            return None
        direct = re.search(r"\bdirect=(?P<target>[0-9A-F]{8})\b", marker)
        if direct is None or direct.group("target") != call.group("target"):
            return None
        result = re.search(
            r"\bexact direct-call result=(?P<type>pointer:[^;\r\n]+)",
            marker,
        )
        if result is None:
            return None
        returned = self._serialized_type_expression(result.group("type").strip())
        signature = re.search(
            r"\bsignature=(?P<signature>[^*\r\n]+?)\s*(?:\*/)?$",
            marker,
        )
        if returned is None:
            return None
        if signature is None:
            return returned, ""
        parts = [part.strip() for part in signature.group("signature").split(";")]
        if len(parts) < 2 or parts[0] not in {
                "__thiscall", "__stdcall", "__cdecl"}:
            return None
        abi_returned = self._serialized_type_expression(parts[1])
        parameters = tuple(
            value for item in parts[2:]
            if (value := self._serialized_type_expression(item)) is not None
        )
        if (abi_returned is None or abi_returned != returned or
                len(parameters) != len(parts) - 2):
            return None
        function_pointer = (
            f"{returned} ({parts[0]} *)"
            f"({', '.join(parameters) if parameters else 'void'})"
        )
        return returned, function_pointer


    def _exact_call_result_view(
        self, body: str, start: int, end: int
    ) -> str | None:
        evidence = self._exact_call_result_evidence(body, start, end)
        return None if evidence is None else evidence[0]


    def _exact_call_result_expression(
        self, body: str, start: int, end: int
    ) -> str | None:
        """Render a call through its exact instruction-local result ABI.

        This is needed only when the physical source declaration is ``void``:
        C++ cannot pass a void expression through an ordinary boundary cast.
        The durable callsite marker contains the independently recovered x86
        ABI, so use that one address-local view without changing the shared
        declaration of the callee.
        """
        evidence = self._exact_call_result_evidence(body, start, end)
        if evidence is None or not evidence[1]:
            return None
        expression = body[start:end].strip()
        call = re.match(r"^st::fn_(?P<target>[0-9A-F]{8})\s*\(", expression)
        if call is None:
            return None
        callee = f"st::fn_{call.group('target')}"
        replacement = (
            f"st::exact_call_result_callee<{evidence[1]}>(&{callee})"
        )
        return replacement + expression[call.end() - 1:]


    def _exact_callsite_abis(
        self, function: Mapping[str, Any]
    ) -> dict[int, tuple[str, str, tuple[str, ...]]]:
        """Read only unanimous exact call-site ABIs exported from Ghidra."""
        by_slot: dict[int, set[str]] = defaultdict(set)
        for comment in function.get("comments", ()):
            for match in EXACT_INDIRECT_CALLSITE_RE.finditer(str(comment)):
                by_slot[int(match.group("slot"), 16)].add(
                    match.group("signature").strip()
                )
        result: dict[int, tuple[str, str, tuple[str, ...]]] = {}
        for slot, signatures in by_slot.items():
            if len(signatures) != 1:
                continue
            parts = next(iter(signatures)).split(";")
            if len(parts) < 2 or parts[0] not in {
                    "__thiscall", "__stdcall", "__cdecl"}:
                continue
            returned = self._serialized_type_expression(parts[1])
            parameters = tuple(
                value for item in parts[2:]
                if (value := self._serialized_type_expression(item)) is not None
            )
            if returned is None or len(parameters) != len(parts) - 2:
                continue
            function_pointer = (
                f"{returned} ({parts[0]} *)"
                f"({', '.join(parameters) if parameters else 'void'})"
            )
            result[slot] = (function_pointer, returned, parameters)
        return result


    def _exact_callsite_abis_by_address(
        self, function: Mapping[str, Any]
    ) -> dict[str, tuple[int, str, str, tuple[str, ...]]]:
        """Return exact instruction-local ABI evidence keyed by machine PC."""
        result: dict[str, tuple[int, str, str, tuple[str, ...]]] = {}
        conflicts: set[str] = set()
        for comment in function.get("comments", ()):
            text = str(comment)
            address_match = re.match(r"(?P<address>[0-9A-Fa-f]{8,16})\b", text)
            signature_match = EXACT_INDIRECT_CALLSITE_RE.search(text)
            if address_match is None or signature_match is None:
                continue
            parts = signature_match.group("signature").strip().split(";")
            if len(parts) < 2 or parts[0] not in {
                    "__thiscall", "__stdcall", "__cdecl"}:
                continue
            returned = self._serialized_type_expression(parts[1])
            parameters = tuple(
                value for item in parts[2:]
                if (value := self._serialized_type_expression(item)) is not None
            )
            if returned is None or len(parameters) != len(parts) - 2:
                continue
            function_pointer = (
                f"{returned} ({parts[0]} *)"
                f"({', '.join(parameters) if parameters else 'void'})"
            )
            address = address_match.group("address").upper()
            value = (
                int(signature_match.group("slot"), 16),
                function_pointer,
                returned,
                parameters,
            )
            if address in result and result[address] != value:
                conflicts.add(address)
            else:
                result[address] = value
        for address in conflicts:
            result.pop(address, None)
        return result


    def _machine_indirect_slots(self, function_address: str) -> dict[str, int]:
        """Read fixed x86 CALL [table + byteOffset] slots by exact call PC."""
        function_address = function_address.upper()
        cached = self.machine_callsite_slots.get(function_address)
        if cached is not None:
            return cached
        result: dict[str, int] = {}
        path = self.corpus / "functions" / function_address / "listing.asm"
        if path.is_file():
            for line in path.read_text(encoding="utf-8").splitlines():
                address_match = re.match(r"(?P<address>[0-9A-Fa-f]{8,16})\s+", line)
                if address_match is None or not re.search(r"\bCALL\b", line):
                    continue
                memory = re.search(
                    r"\[\s*[A-Za-z][A-Za-z0-9]*\s*"
                    r"(?:\+\s*(?P<offset>0[xX][0-9A-Fa-f]+|[0-9]+))?\s*\]",
                    line,
                )
                if memory is None:
                    continue
                result[address_match.group("address").upper()] = int(
                    memory.group("offset") or "0", 0
                )
        self.machine_callsite_slots[function_address] = result
        return result


    def _indirect_vtable_site(
        self, callee: str, declared_types: Mapping[str, str]
    ) -> tuple[int, str, str] | None:
        """Resolve wrapped vtable spelling to (byte slot, receiver, member path).

        When a physical table is shorter than a derived dispatch interface,
        Ghidra prints slot ``N`` as pointer arithmetic over the physical record,
        for example ``vtable[1].vfunc_14``.  The arithmetic is exact because
        both the record length and every named component offset are exported.
        """
        assert self.type_emitter is not None
        match = re.fullmatch(
            r"(?P<base>.+)->vtable"
            r"(?:\[(?P<table_index>0[xX][0-9A-Fa-f]+|[0-9]+)\])?"
            r"(?P<op>->|\.)(?P<member>[A-Za-z_][A-Za-z0-9_]*)"
            r"(?:\[(?P<member_index>0[xX][0-9A-Fa-f]+|[0-9]+)\])?",
            callee.strip(),
        )
        if match is None:
            return None
        vtable_expression = match.group("base").strip() + "->vtable"
        vtable_pointer = self._simple_expression_display(
            vtable_expression, declared_types
        )
        if vtable_pointer is None:
            return None
        table = self.type_emitter.display_pointee_type(vtable_pointer)
        if table is None:
            return None
        table_length = self.type_emitter.display_storage_length(table)
        member_offset = self.type_emitter.display_member_offset(
            table, match.group("member"), False
        )
        member_type = self.type_emitter.display_member_type(
            table, match.group("member"), False
        )
        if table_length is None or member_offset is None or member_type is None:
            return None
        table_index = int(match.group("table_index") or "0", 0)
        slot = table_index * table_length + member_offset
        if match.group("member_index") is not None:
            element = self.type_emitter.display_element_type(member_type)
            element_length = None if element is None else \
                self.type_emitter.display_storage_length(element)
            if element_length is None:
                return None
            slot += int(match.group("member_index"), 0) * element_length
        receiver = match.group("base").strip()
        prefix = receiver + "->"
        if not callee.strip().startswith(prefix):
            return None
        return slot, receiver, callee.strip()[len(prefix):]


    def _indirect_vtable_slot(
        self, callee: str, declared_types: Mapping[str, str]
    ) -> int | None:
        site = self._indirect_vtable_site(callee, declared_types)
        return None if site is None else site[0]


    def _repair_exact_indirect_calls(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
        *,
        register_only: bool = False,
        register_machine_fallback: bool = False,
    ) -> str:
        """Make a proven Ghidra call override visible to the C++ compiler.

        A per-instruction HighFunction override changes decompiler semantics,
        but it cannot change the static type of the physical vtable member in
        the generated header.  Wrap only a callee whose exact computed byte
        slot has one exported override ABI and whose rendered argument count
        agrees with that ABI.  This is source declaration assembly, not a new
        type inference or an error-masking cast.
        """
        body = self._repair_folded_exact_member_calls(
            address, function, body, register_only=register_only
        )
        abis = self._exact_callsite_abis(function)
        address_abis = self._exact_callsite_abis_by_address(function)
        machine_slots = self._machine_indirect_slots(address)
        if not abis and register_only and not register_machine_fallback:
            return body
        declared_types = self._declared_types(function, body)
        pattern = re.compile(
            r"\(\s*\*\s*(?P<callee>[A-Za-z_][A-Za-z0-9_]*"
            r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*|\[[^\]\n]+\])*)"
            r"\s*\)\s*\("
        )
        masked = code_mask(body)
        callsite_markers = [
            (match.start(), match.end(), match.group("address").upper())
            for match in EXACT_CALLSITE_MARKER_RE.finditer(body)
        ]
        consumed_markers: set[int] = set()
        raw_fallback_family_size = len(
            RAW_DUPLICATED_VTABLE_CALL_RE.findall(masked)
        )
        edits: list[tuple[int, int, str, str, str]] = []
        for match in pattern.finditer(masked):
            callee = body[match.start("callee"):match.end("callee")]
            site = self._indirect_vtable_site(callee, declared_types)
            if site is None:
                continue
            slot = site[0]
            abi = None if slot is None else abis.get(slot)
            marker_index = None
            exact_marker_abi = False
            for index in range(len(callsite_markers) - 1, -1, -1):
                marker_start, marker_end, marker_address = callsite_markers[index]
                if marker_end > match.start() or index in consumed_markers:
                    continue
                between = masked[marker_end:match.start()]
                if len(between) > 4096 or ";" in between:
                    break
                address_abi = address_abis.get(marker_address)
                if address_abi is not None:
                    slot = address_abi[0]
                    abi = address_abi[1:]
                    marker_index = index
                    exact_marker_abi = True
                elif marker_address in machine_slots:
                    # The machine offset remains authoritative when Ghidra
                    # renders pointer arithmetic over an incomplete physical
                    # vtable.  Do not borrow a same-numbered ABI from another
                    # receiver in this function; only an independently known
                    # owner/slot wrapper may consume this geometry.
                    slot = machine_slots[marker_address]
                    abi = None
                    marker_index = index
                break
            open_paren = masked.rfind("(", match.start(), match.end())
            parsed = call_argument_spans(masked, open_paren, body)
            if parsed is None:
                continue
            spans, closing = parsed
            if marker_index is not None:
                consumed_markers.add(marker_index)
            receiver = site[1]
            first_argument = body[spans[0][0]:spans[0][1]] if spans else ""
            receiver_display = self._simple_expression_display(
                receiver, declared_types
            )
            wrapper = None
            call_receiver = receiver
            transported_receiver = False
            duplicated_receiver = (
                receiver_display is not None
                and first_argument.strip() == receiver.strip()
            )
            implicit_receiver = (
                abi is not None and receiver_display is not None and
                bool(abi[2]) and len(spans) + 1 == len(abi[2])
            )
            receiver_call = duplicated_receiver or implicit_receiver
            if (abi is not None and receiver_call and (
                    (duplicated_receiver and len(spans) == len(abi[2])) or
                    implicit_receiver)):
                abi_receiver = abi[2][0] if abi[2] else None
                if (abi_receiver is not None and
                        self.type_emitter._display_type_key(abi_receiver) !=
                        self.type_emitter._display_type_key(receiver_display)):
                    # The exact instruction override can expose a narrower
                    # physical receiver than the Listing local which carried
                    # the same unadjusted address.  Reuse only an independently
                    # registered wrapper for that concrete owner/slot and keep
                    # the representation change visible at this call boundary.
                    target_type = self.type_emitter.display_type_expression(
                        abi_receiver
                    )
                    if (target_type is not None and
                            self.type_emitter.display_pointer_kind(
                                abi_receiver) is not None):
                        wrapper = (
                            self.type_emitter.exact_indirect_member_wrapper(
                                receiver_display=abi_receiver,
                                slot=slot,
                                explicit_argument_count=len(spans) - 1,
                            )
                        )
                        if wrapper is not None:
                            call_receiver = (
                                f"st::pointer_boundary_cast<{target_type}>"
                                f"({receiver})"
                            )
                            transported_receiver = True
                else:
                    explicit_count = (
                        len(spans) if implicit_receiver else len(spans) - 1
                    )
                    # A readable folded call may already have registered this
                    # exact owner/slot ABI using the physical member spelling.
                    # Reuse that wrapper before considering the decompiler's
                    # alternate `vtable[index].member` spelling; otherwise the
                    # same slot can look like two competing callees and regress
                    # back to an exact_indirect_callee cast.
                    wrapper = self.type_emitter.exact_indirect_member_wrapper(
                        receiver_display=receiver_display,
                        slot=slot,
                        explicit_argument_count=explicit_count,
                    )
                    if wrapper is None:
                        wrapper = (
                            self.type_emitter.register_exact_indirect_member_wrapper(
                                receiver_display=receiver_display,
                                slot=slot,
                                return_type=abi[1],
                                function_pointer_type=abi[0],
                                parameter_types=abi[2],
                                callee_expression=site[2],
                            )
                        )
            if abi is None and duplicated_receiver:
                wrapper = self.type_emitter.exact_indirect_member_wrapper(
                    receiver_display=receiver_display,
                    slot=slot,
                    explicit_argument_count=len(spans) - 1,
                )
                if (wrapper is None and register_machine_fallback and
                        marker_index is not None and not exact_marker_abi and
                        raw_fallback_family_size <= 32):
                    generic_parameters = (
                        receiver_display,
                        *("undefined4" for _ in spans[1:]),
                    )
                    function_pointer = (
                        "undefined4 (__thiscall *)(" +
                        ", ".join(generic_parameters) + ")"
                    )
                    wrapper = (
                        self.type_emitter.register_exact_indirect_member_wrapper(
                            receiver_display=receiver_display,
                            slot=slot,
                            return_type="undefined4",
                            function_pointer_type=function_pointer,
                            parameter_types=generic_parameters,
                            callee_expression=site[2],
                        )
                    )
                    if wrapper is not None:
                        self.issues.append(Issue(
                            "machine_vtable_member_fallback",
                            f"slot 0x{slot:X}: exact CALLIND PC, duplicated "
                            f"receiver and {len(spans) - 1} machine-word "
                            "stack arguments; semantic argument types unresolved",
                            address,
                        ))
            if register_only:
                continue
            if wrapper is not None:
                argument_spans = spans if implicit_receiver else spans[1:]
                remaining_values = [
                    body[start:end] for start, end in argument_spans
                ]
                if abi is not None:
                    remaining_values = self._exact_member_argument_boundaries(
                        address, slot, remaining_values, abi[2][1:], declared_types
                    )
                remaining = ", ".join(remaining_values)
                replacement = f"{call_receiver}->{wrapper}({remaining})"
                detail = (
                    f"slot 0x{slot:X}: {abi[0]}"
                    if abi is not None
                    else f"slot 0x{slot:X}: propagated unique owner/slot ABI"
                )
                if transported_receiver:
                    detail += (
                        f"; exact receiver transport {receiver_display} -> "
                        f"{abi[2][0]}"
                    )
                edits.append((match.start(), closing + 1, replacement,
                    detail,
                    "exact_indirect_member_call"))
                continue
            if (abi is None and marker_index is not None and not spans and
                    receiver_display is not None):
                callee_display = self._simple_expression_display(
                    callee, declared_types
                )
                line_start = masked.rfind("\n", 0, match.start()) + 1
                statement_only = (
                    not masked[line_start:match.start()].strip() and
                    masked[closing + 1:].lstrip().startswith(";")
                )
                void_storage = (
                    callee_display == "void" or
                    (callee_display is not None and
                     self.type_emitter.display_is_void_pointer(callee_display))
                )
                if (void_storage and statement_only):
                    replacement = (
                        f"STStructuralVirtualCall<void>({receiver}, 0x{slot:X})"
                    )
                    edits.append((
                        match.start(), closing + 1, replacement,
                        f"slot 0x{slot:X}: exact statement-only CALLIND over "
                        "a void-typed physical member; return is ignored",
                        "exact_structural_void_call",
                    ))
                    continue
            if abi is None or len(spans) != len(abi[2]):
                continue
            replacement = f"st::exact_indirect_callee<{abi[0]}>({callee})"
            edits.append((match.start("callee"), match.end("callee"), replacement,
                f"slot 0x{slot:X}: {abi[0]}",
                "exact_indirect_call_declaration"))
        member_calls = 0
        for start, end, replacement, detail, kind in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
            self.issues.append(Issue(kind, detail, address))
            if kind == "exact_indirect_member_call":
                member_calls += 1
        self.stats["exact_indirect_call_declarations"] += len(edits)
        self.stats["exact_indirect_member_calls"] += member_calls
        return body


    def _exact_member_argument_boundaries(
        self,
        address: str,
        slot: int,
        arguments: Sequence[str],
        parameter_types: Sequence[str],
        declared_types: Mapping[str, str],
    ) -> list[str]:
        """Express only proven pointer/word transports at an exact slot ABI.

        Machine-only callsite recovery deliberately keeps semantic pointer types
        out of a physical signature and uses a neutral 32-bit word instead.  C++
        does not implicitly convert an object pointer to that word, although the
        original x86 call transports the same four bytes.  Reuse the ordinary
        boundary classifier here instead of weakening the wrapper declaration or
        inserting an unchecked C cast.
        """
        result = list(arguments)
        if len(result) != len(parameter_types):
            return result
        for index, (expression, target_display) in enumerate(
                zip(arguments, parameter_types)):
            source = self._boundary_expression(expression, declared_types)
            if source is None:
                continue
            converted = self._boundary_replacement(
                target_display, source, expression
            )
            if converted is None:
                continue
            replacement, transition = converted
            result[index] = replacement
            self.issues.append(Issue(
                "exact_indirect_argument_boundary",
                f"slot 0x{slot:X} argument {index + 1}: {transition}",
                address,
            ))
            self.stats["exact_indirect_argument_boundaries"] += 1
        return result


    def _repair_physical_member_call_boundaries(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
    ) -> str:
        """Express x86 word/pointer transports on already folded members.

        ``STDecompExport`` can turn an exact duplicated-receiver dispatch into
        ``object->slot_N(...)`` before the source generator runs.  Its physical
        wrapper declaration remains authoritative, so apply the same exact
        boundary classifier used for raw indirect calls to the fixed prefix of
        that wrapper.  Variadic tail arguments remain untouched.
        """
        assert self.type_emitter is not None
        declared = self._declared_types(function, body)
        pattern = re.compile(
            r"(?<![A-Za-z0-9_])(?P<receiver>[A-Za-z_][A-Za-z0-9_]*)"
            r"->(?P<member>(?:slot|vfunc)_[0-9A-Fa-f]+)\s*\("
        )
        for _ in range(4):
            masked = code_mask(body)
            edits: list[tuple[int, int, str, str]] = []
            for match in pattern.finditer(masked):
                receiver_display = self._simple_expression_display(
                    match.group("receiver"), declared
                )
                if receiver_display is None:
                    continue
                opening = masked.rfind("(", match.start(), match.end())
                parsed = call_argument_spans(masked, opening, body)
                if parsed is None:
                    continue
                spans, _ = parsed
                wrapper = self.type_emitter.physical_member_wrapper(
                    receiver_display, match.group("member"), len(spans)
                )
                if wrapper is None:
                    continue
                for ordinal, ((start, end), target_display) in enumerate(
                        zip(spans, wrapper.parameter_types), 1):
                    source = self._boundary_expression(
                        body[start:end], declared
                    )
                    if source is None:
                        continue
                    converted = self._boundary_replacement(
                        target_display, source, body[start:end]
                    )
                    if converted is None:
                        continue
                    replacement, transition = converted
                    edits.append((
                        start, end, replacement,
                        f"{wrapper.owner_name}::{wrapper.member_name} "
                        f"argument {ordinal}: {transition}",
                    ))
            selected: list[tuple[int, int, str, str]] = []
            for edit in sorted(edits, key=lambda item: (item[1] - item[0], item[0])):
                if any(edit[0] < old[1] and edit[1] > old[0]
                       for old in selected):
                    continue
                selected.append(edit)
            if not selected:
                break
            for start, end, replacement, detail in sorted(selected, reverse=True):
                body = body[:start] + replacement + body[end:]
                self.issues.append(Issue(
                    "physical_member_argument_boundary", detail, address
                ))
            self.stats["physical_member_argument_boundaries"] += len(selected)
        return body


    def _repair_folded_exact_member_calls(
        self,
        address: str,
        function: Mapping[str, Any],
        body: str,
        *,
        register_only: bool,
    ) -> str:
        """Back a Ghidra-folded ``receiver->slot_N()`` with a real wrapper.

        STDecompExport intentionally folds only an exact duplicated receiver.
        The physical member can nevertheless remain ``void *`` in the shared
        declaration.  Recreate the non-virtual wrapper from the unanimous
        instruction overrides for that slot; never emit a C++ member call for
        an unproven slot or mismatched explicit arity.
        """
        abis = self._exact_callsite_abis(function)
        if not abis:
            return body
        declared_types = self._declared_types(function, body)
        pattern = re.compile(
            r"(?<![A-Za-z0-9_])(?P<receiver>[A-Za-z_][A-Za-z0-9_]*)"
            r"->(?P<member>(?:slot|vfunc)_(?P<slot>[0-9A-Fa-f]+))\s*\("
        )
        masked = code_mask(body)
        edits: list[tuple[int, int, str, str]] = []
        for match in pattern.finditer(masked):
            slot = int(match.group("slot"), 16)
            abi = abis.get(slot)
            if abi is None or not abi[2]:
                continue
            open_paren = masked.rfind("(", match.start(), match.end())
            parsed = call_argument_spans(masked, open_paren, body)
            if parsed is None:
                continue
            spans, closing = parsed
            if len(spans) != len(abi[2]) - 1:
                continue
            receiver = match.group("receiver")
            receiver_display = self._simple_expression_display(
                receiver, declared_types
            )
            if receiver_display is None:
                continue
            callee_expression = self.type_emitter.physical_vtable_callee_expression(
                receiver_display, slot
            )
            if callee_expression is None:
                continue
            wrapper = self.type_emitter.register_exact_indirect_member_wrapper(
                receiver_display=receiver_display,
                slot=slot,
                return_type=abi[1],
                function_pointer_type=abi[0],
                parameter_types=abi[2],
                callee_expression=callee_expression,
            )
            if register_only or wrapper is None:
                continue
            arguments = self._exact_member_argument_boundaries(
                address,
                slot,
                [body[start:end] for start, end in spans],
                abi[2][1:],
                declared_types,
            )
            edits.append((match.start(), closing + 1,
                f"{receiver}->{wrapper}({', '.join(arguments)})",
                f"slot 0x{slot:X}: folded duplicated receiver"))
        if register_only:
            return body
        for start, end, replacement, detail in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
            self.issues.append(Issue(
                "exact_indirect_member_call", detail, address
            ))
        self.stats["exact_indirect_call_declarations"] += len(edits)
        self.stats["exact_indirect_member_calls"] += len(edits)
        return body


    def _repair_void_call_assignments(
        self, address: str, function: Mapping[str, Any], body: str
    ) -> str:
        """Discard a phantom assignment from a proven void direct call.

        Ghidra may merge the post-call EAX clobber into a local and render an
        assignment even though the physical callee has a concrete void ABI.
        Only a whole standalone assignment statement is reduced; nested/comma
        expressions and non-void/unsized callees remain untouched.
        """
        masked = code_mask(body)
        line = re.compile(
            r"(?m)^(?P<indent>[ \t]*)(?P<lhs>[A-Za-z_][A-Za-z0-9_]*)"
            r"[ \t]*=[ \t]*(?P<cast>\([^;\n]+?\)[ \t]*)?"
            r"(?P<call>st::fn_(?P<target>[0-9A-F]{8})\s*\([^;\n]*\))"
            r"[ \t]*;"
        )
        edits: list[tuple[int, int, str, str]] = []
        for match in line.finditer(masked):
            target = self.function_by_address.get(match.group("target"))
            if target is None or self._function_result_type(target) != "void":
                continue
            call = body[match.start("call"):match.end("call")]
            replacement = match.group("indent") + call + ";"
            edits.append((match.start(), match.end(), replacement,
                          f"discard phantom void result assigned to {match.group('lhs')}"))
        for start, end, replacement, detail in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
            self.issues.append(Issue("void_call_phantom_assignment", detail, address))
        self.stats["void_call_phantom_assignments"] += len(edits)
        return body


    def _callable_symbol_address(self, spelling: str) -> str | None:
        """Resolve one rendered callable spelling without choosing by order.

        A function and its direct-jump thunk legitimately share one recovered
        name.  For an address-valued occurrence the executable thunk entry is
        the only deterministic representative when exactly one candidate
        names another candidate as its target.  Other overload/name collisions
        stay unresolved.
        """
        if spelling in self.callable_symbol_resolution_cache:
            return self.callable_symbol_resolution_cache[spelling]
        candidates = set(self.callable_addresses_by_spelling.get(spelling, ()))
        if len(candidates) == 1:
            result = next(iter(candidates))
            self.callable_symbol_resolution_cache[spelling] = result
            return result
        thunks = []
        for candidate in candidates:
            function = self.function_by_address.get(candidate, {})
            target, _ = split_address_label(str(function.get("thunk_target") or ""))
            if function.get("thunk") and target in candidates:
                thunks.append(candidate)
        result = thunks[0] if len(thunks) == 1 else None
        self.callable_symbol_resolution_cache[spelling] = result
        return result


    def _repair_callable_symbol_values(self, address: str, body: str) -> str:
        """Use address-stable declarations for calls and address-valued names.

        The ordinary direct-call pass is call-relation driven.  Ghidra also
        prints sanitized names in callback assignments and as variadic
        arguments, where no call relation exists.  Rewrite only an exact
        unique corpus spelling (or its unique direct-jump thunk family); the
        address remains the identity and overloaded names remain review debt.
        """
        token = re.compile(
            r"(?<![A-Za-z0-9_.>])"
            r"(?:[A-Za-z_][A-Za-z0-9_]*::)*"
            r"[A-Za-z_][A-Za-z0-9_]*"
            r"(?=\s*(?:\(|[,);}]|$))"
        )
        repairs = 0

        def replace(piece: str) -> str:
            nonlocal repairs

            def one(match: re.Match[str]) -> str:
                nonlocal repairs
                spelling = match.group(0)
                if (self.type_emitter is not None and
                        spelling in self.type_emitter.record_paths_by_name):
                    return spelling
                target = self._callable_symbol_address(spelling)
                if target is None:
                    return spelling
                # Types and namespace names can share an identifier with a
                # function.  Require either invocation syntax or a value-like
                # punctuation boundary before/after the token.
                before = piece[:match.start()].rstrip()
                after = piece[match.end():].lstrip()
                invocation = after.startswith("(")
                if not invocation and after.startswith("*"):
                    return spelling
                value_context = (
                    (before[-1:] in {"=", ",", "(", "&", "{"}) or
                    (after[:1] in {",", ")", ";", "}"}))
                if invocation and spelling not in self.sanitized_callable_spellings:
                    return spelling
                if not invocation and not value_context:
                    return spelling
                repairs += 1
                return function_symbol(target)

            return token.sub(one, piece)

        rewritten = transform_code(body, replace)
        if repairs:
            self.issues.append(Issue(
                "address_stable_callable_symbol",
                f"{repairs} exact call/address-valued spelling repair(s)",
                address,
            ))
        self.stats["address_stable_callable_symbol_repairs"] += repairs
        return rewritten


    def _rewrite_ambiguous_calls(
        self, body: str, candidates: Mapping[str, set[str]], *,
        address: str | None = None,
    ) -> tuple[str, int, dict[str, set[str]]]:
        if not candidates:
            return body, 0, {}
        masked = code_mask(body)
        direct_targets = {} if address is None else {
            str(relation.get("call_site") or "").split(" ", 1)[0].upper():
                split_address_label(str(relation.get("direct") or ""))[0]
            for relation in self.relations_by_caller.get(address.upper(), ())
            if str(relation.get("call_site") or "")
        }
        callsite_markers = [
            (match.start(), match.end(), match.group("address").upper())
            for match in EXACT_CALLSITE_MARKER_RE.finditer(body)
        ]
        edits: list[tuple[int, int, str]] = []
        occupied: list[tuple[int, int]] = []
        unresolved: dict[str, set[str]] = {}
        for spelling in sorted(candidates, key=len, reverse=True):
            pattern = re.compile(
                rf"(?<![A-Za-z0-9_]){re.escape(spelling)}(?=\s*\()"
            )
            for match in pattern.finditer(masked):
                if any(match.start() < end and match.end() > start
                        for start, end in occupied):
                    continue
                open_paren = masked.find("(", match.end())
                parsed = call_argument_count(masked, open_paren, body)
                if parsed is None:
                    unresolved[spelling] = candidates[spelling]
                    continue
                arity, _ = parsed
                exact_target = None
                for marker_start, marker_end, marker_address in reversed(
                        callsite_markers):
                    if marker_end > match.start():
                        continue
                    between = masked[marker_end:match.start()]
                    if len(between) > 4096 or ";" in between:
                        break
                    target = direct_targets.get(marker_address)
                    if target in candidates[spelling]:
                        exact_target = target
                    break
                if exact_target is not None:
                    edits.append((match.start(), match.end(),
                        address_symbol(exact_target)))
                    occupied.append((match.start(), match.end()))
                    continue
                # Without an exact direct-call PC, a leaf after member-access
                # syntax may be an independent virtual dispatch which merely
                # shares the direct target's name.  Arity does not prove target
                # identity across that boundary.
                if (match.start() >= 2 and
                        body[match.start() - 2:match.start()] in {"->", "::"}) or (
                        match.start() >= 1 and body[match.start() - 1] == "."):
                    unresolved[spelling] = candidates[spelling]
                    continue
                matching = {
                    candidate for candidate in candidates[spelling]
                    if len(self.function_by_address.get(candidate, {}).get(
                        "parameters", ())) == arity
                }
                if len(matching) != 1:
                    unresolved[spelling] = candidates[spelling]
                    continue
                edits.append((match.start(), match.end(),
                    address_symbol(next(iter(matching)))))
                occupied.append((match.start(), match.end()))
        for start, end, replacement in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
        return body, len(edits), unresolved


    def _materialize_callable_local_families(
        self, address: str, function: Mapping[str, Any], body: str
    ) -> str:
        """Give a neutral ``code *`` local one unanimous callback signature.

        Ghidra often preserves a local which holds several compatible function
        addresses only as ``code *``.  Once exact direct callees independently
        require the same function-pointer ABI, keeping that neutral spelling
        adds one cast at every call boundary.  This source-only lifetime view
        changes no Program type: it requires an exact generated callback type,
        agreement across every typed use collected in the function, and a
        standalone local declaration.
        """
        assert self.type_emitter is not None
        declared = self._declared_types(function, body)
        neutral = {
            name for name, display in declared.items()
            if TypeEmitter.cpp_type_key(display) == "code*"
        }
        if not neutral:
            return body
        candidates: dict[str, list[tuple[int, int, str, tuple[Any, ...]]]] = (
            defaultdict(list)
        )
        direct_call = re.compile(r"\bst::fn_([0-9A-F]{8})\s*\(")
        masked = code_mask(body)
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
            for (start, end), target_display in zip(spans, parameters):
                argument = body[start:end].strip()
                if argument not in neutral:
                    continue
                signature = self.type_emitter.display_function_signature(
                    target_display
                )
                if signature is not None:
                    candidates[argument].append(
                        (start, end, target_display, signature)
                    )

        edits: list[tuple[int, int, str, str]] = []
        materialized_names: set[str] = set()
        extra_declarations: dict[str, list[str]] = defaultdict(list)
        for name, uses in candidates.items():
            signatures = {item[3] for item in uses}
            displays = {item[2] for item in uses}
            canonical_display = {
                signature: min(
                    item[2] for item in uses if item[3] == signature
                )
                for signature in signatures
            }
            if len(signatures) == 1:
                # One semantic ABI throughout the function can use one local
                # declaration; exact boundary repair validates assignments.
                display = sorted(displays)[0]
                type_expression = self.type_emitter.display_type_expression(display)
                if type_expression is None:
                    continue
                pattern = re.compile(
                    rf"(?m)^(?P<indent>[ \t]*)code\s*\*\s*"
                    rf"{re.escape(name)}\s*;"
                )
                matches = list(pattern.finditer(masked))
                if len(matches) != 1:
                    continue
                match = matches[0]
                replacement = (
                    match.group("indent") + f"{type_expression} {name};"
                )
                edits.append((match.start(), match.end(), replacement, name))
                materialized_names.add(name)
                continue

            region_for = self._callable_case_region_lookup(masked)
            uses_by_region: dict[int, list[tuple[int, int, str, tuple[Any, ...]]]] = (
                defaultdict(list)
            )
            for item in uses:
                region = region_for(item[0])
                if region is not None:
                    uses_by_region[region].append(item)
            assignment_pattern = re.compile(
                rf"\b(?P<name>{re.escape(name)})\b\s*=\s*"
                r"st::fn_(?P<address>[0-9A-F]{8})\s*;"
            )
            assignments_by_region: dict[
                int, list[tuple[re.Match[str], tuple[str, int, tuple[int, ...], bool] | None]]
            ] = defaultdict(list)
            for assignment in assignment_pattern.finditer(masked):
                region = region_for(assignment.start("name"))
                if region is None:
                    continue
                target = self.function_by_address.get(assignment.group("address"))
                assignments_by_region[region].append((
                    assignment,
                    None if target is None else self._function_machine_signature(target),
                ))

            for region, region_uses in uses_by_region.items():
                region_signatures = {item[3] for item in region_uses}
                if len(region_signatures) != 1:
                    continue
                signature = next(iter(region_signatures))
                display = canonical_display[signature]
                expected_machine = (
                    self.type_emitter.display_function_machine_signature(display)
                )
                region_assignments = assignments_by_region.get(region, ())
                if expected_machine is None or not region_assignments or any(
                        actual != expected_machine
                        for _, actual in region_assignments):
                    continue
                claimed_spans = {
                    (start, end) for start, end, _, _ in region_uses
                }
                claimed_spans.update(
                    assignment.span("name") for assignment, _ in region_assignments
                )
                region_start, region_end = region_for.bounds(region)
                tokens = {
                    match.span() for match in re.finditer(
                        rf"\b{re.escape(name)}\b",
                        masked[region_start:region_end],
                    )
                }
                tokens = {
                    (start + region_start, end + region_start)
                    for start, end in tokens
                }
                # Rewriting only half of one lexical lifetime would disconnect
                # a neutral comparison, indirect call or later consumer from
                # its defining assignment.  Such a region stays review-only.
                if tokens != claimed_spans:
                    continue
                first_assignment = min(
                    assignment.start("name")
                    for assignment, _ in region_assignments
                )
                if first_assignment > min(item[0] for item in region_uses):
                    continue
                type_expression = self.type_emitter.display_type_expression(display)
                if type_expression is None:
                    continue
                digest = hashlib.sha256(repr(signature).encode()).hexdigest()[:8]
                family_name = f"{name}_callback_{digest}"
                extra_declarations[name].append(
                    f"{type_expression} {family_name};"
                )
                materialized_names.add(family_name)
                for assignment, _ in region_assignments:
                    start, end = assignment.span("name")
                    edits.append((start, end, family_name, family_name))
                for start, end, _, _ in region_uses:
                    edits.append((start, end, family_name, family_name))

        for name, declarations in extra_declarations.items():
            pattern = re.compile(
                rf"(?m)^(?P<indent>[ \t]*)code\s*\*\s*"
                rf"{re.escape(name)}\s*;"
            )
            matches = list(pattern.finditer(masked))
            if len(matches) != 1:
                continue
            match = matches[0]
            additions = "".join(
                "\n" + match.group("indent") + declaration
                for declaration in sorted(set(declarations))
            )
            edits.append((match.end(), match.end(), additions, name))
        for start, end, replacement, name in sorted(edits, reverse=True):
            body = body[:start] + replacement + body[end:]
        materialized = len(materialized_names)
        if materialized:
            self.issues.append(Issue(
                "callable_local_family",
                f"{materialized} exact callback local/lifetime family view(s)",
                address,
            ))
        self.stats["callable_local_family_materializations"] += materialized
        return body


    @staticmethod
    def _callable_case_region_lookup(masked: str):
        """Return a lookup for live ``case`` regions in already masked code."""
        labels = list(re.finditer(
            r"(?m)^[ \t]*(?:case\b[^:\n]*|default)[ \t]*:", masked
        ))
        points = sorted({0, len(masked), *(match.start() for match in labels)})
        depths: dict[int, int] = {}
        depth = 0
        cursor = 0
        for point in points:
            while cursor < point:
                if masked[cursor] == "{":
                    depth += 1
                elif masked[cursor] == "}":
                    depth -= 1
                cursor += 1
            depths[point] = depth
        records = [
            (match.start(), depths[match.start()]) for match in labels
        ]
        bounds: dict[int, tuple[int, int]] = {}
        for index, (start, label_depth) in enumerate(records):
            end = len(masked)
            scan_depth = label_depth
            cursor = start
            next_labels = records[index + 1:]
            next_index = 0
            while cursor < len(masked):
                if (next_index < len(next_labels) and
                        cursor == next_labels[next_index][0] and
                        next_labels[next_index][1] == label_depth):
                    end = cursor
                    break
                if masked[cursor] == "{":
                    scan_depth += 1
                elif masked[cursor] == "}":
                    scan_depth -= 1
                    if scan_depth < label_depth:
                        end = cursor
                        break
                cursor += 1
                while (next_index < len(next_labels) and
                       next_labels[next_index][0] < cursor):
                    next_index += 1
            bounds[start] = (start, end)

        def lookup(position: int) -> int | None:
            current_depth = 0
            for char in masked[:position]:
                if char == "{":
                    current_depth += 1
                elif char == "}":
                    current_depth -= 1
            for start, label_depth in reversed(records):
                if start <= position and label_depth <= current_depth:
                    begin, end = bounds[start]
                    if begin <= position < end:
                        return start
            return None

        lookup.bounds = lambda region: bounds[region]  # type: ignore[attr-defined]
        return lookup

