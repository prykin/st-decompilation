"""Exact source publication rules, extracted without policy changes."""
from __future__ import annotations
import json
import os
import re
import shutil
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Mapping, Sequence

from .common import *
from .conventions import restore_convention


class PublicationPasses:
    def _write_tree(self, root: Path) -> None:
        include = root / "include" / "st"
        include.mkdir(parents=True)
        runtime = (self.corpus / "pseudocode_runtime.h").read_text(encoding="utf-8")
        (include / "pseudocode_runtime.hpp").write_text(runtime, encoding="utf-8")

        groups: dict[
            Path, list[tuple[dict[str, Any], str, int]]
        ] = defaultdict(list)
        used_globals: set[str] = set()
        used_imports: set[str] = set()
        assert self.type_emitter is not None
        # The compact function index intentionally lags cached bodies when only
        # a referenced prototype changed.  Preload declarations from every
        # accepted body before transforming any caller, so source-boundary
        # decisions are order-independent and use the exact declaration which
        # will later be emitted into recovered_functions.hpp.
        self._preload_neutral_callable_parameter_roles()
        self._preload_body_declarations()
        # Exact use-site overrides are address-local evidence, but a proven
        # concrete receiver plus physical byte slot identifies one shared ABI.
        # Register every such wrapper before transforming any body so an early
        # address cannot miss evidence discovered at a later address.
        self._preload_exact_indirect_member_wrappers()
        for function in self.functions:
            if not function.get("body_exported"):
                continue
            address = function["address"].upper()
            body_path = self.corpus / "functions" / address / "decomp.c"
            if not body_path.is_file():
                raise GenerationError(f"missing exported body {body_path}")
            body = body_path.read_text(encoding="utf-8")
            include_match = re.match(r"^#include[^\n]*\n+", body)
            body_line_origin = (
                include_match.group(0).count("\n") + 1 if include_match else 1
            )
            transformed = self._transform_body(function, body)
            transformed_code = code_only(transformed)
            self.readability_by_address[address] = self._readability_metrics(
                transformed
            )
            self.type_emitter.observe_field_accesses(transformed_code)
            self._observe_exact_nested_gap_fields(function, transformed_code)
            self.body_declarations[address] = self._body_declaration(address, transformed_code)
            group = self._source_group(function)
            groups[group].append((function, transformed, body_line_origin))
            used_globals.update(
                self._used_global_names(function, transformed_code)
            )
            used_imports.update(self._used_import_names(transformed_code))

        self._require_nonincreasing_source_readability()

        self.type_emitter.prepare_source_member_wrappers(
            self.functions, self.body_declarations
        )

        (include / "recovered_types.hpp").write_text(
            self.type_emitter.emit(), encoding="utf-8"
        )
        self.stats["materialized_gap_field_views"] = (
            self.type_emitter.materialized_gap_fields
        )
        self.stats["generated_virtual_member_wrappers"] = sum(
            len(items)
            for items in self.type_emitter.member_wrappers_by_record_path.values()
        )
        self.stats["generated_exact_indirect_member_wrappers"] = sum(
            len(items)
            for items in self.type_emitter
                .exact_indirect_member_wrappers_by_record_path.values()
        )
        self.stats["generated_source_member_wrappers"] = sum(
            len(items)
            for items in self.type_emitter.source_member_wrappers_by_record_path.values()
        )

        (include / "recovered_globals.hpp").write_text(
            self._emit_globals(used_globals), encoding="utf-8"
        )
        (include / "recovered_imports.hpp").write_text(
            self._emit_imports(used_imports), encoding="utf-8"
        )
        (include / "recovered_functions.hpp").write_text(
            self._emit_function_declarations(), encoding="utf-8"
        )
        (include / "generated.hpp").write_text(
            "#pragma once\n\n"
            "#include \"st/recovered_types.hpp\"\n"
            "#include \"st/recovered_globals.hpp\"\n"
            "#include \"st/recovered_imports.hpp\"\n"
            "#include \"st/recovered_functions.hpp\"\n\n"
            "// Ghidra exposes the x86 ECX receiver as an explicit parameter.\n"
            "// The token macro keeps that ABI parameter source-compatible with C++.\n"
            "#define this st_this\n\n"
            "namespace st {\n"
            "// Exact C-to-C++ compatibility boundary.  Ghidra emits neutral C\n"
            "// pointer views where the address-stable callee prototype already\n"
            "// proves the concrete pointee type.  This changes no image bits.\n"
            "template <typename Target, typename Source>\n"
            "inline Target pointer_boundary_cast(Source value) noexcept {\n"
            "    static_assert(std::is_pointer_v<Target>);\n"
            "    static_assert(std::is_pointer_v<Source> || std::is_integral_v<Source>);\n"
            "    if constexpr (std::is_pointer_v<Source>) {\n"
            "        using TargetPointee = std::remove_pointer_t<Target>;\n"
            "        using SourcePointee = std::remove_pointer_t<Source>;\n"
            "        if constexpr (std::is_same_v<\n"
            "                std::remove_const_t<TargetPointee>,\n"
            "                std::remove_const_t<SourcePointee>>)\n"
            "            return const_cast<Target>(value);\n"
            "        else if constexpr (std::is_const_v<SourcePointee> &&\n"
            "                           !std::is_const_v<TargetPointee>) {\n"
            "            using MutableSource = std::add_pointer_t<\n"
            "                std::remove_const_t<SourcePointee>>;\n"
            "            return reinterpret_cast<Target>(\n"
            "                const_cast<MutableSource>(value));\n"
            "        }\n"
            "        else\n"
            "            return reinterpret_cast<Target>(value);\n"
            "    }\n"
            "    else\n"
            "        return reinterpret_cast<Target>(static_cast<uintptr_t>(value));\n"
            "}\n"
            "template <typename Target, typename Source>\n"
            "inline Target machine_word_boundary_cast(Source value) noexcept {\n"
            "    static_assert(std::is_integral_v<Target>);\n"
            "    static_assert(std::is_pointer_v<Source> || std::is_integral_v<Source> || "
            "std::is_null_pointer_v<Source>);\n"
            "    if constexpr (std::is_null_pointer_v<Source>)\n"
            "        return static_cast<Target>(0);\n"
            "    else if constexpr (std::is_pointer_v<Source>)\n"
            "        return static_cast<Target>(reinterpret_cast<uintptr_t>(value));\n"
            "    else\n"
            "        return static_cast<Target>(value);\n"
            "}\n"
            "template <typename Target, typename Source>\n"
            "inline Target storage_bit_cast(const Source &value) noexcept {\n"
            "    static_assert(sizeof(Target) == sizeof(Source));\n"
            "    static_assert(std::is_trivially_copyable_v<Target>);\n"
            "    static_assert(std::is_trivially_copyable_v<Source>);\n"
            "    Target result{};\n"
            "    ::memcpy(&result, &value, sizeof(result));\n"
            "    return result;\n"
            "}\n"
            "template <typename Target, typename Source>\n"
            "inline Target function_address_boundary_cast(Source value) noexcept {\n"
            "    static_assert(std::is_pointer_v<Target>);\n"
            "    static_assert(std::is_pointer_v<Source>);\n"
            "    return reinterpret_cast<Target>(value);\n"
            "}\n"
            "inline char *mutable_c_string(const char *value) noexcept {\n"
            "    return const_cast<char *>(value);\n"
            "}\n"
            "inline STMessageArg message_arg_u32(uint32_t value) noexcept {\n"
            "    STMessageArg result{};\n"
            "    result.u32 = value;\n"
            "    return result;\n"
            "}\n"
            "inline STMessageArg message_arg_i32(int32_t value) noexcept {\n"
            "    STMessageArg result{};\n"
            "    result.i32 = value;\n"
            "    return result;\n"
            "}\n"
            "template <typename T>\n"
            "inline STMessageArg message_arg_pointer(T *value) noexcept {\n"
            "    STMessageArg result{};\n"
            "    result.ptr = const_cast<void *>(static_cast<const void *>(value));\n"
            "    return result;\n"
            "}\n"
            "// Ghidra p-code exposes CPUID result tuples through a synthetic\n"
            "// pointer-returning intrinsic.  The source port must provide it.\n"
            "int *pcode_cpuid_info(uint leaf);\n"
            "// Exact per-instruction HighFunction call override exported from\n"
            "// Ghidra.  The physical vtable member can retain a shorter/base\n"
            "// declaration while this boundary exposes the proven call ABI.\n"
            "template <typename Target, typename Source>\n"
            "inline Target exact_indirect_callee(Source value) noexcept {\n"
            "    static_assert(std::is_pointer_v<Target>);\n"
            "    static_assert(std::is_pointer_v<Source> || std::is_integral_v<Source>);\n"
            "    if constexpr (std::is_pointer_v<Source>)\n"
            "        return reinterpret_cast<Target>(value);\n"
            "    else\n"
            "        return reinterpret_cast<Target>(static_cast<uintptr_t>(value));\n"
            "}\n"
            "// Exact direct-call result override for a physical declaration\n"
            "// whose shared return remains void.  The selected function type\n"
            "// comes from the address-local machine callsite marker.\n"
            "template <typename Target, typename Source>\n"
            "inline Target exact_call_result_callee(Source value) noexcept {\n"
            "    static_assert(std::is_pointer_v<Target>);\n"
            "    static_assert(std::is_pointer_v<Source>);\n"
            "    return reinterpret_cast<Target>(value);\n"
            "}\n"
            "}\n",
            encoding="utf-8",
        )

        source_files: list[Path] = []
        for relative, entries in sorted(groups.items(), key=lambda item: str(item[0])):
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            chunks = [
                '#include "st/generated.hpp"\n',
                f"// Generated translation unit: {relative_include(str(relative))}\n\n",
            ]
            for function, body, body_line_origin in sorted(
                entries, key=lambda item: item[0]["address"]
            ):
                address = function["address"].upper()
                # Decompiler line wrapping can leave indentation after a cast
                # whose operand starts on the following line.  Trailing space
                # has no storage or ABI meaning and makes the generated tree
                # fail repository hygiene checks, so normalize it only at the
                # final presentation boundary.
                clean_body = "\n".join(
                    line.rstrip() for line in body.rstrip().splitlines()
                )
                chunks.append(
                    f"// {address} {function['qualified_name']}\n"
                    f"#line {body_line_origin} "
                    f"\"decomp/ST.exe/functions/{address}/decomp.c\"\n"
                    f"{clean_body}\n\n"
                )
            target.write_text(
                "".join(chunks).rstrip() + "\n", encoding="utf-8"
            )
            source_files.append(relative)
        self.stats["translation_units"] = len(source_files)
        self.stats["body_functions"] = sum(len(items) for items in groups.values())
        self.stats["declared_globals"] = len(used_globals)
        self.stats["declared_imports"] = len(used_imports)

        (root / "CMakeLists.txt").write_text(
            self._emit_cmake(source_files), encoding="utf-8"
        )
        (root / "README.generated.md").write_text(
            self._emit_readme(), encoding="utf-8"
        )
        audit = root / "audit"
        audit.mkdir()
        ordered_issues = sorted(
            self.issues,
            key=lambda issue: (issue.kind, issue.address, issue.source_file, issue.detail),
        )
        (audit / "issues.jsonl").write_text(
            "".join(json.dumps(issue.as_json(), ensure_ascii=False, sort_keys=True) + "\n"
                    for issue in ordered_issues),
            encoding="utf-8",
        )
        issue_counts = Counter(issue.kind for issue in ordered_issues)
        summary = {
            "schema": "st-source-generation-summary",
            "schema_version": GENERATOR_VERSION,
            "input_manifest_sha256": self.receipt["current_manifest_sha256"],
            "program_semantic_sha256": self.receipt["program_semantic_sha256"],
            "generator_sha256": self.generator_sha256,
            "input_files": dict(sorted(self.input_hashes.items())),
            "statistics": dict(sorted(self.stats.items())),
            "issue_counts": dict(sorted(issue_counts.items())),
        }
        (audit / "summary.json").write_text(json_dump(summary), encoding="utf-8")
        readability_totals: Counter[str] = Counter()
        for metrics in self.readability_by_address.values():
            readability_totals.update(metrics)
        readability = {
            "schema": "st-source-readability",
            "schema_version": 3,
            "policy": "per-address-nonincreasing",
            "metric_kinds": sorted(READABILITY_METRIC_KINDS),
            "totals": dict(sorted(readability_totals.items())),
            "by_address": {
                address: dict(sorted(metrics.items()))
                for address, metrics in sorted(self.readability_by_address.items())
                if metrics
            },
        }
        (audit / "readability.json").write_text(
            json_dump(readability), encoding="utf-8"
        )


    def _body_declaration(self, address: str, code: str) -> str:
        symbol = function_symbol(address)
        position = code.find(symbol)
        if position < 0:
            raise GenerationError(f"missing stable definition symbol for {address}")
        brace = code.find("{", position)
        if brace < 0:
            raise GenerationError(f"missing definition body for {address}")
        declaration = code[:brace].strip()
        declaration = declaration.replace(symbol, f"fn_{address}", 1)
        declaration = re.sub(r"\bthis\b", "st_this", declaration)
        return declaration


    def _used_global_names(self, function: Mapping[str, Any], code: str) -> set[str]:
        names: set[str] = set()
        for item in function.get("referenced_globals", ()):
            match = re.match(r"^[^ ]+ (.+?)(?: =|$)", str(item))
            if not match:
                continue
            name = match.group(1)
            collision_name = self.global_type_collisions.get(name)
            if collision_name and re.search(
                    rf"\b{re.escape(collision_name)}\b", code):
                names.add(name)
                continue
            if IDENTIFIER_RE.fullmatch(name) and re.search(rf"\b{re.escape(name)}\b", code):
                names.add(name)
            overlap = "_" + name
            if IDENTIFIER_RE.fullmatch(overlap) and re.search(rf"\b{re.escape(overlap)}\b", code):
                names.add(overlap)
        names.update(ADDRESS_NAME_RE.findall(code))
        # Some switch/jump-table companion symbols are present in globals.jsonl
        # but absent from a function's compact referenced-global list.  Their
        # address-bearing spelling is still an exact identity; retain the
        # original declaration when it matches that one exported global.
        for match in ADDRESS_CODED_GLOBAL_RE.finditer(code_only(code)):
            item = self.global_by_address.get(match.group("address").upper())
            name = match.group("name")
            if (item is not None and name == str(item.get("name") or "") and
                    IDENTIFIER_RE.fullmatch(name)):
                names.add(name)
        names.update(re.findall(r"\bst_global_[0-9A-F]{8}\b", code))
        names.update(re.findall(r"\bst_image_[0-9A-F]{8}\b", code))
        names.update(re.findall(r"\bst_string_[0-9A-F]{8}\b", code))
        return names


    def _used_import_names(self, code: str) -> set[str]:
        called = set(re.findall(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*\(", code))
        return called & self.import_spellings


    def _emit_globals(self, names: set[str]) -> str:
        assert self.type_emitter is not None
        by_name = {item["name"]: item for item in self.globals}
        lines = ["#pragma once", "", '#include "st/recovered_types.hpp"', ""]
        for name in sorted(names):
            if name.startswith("st_string_"):
                lines.append(
                    f"extern const char {name}[]; // exact image string address"
                )
                self.stats["image_string_address_declarations"] += 1
                continue
            if name.startswith("st_image_"):
                lines.append(f"extern byte {name}; // exact image address, semantic type unresolved")
                self.stats["opaque_image_address_declarations"] += 1
                continue
            lookup = name[1:] if name.startswith("_DAT_") else name
            item = (self.global_alias_records.get(name) or by_name.get(name) or
                    by_name.get(lookup))
            if item is None:
                lines.append(f"extern undefined4 {name};")
                self.issues.append(Issue(
                    "global_type_fallback", f"{name}: no globals.jsonl data record"
                ))
                self.stats["fallback_global_declarations"] += 1
                continue
            type_text = str(item["type"])
            declaration_name = (
                name if name in self.global_alias_records else
                self.global_type_collisions.get(name, name)
            )
            provenance = (
                f" // image symbol: {item['name']}"
                if declaration_name != str(item["name"]) else ""
            )
            declaration = self.type_emitter.display_declaration(
                type_text, declaration_name
            )
            if declaration is None:
                lines.append(f"extern undefined4 {declaration_name};{provenance}")
                self.issues.append(Issue(
                    "global_type_fallback", f"{name}: unsupported display type {type_text!r}"
                ))
                self.stats["fallback_global_declarations"] += 1
            else:
                lines.append(f"extern {declaration};{provenance}")
        lines.append("")
        return "\n".join(lines)


    def _emit_imports(self, names: set[str]) -> str:
        assert self.type_emitter is not None
        fn_by_name: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for record in self.types:
            if record["class"] == "FunctionDefinitionDB":
                fn_by_name[safe_identifier(record["name"].replace("@", "_"), "import")].append(record)
        lines = ["#pragma once", "", '#include "st/recovered_types.hpp"', ""]
        for name in sorted(names):
            candidates = fn_by_name.get(name, [])
            if len(candidates) == 1:
                declaration = self.type_emitter.declaration(candidates[0]["path"], name)
                lines.append(declaration + ";")
                self.stats["typed_import_declarations"] += 1
            else:
                lines.append(f"undefined4 __stdcall {name}(...);")
                reason = "no matching function definition" if not candidates else "ambiguous function definitions"
                self.issues.append(Issue("import_prototype_fallback", f"{name}: {reason}"))
                self.stats["fallback_import_declarations"] += 1
        lines.append("")
        return "\n".join(lines)


    def _emit_function_declarations(self) -> str:
        lines = [
            "#pragma once", "", '#include "st/recovered_types.hpp"', "",
            "namespace st {",
        ]
        for function in sorted(self.functions, key=lambda item: item["address"]):
            address = function["address"].upper()
            provenance = f"// {address} {function['qualified_name']}"
            if function.get("library") and not function.get("body_exported"):
                provenance += " [statically linked library; implementation excluded]"
            if function.get("body_exported") and address in self.body_declarations:
                lines.append(provenance)
                lines.append(self.body_declarations[address] + ";")
                continue
            signature_owner = self._thunk_signature_owner(function)
            # A transparent thunk is one address identity with the exact ABI of
            # its final target.  Ghidra can temporarily retain the old
            # ``unknown f(void)`` presentation on the thunk until the next
            # propagation pass.  Source assembly must not discard the already
            # recovered target prototype during that window.
            signature = str(signature_owner["signature"])
            signature = re.sub(r"^noreturn\s+", "[[noreturn]] ", signature)
            if (not signature_owner.get("body_exported") and
                    int(signature_owner.get("parameter_count") or
                        len(signature_owner.get("parameters", ()))) > 0 and
                    re.match(r"^\s*undefined\s+", signature)):
                # Bare ``undefined`` is Ghidra's unknown/default return, not a
                # proven one-byte ABI.  Preserve the complete x86 EAX
                # transport in the standalone source declaration.  A real
                # narrow return is exported as byte/char/undefined1 and is not
                # touched here.
                signature = re.sub(
                    r"^(\s*)undefined(?=\s+)", r"\1undefined4", signature,
                    count=1,
                )
                self.issues.append(Issue(
                    "default_return_transport",
                    f"{address}: unknown DefaultDataType return retained as "
                    "full x86 EAX word",
                    address,
                ))
            signature = self._rewrite_neutral_callable_parameter_declarations(
                address, signature_owner, signature
            )
            name = str(signature_owner["name"])
            replacement = f"fn_{function['address'].upper()}"
            signature, count = re.subn(
                re.escape(name) + r"(?=\s*\()", replacement, signature, count=1
            )
            signature = re.sub(r"\bthis\b", "st_this", signature)
            if count != 1:
                self.issues.append(Issue(
                    "function_declaration_fallback",
                    f"could not replace {name!r} in {function['signature']!r}",
                    function["address"].upper(),
                ))
                parameters = ", ".join(
                    f"{item['type']} {safe_identifier(item['name'] or f'param_{index}')}"
                    for index, item in enumerate(function.get("parameters", ()))
                ) or "void"
                signature = f"undefined4 {replacement}({parameters})"
            elif (not function.get("body_exported") and
                    re.match(r"^\s*undefined\s+", signature) and
                    int(signature_owner.get("parameter_count") or 0) == 0):
                # An unresolved imported/external boundary is not source-level
                # void merely because Ghidra uses DefaultDataType.  Preserve a
                # callable machine-word result and unknown argument tail until
                # an imported prototype is recovered.  This is declaration
                # assembly only; the address remains in the explicit audit.
                signature = re.sub(
                    r"^\s*undefined\s+.*$",
                    f"undefined4 {replacement}(...)",
                    signature,
                    flags=re.DOTALL,
                )
                self.issues.append(Issue(
                    "unresolved_external_prototype_boundary",
                    f"{address}: unsized external/thunk prototype retained as "
                    "machine-word variadic declaration",
                    address,
                ))
            # Unsized fallback declarations already carry an explicit review
            # issue. A callee-cleaned varargs declaration cannot express that
            # ABI; do not pretend an ignored __stdcall attribute fixes it.
            unsized = re.fullmatch(r"undefined4 " + re.escape(replacement) + r"\(\.\.\.\)", signature)
            if not (unsized and function.get("calling_convention") in {"__stdcall", "__thiscall", "__fastcall"}):
                signature = restore_convention(signature, replacement, function.get("calling_convention"))
            lines.append(provenance)
            lines.append(signature + ";")
        for address in sorted(self.external_signatures):
            signatures = {item for item in self.external_signatures[address] if item}
            if len(signatures) != 1:
                lines.append(f"undefined4 {external_local_name(address)}(...);")
                self.issues.append(Issue(
                    "external_prototype_conflict",
                    f"{address}: {len(signatures)} resolved signatures",
                ))
                continue
            signature = next(iter(signatures))
            signature = re.sub(r"^noreturn\s+", "[[noreturn]] ", signature)
            name_match = re.search(r"~?[A-Za-z_][A-Za-z0-9_@]*\s*(?=\()", signature)
            if not name_match:
                lines.append(f"undefined4 {external_local_name(address)}(...);")
                self.issues.append(Issue(
                    "external_declaration_fallback", f"{address}: {signature!r}"
                ))
                continue
            external_name = external_local_name(address)
            signature = signature[:name_match.start()] + external_name + signature[name_match.end():]
            signature = re.sub(r"\bthis\b", "st_this", signature)
            lines.append(f"// {address}")
            lines.append(signature + ";")
        lines.extend(["}", ""])
        assert self.type_emitter is not None
        for owner_path in sorted(
            self.type_emitter.source_member_wrappers_by_record_path
        ):
            wrappers = self.type_emitter.source_member_wrappers_by_record_path[
                owner_path
            ]
            for wrapper in sorted(
                wrappers,
                key=lambda item: (
                    item.member_name, item.parameter_types, item.address
                ),
            ):
                parameters = ", ".join(wrapper.parameters)
                lines.append(
                    f"inline {wrapper.return_type} {wrapper.owner_name}::"
                    f"{wrapper.member_name}({parameters}) {{"
                )
                arguments = ", ".join(("this", *wrapper.argument_names))
                call = f"st::fn_{wrapper.address}({arguments})"
                if wrapper.return_type == "void":
                    lines.append(f"    {call};")
                else:
                    lines.append(f"    return {call};")
                lines.extend(["}", ""])
        return "\n".join(lines)


    @staticmethod
    def _emit_cmake(source_files: Sequence[Path]) -> str:
        lines = [
            "cmake_minimum_required(VERSION 3.20)",
            "project(SubmarineTitansRecovered LANGUAGES CXX)",
            "",
            "add_library(st_recovered OBJECT",
        ]
        lines.extend(f"    {relative_include(str(path))}" for path in source_files)
        lines.extend([
            ")",
            "target_include_directories(st_recovered PRIVATE include)",
            "target_compile_features(st_recovered PRIVATE cxx_std_17)",
            "if(MSVC)",
            "    target_compile_options(st_recovered PRIVATE /Zp1)",
            "else()",
            "    target_compile_options(st_recovered PRIVATE -fms-extensions)",
            "endif()",
            "",
            "# This object target intentionally does not link yet. Imports, image-backed",
            "# globals, library replacements, and unresolved indirect ABIs remain audited",
            "# extraction boundaries rather than generated zero-filled implementations.",
            "",
        ])
        return "\n".join(lines)


    def _emit_readme(self) -> str:
        return f"""# Generated Submarine Titans source projection

This directory is generated by `tools/st_source_tree.py` from the accepted
`decomp/ST.exe` corpus. Do not repair Ghidra facts by editing these files.

- Input manifest: `{self.receipt['current_manifest_sha256']}`
- Program semantic fingerprint: `{self.receipt['program_semantic_sha256']}`
- Address-stable implementation name: `st::fn_ADDRESS`
- Recovered original paths are used only when debug metadata proves them.
- Unplaced functions are grouped deterministically by owner or address page.
- Exact anonymous byte views are materialized only when a statically typed body
  references that record/offset pair.
- Typed physical-vtable slots receive non-virtual member wrappers; the explicit
  vtable field and packed recovered layout remain authoritative.
- Proven non-virtual `__thiscall` owners receive forwarding member methods while
  `st::fn_ADDRESS` remains the address-stable implementation identity.

The CMake target is an object-only compile boundary. It deliberately does not
define image-backed globals, resolve imports, invent indirect-call ABIs, or
silently stub missing game/library behavior. See `audit/summary.json` and
`audit/issues.jsonl` for the remaining source-assembly debt.

Run `python3 tools/st_compile_audit.py` from the repository root for a local,
address-stable per-translation-unit compiler audit.
"""


    def _write_manifest(self, root: Path) -> None:
        files: list[dict[str, Any]] = []
        for path in sorted(item for item in root.rglob("*") if item.is_file()):
            relative = relative_include(str(path.relative_to(root)))
            files.append({
                "path": relative,
                "size": path.stat().st_size,
                "sha256": sha256_file(path),
            })
        manifest = {
            "schema": GENERATOR_SCHEMA,
            "schema_version": GENERATOR_VERSION,
            "input_manifest_sha256": self.receipt["current_manifest_sha256"],
            "program_semantic_sha256": self.receipt["program_semantic_sha256"],
            "generator_sha256": self.generator_sha256,
            "input_files": dict(sorted(self.input_hashes.items())),
            "function_identity": "entry_address",
            "files": files,
        }
        (root / "source_manifest.json").write_text(json_dump(manifest), encoding="utf-8")
        marker = {
            "schema": GENERATOR_SCHEMA,
            "schema_version": GENERATOR_VERSION,
            "input_manifest_sha256": self.receipt["current_manifest_sha256"],
            "generator_sha256": self.generator_sha256,
        }
        (root / MARKER).write_text(json_dump(marker), encoding="utf-8")


    def _promote(self, staging: Path) -> None:
        # Independently manifested library references are not application source
        # inputs. Preserve them outside the application manifest when replacing
        # the parent tree; their own binding verifier will reject stale inputs.
        libraries = self.output / "libraries"
        if self.output.resolve() == (self.repo / "src/ST.exe").resolve() and libraries.exists():
            if (staging / "libraries").exists() or libraries.is_symlink() or any(p.is_symlink() for p in libraries.rglob("*")):
                raise GenerationError("unsafe independent library subtree during application promotion")
            shutil.copytree(libraries, staging / "libraries")
        if self.output.exists():
            marker = self.output / MARKER
            if not marker.is_file():
                raise GenerationError(
                    f"refusing to replace non-generated directory {self.output}"
                )
            previous = self.output.parent / f".{self.output.name}.source-previous-{os.getpid()}"
            if previous.exists():
                shutil.rmtree(previous)
            os.replace(self.output, previous)
            try:
                os.replace(staging, self.output)
            except Exception:
                os.replace(previous, self.output)
                raise
            shutil.rmtree(previous)
        else:
            os.replace(staging, self.output)
