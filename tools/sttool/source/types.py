"""Declaration/layout emission, without Program mutation."""
from __future__ import annotations
import functools
import hashlib
import re
from collections import Counter, defaultdict
from typing import Any, Mapping, Sequence

from .common import *

class TypeEmitter:
    """Render exact exported data-type paths as one dependency-ordered header."""

    RECORD_KINDS = {"StructureDB", "UnionDB"}

    def __init__(self, records: Sequence[dict[str, Any]], issues: list[Issue]):
        self.records = list(records)
        self.by_path = {record["path"]: record for record in self.records}
        self.issues = issues
        self.public_name: dict[str, str] = {}
        self.canonical_path: dict[str, str] = {}
        self.fn_name: dict[str, str] = {}
        self.skipped_paths: set[str] = set()
        self.reported_missing_paths: set[str] = set()
        self.required_gap_fields: dict[str, set[int]] = defaultdict(set)
        self.global_record_paths_by_name: dict[str, set[str]] = defaultdict(set)
        self.materialized_gap_fields = 0
        self._prepare_names()
        self.paths_by_display_name: dict[str, set[str]] = defaultdict(set)
        for record in self.records:
            for spelling in {
                str(record.get("display_name") or ""),
                str(record.get("name") or ""),
            }:
                if spelling:
                    self.paths_by_display_name[spelling].add(str(record["path"]))
        # Generated declarations use canonicalized ``type_name`` spellings,
        # which are not always the Listing display name (notably function
        # definitions).  Keep the reverse map address/path authoritative.
        for record in self.records:
            self.paths_by_display_name[self.type_name(str(record["path"]))].add(
                str(record["path"])
            )
        self.record_paths_by_name: dict[str, set[str]] = defaultdict(set)
        for record in self.records:
            if record["class"] not in self.RECORD_KINDS:
                continue
            path = str(record["path"])
            canonical = self.canonical_path.get(path, path)
            self.record_paths_by_name[self.type_name(path)].add(canonical)
        self.pointer_fields_by_record_path: dict[str, dict[str, str]] = (
            defaultdict(dict)
        )
        self._prepare_pointer_fields()
        self.member_wrappers_by_record_path: dict[str, list[MemberWrapper]] = (
            defaultdict(list)
        )
        self._prepare_member_wrappers()
        self.exact_indirect_member_wrappers_by_record_path: dict[
            str, list[ExactIndirectMemberWrapper]
        ] = defaultdict(list)
        self.exact_indirect_member_wrapper_conflicts: set[tuple[str, str]] = set()
        self.source_member_wrappers_by_record_path: dict[
            str, list[SourceMemberWrapper]
        ] = defaultdict(list)

    def register_global_types(
        self,
        globals_: Sequence[Mapping[str, Any]],
        collision_names: Mapping[str, str],
    ) -> None:
        for item in globals_:
            display_name = str(item.get("type") or "")
            targets: set[str] = set()
            for path in self.paths_by_display_name.get(display_name, ()):
                targets.update(self._record_storage_targets(path, set()))
            if len(targets) != 1:
                continue
            name = str(item.get("name") or "")
            if not name:
                continue
            self.global_record_paths_by_name[name].update(targets)
            collision = collision_names.get(name)
            if collision:
                self.global_record_paths_by_name[collision].update(targets)

    def _record_storage_targets(self, path: str, seen: set[str]) -> set[str]:
        if path in seen:
            return set()
        seen = set(seen)
        seen.add(path)
        record = self.by_path.get(path)
        if record is None:
            return set()
        kind = str(record["class"])
        if kind in self.RECORD_KINDS:
            return {self.canonical_path.get(path, path)}
        if kind == "ArrayDB":
            return self._record_storage_targets(
                str(record["detail"]["element_type"]), seen
            )
        if kind == "PointerDB":
            return self._record_storage_targets(
                str(record["detail"]["points_to"]), seen
            )
        if kind == "TypedefDB":
            return self._record_storage_targets(
                str(record["detail"]["base_type"]), seen
            )
        return set()

    def _prepare_pointer_fields(self) -> None:
        for record in self.records:
            if record["class"] != "StructureDB":
                continue
            owner_path = self.canonical_path.get(
                str(record["path"]), str(record["path"])
            )
            for component in record["detail"]["components"]:
                field_name = str(component.get("field_name") or "")
                if not field_name:
                    continue
                field_type = self.by_path.get(str(component.get("type") or ""))
                if field_type is None or field_type["class"] != "PointerDB":
                    continue
                target_path = str(field_type["detail"]["points_to"])
                target = self.by_path.get(target_path)
                if target is None or target["class"] != "StructureDB":
                    continue
                self.pointer_fields_by_record_path[owner_path][field_name] = (
                    self.canonical_path.get(target_path, target_path)
                )

    def _prepare_member_wrappers(self) -> None:
        for record in self.records:
            if record["class"] != "StructureDB":
                continue
            record_path = self.canonical_path.get(
                str(record["path"]), str(record["path"])
            )
            for component in record["detail"]["components"]:
                if component.get("field_name") != "vtable":
                    continue
                pointer = self.by_path.get(str(component.get("type") or ""))
                if pointer is None or pointer["class"] != "PointerDB":
                    continue
                table_path = str(pointer["detail"]["points_to"])
                table = self.by_path.get(table_path)
                if table is None or table["class"] != "StructureDB":
                    continue
                existing_fields = {
                    str(item["field_name"])
                    for item in record["detail"]["components"]
                    if item.get("field_name")
                }
                for slot in table["detail"]["components"]:
                    member_name = str(slot.get("field_name") or "")
                    if (not IDENTIFIER_RE.fullmatch(member_name) or
                            member_name in RESERVED or member_name in existing_fields):
                        continue
                    slot_pointer = self.by_path.get(str(slot.get("type") or ""))
                    if slot_pointer is None or slot_pointer["class"] != "PointerDB":
                        continue
                    function = self.by_path.get(
                        str(slot_pointer["detail"]["points_to"])
                    )
                    if function is None or function["class"] != "FunctionDefinitionDB":
                        continue
                    detail = function["detail"]
                    arguments = list(detail.get("arguments", ()))
                    if not arguments:
                        continue
                    receiver = self.by_path.get(str(arguments[0].get("type") or ""))
                    if receiver is None or receiver["class"] != "PointerDB":
                        continue
                    receiver_path = self.canonical_path.get(
                        str(receiver["detail"]["points_to"]),
                        str(receiver["detail"]["points_to"]),
                    )
                    if receiver_path != record_path:
                        continue
                    parameters: list[str] = []
                    parameter_types: list[str] = []
                    argument_names: list[str] = []
                    for index, argument in enumerate(arguments[1:], 1):
                        argument_name = safe_identifier(
                            str(argument.get("name") or f"arg_{index}"), "arg"
                        )
                        parameter_types.append(
                            self.type_name(str(argument["type"]))
                        )
                        parameters.append(
                            self.declaration(str(argument["type"]), argument_name)
                        )
                        argument_names.append(argument_name)
                    self.member_wrappers_by_record_path[record_path].append(
                        MemberWrapper(
                            owner_path=record_path,
                            owner_name=self.type_name(record_path),
                            member_name=member_name,
                            return_type=self.type_name(str(detail["return_type"])),
                            parameter_types=tuple(parameter_types),
                            parameters=tuple(parameters),
                            argument_names=tuple(argument_names),
                            variadic=bool(detail.get("varargs")),
                        )
                    )

    def register_exact_indirect_member_wrapper(
        self,
        receiver_display: str,
        slot: int,
        return_type: str,
        function_pointer_type: str,
        parameter_types: tuple[str, ...],
        callee_expression: str,
    ) -> str | None:
        """Expose one exact duplicated-receiver override as member-call sugar.

        A call override beyond the current physical vtable record can make
        Ghidra spell slot F8 as ``vtable[1].vfunc_24``.  That arithmetic is a
        declaration limitation, not source semantics.  Keep it inside one
        generated non-virtual forwarding wrapper and preserve readable
        ``object->vfunc_F8(...)`` at every exact duplicated-receiver callsite.
        """
        owner_name = self.display_pointee_type(receiver_display)
        if owner_name is None:
            return None
        paths = self.record_paths_by_name.get(owner_name, set())
        if len(paths) != 1:
            return None
        owner_path = next(iter(paths))
        owner = self.by_path.get(owner_path)
        if owner is None or owner["class"] != "StructureDB":
            return None
        receiver_key = self._display_type_key(receiver_display)
        if not parameter_types or self._display_type_key(
                parameter_types[0]) != receiver_key:
            return None
        member_name = f"vfunc_{slot:X}"
        explicit_types = tuple(parameter_types[1:])
        return_key = self._display_type_key(return_type)

        for wrapper in self.member_wrappers_by_record_path.get(owner_path, ()):
            if wrapper.member_name != member_name:
                continue
            if (self._display_type_key(wrapper.return_type) == return_key and
                    (tuple(map(self._display_type_key, wrapper.parameter_types)) ==
                     tuple(map(self._display_type_key, explicit_types)) or
                     (wrapper.variadic and
                      tuple(map(self._display_type_key, explicit_types[:len(
                          wrapper.parameter_types)])) ==
                      tuple(map(self._display_type_key,
                                wrapper.parameter_types))))):
                return member_name
            return None

        data_fields = {
            str(component.get("field_name") or "")
            for component in owner["detail"]["components"]
        }
        if member_name in data_fields:
            return None
        existing = self.exact_indirect_member_wrappers_by_record_path[owner_path]
        for wrapper in existing:
            if wrapper.member_name != member_name:
                continue
            if (self._display_type_key(wrapper.return_type) == return_key and
                    tuple(map(self._display_type_key, wrapper.parameter_types)) ==
                    tuple(map(self._display_type_key, explicit_types)) and
                    wrapper.callee_expression == callee_expression):
                return member_name
            self.issues.append(Issue(
                "exact_indirect_member_wrapper_conflict",
                f"{owner_name}::{member_name}: conflicting callsite ABI or storage",
            ))
            self.exact_indirect_member_wrapper_conflicts.add(
                (owner_path, member_name)
            )
            return None

        parameters: list[str] = []
        argument_names: list[str] = []
        for index, display in enumerate(explicit_types, 1):
            name = f"arg_{index}"
            parameters.append(f"{display} {name}")
            argument_names.append(name)
        existing.append(ExactIndirectMemberWrapper(
            owner_path=owner_path,
            owner_name=owner_name,
            member_name=member_name,
            return_type=return_type,
            function_pointer_type=function_pointer_type,
            parameter_types=explicit_types,
            parameters=tuple(parameters),
            argument_names=tuple(argument_names),
            callee_expression=callee_expression,
        ))
        return member_name

    def physical_vtable_callee_expression(
        self, receiver_display: str, slot: int
    ) -> str | None:
        """Spell one exact byte slot through the exported physical vtable.

        Derived dispatch slots can lie beyond the first physical table record.
        Ghidra then renders, for example, byte slot ``0xF8`` of a ``0xD4``
        table as ``vtable[1].vfunc_24``.  Reconstruct that expression only from
        the owner's offset-zero vptr, the table's exact length, and one named
        component at the remainder; never manufacture a synthetic tail member.
        """
        owner_paths = self._display_record_paths(
            receiver_display, True, allow_name_fallback=True
        )
        if len(owner_paths) != 1:
            return None
        owner = self.by_path.get(next(iter(owner_paths)))
        if owner is None or owner["class"] != "StructureDB":
            return None
        vptrs = [
            item for item in owner["detail"].get("components", ())
            if int(item.get("offset", -1)) == 0 and
            str(item.get("field_name") or "") == "vtable"
        ]
        if len(vptrs) != 1:
            return None
        pointer = self.by_path.get(str(vptrs[0].get("type") or ""))
        if pointer is None or pointer["class"] != "PointerDB":
            return None
        table_path = self._unwrap_typedef_path(
            str(pointer["detail"].get("points_to") or ""), set()
        )
        table = self.by_path.get(table_path or "")
        if table is None or table["class"] != "StructureDB":
            return None
        table_length = int(table.get("length", 0))
        if table_length <= 0 or slot < 0:
            return None
        table_index, remainder = divmod(slot, table_length)
        members = [
            str(item.get("field_name") or "")
            for item in table["detail"].get("components", ())
            if int(item.get("offset", -1)) == remainder and
            IDENTIFIER_RE.fullmatch(str(item.get("field_name") or ""))
        ]
        if len(set(members)) != 1:
            return None
        access = "vtable" if table_index == 0 else f"vtable[{table_index}]"
        return access + ("->" if table_index == 0 else ".") + members[0]

    def exact_indirect_member_wrapper(
        self,
        receiver_display: str,
        slot: int,
        explicit_argument_count: int,
    ) -> str | None:
        """Reuse one already proven physical owner/slot ABI without order bias.

        The wrapper is keyed by the unique concrete receiver record and exact byte
        slot.  An arity mismatch or any independently observed ABI/storage conflict
        cancels reuse; declaration order is never evidence.
        """
        owner_name = self.display_pointee_type(receiver_display)
        if owner_name is None:
            return None
        paths = self.record_paths_by_name.get(owner_name, set())
        if len(paths) != 1:
            return None
        owner_path = next(iter(paths))
        member_name = f"vfunc_{slot:X}"
        if (owner_path, member_name) in self.exact_indirect_member_wrapper_conflicts:
            return None
        # A receiver-aware function-pointer member recovered on the physical
        # vtable is stronger evidence than a use-site override or a generic
        # machine-word fallback.  Fresh decompilation may unfold the same slot
        # back into ``(*object->vtable->slot)(object, ...)``; reuse the already
        # proven wrapper by exact owner/slot/arity instead of degrading it.
        physical = [
            wrapper
            for wrapper in self.member_wrappers_by_record_path.get(owner_path, ())
            if wrapper.member_name == member_name
            and (len(wrapper.parameter_types) == explicit_argument_count or
                 (wrapper.variadic and
                  len(wrapper.parameter_types) <= explicit_argument_count))
        ]
        if len(physical) == 1:
            return member_name
        if physical:
            return None
        candidates = [
            wrapper
            for wrapper in self.exact_indirect_member_wrappers_by_record_path.get(
                owner_path, ()
            )
            if wrapper.member_name == member_name
            and len(wrapper.parameter_types) == explicit_argument_count
        ]
        return member_name if len(candidates) == 1 else None

    def physical_member_wrapper(
        self,
        receiver_display: str,
        member_name: str,
        explicit_argument_count: int,
    ) -> MemberWrapper | None:
        """Return one exact physical wrapper already present on the owner.

        Export can fold a duplicated receiver before source assembly sees the
        call.  The call then no longer contains an indirect function-pointer
        expression, but its generated non-virtual member still has the exact
        physical slot ABI.  Resolve that ABI only through one unique concrete
        receiver record and matching arity; never select by record order.
        """
        owner_name = self.display_pointee_type(receiver_display)
        if owner_name is None:
            return None
        paths = self.record_paths_by_name.get(owner_name, set())
        if len(paths) != 1:
            return None
        owner_path = next(iter(paths))
        candidates = [
            wrapper
            for wrapper in self.member_wrappers_by_record_path.get(owner_path, ())
            if wrapper.member_name == member_name and (
                len(wrapper.parameter_types) == explicit_argument_count or
                (wrapper.variadic and
                 len(wrapper.parameter_types) <= explicit_argument_count)
            )
        ]
        return candidates[0] if len(candidates) == 1 else None

    @staticmethod
    def _display_type_key(type_text: str) -> str:
        return re.sub(r"\s+", "", type_text.replace("const ", ""))

    @staticmethod
    def cpp_type_key(type_text: str) -> str:
        """Return the host-C++ identity of the repository's scalar aliases.

        Ghidra deliberately keeps storage-oriented names such as ``dword`` and
        ``undefined4`` distinct from semantic ``uint``.  In
        ``pseudocode_runtime.h`` they are nevertheless aliases of the same
        fixed-width C++ type.  A source-boundary cast between those spellings
        is therefore not merely noisy: it can turn one reused stack buffer into
        dozens of apparent pointer reinterpretations.  Keep pointee depth and
        constness, and collapse only aliases whose equality is executable in
        the generated runtime header.
        """
        compact = re.sub(r"\s+", "", type_text)
        stars = ""
        while compact.endswith("*"):
            stars += "*"
            compact = compact[:-1]
        const = ""
        if compact.startswith("const"):
            const = "const"
            compact = compact[len("const"):]
        aliases = {
            "undefined": "uint8_t",
            "undefined1": "uint8_t",
            "byte": "uint8_t",
            "uchar": "uint8_t",
            "uint8_t": "uint8_t",
            "undefined2": "uint16_t",
            "ushort": "uint16_t",
            "uint16_t": "uint16_t",
            "undefined4": "uint32_t",
            "uint": "uint32_t",
            "ulong": "unsigned_long",
            "dword": "uint32_t",
            "DWORD": "unsigned_long",
            "UINT": "uint32_t",
            "size_t": "uint32_t",
            "uint32_t": "uint32_t",
            "undefined8": "uint64_t",
            "ulonglong": "uint64_t",
            "uint64_t": "uint64_t",
            "longlong": "int64_t",
            "int64_t": "int64_t",
        }
        return const + aliases.get(compact, compact) + stars

    def display_cpp_equivalent(self, left: str, right: str) -> bool:
        """Whether two display spellings denote exactly one emitted C++ type."""
        if self.cpp_type_key(left) == self.cpp_type_key(right):
            return True
        left_signature = self.display_function_signature(left)
        return left_signature is not None and \
            left_signature == self.display_function_signature(right)

    @staticmethod
    def _signature_return_type(
        function: Mapping[str, Any], body_declaration: str | None = None
    ) -> str | None:
        if body_declaration:
            marker = " __thiscall "
            compact = re.sub(r"\s+", " ", body_declaration).strip()
            if marker in compact:
                result = compact.split(marker, 1)[0].strip()
                if result.startswith("noreturn "):
                    result = result[len("noreturn "):].strip()
                if result:
                    return result
        signature = str(function.get("signature") or "")
        marker = " __thiscall "
        if marker not in signature:
            return None
        result = signature.split(marker, 1)[0].strip()
        if result.startswith("noreturn "):
            result = result[len("noreturn "):].strip()
        return result or None

    @staticmethod
    def _body_parameters(
        body_declaration: str, address: str
    ) -> list[str] | None:
        compact = re.sub(r"\s+", " ", body_declaration).strip()
        symbol = f"fn_{address}"
        symbol_at = compact.find(symbol)
        if symbol_at < 0:
            return None
        start = compact.find("(", symbol_at + len(symbol))
        if start < 0:
            return None
        depth = 0
        end = -1
        for index in range(start, len(compact)):
            char = compact[index]
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth == 0:
                    end = index
                    break
        if end < 0:
            return None
        payload = compact[start + 1:end].strip()
        if not payload or payload == "void":
            return []
        result: list[str] = []
        item_start = 0
        paren = bracket = angle = 0
        for index, char in enumerate(payload):
            if char == "(":
                paren += 1
            elif char == ")":
                paren -= 1
            elif char == "[":
                bracket += 1
            elif char == "]":
                bracket -= 1
            elif char == "<":
                angle += 1
            elif char == ">" and angle:
                angle -= 1
            elif char == "," and paren == 0 and bracket == 0 and angle == 0:
                result.append(payload[item_start:index].strip())
                item_start = index + 1
        result.append(payload[item_start:].strip())
        return result

    @staticmethod
    def _declaration_name(declaration: str) -> tuple[str, tuple[int, int]] | None:
        function_pointer = re.search(
            r"\(\s*(?:__[A-Za-z0-9_]+\s+)?\*\s*"
            r"([A-Za-z_][A-Za-z0-9_]*)\s*\)",
            declaration,
        )
        if function_pointer:
            return function_pointer.group(1), function_pointer.span(1)
        array = re.search(
            r"\b([A-Za-z_][A-Za-z0-9_]*)\s*(?:\[[^\]]*\]\s*)+$",
            declaration,
        )
        if array:
            return array.group(1), array.span(1)
        plain = re.search(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*$", declaration)
        if plain:
            return plain.group(1), plain.span(1)
        return None

    def prepare_source_member_wrappers(
        self,
        functions: Sequence[Mapping[str, Any]],
        body_declarations: Mapping[str, str] | None = None,
    ) -> None:
        """Expose proven non-virtual ``__thiscall`` owners as C++ methods.

        The address-stable ``st::fn_ADDRESS`` function remains the implementation
        identity.  These wrappers are a source-assembly view over an already
        recovered receiver boundary; they never create inheritance, a host vptr,
        or a new semantic owner.
        """
        candidates: dict[
            tuple[str, str, tuple[str, ...]], list[SourceMemberWrapper]
        ] = defaultdict(list)
        data_fields: dict[str, set[str]] = defaultdict(set)
        for record in self.records:
            if record["class"] != "StructureDB":
                continue
            path = self.canonical_path.get(str(record["path"]), str(record["path"]))
            data_fields[path].update(
                str(component.get("field_name") or "")
                for component in record["detail"]["components"]
                if component.get("field_name")
            )

        for function in functions:
            if (function.get("calling_convention") != "__thiscall" or
                    function.get("external") or function.get("thunk")):
                continue
            namespace = str(function.get("namespace") or "")
            if not namespace or namespace == "Global":
                continue
            owner_name = namespace.rsplit("::", 1)[-1]
            owner_paths = self.record_paths_by_name.get(owner_name, set())
            if len(owner_paths) != 1:
                self.issues.append(Issue(
                    "source_member_owner_ambiguous",
                    f"{function.get('address', '')} {namespace}: "
                    f"{len(owner_paths)} matching record paths",
                    str(function.get("address") or "").upper(),
                ))
                continue
            owner_path = next(iter(owner_paths))
            owner_record = self.by_path.get(owner_path)
            if owner_record is None or owner_record["class"] != "StructureDB":
                continue
            method_name = str(function.get("name") or "")
            if not IDENTIFIER_RE.fullmatch(method_name) or method_name in RESERVED:
                continue
            if method_name.lstrip("~") == owner_name:
                self.issues.append(Issue(
                    "source_member_lifetime_deferred",
                    f"{function.get('address', '')} {namespace}::{method_name}",
                    str(function.get("address") or "").upper(),
                ))
                continue
            if method_name in data_fields[owner_path]:
                self.issues.append(Issue(
                    "source_member_field_collision",
                    f"{function.get('address', '')} {namespace}::{method_name}",
                    str(function.get("address") or "").upper(),
                ))
                continue
            if "RECOVERED_VIRTUAL_METHOD" in function.get("tags", ()):
                continue
            parameters = list(function.get("parameters") or ())
            if not parameters:
                continue
            receiver_type = self._display_type_key(str(parameters[0].get("type") or ""))
            expected_receiver = self._display_type_key(owner_name + " *")
            if receiver_type != expected_receiver:
                self.issues.append(Issue(
                    "source_member_receiver_mismatch",
                    f"{function.get('address', '')} {namespace}::{method_name}: "
                    f"receiver={parameters[0].get('type')!r}",
                    str(function.get("address") or "").upper(),
                ))
                continue
            address = str(function["address"]).upper()
            return_type = self._signature_return_type(
                function,
                (body_declarations or {}).get(address),
            )
            if return_type is None:
                continue
            parameter_types: list[str] = []
            declarations: list[str] = []
            argument_names: list[str] = []
            exact_parameters = None
            parameter_parse_failed = False
            body_declaration = (body_declarations or {}).get(address)
            if body_declaration:
                exact_parameters = self._body_parameters(body_declaration, address)
            if exact_parameters:
                for declaration in exact_parameters[1:]:
                    named = self._declaration_name(declaration)
                    if named is None:
                        parameter_parse_failed = True
                        break
                    name, span = named
                    type_text = declaration[:span[0]] + declaration[span[1]:]
                    parameter_types.append(self._display_type_key(type_text))
                    declarations.append(declaration)
                    argument_names.append(name)
            else:
                for index, parameter in enumerate(parameters[1:], 1):
                    type_text = str(parameter.get("type") or "undefined4")
                    name = safe_identifier(
                        str(parameter.get("name") or f"param_{index}"), "param"
                    )
                    parameter_types.append(self._display_type_key(type_text))
                    declarations.append(f"{type_text} {name}")
                    argument_names.append(name)
            if parameter_parse_failed or len(declarations) != len(argument_names):
                continue
            wrapper = SourceMemberWrapper(
                owner_path=owner_path,
                owner_name=owner_name,
                member_name=method_name,
                address=address,
                return_type=return_type,
                parameter_types=tuple(parameter_types),
                parameters=tuple(declarations),
                argument_names=tuple(argument_names),
            )
            candidates[(owner_path, method_name, wrapper.parameter_types)].append(
                wrapper
            )

        virtual_names = {
            (path, wrapper.member_name)
            for path, wrappers in self.member_wrappers_by_record_path.items()
            for wrapper in wrappers
        }
        for key, wrappers in sorted(candidates.items()):
            if (key[0], key[1]) in virtual_names:
                continue
            if len(wrappers) != 1:
                addresses = ", ".join(item.address for item in wrappers)
                self.issues.append(Issue(
                    "source_member_overload_conflict",
                    f"{wrappers[0].owner_name}::{wrappers[0].member_name}: {addresses}",
                ))
                continue
            wrapper = wrappers[0]
            self.source_member_wrappers_by_record_path[wrapper.owner_path].append(
                wrapper
            )

    def _static_record_variables(self, body: str) -> dict[str, set[str]]:
        variables: dict[str, set[str]] = defaultdict(set)
        for name, paths in self.global_record_paths_by_name.items():
            variables[name].update(paths)
        pointer_declaration = re.compile(
            r"\b([A-Za-z_][A-Za-z0-9_]*)\s+(?:const\s+)?\*+\s*"
            r"(?:const\s+)?([A-Za-z_][A-Za-z0-9_]*)\b"
        )
        for match in pointer_declaration.finditer(body):
            type_name, variable = match.groups()
            variables[variable].update(self.record_paths_by_name.get(type_name, ()))
        value_declaration = re.compile(
            r"\b([A-Za-z_][A-Za-z0-9_]*)\s+"
            r"([A-Za-z_][A-Za-z0-9_]*)"
            r"(?:\s*\[[^;\]\n]+\])?\s*(?=[,;)={])"
        )
        for match in value_declaration.finditer(body):
            type_name, variable = match.groups()
            variables[variable].update(self.record_paths_by_name.get(type_name, ()))
        return variables

    def observe_field_accesses(self, body: str) -> None:
        """Retain exact anonymous-byte members which exported code names.

        Ghidra may render an access through a typed pointer as
        ``value->field_0x1af`` even though the exported structure still contains
        one unnamed byte at that offset.  Coalescing every unnamed byte into a
        storage array then loses a declaration which the body legitimately
        references.  Recover only the path/offset pairs whose receiver has an
        explicit static pointer type in the same body.  This is source assembly,
        not a semantic field-type inference: the materialized view stays one
        exact byte.
        """
        variables = self._static_record_variables(body)

        for match in re.finditer(
            r"\b([A-Za-z_][A-Za-z0-9_]*)->field_0x([0-9A-Fa-f]+)", body
        ):
            variable, raw_offset = match.groups()
            paths = variables.get(variable, ())
            if len(paths) != 1:
                continue
            self.required_gap_fields[next(iter(paths))].add(int(raw_offset, 16))
        for match in re.finditer(
            r"\b([A-Za-z_][A-Za-z0-9_]*)"
            r"((?:->[A-Za-z_][A-Za-z0-9_]*)+)->"
            r"field_0x([0-9A-Fa-f]+)", body
        ):
            variable, raw_chain, raw_offset = match.groups()
            paths = variables.get(variable, ())
            if len(paths) != 1:
                continue
            path = next(iter(paths))
            resolved = True
            for field_name in raw_chain.split("->")[1:]:
                target = self.pointer_fields_by_record_path.get(path, {}).get(
                    field_name
                )
                if target is None:
                    resolved = False
                    break
                path = target
            if resolved:
                self.required_gap_fields[path].add(int(raw_offset, 16))
        for match in re.finditer(
            r"\b([A-Za-z_][A-Za-z0-9_]*)\s*"
            r"(?:\[[^\]\n]+\])?\.field_0x([0-9A-Fa-f]+)", body
        ):
            variable, raw_offset = match.groups()
            paths = variables.get(variable, ())
            if len(paths) != 1:
                continue
            self.required_gap_fields[next(iter(paths))].add(int(raw_offset, 16))

    def require_exact_gap_field(
        self, display_name: str, offset: int, pointer_access: bool
    ) -> bool:
        """Materialize one exact unnamed byte reached through a typed expression.

        ``observe_field_accesses`` intentionally has a small declaration parser.
        The source assembler has a stronger exact expression walker which can
        resolve indexed inline arrays and nested by-value members.  This method
        accepts that already resolved display type, but still requires one
        unique physical record and one exact unnamed one-byte component.  A
        containing wide member or a missing component is not a field-recovery
        licence and remains compiler/audit debt.
        """
        targets: set[str] = set()
        for current in self._display_record_paths(
                display_name, pointer_access, allow_name_fallback=True):
            record = self.by_path.get(current)
            if record is None or record["class"] != "StructureDB":
                continue
            candidates = [
                item for item in record["detail"].get("components", ())
                if int(item.get("offset", -1)) == offset
            ]
            if len(candidates) != 1:
                continue
            component = candidates[0]
            if (component.get("field_name") or
                    int(component.get("length", 0)) != 1 or
                    component.get("type") not in {"/undefined", "/-BAD-", ""}):
                continue
            targets.add(current)
        if len(targets) != 1:
            return False
        self.required_gap_fields[next(iter(targets))].add(offset)
        return True

    def _prepare_names(self) -> None:
        named: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for record in self.records:
            if record["class"] == "FunctionDefinitionDB":
                digest = hashlib.sha256(record["path"].encode()).hexdigest()[:8]
                self.fn_name[record["path"]] = (
                    f"STFnType_{safe_identifier(record['name'])}_{digest}"
                )
                continue
            if record["class"] in {"PointerDB", "ArrayDB"}:
                continue
            named[record["name"]].append(record)

        for name, candidates in named.items():
            if name in STANDARD_TYPE_NAMES:
                for record in candidates:
                    self.public_name[record["path"]] = name
                    self.skipped_paths.add(record["path"])
                continue
            chosen = max(candidates, key=self._canonical_score)
            c_name = safe_identifier(name, "STType")
            for record in candidates:
                self.public_name[record["path"]] = c_name
                self.canonical_path[record["path"]] = chosen["path"]
                if record is not chosen:
                    self.skipped_paths.add(record["path"])
            if len(candidates) > 1:
                detail = ", ".join(record["path"] for record in candidates)
                self.issues.append(Issue(
                    "type_name_collision",
                    f"{name}: selected {chosen['path']}; aliases {detail}",
                ))

    @staticmethod
    def _canonical_score(record: Mapping[str, Any]) -> tuple[int, int, int, int, str]:
        path = str(record["path"])
        kind = str(record["class"])
        description = str(record.get("description") or "")
        return (
            200 if "[ST_SEMANTIC_ANCHOR]" in description else 0,
            100 if "/SubmarineTitans/Recovered/" in path else 0,
            20 if kind in {"StructureDB", "UnionDB", "EnumDB", "TypedefDB"} else 0,
            5 if kind == "TypedefDB" else 0,
            path,
        )

    def type_name(self, path: str) -> str:
        if path == "/undefined":
            return "undefined"
        if path in {"", "/-BAD-"}:
            if path not in self.reported_missing_paths:
                self.reported_missing_paths.add(path)
                self.issues.append(Issue("missing_type_path", path or "<empty>"))
            return "undefined"
        record = self.by_path.get(path)
        if record is None:
            bitfield = re.fullmatch(r"/dword:(\d+)", path)
            if bitfield:
                return "uint32_t"
            leaf = path.rsplit("/", 1)[-1]
            if leaf.endswith(" *32"):
                return f"{safe_identifier(leaf[:-3].strip())} *"
            if leaf.endswith(" *"):
                return f"{safe_identifier(leaf[:-2].strip())} *"
            if path not in self.reported_missing_paths:
                self.reported_missing_paths.add(path)
                self.issues.append(Issue("missing_type_path", path))
            return safe_identifier(leaf or "undefined4", "STMissingType")
        kind = record["class"]
        if kind == "PointerDB":
            return self.type_name(record["detail"]["points_to"]) + " *"
        if kind == "ArrayDB":
            detail = record["detail"]
            return f"{self.type_name(detail['element_type'])}[{detail['element_count']}]"
        if kind == "FunctionDefinitionDB":
            return self.fn_name[path]
        if kind in self.public_name:
            return self.public_name[path]
        return self._primitive_name(record)

    @staticmethod
    def _primitive_name(record: Mapping[str, Any]) -> str:
        path = str(record["path"])
        mapping = {
            "/bool": "bool", "/byte": "byte", "/char": "char",
            "/double": "double", "/dword": "dword", "/float": "float",
            "/float10": "float10", "/int": "int", "/long": "int32_t",
            "/longlong": "longlong", "/short": "short", "/uchar": "uchar",
            "/uint": "uint", "/ulong": "ulong", "/ulonglong": "ulonglong",
            "/undefined1": "undefined1", "/undefined2": "undefined2",
            "/undefined4": "undefined4", "/undefined5": "undefined5",
            "/undefined6": "undefined6", "/undefined8": "undefined8",
            "/ushort": "ushort", "/void": "void", "/wchar16": "wchar16",
            "/wchar_t": "wchar_t", "/word": "word",
            "/ImageBaseOffset32": "ImageBaseOffset32",
        }
        return mapping.get(path, safe_identifier(str(record["name"]), "STLeaf"))

    def declaration(self, path: str, name: str) -> str:
        record = self.by_path.get(path)
        if record is None:
            bitfield = re.fullmatch(r"/dword:(\d+)", path)
            if bitfield:
                return f"uint32_t {name} : {bitfield.group(1)}"
            return f"{self.type_name(path)} {name}"
        kind = record["class"]
        if kind == "PointerDB":
            target = record["detail"]["points_to"]
            target_record = self.by_path.get(target)
            inner = f"*{name}"
            if target_record and target_record["class"] in {"ArrayDB", "FunctionDefinitionDB"}:
                inner = f"(*{name})"
            return self.declaration(target, inner)
        if kind == "ArrayDB":
            detail = record["detail"]
            return self.declaration(
                detail["element_type"], f"{name}[{detail['element_count']}]"
            )
        if kind == "FunctionDefinitionDB":
            detail = record["detail"]
            arguments = []
            for index, argument in enumerate(detail["arguments"]):
                arg_name = safe_identifier(argument.get("name") or f"arg_{index}")
                arguments.append(self.declaration(argument["type"], arg_name))
            if detail.get("varargs"):
                arguments.append("...")
            if not arguments:
                arguments.append("void")
            convention = detail.get("calling_convention") or ""
            convention = "" if convention == "unknown" else convention
            result = self.type_name(detail["return_type"])
            middle = " ".join(part for part in (convention, name) if part)
            return f"{result} {middle}({', '.join(arguments)})"
        return f"{self.type_name(path)} {name}"

    @functools.lru_cache(maxsize=None)
    def display_declaration(self, display_name: str, name: str) -> str | None:
        """Resolve an exported Listing display type back to its exact type path.

        globals.jsonl intentionally carries Ghidra's display spelling rather
        than an internal datatype path.  Pointer and array spellings are still
        authoritative when every matching exported datatype renders the same C++
        declarator.  Requiring declarator agreement avoids selecting one of two
        semantically different same-named records by proposal or export order.
        """
        candidates = self.paths_by_display_name.get(display_name, set())
        declarations = {self.declaration(path, name) for path in candidates}
        if len(declarations) == 1:
            return next(iter(declarations))
        return None

    @functools.lru_cache(maxsize=None)
    def display_type_expression(self, display_name: str) -> str | None:
        """Render an unambiguous Listing display type as a C++ type-id.

        Function pointers and arrays need an abstract declarator and are not
        valid template arguments after merely removing an identifier, so this
        intentionally accepts only ordinary scalar/pointer spellings.
        """
        marker = "st_boundary_value"
        declaration = self.display_declaration(display_name, marker)
        if declaration is None:
            compact = re.sub(r"\s+", " ", display_name).strip()
            if re.fullmatch(
                r"(?:const\s+)?[A-Za-z_][A-Za-z0-9_:]*(?:\s*\*+)?",
                compact,
            ):
                return compact
            return None
        if re.search(
                rf"\(\s*(?:__[A-Za-z0-9_]+\s+)?\*\s*{marker}\s*\)",
                declaration):
            aliases: set[str] = set()
            for path in self.paths_by_display_name.get(display_name, ()):
                current = self._unwrap_typedef_path(path, set())
                record = self.by_path.get(current) if current else None
                if record is None or record["class"] != "PointerDB":
                    continue
                target = self.by_path.get(str(record["detail"]["points_to"]))
                if target is not None and target["class"] == "FunctionDefinitionDB":
                    aliases.add(self.type_name(path))
            return next(iter(aliases)) if len(aliases) == 1 else None
        if "[" in declaration or "]" in declaration:
            return None
        if not re.search(rf"\b{marker}\b", declaration):
            return None
        result = re.sub(rf"\b{marker}\b", "", declaration).strip()
        return re.sub(r"\s+", " ", result)

    @functools.lru_cache(maxsize=None)
    def display_pointer_kind(self, display_name: str) -> str | None:
        """Return ``generic`` or ``concrete`` for an exact pointer display.

        A typedef is followed to its storage type.  All same-spelled exported
        candidates must agree; name collisions otherwise remain unresolved.
        ``void`` and Ghidra ``undefinedN`` pointees are neutral byte/word views,
        not recovered semantic object types.
        """
        candidates = self.paths_by_display_name.get(display_name, set())
        kinds = {
            kind for path in candidates
            if (kind := self._pointer_kind(path, set())) is not None
        }
        if len(kinds) == 1:
            return next(iter(kinds))
        compact = re.sub(r"\s+", "", display_name)
        fallback = re.fullmatch(
            r"(?:const)?(void|code|byte|uchar|uint1|undefined(?:1|2|3|4|5|6|8)?)\*+", compact
        )
        if fallback:
            return "generic"
        if re.fullmatch(
            r"(?:const)?[A-Za-z_][A-Za-z0-9_:]*\*+", compact
        ):
            return "concrete"
        return None

    @functools.lru_cache(maxsize=None)
    def display_is_void_pointer(self, display_name: str) -> bool:
        """Whether a display spelling resolves exactly to ``void *``.

        Win32 aliases such as ``LPVOID`` do not contain a literal star, but the emitted
        typedef still has ordinary C++ object-pointer conversion rules.  Follow the exported
        datatype graph instead of making every such assignment use a project helper.
        """
        candidates = self.paths_by_display_name.get(display_name, set())
        results: set[bool] = set()
        for path in candidates:
            current = self._unwrap_typedef_path(path, set())
            record = self.by_path.get(current) if current else None
            if record is None or record["class"] != "PointerDB":
                results.add(False)
                continue
            pointee = self._unwrap_typedef_path(
                str(record["detail"]["points_to"]), set()
            )
            results.add(pointee == "/void")
        if len(results) == 1:
            return next(iter(results))
        return re.sub(r"\s+", "", display_name) in {"void*", "constvoid*"}

    def display_is_neutral_storage_pointer(self, display_name: str) -> bool:
        """Whether a pointer is an exact byte/word storage view.

        This deliberately excludes signed semantic scalars and every structure pointer.  It is
        used only when the expression is independently known to be an address of storage.
        """
        pointee = self.display_pointee_type(display_name)
        if pointee is None:
            return False
        key = self.cpp_type_key(pointee)
        return key in {
            "uint8_t", "uint16_t", "uint32_t", "uint64_t",
            "unsigned_long", "char",
        }

    @functools.lru_cache(maxsize=None)
    def display_integer_pointer_width(self, display_name: str) -> int | None:
        """Return an exact primitive-integer pointee width.

        Equal-width signed/unsigned and Win32 alias pointers are storage views
        of the same x86 bytes but remain distinct C++ pointer types.  Records,
        enums, floats, void and function pointers are deliberately excluded.
        """
        pointee = self.display_pointee_type(display_name)
        if pointee is None:
            return None
        # Prefer the emitted C++ identity.  Ghidra's concrete byte/word classes
        # are named ByteDataType/ShortDataType rather than IntegerDataType, but
        # they still emit the same exact primitive storage types as byte,
        # undefined1, WORD, and their Win32 typedefs.
        key = self.cpp_type_key(pointee)
        widths = {
            "uint8_t": 1, "int8_t": 1, "char": 1,
            "uint16_t": 2, "int16_t": 2, "short": 2,
            "uint32_t": 4, "int32_t": 4, "int": 4,
            "unsigned_long": 4, "long": 4,
            "size_t": 4,
            "uint64_t": 8, "int64_t": 8,
        }
        if key in widths:
            return widths[key]
        candidates = self.paths_by_display_name.get(pointee, set())
        if candidates:
            widths: set[int] = set()
            for path in candidates:
                current = self._unwrap_typedef_path(path, set())
                record = self.by_path.get(current) if current else None
                if record is None:
                    return None
                kind = str(record.get("class") or "")
                if not (kind.endswith("IntegerDataType") or
                        kind.startswith("Undefined")):
                    return None
                width = int(record.get("length", -1))
                if width <= 0:
                    return None
                widths.add(width)
            return next(iter(widths)) if len(widths) == 1 else None
        return widths.get(key)

    @functools.lru_cache(maxsize=None)
    def display_integer_scalar_width(self, display_name: str) -> int | None:
        """Return the exact emitted primitive-integer width, if any."""
        key = self.cpp_type_key(display_name)
        return {
            "uint8_t": 1, "int8_t": 1, "char": 1,
            "uint16_t": 2, "int16_t": 2, "short": 2,
            "uint32_t": 4, "int32_t": 4, "int": 4,
            "unsigned_long": 4, "long": 4, "size_t": 4,
            "uint64_t": 8, "int64_t": 8,
        }.get(key)

    @functools.lru_cache(maxsize=None)
    def display_pointee_type(self, display_name: str) -> str | None:
        """Return the unanimous pointee type for one exported display name."""
        results: set[str] = set()
        for path in self.paths_by_display_name.get(display_name, ()):
            current = self._unwrap_typedef_path(path, set())
            record = self.by_path.get(current) if current else None
            if record is None or record["class"] != "PointerDB":
                continue
            results.add(self.type_name(str(record["detail"]["points_to"])))
        if len(results) == 1:
            return next(iter(results))
        compact = re.sub(r"\s+", " ", display_name).strip()
        fallback = re.fullmatch(r"(.+?)\s*\*", compact)
        return fallback.group(1).strip() if fallback else None

    @functools.lru_cache(maxsize=None)
    def display_element_type(self, display_name: str) -> str | None:
        """Return an exact array element (or pointer pointee) display type."""
        results: set[str] = set()
        for path in self.paths_by_display_name.get(display_name, ()):
            current = self._unwrap_typedef_path(path, set())
            record = self.by_path.get(current) if current else None
            if record is None:
                continue
            if record["class"] == "ArrayDB":
                results.add(self.type_name(str(record["detail"]["element_type"])))
            elif record["class"] == "PointerDB":
                results.add(self.type_name(str(record["detail"]["points_to"])))
        if len(results) == 1:
            return next(iter(results))
        compact = re.sub(r"\s+", " ", display_name).strip()
        array = re.fullmatch(r"(.+?)\s*\[[^]]+\]", compact)
        if array:
            return array.group(1).strip()
        return self.display_pointee_type(display_name)

    @functools.lru_cache(maxsize=None)
    def display_array_decay_type(self, display_name: str) -> str | None:
        """Return the exact pointer type produced by C array-to-pointer decay.

        This deliberately accepts arrays only.  ``display_element_type`` also
        follows pointers and therefore cannot be used to decide whether a value
        expression denotes an array object whose C++ boundary type is ``T *``.
        """
        elements: set[str] = set()
        for path in self.paths_by_display_name.get(display_name, ()):
            current = self._unwrap_typedef_path(path, set())
            record = self.by_path.get(current) if current else None
            if record is None or record["class"] != "ArrayDB":
                continue
            elements.add(self.type_name(str(record["detail"]["element_type"])))
        if len(elements) == 1:
            return next(iter(elements)) + " *"
        compact = re.sub(r"\s+", " ", display_name).strip()
        array = re.fullmatch(r"(.+?)\s*\[[^]]+\]", compact)
        return array.group(1).strip() + " *" if array else None

    @functools.lru_cache(maxsize=None)
    def display_zero_member_for_pointer_conversion(
        self, source_display: str, target_display: str
    ) -> str | None:
        """Find an exact named offset-zero view matching a pointer target.

        A generated record passed where ``T *`` is expected often denotes its
        first storage member (for example an output count).  This is not a
        reinterpretation when the exported graph proves one unique source
        record, one unique target pointee, and an exactly matching component at
        offset zero.  Returning the member name lets the source projection use
        ``&value->member`` and preserve both object identities.
        """
        source_records: set[str] = set()
        for path in self.paths_by_display_name.get(source_display, ()):
            current = self._unwrap_typedef_path(path, set())
            pointer = self.by_path.get(current) if current else None
            if pointer is None or pointer["class"] != "PointerDB":
                continue
            pointee = self._unwrap_typedef_path(
                str(pointer["detail"]["points_to"]), set()
            )
            record = self.by_path.get(pointee) if pointee else None
            if record is not None and record["class"] in self.RECORD_KINDS:
                source_records.add(self.canonical_path.get(pointee, pointee))
        target_pointees: set[str] = set()
        for path in self.paths_by_display_name.get(target_display, ()):
            current = self._unwrap_typedef_path(path, set())
            pointer = self.by_path.get(current) if current else None
            if pointer is None or pointer["class"] != "PointerDB":
                continue
            pointee = self._unwrap_typedef_path(
                str(pointer["detail"]["points_to"]), set()
            )
            if pointee:
                target_pointees.add(self.canonical_path.get(pointee, pointee))
        if len(source_records) != 1 or len(target_pointees) != 1:
            return None
        record_path = next(iter(source_records))
        target_path = next(iter(target_pointees))
        record = self.by_path.get(record_path)
        target = self.by_path.get(target_path)
        if record is None or target is None:
            return None
        target_length = int(target.get("length", -1))
        matches: set[str] = set()
        for item in record["detail"].get("components", ()):
            member_path = self._unwrap_typedef_path(str(item.get("type") or ""), set())
            member_path = self.canonical_path.get(member_path, member_path)
            name = str(item.get("field_name") or "")
            if (int(item.get("offset", -1)) == 0 and
                    int(item.get("length", -1)) == target_length and
                    member_path == target_path and IDENTIFIER_RE.fullmatch(name)):
                matches.add(name)
        return next(iter(matches)) if len(matches) == 1 else None

    @functools.lru_cache(maxsize=None)
    def display_member_type(
        self, display_name: str, field_name: str, pointer_access: bool,
        allow_name_fallback: bool = False,
    ) -> str | None:
        """Resolve a named member through the exact exported record graph.

        This follows typedefs and, for ``->`` only, one pointer edge.  Duplicate
        datatype paths are harmless only when every viable record yields the
        same rendered member type.
        """
        results: set[str] = set()
        for current in self._display_record_paths(
                display_name, pointer_access, allow_name_fallback):
            record = self.by_path.get(current)
            if record is None or record["class"] not in self.RECORD_KINDS:
                continue
            matches = []
            raw_gap = re.fullmatch(
                r"field_(?:0x)?([0-9A-Fa-f]+)", field_name
            )
            for item in record["detail"].get("components", ()):
                actual = str(item.get("field_name") or "")
                synthesized = (
                    f"field{item['ordinal']}_0x{int(item['offset']):x}"
                    if not actual else actual
                )
                if field_name == synthesized or (
                    raw_gap is not None and
                    int(item["offset"]) == int(raw_gap.group(1), 16)
                ):
                    matches.append(item)
            if len(matches) == 1:
                results.add(self.type_name(str(matches[0]["type"])))
        return next(iter(results)) if len(results) == 1 else None

    @functools.lru_cache(maxsize=None)
    def display_member_offset(
        self, display_name: str, field_name: str, pointer_access: bool
    ) -> int | None:
        """Return one exact byte offset for a named exported member."""
        offsets: set[int] = set()
        viable = 0
        for current in self._display_record_paths(display_name, pointer_access):
            record = self.by_path.get(current)
            if record is None or record["class"] not in self.RECORD_KINDS:
                continue
            viable += 1
            matches = [
                item for item in record["detail"].get("components", ())
                if str(item.get("field_name") or "") == field_name
            ]
            if len(matches) != 1:
                return None
            offsets.add(int(matches[0]["offset"]))
        return next(iter(offsets)) if viable > 0 and len(offsets) == 1 else None

    @functools.lru_cache(maxsize=None)
    def display_storage_length(self, display_name: str) -> int | None:
        """Return the unanimous exact storage width of one display type."""
        lengths: set[int] = set()
        for path in self.paths_by_display_name.get(display_name, ()):
            current = self._unwrap_typedef_path(path, set())
            record = self.by_path.get(current) if current else None
            if record is not None:
                length = int(record.get("length", -1))
                if length >= 0:
                    lengths.add(length)
        return next(iter(lengths)) if len(lengths) == 1 else None

    @functools.lru_cache(maxsize=None)
    def display_record_length(self, display_name: str) -> int | None:
        """Return one unanimous by-value record length, otherwise ``None``."""
        lengths: set[int] = set()
        for path in self.paths_by_display_name.get(display_name, ()):
            current = self._unwrap_typedef_path(path, set())
            record = self.by_path.get(current) if current else None
            if record is not None and record["class"] in self.RECORD_KINDS:
                lengths.add(int(record.get("length", -1)))
        return next(iter(lengths)) if len(lengths) == 1 else None

    @functools.lru_cache(maxsize=None)
    def display_machine_word_member(self, display_name: str) -> str | None:
        """Return one exact offset-zero 32-bit scalar storage view."""
        views: set[tuple[int, str]] = set()
        priorities = {
            "/undefined4": 0, "/dword": 1, "/uint": 2, "/ulong": 3,
            "/WinDef.h/DWORD": 4,
        }
        for path in self.paths_by_display_name.get(display_name, ()):
            current = self._unwrap_typedef_path(path, set())
            record = self.by_path.get(current) if current else None
            if (record is None or record["class"] not in self.RECORD_KINDS or
                    int(record.get("length", -1)) != 4):
                continue
            for item in record["detail"].get("components", ()):
                field_name = str(item.get("field_name") or "")
                type_path = str(item.get("type") or "")
                if (field_name and int(item["offset"]) == 0 and
                        int(item["length"]) == 4 and type_path in priorities):
                    views.add((priorities[type_path], field_name))
        if not views:
            return None
        best = min(priority for priority, _ in views)
        names = {name for priority, name in views if priority == best}
        return next(iter(names)) if len(names) == 1 else None

    @functools.lru_cache(maxsize=None)
    def display_machine_word_scalar(self, display_name: str) -> bool:
        """Whether an exact display type is a 32-bit integral storage word.

        The generated tree is compiled by a 64-bit host compiler, while every
        recovered ABI value belongs to the 32-bit image.  Pointer-to-word
        conversions therefore need an explicit compatibility boundary not only
        for Ghidra's ``undefined4`` spelling, but also for exact four-byte
        integer typedefs such as ``HRESULT`` and ``DWORD``.  Records, arrays,
        pointers, floats and host-width guesses are deliberately excluded.
        """
        candidates = self.paths_by_display_name.get(display_name, set())
        if candidates:
            results = {
                self._machine_word_scalar_path(path, set())
                for path in candidates
            }
            return results == {True}
        compact = re.sub(r"\s+", "", display_name)
        return compact in {
            "int", "uint", "dword", "long", "ulong", "undefined4",
            "int32_t", "uint32_t",
        }

    def _machine_word_scalar_path(self, path: str, seen: set[str]) -> bool:
        if path in seen:
            return False
        seen = set(seen)
        seen.add(path)
        record = self.by_path.get(path)
        if record is None or int(record.get("length", -1)) != 4:
            return False
        kind = str(record.get("class") or "")
        if kind == "TypedefDB":
            return self._machine_word_scalar_path(
                str(record.get("detail", {}).get("base_type") or ""), seen
            )
        return kind.endswith("IntegerDataType") or kind in {
            "EnumDB", "Undefined4DataType",
        }

    @functools.lru_cache(maxsize=None)
    def display_member_name_at_offset(
        self, display_name: str, offset: int, pointer_access: bool
    ) -> str | None:
        """Resolve a raw ``field_0xN`` spelling to one exact existing member."""
        names: set[str] = set()
        viable = 0
        for current in self._display_record_paths(display_name, pointer_access):
            record = self.by_path.get(current)
            if record is None or record["class"] not in self.RECORD_KINDS:
                continue
            viable += 1
            matches = [
                item for item in record["detail"].get("components", ())
                if int(item.get("offset", -1)) == offset
            ]
            if len(matches) != 1:
                return None
            item = matches[0]
            name = str(item.get("field_name") or "")
            # Unnamed undefined components are emitted as aggregate padding,
            # not as individually addressable C++ members.  Keep the raw
            # spelling so observe_field_accesses() can materialize its exact
            # view instead of inventing a declaration which the header omits.
            if not name or not IDENTIFIER_RE.fullmatch(name):
                return None
            names.add(name)
        return next(iter(names)) if viable > 0 and len(names) == 1 else None

    @functools.lru_cache(maxsize=None)
    def _display_record_paths(
        self, display_name: str, pointer_access: bool,
        allow_name_fallback: bool = False,
    ) -> frozenset[str]:
        """Resolve one display spelling to its exact physical record paths.

        Ghidra exports every concrete record, but it does not necessarily emit
        a standalone PointerDB for every ``Owner *`` spelling present in a
        function signature.  Follow exported PointerDB/typedef paths first.  A
        missing pointer record may fall back only to one unique generated C++
        record name; this recovers declaration assembly, not ownership or
        layout evidence.
        """
        results: set[str] = set()
        for path in self.paths_by_display_name.get(display_name, ()):
            current = self._unwrap_typedef_path(path, set())
            record = self.by_path.get(current) if current else None
            if pointer_access:
                if record is None or record["class"] != "PointerDB":
                    continue
                current = self._unwrap_typedef_path(
                    str(record["detail"]["points_to"]), set()
                )
                record = self.by_path.get(current) if current else None
            if record is None or record["class"] not in self.RECORD_KINDS:
                continue
            results.add(self.canonical_path.get(str(current), str(current)))
        if results or not allow_name_fallback:
            return frozenset(results)

        record_name = (
            self.display_pointee_type(display_name)
            if pointer_access else re.sub(r"\s+", " ", display_name).strip()
        )
        if not record_name:
            return frozenset()
        candidates = self.record_paths_by_name.get(record_name, set())
        return frozenset(candidates) if len(candidates) == 1 else frozenset()

    @functools.lru_cache(maxsize=None)
    def display_generated_record_view_compatible(
        self, source_display: str, target_display: str
    ) -> bool:
        """Prove an exact generated record pointer can use an anonymous view.

        This does not merge datatype identities.  It only permits an audited
        C++ boundary cast when the callee's script-owned anonymous pointer shape
        is a byte-for-byte subset of another script-owned record of the same
        extent.  The physical source record remains authoritative.
        """
        source_paths = self._display_record_pointer_paths(source_display)
        target_paths = self._display_record_pointer_paths(target_display)
        if len(source_paths) != 1 or len(target_paths) != 1:
            return False
        source_path = next(iter(source_paths))
        target_path = next(iter(target_paths))
        if source_path == target_path:
            return False
        source = self.by_path.get(source_path)
        target = self.by_path.get(target_path)
        if source is None or target is None:
            return False
        target_description = str(target.get("description") or "")
        source_description = str(source.get("description") or "")
        if ("[STPointerShapeApplier]" not in target_description or
                "AnonShape_" not in str(target.get("name") or "") or
                not source_description.startswith("[ST")):
            return False
        if int(source.get("length", -1)) != int(target.get("length", -2)):
            return False
        source_components = {
            (int(item.get("offset", -1)), int(item.get("length", -1))): item
            for item in source["detail"].get("components", ())
        }
        constraints = 0
        for item in target["detail"].get("components", ()):
            target_type = str(item.get("type") or "")
            if target_type in {"", "/undefined"}:
                continue
            constraints += 1
            key = (int(item.get("offset", -1)), int(item.get("length", -1)))
            other = source_components.get(key)
            if other is None or not self._storage_view_compatible(
                    str(other.get("type") or ""), target_type, key[1]):
                return False
        return constraints >= 2

    def _display_record_pointer_paths(self, display_name: str) -> set[str]:
        result: set[str] = set()
        for path in self.paths_by_display_name.get(display_name, ()):
            current = self._unwrap_typedef_path(path, set())
            pointer = self.by_path.get(current) if current else None
            if pointer is None or pointer["class"] != "PointerDB":
                continue
            pointee = self._unwrap_typedef_path(
                str(pointer["detail"]["points_to"]), set()
            )
            record = self.by_path.get(pointee) if pointee else None
            if record is not None and record["class"] in self.RECORD_KINDS:
                result.add(self.canonical_path.get(pointee, pointee))
        return result

    def _storage_view_compatible(
        self, source_path: str, target_path: str, length: int
    ) -> bool:
        source = self._unwrap_typedef_path(source_path, set())
        target = self._unwrap_typedef_path(target_path, set())
        if self.canonical_path.get(source, source) == self.canonical_path.get(target, target):
            return True
        source_record = self.by_path.get(source) if source else None
        target_record = self.by_path.get(target) if target else None
        if source_record is None or target_record is None:
            return False
        if (int(source_record.get("length", -1)) != length or
                int(target_record.get("length", -1)) != length):
            return False
        if source_record["class"] == "PointerDB" and target_record["class"] == "PointerDB":
            return length == 4
        if (str(target_record["class"]).startswith("Undefined") and
                target_record["class"] != "UndefinedDataType" and
                source_record["class"] not in self.RECORD_KINDS and
                source_record["class"] not in {
                    "PointerDB", "ArrayDB", "FunctionDefinitionDB",
                }):
            return True
        scalar = lambda record: (
            str(record["class"]).endswith("IntegerDataType") or
            record["class"] in {"EnumDB", "Undefined1DataType", "Undefined2DataType",
                                "Undefined4DataType", "Undefined8DataType"}
        )
        return scalar(source_record) and scalar(target_record)

    @functools.lru_cache(maxsize=None)
    def display_function_parameters(
        self, display_name: str
    ) -> tuple[str, ...] | None:
        """Return the exact arguments of one rendered function-pointer type."""
        signatures: set[tuple[str, ...]] = set()
        for path in self.paths_by_display_name.get(display_name, ()):
            current = self._unwrap_typedef_path(path, set())
            record = self.by_path.get(current) if current else None
            if record is not None and record["class"] == "PointerDB":
                current = self._unwrap_typedef_path(
                    str(record["detail"]["points_to"]), set()
                )
                record = self.by_path.get(current) if current else None
            if record is None or record["class"] != "FunctionDefinitionDB":
                continue
            signatures.add(tuple(
                self.type_name(str(argument["type"]))
                for argument in record["detail"].get("arguments", ())
            ))
        return next(iter(signatures)) if len(signatures) == 1 else None

    @functools.lru_cache(maxsize=None)
    def display_function_signature(
        self, display_name: str
    ) -> tuple[str, str, tuple[str, ...], bool] | None:
        """Return one exact emitted C++ function-pointer signature.

        Generated callback definitions at different datatype paths are aliases
        of one C++ function type when convention, result, fixed arguments and
        varargs agree.  Treating those aliases as unrelated creates a cast at
        every callsite even though the compiler sees the same type.
        """
        signatures: set[tuple[str, str, tuple[str, ...], bool]] = set()
        for path in self.paths_by_display_name.get(display_name, ()):
            current = self._unwrap_typedef_path(path, set())
            record = self.by_path.get(current) if current else None
            if record is not None and record["class"] == "PointerDB":
                current = self._unwrap_typedef_path(
                    str(record["detail"]["points_to"]), set()
                )
                record = self.by_path.get(current) if current else None
            if record is None or record["class"] != "FunctionDefinitionDB":
                continue
            detail = record["detail"]
            convention = str(detail.get("calling_convention") or "")
            convention = "" if convention == "unknown" else convention
            signatures.add((
                convention,
                self.cpp_type_key(self.type_name(str(detail["return_type"]))),
                tuple(
                    self.cpp_type_key(self.type_name(str(argument["type"])))
                    for argument in detail.get("arguments", ())
                ),
                bool(detail.get("varargs")),
            ))
        return next(iter(signatures)) if len(signatures) == 1 else None

    @functools.lru_cache(maxsize=None)
    def display_function_machine_signature(
        self, display_name: str
    ) -> tuple[str, int, tuple[int, ...], bool] | None:
        """Return the exact x86 storage ABI of a function-pointer display.

        Signedness and semantic pointee names are deliberately absent here:
        they matter to C++ type identity, but not to matching an address-stored
        callback with the lexical family which consumes one machine word per
        argument.  Convention, arity, varargs and every storage width still
        have to agree exactly.
        """
        signatures: set[tuple[str, int, tuple[int, ...], bool]] = set()
        for path in self.paths_by_display_name.get(display_name, ()):
            current = self._unwrap_typedef_path(path, set())
            record = self.by_path.get(current) if current else None
            if record is not None and record["class"] == "PointerDB":
                current = self._unwrap_typedef_path(
                    str(record["detail"]["points_to"]), set()
                )
                record = self.by_path.get(current) if current else None
            if record is None or record["class"] != "FunctionDefinitionDB":
                continue
            detail = record["detail"]
            convention = str(detail.get("calling_convention") or "")
            convention = "" if convention == "unknown" else convention
            return_width = self._path_storage_length(
                str(detail.get("return_type") or "")
            )
            argument_widths = tuple(
                self._path_storage_length(str(argument.get("type") or ""))
                for argument in detail.get("arguments", ())
            )
            if return_width is None or any(
                    width is None for width in argument_widths):
                continue
            signatures.add((
                convention,
                return_width,
                tuple(int(width) for width in argument_widths),
                bool(detail.get("varargs")),
            ))
        return next(iter(signatures)) if len(signatures) == 1 else None

    def _path_storage_length(self, path: str) -> int | None:
        current = self._unwrap_typedef_path(path, set())
        record = self.by_path.get(current) if current else None
        if record is None:
            return None
        if str(record.get("path") or "") == "/void":
            return 0
        length = int(record.get("length", -1))
        return length if length >= 0 else None

    def _unwrap_typedef_path(self, path: str, seen: set[str]) -> str | None:
        while path not in seen:
            seen.add(path)
            record = self.by_path.get(path)
            if record is None or record["class"] != "TypedefDB":
                return path
            path = str(record["detail"]["base_type"])
        return None

    def _pointer_kind(self, path: str, seen: set[str]) -> str | None:
        if path in seen:
            return None
        seen = set(seen)
        seen.add(path)
        record = self.by_path.get(path)
        if record is None:
            return None
        if record["class"] == "TypedefDB":
            return self._pointer_kind(str(record["detail"]["base_type"]), seen)
        if record["class"] != "PointerDB":
            return None
        target_path = str(record["detail"]["points_to"])
        target = self.by_path.get(target_path)
        while target is not None and target["class"] == "TypedefDB":
            target_path = str(target["detail"]["base_type"])
            target = self.by_path.get(target_path)
        leaf = target_path.rsplit("/", 1)[-1]
        if not leaf or leaf in {
                "-BAD-", "void", "code", "byte", "uchar", "uint1"
        } or re.fullmatch(
                r"undefined(?:1|2|3|4|5|6|8)?", leaf):
            return "generic"
        return "concrete"

    def _record_dependencies(self, path: str) -> set[str]:
        record = self.by_path[path]
        dependencies: set[str] = set()
        references: list[str]
        if record["class"] in self.RECORD_KINDS:
            references = [item["type"] for item in record["detail"]["components"]]
        elif record["class"] == "TypedefDB":
            references = [record["detail"]["base_type"]]
        else:
            return dependencies
        for reference in references:
            dependencies.update(self._complete_dependencies(reference, set()))
        dependencies.discard(path)
        canonical = self.canonical_path.get(path, path)
        dependencies.discard(canonical)
        return {self.canonical_path.get(item, item) for item in dependencies}

    def _complete_dependencies(self, path: str, seen: set[str]) -> set[str]:
        if path in seen:
            return set()
        seen = set(seen)
        seen.add(path)
        record = self.by_path.get(path)
        if record is None:
            return set()
        kind = record["class"]
        if kind in {"PointerDB", "FunctionDefinitionDB"}:
            return set()
        if kind == "ArrayDB":
            return self._complete_dependencies(record["detail"]["element_type"], seen)
        if kind == "TypedefDB":
            result = {self.canonical_path.get(path, path)}
            result.update(self._complete_dependencies(record["detail"]["base_type"], seen))
            return result
        if kind in self.RECORD_KINDS:
            return {self.canonical_path.get(path, path)}
        return set()

    def _ordered_definitions(self) -> list[str]:
        nodes = []
        for record in self.records:
            path = record["path"]
            if path in self.skipped_paths:
                continue
            if record["class"] in self.RECORD_KINDS:
                nodes.append(path)
        node_set = set(nodes)
        dependencies = {
            node: self._record_dependencies(node) & node_set for node in nodes
        }
        reverse: dict[str, set[str]] = defaultdict(set)
        indegree = {node: len(values) for node, values in dependencies.items()}
        for node, values in dependencies.items():
            for value in values:
                reverse[value].add(node)
        ready = sorted(node for node, degree in indegree.items() if degree == 0)
        result: list[str] = []
        while ready:
            node = ready.pop(0)
            result.append(node)
            for consumer in sorted(reverse.get(node, ())):
                indegree[consumer] -= 1
                if indegree[consumer] == 0:
                    ready.append(consumer)
                    ready.sort()
        if len(result) != len(nodes):
            remaining = sorted(node for node in nodes if node not in result)
            raise GenerationError(
                "by-value type dependency cycle: " + ", ".join(remaining[:20])
            )
        return result

    def _alias_dependencies(self, path: str, seen: set[str]) -> set[str]:
        if path in seen:
            return set()
        seen = set(seen)
        seen.add(path)
        record = self.by_path.get(path)
        if record is None:
            return set()
        kind = record["class"]
        if kind == "TypedefDB":
            return {self.canonical_path.get(path, path)}
        if kind == "FunctionDefinitionDB":
            return {path}
        if kind == "PointerDB":
            return self._alias_dependencies(record["detail"]["points_to"], seen)
        if kind == "ArrayDB":
            return self._alias_dependencies(record["detail"]["element_type"], seen)
        return set()

    def _ordered_aliases(self) -> list[str]:
        nodes = []
        for record in self.records:
            path = record["path"]
            if record["class"] == "FunctionDefinitionDB":
                nodes.append(path)
            elif record["class"] == "TypedefDB" and path not in self.skipped_paths:
                nodes.append(path)
        node_set = set(nodes)
        dependencies: dict[str, set[str]] = {}
        for path in nodes:
            record = self.by_path[path]
            if record["class"] == "TypedefDB":
                references = [record["detail"]["base_type"]]
            else:
                detail = record["detail"]
                references = [detail["return_type"]]
                references.extend(argument["type"] for argument in detail["arguments"])
            values: set[str] = set()
            for reference in references:
                values.update(self._alias_dependencies(reference, set()))
            values.discard(path)
            dependencies[path] = values & node_set
        reverse: dict[str, set[str]] = defaultdict(set)
        indegree = {node: len(values) for node, values in dependencies.items()}
        for node, values in dependencies.items():
            for value in values:
                reverse[value].add(node)
        ready = sorted(node for node, degree in indegree.items() if degree == 0)
        result: list[str] = []
        while ready:
            node = ready.pop(0)
            result.append(node)
            for consumer in sorted(reverse.get(node, ())):
                indegree[consumer] -= 1
                if indegree[consumer] == 0:
                    ready.append(consumer)
                    ready.sort()
        if len(result) != len(nodes):
            remaining = sorted(node for node in nodes if node not in result)
            raise GenerationError(
                "typedef/function-type dependency cycle: " + ", ".join(remaining[:20])
            )
        return result

    def emit(self) -> str:
        lines = [
            "#pragma once",
            "",
            "#include <ctime>",
            "#include \"st/pseudocode_runtime.hpp\"",
            "",
            "// Exact-width leaf spellings absent from the exporter runtime.",
            "using uchar = uint8_t;",
            "using word = uint16_t;",
            "using dword = uint32_t;",
            "using pointer = uintptr_t;",
            "using undefined5 = STUnsignedBytes<5>;",
            "using wchar16 = char16_t;",
            "using ImageBaseOffset32 = uint32_t;",
            "using string = byte;",
            "using unicode = wchar16;",
            "using TerminatedCString = char;",
            "using IconResource = byte;",
            "using GroupIconResource = byte;",
            "using IMAGE_RICH_HEADER = byte;",
            "",
        ]

        emitted_names: set[str] = set()
        for record in self.records:
            path = record["path"]
            if path in self.skipped_paths or record["class"] not in self.RECORD_KINDS:
                continue
            name = self.type_name(path)
            if name in emitted_names:
                continue
            keyword = "struct" if record["class"] == "StructureDB" else "union"
            lines.append(f"{keyword} {name};")
            emitted_names.add(name)
        lines.append("")

        for record in self.records:
            if record["class"] != "EnumDB" or record["path"] in self.skipped_paths:
                continue
            width = int(record.get("length", 4))
            values = [int(item["value"]) for item in record["detail"]["values"]]
            signed = any(value < 0 for value in values)
            base = {
                (1, False): "uint8_t", (1, True): "int8_t",
                (2, False): "uint16_t", (2, True): "int16_t",
                (4, False): "uint32_t", (4, True): "int32_t",
                (8, False): "uint64_t", (8, True): "int64_t",
            }.get((width, signed), "int32_t")
            lines.append(f"using {self.type_name(record['path'])} = {base};")
        lines.append("")

        enum_values: dict[str, int] = {}
        for record in self.records:
            if record["class"] != "EnumDB":
                continue
            for item in record["detail"]["values"]:
                enum_values.setdefault(item["name"], int(item["value"]))
        for name in sorted(enum_values):
            lines.append(f"inline constexpr auto {name} = {enum_values[name]};")
        lines.append("")

        # Typedefs and exported callback signatures form one small dependency
        # graph (for example UINT -> TIMECALLBACK -> LPTIMECALLBACK).
        for path in self._ordered_aliases():
            record = self.by_path[path]
            if record["class"] == "TypedefDB":
                name = self.type_name(path)
                if name not in STANDARD_TYPE_NAMES:
                    lines.append(
                        f"using {name} = {self.type_name(record['detail']['base_type'])};"
                    )
                continue
            detail = record["detail"]
            arguments = []
            for index, argument in enumerate(detail["arguments"]):
                arg_name = safe_identifier(argument.get("name") or f"arg_{index}")
                arguments.append(self.declaration(argument["type"], arg_name))
            if detail.get("varargs"):
                arguments.append("...")
            if not arguments:
                arguments.append("void")
            convention = detail.get("calling_convention") or ""
            convention = "" if convention == "unknown" else convention
            result = self.type_name(detail["return_type"])
            middle = " ".join(part for part in (result, convention) if part)
            lines.append(f"using {self.fn_name[path]} = {middle}({', '.join(arguments)});")
        non_function_names = {
            record["name"] for record in self.records
            if record["class"] != "FunctionDefinitionDB"
        }
        for record in self.records:
            if record["class"] != "FunctionDefinitionDB":
                continue
            name = str(record["name"])
            if IDENTIFIER_RE.fullmatch(name) and name not in non_function_names:
                lines.append(f"using {name} = {self.fn_name[record['path']]};")
        lines.extend(["", "#pragma pack(push, 1)", ""])

        definition_order = self._ordered_definitions()
        for path in definition_order:
            record = self.by_path[path]
            lines.extend(self._emit_record(record))
        lines.extend(["#pragma pack(pop)", ""])
        for path in definition_order:
            for wrapper in self.member_wrappers_by_record_path.get(path, ()):
                parameters = list(wrapper.parameters)
                if wrapper.variadic:
                    parameters.append("Args... st_varargs")
                    lines.append("template <typename... Args>")
                lines.append(
                    f"inline {wrapper.return_type} {wrapper.owner_name}::"
                    f"{wrapper.member_name}({', '.join(parameters)}) {{"
                )
                arguments = list(("this", *wrapper.argument_names))
                if wrapper.variadic:
                    arguments.append("st_varargs...")
                call = f"(vtable->{wrapper.member_name})({', '.join(arguments)})"
                if wrapper.return_type == "void":
                    lines.append(f"    {call};")
                else:
                    lines.append(f"    return {call};")
                lines.extend(["}", ""])
            for wrapper in self.exact_indirect_member_wrappers_by_record_path.get(
                    path, ()):
                parameters = ", ".join(wrapper.parameters)
                lines.append(
                    f"inline {wrapper.return_type} {wrapper.owner_name}::"
                    f"{wrapper.member_name}({parameters}) {{"
                )
                arguments = ", ".join(("this", *wrapper.argument_names))
                call = (
                    f"reinterpret_cast<{wrapper.function_pointer_type}>("
                    f"{wrapper.callee_expression})({arguments})"
                )
                if wrapper.return_type == "void":
                    lines.append(f"    {call};")
                else:
                    lines.append(f"    return {call};")
                lines.extend(["}", ""])
        return "\n".join(lines)

    def _emit_record(self, record: Mapping[str, Any]) -> list[str]:
        keyword = "struct" if record["class"] == "StructureDB" else "union"
        name = self.type_name(str(record["path"]))
        if name == "tm":
            self.issues.append(Issue("host_type_reused", "skipped exported struct tm"))
            return []
        lines = [f"{keyword} {name} {{"]
        offset = 0
        field_counts: Counter[str] = Counter()
        components = list(record["detail"]["components"])
        record_path = self.canonical_path.get(str(record["path"]), str(record["path"]))
        required_gap_fields = self.required_gap_fields.get(record_path, set())
        index = 0
        while index < len(components):
            component = components[index]
            component_offset = int(component["offset"])
            component_length = int(component["length"])
            if (keyword == "struct" and not component.get("field_name") and
                    component.get("type") in {"/undefined", "/-BAD-", ""}):
                if component_offset in required_gap_fields:
                    if component_offset > offset:
                        lines.append(
                            f"    byte _pad_{offset:04X}[{component_offset - offset}];"
                        )
                    lines.append(
                        f"    undefined1 field_0x{component_offset:x}; "
                        "// exact unnamed-byte view referenced by exported code"
                    )
                    if component_length > 1:
                        lines.append(
                            f"    byte _unknown_{component_offset + 1:04X}"
                            f"[{component_length - 1}];"
                        )
                    offset = max(offset, component_offset + component_length)
                    self.materialized_gap_fields += 1
                    index += 1
                    continue
                end = component_offset + component_length
                next_index = index + 1
                while next_index < len(components):
                    candidate = components[next_index]
                    if (candidate.get("field_name") or
                            candidate.get("type") not in {"/undefined", "/-BAD-", ""} or
                            int(candidate["offset"]) != end or
                            int(candidate["offset"]) in required_gap_fields):
                        break
                    end += int(candidate["length"])
                    next_index += 1
                if component_offset > offset:
                    lines.append(
                        f"    byte _pad_{offset:04X}[{component_offset - offset}];"
                    )
                lines.append(
                    f"    byte _unknown_{component_offset:04X}[{end - component_offset}];"
                )
                offset = max(offset, end)
                index = next_index
                continue
            if keyword == "struct" and component_offset > offset:
                gap = component_offset - offset
                lines.append(f"    byte _pad_{offset:04X}[{gap}];")
            raw_name = component.get("field_name") or (
                f"field{component['ordinal']}_0x{component_offset:x}"
            )
            array_suffix = ""
            array_match = re.fullmatch(r"(.+?)(\[[0-9]+\])", raw_name)
            if array_match:
                raw_name, array_suffix = array_match.groups()
            field_name = safe_identifier(raw_name, "field")
            field_counts[field_name] += 1
            if field_counts[field_name] > 1:
                original = field_name
                field_name = f"{field_name}_dup{field_counts[original]}"
                self.issues.append(Issue(
                    "duplicate_field_name",
                    f"{record['path']}:{original} renamed to {field_name}",
                ))
            try:
                declaration = self.declaration(
                    component["type"], field_name + array_suffix
                )
            except Exception as error:  # retain exact storage when declarator fails
                declaration = f"byte {field_name}[{component_length}]"
                self.issues.append(Issue(
                    "field_declaration_fallback",
                    f"{record['path']}+0x{component_offset:x}: {error}",
                ))
            comment = str(component.get("comment") or "").replace("*/", "* /")
            comment = " | ".join(part.strip() for part in comment.splitlines() if part.strip())
            suffix = f" // {comment}" if comment else ""
            lines.append(f"    {declaration};{suffix}")
            if keyword == "struct":
                offset = max(offset, component_offset + component_length)
            index += 1
        length = int(record.get("length", 0))
        if not record["detail"]["components"] and length > 0:
            lines.append(f"    byte _storage[{length}];")
        elif keyword == "struct" and length > offset:
            lines.append(f"    byte _pad_{offset:04X}[{length - offset}];")
        for wrapper in self.member_wrappers_by_record_path.get(record_path, ()):
            if wrapper.variadic:
                lines.append("    template <typename... Args>")
            parameters = list(wrapper.parameters)
            if wrapper.variadic:
                parameters.append("Args... st_varargs")
            lines.append(
                f"    {wrapper.return_type} {wrapper.member_name}"
                f"({', '.join(parameters)});"
            )
        for wrapper in self.exact_indirect_member_wrappers_by_record_path.get(
                record_path, ()):
            lines.append(
                f"    {wrapper.return_type} {wrapper.member_name}"
                f"({', '.join(wrapper.parameters)});"
            )
        for wrapper in self.source_member_wrappers_by_record_path.get(record_path, ()):
            lines.append(
                f"    {wrapper.return_type} {wrapper.member_name}"
                f"({', '.join(wrapper.parameters)});"
            )
        lines.extend(["};", ""])
        return lines

