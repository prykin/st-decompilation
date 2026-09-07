"""Game source orchestration; the public writer remains st_source_tree.py."""
from __future__ import annotations
import csv
import os
import re
import shutil
import time
from collections import Counter, defaultdict
from pathlib import Path, PureWindowsPath
from typing import Any, Mapping
from sttool.producers import producer_digest
from sttool.source_identity import source_producer_digest

from .common import *

from .types import TypeEmitter
from .readability import ReadabilityPasses
from .boundaries import BoundariesPasses
from .calls import CallsPasses
from .storage import StoragePasses
from .publication import PublicationPasses
from .conventions import restore_convention

class SourceTreeGenerator(ReadabilityPasses, BoundariesPasses, CallsPasses, StoragePasses, PublicationPasses):
    PRODUCER_MODE = "game"
    def __init__(self, repo: Path, corpus: Path, output: Path, receipt: Path):
        self.repo = repo
        self.corpus = corpus
        self.output = output
        self.receipt_path = receipt
        self.issues: list[Issue] = []
        self.stats: Counter[str] = Counter()
        self.functions: list[dict[str, Any]] = []
        self.function_by_address: dict[str, dict[str, Any]] = {}
        self.globals: list[dict[str, Any]] = []
        self.global_by_address: dict[str, dict[str, Any]] = {}
        self.strings: list[dict[str, Any]] = []
        self.string_by_address: dict[str, dict[str, Any]] = {}
        self.image_address_min = 0
        self.image_address_max = 0
        self.global_alias_records: dict[str, dict[str, Any]] = {}
        self.types: list[dict[str, Any]] = []
        self.imports: list[dict[str, Any]] = []
        self.import_spellings: set[str] = set()
        self.call_relations: list[dict[str, Any]] = []
        self.relations_by_caller: dict[str, list[dict[str, Any]]] = defaultdict(list)
        self.external_signatures: dict[str, set[str]] = defaultdict(set)
        self.external_parameter_types: dict[str, tuple[str, ...]] = {}
        self.external_variadic: set[str] = set()
        self.callable_addresses_by_spelling: dict[str, set[str]] = defaultdict(set)
        self.sanitized_callable_spellings: set[str] = set()
        self.callable_symbol_resolution_cache: dict[str, str | None] = {}
        self.global_type_collisions: dict[str, str] = {}
        self.global_display_types: dict[str, str] = {}
        self.body_declarations: dict[str, str] = {}
        self.neutral_callable_parameters: dict[str, set[int]] = defaultdict(set)
        self.neutral_callable_boundary_casts: Counter[str] = Counter()
        self.exact_call_result_boundary_casts: Counter[str] = Counter()
        self.exact_address_storage_boundary_casts: Counter[str] = Counter()
        self.exact_existing_pointer_view_casts: Counter[str] = Counter()
        self.promoted_slot_boundary_casts: Counter[str] = Counter()
        self.machine_callsite_slots: dict[str, dict[str, int]] = {}
        self.local_lifetime_call_views: dict[str, list[dict[str, str]]] = (
            defaultdict(list)
        )
        self.previous_readability_by_address: dict[str, dict[str, int]] = {}
        self.readability_by_address: dict[str, dict[str, int]] = {}
        self.receipt: dict[str, Any] = {}
        self.type_emitter: TypeEmitter | None = None
        self.input_hashes: dict[str, str] = {}
        self.generator_sha256 = source_producer_digest(Path(__file__).resolve().parents[2] / "st_source_tree.py", self.PRODUCER_MODE)


    def load(self) -> None:
        required = [
            self.corpus / "manifest.json", self.corpus / "functions.json",
            self.corpus / "types.jsonl", self.corpus / "globals.jsonl",
            self.corpus / "strings.jsonl", self.corpus / "imports.json",
            self.corpus / "pseudocode_runtime.h",
            self.corpus / "call_relations.jsonl",
            self.receipt_path,
            self.receipt_path.parent / "local_lifetime_proposals.tsv",
        ]
        missing = [str(path) for path in required if not path.is_file()]
        if missing:
            raise GenerationError("missing inputs: " + ", ".join(missing))
        self.receipt = read_json(self.receipt_path)
        if self.receipt.get("status") != "passed":
            raise GenerationError(
                f"corpus receipt is {self.receipt.get('status')!r}, expected 'passed'"
            )
        actual_manifest = sha256_file(self.corpus / "manifest.json")
        expected_manifest = self.receipt.get("current_manifest_sha256")
        if actual_manifest != expected_manifest:
            raise GenerationError(
                f"manifest hash mismatch: receipt={expected_manifest}, actual={actual_manifest}"
            )
        for name in (
            "manifest.json", "functions.json", "types.jsonl", "globals.jsonl",
            "strings.jsonl", "imports.json", "call_relations.jsonl",
            "pseudocode_runtime.h",
        ):
            self.input_hashes[name] = sha256_file(self.corpus / name)
        lifetime_path = self.receipt_path.parent / "local_lifetime_proposals.tsv"
        self.input_hashes["recovery/local_lifetime_proposals.tsv"] = sha256_file(
            lifetime_path
        )
        with lifetime_path.open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                if (
                    str(row.get("apply") or "") != "0"
                    or str(row.get("anchor_kind") or "") != "call_argument"
                    or "exact call-boundary type is proven" not in str(
                        row.get("reason") or ""
                    )
                    or "no same-width transparent p-code path" not in str(
                        row.get("reason") or ""
                    )
                ):
                    continue
                current = str(row.get("expected_current_type") or "")
                proposed = str(row.get("proposed_type") or "")
                def domain(specification: str) -> str:
                    if specification.startswith("pointer:"):
                        return "pointer"
                    if specification in {"/float", "/double", "/float10"}:
                        return "floating"
                    if specification == "/void":
                        return "void"
                    return "scalar"
                current_domain = domain(current)
                proposed_domain = domain(proposed)
                if current_domain == proposed_domain or not (
                    {current_domain, proposed_domain} &
                    {"pointer", "floating", "void"}
                ):
                    continue
                address = str(row.get("function_address") or "").upper()
                if not (
                    re.fullmatch(r"[0-9A-F]{8}", address)
                    and IDENTIFIER_RE.fullmatch(
                        str(row.get("original_name") or "")
                    )
                ):
                    continue
                raw_anchors = str(row.get("supporting_anchors") or "")
                expanded: list[dict[str, str]] = []
                for token in raw_anchors.split(","):
                    parts = token.strip().split(":", 5)
                    if len(parts) != 6:
                        continue
                    anchor, raw_time, kind, raw_operand, target, resolved = parts
                    if not (
                        re.fullmatch(r"[0-9A-Fa-f]{8}", anchor)
                        and raw_time.startswith("t")
                        and raw_time[1:].isdigit()
                        and kind == "call_argument"
                        and raw_operand.isdigit()
                        and re.fullmatch(r"[0-9A-Fa-f]{8}", target)
                    ):
                        continue
                    item = dict(row)
                    item.update({
                        "anchor_address": anchor.upper(),
                        "anchor_time": raw_time[1:],
                        "anchor_kind": kind,
                        "anchor_operand": raw_operand,
                        "direct_target_address": target.upper(),
                        "resolved_target_address": resolved.upper(),
                    })
                    expanded.append(item)
                if not expanded:
                    anchor = str(row.get("anchor_address") or "").upper()
                    target = str(row.get("direct_target_address") or "").upper()
                    if not (
                        re.fullmatch(r"[0-9A-F]{8}", anchor)
                        and re.fullmatch(r"[0-9A-F]{8}", target)
                        and str(row.get("anchor_operand") or "").isdigit()
                    ):
                        continue
                    expanded.append(dict(row))
                self.local_lifetime_call_views[address].extend(expanded)
        self.functions = read_json(self.corpus / "functions.json")
        self.function_by_address = {
            function["address"].upper(): function for function in self.functions
        }
        for function in self.functions:
            address = str(function["address"]).upper()
            for spelling in {
                str(function.get("qualified_name") or ""),
                str(function.get("name") or ""),
            }:
                if spelling:
                    self.callable_addresses_by_spelling[spelling].add(address)
                    for alias in {
                        spelling.replace("@", "_"),
                        safe_identifier(spelling, "function"),
                    }:
                        self.callable_addresses_by_spelling[alias].add(address)
                        if alias != spelling:
                            self.sanitized_callable_spellings.add(alias)
        self.types = read_jsonl(self.corpus / "types.jsonl")
        self.globals = read_jsonl(self.corpus / "globals.jsonl")
        self.global_by_address = {
            str(item["address"]).upper(): item for item in self.globals
        }
        self.strings = read_jsonl(self.corpus / "strings.jsonl")
        self.string_by_address = {
            str(item["address"]).upper(): item for item in self.strings
        }
        image_addresses = [
            int(str(item["address"]), 16)
            for item in (*self.globals, *self.strings, *self.functions)
            if re.fullmatch(r"[0-9A-Fa-f]{8}", str(item.get("address") or ""))
        ]
        if image_addresses:
            self.image_address_min = min(image_addresses)
            self.image_address_max = max(image_addresses)
        self.imports = read_json(self.corpus / "imports.json")
        self.import_spellings = {
            safe_identifier(str(item["name"]).replace("@", "_"), "import")
            for item in self.imports
        }
        self.call_relations = read_jsonl(self.corpus / "call_relations.jsonl")
        for relation in self.call_relations:
            caller_address, _ = split_address_label(str(relation["caller"]))
            self.relations_by_caller[caller_address].append(relation)
            direct_address, _ = split_address_label(str(relation["direct"]))
            if direct_address.startswith("EXTERNAL:"):
                self.external_signatures[direct_address].add(
                    str(relation.get("resolved_signature") or "")
                )
        bodies = sum(bool(function.get("body_exported")) for function in self.functions)
        if bodies != int(self.receipt.get("body_function_count", -1)):
            raise GenerationError(
                f"body count mismatch: receipt={self.receipt.get('body_function_count')}, "
                f"functions.json={bodies}"
            )
        self.type_emitter = TypeEmitter(self.types, self.issues)
        for external_address, signatures in self.external_signatures.items():
            parsed = {
                specification for signature in signatures
                if signature and (
                    specification := self._signature_parameter_spec(signature)
                ) is not None
            }
            if len(parsed) == 1:
                local_name = external_local_name(external_address)
                parameters, variadic = next(iter(parsed))
                self.external_parameter_types[local_name] = parameters
                if variadic:
                    self.external_variadic.add(local_name)
        globals_by_name: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for item in self.globals:
            globals_by_name[str(item["name"])].append(item)
        for name, items in globals_by_name.items():
            if (len(items) != 1 or
                    name not in self.type_emitter.record_paths_by_name or
                    not IDENTIFIER_RE.fullmatch(name)):
                continue
            address = str(items[0]["address"]).upper()
            self.global_type_collisions[name] = f"st_global_{address}"
            self.global_alias_records[f"st_global_{address}"] = items[0]
            self.global_display_types[f"st_global_{address}"] = str(
                items[0].get("type") or ""
            )
        for item in self.globals:
            name = str(item["name"])
            address = str(item["address"]).upper()
            display_type = str(item.get("type") or "")
            if name and display_type:
                self.global_display_types[name] = display_type
                rendered_name = safe_identifier(name, "global")
                self.global_display_types[rendered_name] = display_type
                self.global_display_types["_" + rendered_name] = display_type
            rendered = safe_identifier(name, "global")
            if not IDENTIFIER_RE.fullmatch(name) and rendered.upper().endswith(address):
                self.global_alias_records[f"st_global_{address}"] = item
                self.global_display_types[f"st_global_{address}"] = display_type
        self.type_emitter.register_global_types(
            self.globals, self.global_type_collisions
        )
        self.stats["exported_function_records"] = len(self.functions)
        self.stats["exported_type_records"] = len(self.types)
        self.stats["external_call_identities"] = len(self.external_signatures)


    def generate(self) -> None:
        started = time.monotonic()
        self.load()
        loaded = time.monotonic()
        self.previous_readability_by_address = (
            self._previous_source_readability_by_address()
        )
        self._prune_stale_staging()
        prepared = time.monotonic()
        staging = self.output.parent / f".{self.output.name}.source-staging-{os.getpid()}"
        if staging.exists():
            shutil.rmtree(staging)
        staging.mkdir(parents=True)
        try:
            self._write_tree(staging)
            rendered = time.monotonic()
            self._write_manifest(staging)
            self._promote(staging)
            finished = time.monotonic()
            print("Source stages: load=" + self._elapsed(loaded-started) +
                  ", prepare=" + self._elapsed(prepared-loaded) +
                  ", render=" + self._elapsed(rendered-prepared) +
                  ", publish=" + self._elapsed(finished-rendered) +
                  ", total=" + self._elapsed(finished-started))
        except Exception:
            if staging.exists():
                shutil.rmtree(staging)
            raise

    @staticmethod
    def _elapsed(seconds: float) -> str:
        total = max(0, int(seconds))
        return f"{total//3600:02d}:{total//60%60:02d}:{total%60:02d}"


    def _prune_stale_staging(self) -> None:
        self.output.parent.mkdir(parents=True, exist_ok=True)
        prefixes = (
            f".{self.output.name}.source-staging-",
            f".{self.output.name}.source-previous-",
        )
        for candidate in self.output.parent.iterdir():
            if not candidate.is_dir() or not candidate.name.startswith(prefixes):
                continue
            # The exact sibling prefix is generator-owned; never follow a symlink.
            if candidate.is_symlink():
                raise GenerationError(f"refusing to remove staging symlink {candidate}")
            shutil.rmtree(candidate)


    def _source_group(self, function: Mapping[str, Any]) -> Path:
        comments = " ".join(str(item) for item in function.get("comments", ()))
        match = SOURCE_FILE_RE.search(comments)
        if match:
            raw = match.group(0).strip()
            windows = PureWindowsPath(raw)
            parts = [part for part in windows.parts if part not in {windows.anchor, "__titans"}]
            safe_parts = [safe_identifier(part.rsplit(".", 1)[0], "path") for part in parts[:-1]]
            filename = parts[-1] if parts else f"{function['address']}.cpp"
            stem = safe_identifier(Path(filename).stem, "source")
            self.stats["functions_with_recovered_source"] += 1
            return Path("source", "original", *safe_parts, stem + ".cpp")
        namespace = str(function.get("namespace") or "Global")
        self.stats["functions_without_recovered_source"] += 1
        if namespace == "Global":
            return Path("source", "recovered", "by_address", function["address"][:4] + ".cpp")
        owner = safe_identifier(namespace.replace("::", "__"), "owner")
        return Path("source", "recovered", "by_owner", owner + ".cpp")


    @staticmethod
    def _own_definition_pattern(function: Mapping[str, Any]) -> re.Pattern[str]:
        candidates = [
            str(function["qualified_name"]),
            safe_identifier(str(function["qualified_name"]), "function"),
            str(function["name"]),
            safe_identifier(str(function["name"]), "function"),
        ]
        spellings = list(dict.fromkeys(candidates))
        return re.compile(
            r"(?<![A-Za-z0-9_])(?:"
            + "|".join(re.escape(item) for item in spellings)
            + r")(?=\s*\()"
        )


    def _preload_body_declarations(self) -> None:
        """Read every body declaration before transforming cross-function calls.

        Per-function cached C is the declaration ultimately compiled by the
        generated tree.  Resolving it up front prevents function-address order
        from making an older functions.json prototype override that body.
        """
        for function in self.functions:
            if not function.get("body_exported"):
                continue
            address = str(function["address"]).upper()
            path = self.corpus / "functions" / address / "decomp.c"
            if not path.is_file():
                raise GenerationError(f"missing exported body {path}")
            body = re.sub(
                r"^#include[^\n]*\n+", "", path.read_text(encoding="utf-8"), count=1
            )
            body = self._rewrite_neutral_callable_parameter_declarations(
                address, function, body
            )
            pattern = self._own_definition_pattern(function)
            replaced = False

            def replace(piece: str) -> str:
                nonlocal replaced
                if replaced:
                    return piece
                result, count = pattern.subn(function_symbol(address), piece, count=1)
                replaced = count == 1
                return result

            rewritten = code_only(transform_code(body, replace))
            if not replaced:
                raise GenerationError(
                    f"could not preload definition for {address} "
                    f"{function['qualified_name']!r}"
                )
            rewritten = restore_convention(rewritten, function_symbol(address), function.get("calling_convention"))
            self.body_declarations[address] = self._body_declaration(address, rewritten)


    def _transform_body(self, function: Mapping[str, Any], body: str) -> str:
        body = re.sub(r"^#include[^\n]*\n+", "", body, count=1)
        body = self._rewrite_neutral_callable_parameter_declarations(
            str(function["address"]).upper(), function, body
        )
        body = self._rewrite_referenced_string_literals(function, body)
        body = self._rewrite_referenced_invalid_globals(function, body)
        local_labels = set(LOCAL_LABEL_RE.findall(code_only(body)))
        address = str(function["address"]).upper()
        own_pattern = self._own_definition_pattern(function)
        definition_rewritten = False
        replacements: dict[str, set[str]] = defaultdict(set)
        for callee in function.get("callees", ()):
            callee_address, label = split_address_label(str(callee))
            target = self.function_by_address.get(callee_address)
            if target is None:
                if callee_address.startswith("EXTERNAL:") and label:
                    parts = label.split("::")
                    for index in range(len(parts)):
                        replacements["::".join(parts[index:])].add(callee_address)
                continue
            qualified = str(target["qualified_name"])
            name = str(target["name"])
            replacements[qualified].add(callee_address)
            terminal_owner = qualified.rsplit("::", 1)[0].rsplit("::", 1)[-1] if "::" in qualified else ""
            if name != terminal_owner:
                replacements[name].add(callee_address)
            if label:
                replacements[label].add(callee_address)

        resolved: dict[str, str] = {}
        ambiguous: dict[str, set[str]] = {}
        for spelling, addresses in replacements.items():
            if len(addresses) == 1:
                resolved[spelling] = address_symbol(next(iter(addresses)))
            else:
                ambiguous[spelling] = addresses

        ordered = sorted(resolved, key=len, reverse=True)
        call_pattern = (
            re.compile(
                # A bare callee spelling proves a direct call only when it is
                # not the leaf of ``object->method``, ``object.method`` or a
                # longer qualified name.  One function may directly call
                # ``PanelTy::GetMessage`` and independently dispatch another
                # receiver's virtual ``GetMessage``; rewriting both leaves to
                # the direct target corrupts the latter receiver and ABI.
                r"(?<![A-Za-z0-9_.>:])(?:"
                + "|".join(re.escape(item) for item in ordered)
                + r")(?=\s*\()"
            )
            if ordered else None
        )

        global_rewrites: dict[str, str] = {}
        for item in function.get("referenced_globals", ()):
            match = re.match(r"^[^ ]+ (.+?)(?: =|$)", str(item))
            if not match:
                continue
            name = match.group(1)
            replacement = self.global_type_collisions.get(name)
            if replacement:
                global_rewrites[name] = replacement
        exref_rewrites = exact_exref_global_rewrites(
            function.get("referenced_globals", ())
        )
        def replace(piece: str) -> str:
            nonlocal definition_rewritten
            result = piece
            if exref_rewrites:
                result, count = rewrite_exact_identifiers(result, exref_rewrites)
                self.stats["exact_exref_global_rewrites"] += count
            if global_rewrites:
                result, count = rewrite_address_taken_globals(
                    result, global_rewrites
                )
                self.stats["global_type_collision_rewrites"] += count
            address_global_rewrites = 0
            def replace_address_coded_global(match: re.Match[str]) -> str:
                nonlocal address_global_rewrites
                address = match.group("address").upper()
                item = self.global_by_address.get(address)
                if item is None and address in self.string_by_address:
                    address_global_rewrites += 1
                    return "st_string_" + address
                if item is None:
                    return match.group(0)
                token = match.group("name")
                alias = global_alias_for_token(token, address, item)
                if alias is None:
                    return match.group(0)
                self.global_alias_records[alias] = item
                address_global_rewrites += 1
                return alias
            result = ADDRESS_CODED_GLOBAL_RE.sub(
                replace_address_coded_global, result
            )
            self.stats["address_coded_global_rewrites"] += address_global_rewrites
            opaque_image_rewrites = 0
            def replace_opaque_image_token(match: re.Match[str]) -> str:
                nonlocal opaque_image_rewrites
                address = int(match.group("address"), 16)
                if not (self.image_address_min <= address <= self.image_address_max):
                    return match.group(0)
                opaque_image_rewrites += 1
                return "st_image_" + match.group("address").upper()
            result = OPAQUE_IMAGE_TOKEN_RE.sub(
                replace_opaque_image_token, result
            )
            self.stats["opaque_image_token_rewrites"] += opaque_image_rewrites
            external_label_rewrites = 0
            def replace_external_label(match: re.Match[str]) -> str:
                nonlocal external_label_rewrites
                label = match.group(1)
                if label in local_labels:
                    return match.group(0)
                external_label_rewrites += 1
                return "&st_image_" + match.group(2).upper()
            result = ADDRESS_TAKEN_LABEL_RE.sub(replace_external_label, result)
            self.stats["external_label_address_rewrites"] += external_label_rewrites
            if not definition_rewritten:
                result, count = own_pattern.subn(
                    function_symbol(address), result, count=1
                )
                if count:
                    definition_rewritten = True
                    self.stats["function_definition_rewrites"] += 1
            if call_pattern is not None:
                result, count = call_pattern.subn(
                    lambda match: resolved[match.group(0)], result
                )
                self.stats["direct_call_or_definition_rewrites"] += count
            address_coded_rewrites = 0
            def replace_address_coded_function(match: re.Match[str]) -> str:
                nonlocal address_coded_rewrites
                spelling = re.sub(r"\s+", "", match.group(0))
                addresses = self.callable_addresses_by_spelling.get(spelling, set())
                # A recovered owner can make the rendered qualifier stale while
                # a thunk wrapper retains the target's FUN_ADDRESS leaf.  The
                # encoded entry address is authoritative even when that owner or
                # the optional `thunk_` prefix differs from the current symbol.
                encoded = re.search(r"([0-9A-Fa-f]{8})$", spelling)
                if encoded is not None:
                    exact = encoded.group(1).upper()
                    if exact in self.function_by_address:
                        addresses = {exact}
                if len(addresses) != 1:
                    return match.group(0)
                address_coded_rewrites += 1
                return function_symbol(next(iter(addresses)))
            result = ADDRESS_CODED_FUNCTION_RE.sub(
                replace_address_coded_function, result
            )
            self.stats["address_coded_function_rewrites"] += address_coded_rewrites
            return result

        transformed = transform_code(body, replace)
        transformed, arity_resolved, unresolved = self._rewrite_ambiguous_calls(
            transformed, ambiguous, address=address
        )
        self.stats["arity_resolved_direct_calls"] += arity_resolved
        for spelling, addresses in unresolved.items():
            self.issues.append(Issue(
                "ambiguous_direct_call",
                f"{spelling}: {', '.join(sorted(addresses))}",
                address,
            ))
            self.stats["ambiguous_direct_calls"] += 1
        # A direct-call spelling can be line-wrapped immediately after its
        # recovered owner.  The first replacement pass may then see only the
        # leaf and produce the mechanically impossible `Owner::st::fn_ADDRESS`.
        # Once the address-stable symbol exists, the preceding qualifier is
        # stale by definition: generated implementations live in namespace st.
        transformed, count = QUALIFIED_ADDRESS_SYMBOL_RE.subn(
            lambda match: match.group(1), transformed
        )
        self.stats["qualified_address_symbol_repairs"] += count
        transformed, count = QUALIFIED_GENERATED_GLOBAL_RE.subn(
            lambda match: match.group(1), transformed
        )
        self.stats["qualified_generated_global_repairs"] += count
        transformed = self._repair_split_qualified_address_symbols(
            address, transformed
        )
        transformed = self._repair_callable_symbol_values(address, transformed)
        transformed = self._repair_pcode_intrinsics(address, transformed)
        transformed = self._repair_stale_address_member_calls(
            address, function, transformed
        )
        transformed = self._materialize_callable_local_families(
            address, function, transformed
        )
        transformed = self._materialize_tagged_lifetimes(address, transformed)
        transformed = self._refine_exact_auto_output_storage(
            address, function, transformed
        )
        transformed = self._materialize_exact_output_lifetimes(
            address, function, transformed
        )
        transformed = self._materialize_machine_word_output_lifetimes(
            address, function, transformed
        )
        transformed = self._materialize_promoted_parameter_slots(
            address, function, transformed
        )
        transformed = self._materialize_unscoped_synthetic_words(
            address, function, transformed
        )
        transformed = self._materialize_raw_stack_arena(
            address, function, transformed
        )
        transformed = self._repair_raw_global_pointer_uses(
            address, function, transformed
        )
        transformed = self._repair_exact_field_names(address, function, transformed)
        transformed = self._repair_missing_field_addresses(
            address, function, transformed
        )
        transformed = self._repair_exact_indirect_calls(
            address, function, transformed
        )
        transformed = self._repair_physical_member_call_boundaries(
            address, function, transformed
        )
        transformed = self._repair_commuted_byte_subscripts(
            address, function, transformed
        )
        transformed = self._repair_grid_index_boundaries(
            address, function, transformed
        )
        transformed = self._repair_message_arg_facets(
            address, function, transformed
        )
        transformed = self._repair_message_arg_pointer_views(
            address, function, transformed
        )
        transformed = self._repair_pointer_float_storage_views(
            address, function, transformed
        )
        transformed = self._repair_cancelled_unary_negation(
            address, transformed
        )
        transformed = self._repair_exact_storage_casts(
            address, function, transformed
        )
        transformed = self._materialize_opaque_decompiler_storage(
            address, function, transformed
        )
        transformed = self._repair_scalarized_word_arrays(
            address, function, transformed
        )
        transformed = self._repair_scalarized_record_indices(
            address, function, transformed
        )
        transformed = self._repair_exact_machine_lifetime_call_views(
            address, function, transformed
        )
        transformed = self._repair_exact_pointer_boundaries(
            address, function, transformed
        )
        transformed = self._repair_void_call_assignments(
            address, function, transformed
        )
        transformed = self._repair_exact_return_boundaries(
            address, function, transformed
        )
        transformed = self._repair_exact_storage_comparisons(
            address, function, transformed
        )
        transformed = self._repair_machine_word_null_literals(
            address, function, transformed
        )
        self._reject_degraded_duplicated_receiver_calls(address, transformed)
        self._reject_broken_piece_template_splice(address, transformed)
        if not definition_rewritten:
            self.issues.append(Issue(
                "definition_not_rewritten",
                f"could not find {function['qualified_name']!r} in exported definition",
                address,
            ))
        return restore_convention(transformed, function_symbol(address), function.get("calling_convention"))


    def _rewrite_referenced_string_literals(
        self, function: Mapping[str, Any], body: str
    ) -> str:
        """Replace one malformed Ghidra string symbol by its exact image bytes.

        Symbol names derived from strings may contain ``<``, ``>``, brackets,
        or backslashes.  Ghidra prints those bytes inside the identifier and C++
        consequently parses operators plus several undeclared names.  The
        function's exported reference list supplies the exact address and the
        central string index supplies the already escaped literal.  No name or
        text search participates in the decision.
        """
        addresses: set[str] = set()
        for item in function.get("referenced_strings", ()):
            match = re.match(r"^([0-9A-Fa-f]{8})\b", str(item))
            if match and match.group(1).upper() in self.string_by_address:
                addresses.add(match.group(1).upper())
        if not addresses:
            return body

        replacements = 0
        def replace(piece: str) -> str:
            nonlocal replacements
            result = piece
            for address in sorted(addresses):
                literal = str(self.string_by_address[address].get("value") or "")
                if not (literal.startswith('"') and literal.endswith('"')):
                    continue
                pattern = re.compile(
                    r"(?<![A-Za-z0-9_])s_[^\s(),;=&|+*]*_" +
                    re.escape(address) + r"(?![A-Za-z0-9_])",
                    re.IGNORECASE,
                )
                result, count = pattern.subn(
                    lambda _match, value=literal: value, result
                )
                replacements += count
            return result

        rewritten = transform_code(body, replace)
        self.stats["referenced_string_literal_rewrites"] += replacements
        return rewritten


    def _rewrite_referenced_invalid_globals(
        self, function: Mapping[str, Any], body: str
    ) -> str:
        """Give an invalid rendered data label one exact address-stable alias."""
        candidates: dict[str, dict[str, Any]] = {}
        for reference in function.get("referenced_globals", ()):
            match = re.match(r"^([0-9A-Fa-f]{8})\b", str(reference))
            if not match:
                continue
            address = match.group(1).upper()
            item = self.global_by_address.get(address)
            if item is None or IDENTIFIER_RE.fullmatch(str(item.get("name") or "")):
                continue
            candidates[address] = item
        if not candidates:
            return body

        replacements = 0
        def replace(piece: str) -> str:
            nonlocal replacements
            result = piece
            for address, item in sorted(candidates.items()):
                pattern = re.compile(
                    r"(?<![A-Za-z0-9_])[A-Za-z_][^\s(),;=&|+*]*_" +
                    re.escape(address) + r"(?![A-Za-z0-9_])",
                    re.IGNORECASE,
                )
                alias = "st_global_" + address
                result, count = pattern.subn(alias, result)
                if count:
                    self.global_alias_records[alias] = item
                    replacements += count
            return result

        rewritten = transform_code(body, replace)
        self.stats["invalid_global_label_rewrites"] += replacements
        return rewritten
