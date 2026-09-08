"""Quarantined library input/policy adapter; not game semantic recovery."""
from __future__ import annotations
import json
import re
import shutil
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Mapping

from .common import *

from .generator import SourceTreeGenerator
from .conventions import restore_convention

class LibraryReferenceGenerator(SourceTreeGenerator):
    """Isolated declaration assembly, deliberately NOT the recovery transformer.

    Listing signatures are shown as they stand. No ABI-driven casts, local
    retyping, thunk signature propagation, arity guesses, or fallback stubs.
    """

    PRODUCER_MODE = "library"

    def __init__(self, repo: Path, scope_path: Path, storage_views: bool = False, declaration_probe: bool = False,
                 breakpoints: bool = False):
        import st_library_reference as reference
        self.library_scope = scope_path
        self.library_manifest = reference.verify(repo, scope_path)
        self.library_family, roots, _ = reference.context(repo, scope_path)
        self.library_membership = {a: self.library_family for a in self.library_manifest["selected_addresses"]}
        self.library_control = None
        self.library_corpus = roots["decomp"]
        self.library_body_root = self.library_corpus
        self.library_breakpoints = breakpoints
        self.library_views = None
        self.library_declaration_probe = declaration_probe
        if storage_views:
            import st_library_views as views
            self.library_views = views.verify(repo, scope_path)
        super().__init__(repo, repo / "decomp/ST.exe", roots["source"],
                         repo / "recovery/ST.exe/export_receipt.json")
        if declaration_probe:
            self.output = repo / ".st-local/library-declaration-probe" / self.library_family
        if breakpoints:
            if storage_views or declaration_probe:
                raise GenerationError("breakpoint projection has its own exact storage proofs and compiler baseline")
            import st_library_breakpoints as bp
            self.library_views = bp.verify(repo, scope_path)
            projection, self.output = bp.roots(repo, scope_path)
            self.library_body_root = projection / "machine"

    def _reference_body(self, function: Mapping[str, Any], body: str) -> str:
        """Only exact symbol identity and string spelling; preserve operations."""
        address = str(function["address"])
        body = self._rewrite_referenced_string_literals(function, body)
        pattern = self._own_definition_pattern(function)
        replaced = False
        candidates: dict[str, set[str]] = defaultdict(set)
        for item in function.get("callees", ()):
            target_address, label = split_address_label(str(item))
            target = self.function_by_address.get(target_address)
            if target:
                for name in (target["qualified_name"], target["name"], label):
                    if name:
                        candidates[str(name)].add(target_address)
            elif target_address.startswith("EXTERNAL:") and label:
                candidates[label].add(target_address)
                candidates[label.rsplit("::", 1)[-1]].add(target_address)
        # Address-taken functions also need declarations, but names alone must
        # never resolve overloaded leaves. Exact global uniqueness is required.
        for spelling, addresses in self.callable_addresses_by_spelling.items():
            if len(addresses) == 1:
                candidates[spelling].update(addresses)
        resolved = {k: address_symbol(next(iter(v))) for k, v in candidates.items() if len(v) == 1}
        spellings = sorted(resolved, key=lambda name: (-len(name), name))
        names = re.compile(r"(?<![A-Za-z0-9_.>:])(?:" + "|".join(re.escape(n) for n in spellings) + r")(?![A-Za-z0-9_])") if spellings else None
        type_names = set(self.type_emitter.paths_by_display_name) if self.type_emitter else set()
        def replace(piece: str) -> str:
            nonlocal replaced
            if not replaced:
                piece, count = pattern.subn(function_symbol(address), piece, count=1)
                replaced = bool(count)
            def symbol(match: re.Match[str]) -> str:
                # A constructor leaf also names its record. Only the exact
                # call token can denote that function; a type declaration,
                # sizeof operand or cast must retain the record spelling.
                if match.group() in type_names and not re.match(r"\s*\(", piece[match.end():]):
                    return match.group()
                return resolved[match.group()]
            if names is not None:
                piece = names.sub(symbol, piece)
            # Only the exact global symbol whose name collides with a type.
            for name, alias in sorted(self.global_type_collisions.items()):
                if any(re.match(r"^[^ ]+ " + re.escape(name) + r"(?: =|$)", str(r))
                       for r in function.get("referenced_globals", ())):
                    piece, _ = rewrite_address_taken_globals(piece, {name: alias})
            return piece
        body = transform_code(body, replace)
        body = QUALIFIED_ADDRESS_SYMBOL_RE.sub(lambda m: m.group(1), body)
        if not replaced:
            raise GenerationError("reference definition identity missing: " + address)
        return restore_convention(body, function_symbol(address), function.get("calling_convention"))

    def _write_tree(self, root: Path) -> None:
        import st_library_reference as reference
        selected = set(self.library_membership)
        self.input_hashes["library/reference_manifest.json"] = sha256_file(self.library_corpus / "reference_manifest.json")
        self.input_hashes["library/scope_manifest.json"] = sha256_file(self.library_scope / "manifest.json")
        if self.library_views is not None:
            view_kind = "breakpoint_view" if self.library_breakpoints else "source_views"
            self.input_hashes[f"library/{view_kind}/manifest.json"] = sha256_file(self.library_scope / view_kind / "manifest.json")
            self.input_hashes["library/reference-views.hpp"] = sha256_file(self.repo / "config/library-reference-views.hpp")
        if self.library_breakpoints:
            self.input_hashes["library/breakpoint.hpp"] = sha256_file(self.repo / "config/library-breakpoint.hpp")
        word_outputs = self.library_views is not None and not self.library_declaration_probe and any(
            r["kind"] == "terminal_word_output" and r["status"] == "apply" for r in self.library_views["edits"])
        if word_outputs:
            self.input_hashes["library/word-output.hpp"] = sha256_file(self.repo / "config/library-word-output.hpp")
        word_arguments = self.library_views is not None and not self.library_declaration_probe and any(
            r["kind"] == "stack_address_word_argument" and r["status"] == "apply" for r in self.library_views["edits"])
        if word_arguments:
            self.input_hashes["library/word-argument.hpp"] = sha256_file(self.repo / "config/library-word-argument.hpp")
        word_aliases = self.library_views is not None and not self.library_declaration_probe and any(
            r["kind"] in {"word_alias_argument", "word_alias_assignment"} and r["status"] == "apply" for r in self.library_views["edits"])
        if word_aliases:
            self.input_hashes["library/word-alias.hpp"] = sha256_file(self.repo / "config/library-word-alias.hpp")
        assert self.type_emitter is not None
        # No wrappers or inferred members in the quarantine. Emit the accepted
        # physical declarations only; missing views stay compiler/audit debt.
        self.type_emitter.member_wrappers_by_record_path.clear()
        self.type_emitter.source_member_wrappers_by_record_path.clear()
        self.type_emitter.exact_indirect_member_wrappers_by_record_path.clear()
        bodies, used_globals, used_functions, used_external = {}, set(), set(selected), set()
        for address in sorted(selected):
            f = self.function_by_address[address]
            if not f.get("library") or self.library_membership[address] not in f["tags"]:
                raise GenerationError("reference member lost library ownership: " + address)
            raw = (self.library_body_root / "functions" / address / "decomp.c").read_text(encoding="utf-8")
            if self.library_views is not None:
                import st_library_views as views
                raw = views.apply_body(raw, [r for r in self.library_views["edits"] if r["address"] == address and
                                            (not self.library_declaration_probe or r["kind"] == "image_declaration")])
            body = self._reference_body(f, raw)
            bodies[address] = body
            self.body_declarations[address] = self._body_declaration(address, code_only(body))
            used_globals.update(self._used_global_names(f, code_only(body)))
            used_functions.update(re.findall(r"\bst::fn_([0-9A-F]{8})\b", code_only(body)))
            used_external.update(re.findall(r"\bst::(external_[A-Za-z0-9_]+)\b", code_only(body)))
        include = root / "include/st"
        include.mkdir(parents=True)
        shutil.copyfile(self.corpus / "pseudocode_runtime.h", include / "pseudocode_runtime.hpp")
        (include / "recovered_types.hpp").write_text(self.type_emitter.emit(), encoding="utf-8")
        declarations = ["#pragma once", '#include "st/recovered_types.hpp"', "namespace st {"]
        for address in sorted(used_functions):
            if address in self.body_declarations:
                signature = self.body_declarations[address]
            else:
                f = self.function_by_address.get(address)
                if f is None:
                    self.issues.append(Issue("missing_reference_declaration", "no exact Listing record", address))
                    continue
                signature, count = self._own_definition_pattern(f).subn("fn_" + address, str(f["signature"]), count=1)
                if count != 1:
                    self.issues.append(Issue("missing_reference_declaration", str(f["signature"]), address))
                    continue
            signature = re.sub(r"^noreturn\s+", "[[noreturn]] ", signature)
            signature = re.sub(r"\bthis\b", "st_this", signature)
            declarations.extend([f"// {address}: quarantined current declaration; not ABI evidence", signature + ";"])
        for address, signatures in sorted(self.external_signatures.items()):
            if external_local_name(address) not in used_external:
                continue
            if len(signatures) != 1:
                self.issues.append(Issue("missing_reference_external", "ambiguous current signatures", address))
                continue
            signature = next(iter(signatures))
            signature, count = re.subn(r"~?[A-Za-z_][A-Za-z0-9_@]*\s*(?=\()", external_local_name(address), signature, count=1)
            if count:
                declarations.append(signature + ";")
            else:
                self.issues.append(Issue("missing_reference_external", signature, address))
        declarations.append("}\n")
        (include / "recovered_functions.hpp").write_text("\n".join(declarations), encoding="utf-8")
        globals_header = ["#pragma once", '#include "st/recovered_types.hpp"']
        if self.library_views is not None:
            for name, item in sorted(self.library_views["declarations"].items()):
                globals_header.extend([f"// {item['address']}: exact image span; declaration only, no provider definition",
                                       f"extern char {name}[{item['length']}];"])
        by_name = {f["name"]: f for f in self.globals}
        for name in sorted(used_globals):
            if self.library_views is not None and name in self.library_views["declarations"]:
                continue
            item = self.global_alias_records.get(name) or by_name.get(name)
            declaration = self.type_emitter.display_declaration(str(item["type"]), name) if item else None
            if declaration is None:
                self.issues.append(Issue("missing_reference_global", name))
            else:
                globals_header.append("extern " + declaration + ";")
        (include / "recovered_globals.hpp").write_text("\n".join(globals_header) + "\n", encoding="utf-8")
        view_include = ""
        if self.library_views is not None:
            shutil.copyfile(self.repo / "config/library-reference-views.hpp", include / "library_reference_views.hpp")
            view_include = '#include "st/library_reference_views.hpp"\n'
        if self.library_breakpoints:
            shutil.copyfile(self.repo / "config/library-breakpoint.hpp", include / "library_breakpoint.hpp")
            view_include += '#include "st/library_breakpoint.hpp"\n'
        if word_outputs:
            shutil.copyfile(self.repo / "config/library-word-output.hpp", include / "library_word_output.hpp")
            view_include += '#include "st/library_word_output.hpp"\n'
        if word_arguments:
            shutil.copyfile(self.repo / "config/library-word-argument.hpp", include / "library_word_argument.hpp")
            view_include += '#include "st/library_word_argument.hpp"\n'
        if word_aliases:
            shutil.copyfile(self.repo / "config/library-word-alias.hpp", include / "library_word_alias.hpp")
            view_include += '#include "st/library_word_alias.hpp"\n'
        (include / "generated.hpp").write_text(
            '#pragma once\n#include "st/recovered_functions.hpp"\n#include "st/recovered_globals.hpp"\n'
            + view_include + '// Explicit Ghidra ABI receiver spelling only; no C++ virtual layout.\n#define this st_this\n', encoding="utf-8")
        units = []
        for address, body in sorted(bodies.items()):
            relative = Path("source") / (address + ".cpp")
            path = root / relative
            path.parent.mkdir(exist_ok=True)
            origin = (self.library_body_root / "functions" / address / "decomp.c").relative_to(self.repo).as_posix()
            path.write_text('#include "st/generated.hpp"\n' + f'// {self.library_membership[address]}; reference only\n#line 1 "{origin}"\n' +
                            "\n".join(line.rstrip() for line in body.rstrip().splitlines()) + "\n", encoding="utf-8")
            units.append(relative)
        self.stats.update(body_functions=len(bodies), translation_units=len(units))
        audit = root / "audit"
        audit.mkdir()
        issues = sorted((i.as_json() for i in self.issues), key=lambda i: json_dump(i))
        (audit / "issues.jsonl").write_text("".join(json.dumps(i, sort_keys=True) + "\n" for i in issues), encoding="utf-8")
        summary = dict(mode="reference_only", abi_accepted=False, statistics=dict(sorted(self.stats.items())),
                       issue_counts=dict(sorted(Counter(i.kind for i in self.issues).items())))
        (audit / "summary.json").write_text(json_dump(summary), encoding="utf-8")
        (root / "CMakeLists.txt").write_text(self._emit_cmake(units), encoding="utf-8")
        (root / "README.generated.md").write_text(
            "# Quarantined library source reference\n\n"
            "One address per translation unit. Current Listing/High types are declarations, not trusted ABI evidence.\n"
            "Symbol identity and exact string spelling are normalized. When source_views is bound in the manifest,\n"
            "exact machine/markup-backed image declarations and byte-storage views are replayed from its proofs.\n"
            "Raw decompilation is retained separately. No semantic member/type inference, new casts, fallback prototypes,\n"
            "zero definitions, local retyping, or thunk ABI propagation are permitted in this mode.\n"
            "Compiler errors and warnings are expected debt, not application regressions.\n"
            "This tree is independently manifested and is not included in the accepted game build.\n" +
            ("\nThis is a session-local INT3 control-flow projection. Every breakpoint retains a real resumable INT3\n"
             "and one machine-proved continuation. The Program and original reference are unchanged;\n"
             "the debugger is assumed to resume without editing the interrupted register context.\n"
             if self.library_breakpoints else ""), encoding="utf-8")

    def _write_manifest(self, root: Path) -> None:
        super()._write_manifest(root)
        path = root / "source_manifest.json"
        manifest = read_json(path)
        manifest.update(mode="reference_only", abi_accepted=False, library_family=self.library_family,
                        library_reference_sha256=sha256_file(self.library_corpus / "reference_manifest.json"),
                        scope_manifest_sha256=sha256_file(self.library_scope / "manifest.json"))
        if self.library_breakpoints:
            manifest["library_breakpoints_sha256"] = sha256_file(self.library_scope / "breakpoint_view/manifest.json")
        elif self.library_views is not None:
            manifest["library_views_sha256"] = sha256_file(self.library_scope / "source_views/manifest.json")
            manifest["library_declaration_probe"] = self.library_declaration_probe
        if self.library_control is not None:
            # A separately proved shared-call boundary is not a replacement
            # for the original receipt-bound library selection or its owner.
            manifest.update(mode="shared_boundary_control", shared_boundary=self.library_control,
                            affected_library_members=dict(sorted(self.library_membership.items())))
        path.write_text(json_dump(manifest), encoding="utf-8")
