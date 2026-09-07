#!/usr/bin/env python3
"""Build a deterministic C++ source projection from an accepted ST corpus.

The Ghidra database remains authoritative.  This tool consumes only the
accepted text corpus, never opens the project, and never invents a class owner
or a semantic type.  Address-stable free functions form the extraction ABI;
the recovered Ghidra names are retained as provenance.
"""

from __future__ import annotations

import argparse
import csv
import functools
import hashlib
import json
import os
import re
import shutil
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path, PureWindowsPath
from typing import Any, Iterable, Iterator, Mapping, Sequence
from sttool.producers import producer_digest


GENERATOR_SCHEMA = "st-source-tree"
GENERATOR_VERSION = 1
MARKER = ".st-generated-source-tree.json"
SOURCE_FILE_RE = re.compile(
    r"[A-Za-z]:\\[^\s\[]+?\.(?:cpp|c)\b", re.IGNORECASE
)
IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
ADDRESS_NAME_RE = re.compile(r"\b_?(?:DAT|PTR)_[0-9A-Fa-f]{8}\b")
ADDRESS_CODED_GLOBAL_RE = re.compile(
    r"\b(?P<name>[A-Za-z_][A-Za-z0-9_]*_(?P<address>[0-9A-Fa-f]{8}))\b"
)
OPAQUE_IMAGE_TOKEN_RE = re.compile(
    r"(?<![A-Za-z0-9_])"
    r"(?P<name>(?:_?UNK_|[A-Za-z]?Ram(?:0x)?|ram0x)"
    r"(?P<address>[0-9A-Fa-f]{8}))"
    r"(?![A-Za-z0-9_])"
)
LOCAL_LABEL_RE = re.compile(r"(?m)^\s*(LAB_[0-9A-Fa-f]{8})\s*:")
ADDRESS_TAKEN_LABEL_RE = re.compile(r"&\s*(LAB_([0-9A-Fa-f]{8}))\b")
ADDRESS_CODED_FUNCTION_RE = re.compile(
    # An address-coded leaf after ``->``/``.`` is a generated member wrapper,
    # not proof of a direct free-function call.  Replacing it with
    # ``st::fn_ADDRESS`` can expose a different recovered owner, force a cast,
    # and make an already readable virtual/member call worse.
    r"(?<![A-Za-z0-9_.>])"
    r"(?:(?:[A-Za-z_][A-Za-z0-9_]*)\s*::\s*)*"
    r"(?:(?:thunk_)?FUN|sub)_[0-9A-Fa-f]{8}"
    r"(?![A-Za-z0-9_])"
)
QUALIFIED_ADDRESS_SYMBOL_RE = re.compile(
    r"(?<![A-Za-z0-9_])"
    r"(?:(?:[A-Za-z_][A-Za-z0-9_]*)\s*::\s*)+"
    r"(st::fn_[0-9A-Fa-f]{8})"
    r"(?![A-Za-z0-9_])"
)
QUALIFIED_GENERATED_GLOBAL_RE = re.compile(
    r"(?<![A-Za-z0-9_])"
    r"(?:(?:[A-Za-z_][A-Za-z0-9_]*)\s*::\s*)+"
    r"(st_(?:global|image|string)_[0-9A-F]{8})"
    r"(?![A-Za-z0-9_])"
)
OPAQUE_DECOMPILER_STORAGE_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?P<name>"
    r"(?:[A-Za-z]*Ram(?:0x)?[0-9A-Fa-f]{8}|"
    r"register0x[0-9A-Fa-f]{8}|unique0x[0-9A-Fa-f]+))"
    r"(?![A-Za-z0-9_])"
)
DEGRADED_DUPLICATED_RECEIVER_CALL_RE = re.compile(
    r"\(\*\s*st::exact_indirect_callee<[^;\n]+?>\(\s*"
    r"(?P<receiver>[A-Za-z_][A-Za-z0-9_]*)->vtable"
    r"[^;\n]*?\)\s*\)\s*\(\s*(?P=receiver)\s*(?:,|\))"
)
BROKEN_PIECE_TEMPLATE_SPLICE_RE = re.compile(
    r"\bST(?:Literal)?Piece\s*<[^>\r\n]+>\s*"
    r"st::machine_word_boundary_cast\s*<"
)
RAW_DUPLICATED_VTABLE_CALL_RE = re.compile(
    r"\(\s*\*\s*(?P<receiver>[A-Za-z_][A-Za-z0-9_]*)->vtable"
    r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*|\[[^\]\n]+\])*"
    r"\s*\)\s*\(\s*(?P=receiver)\s*(?:,|\))"
)
STALE_ADDRESS_MEMBER_CALL_RE = re.compile(
    r"(?<![A-Za-z0-9_])"
    r"(?P<receiver>[A-Za-z_][A-Za-z0-9_]*"
    r"(?:(?:->|\.)[A-Za-z_][A-Za-z0-9_]*|\[[^\]\n]+\])*)"
    r"\s*->\s*(?P<callee>st::fn_(?P<address>[0-9A-F]{8}))\s*\("
)
READABILITY_METRIC_KINDS = frozenset({
    "exact_indirect_callee",
    "raw_code_indirect_call",
    "raw_duplicated_vtable_call",
    "generic_pointer_tower",
    "generic_undefined_declaration",
    "unaff_or_extraout",
    "undefined_static_cast",
    "presentation_failure",
    "stale_address_member_call",
    "dangling_qualified_address_prefix",
    "machine_word_nullptr",
    "pointer_boundary_cast",
    "raw_machine_field_projection",
    "raw_pointer_field_projection",
    "opaque_decompiler_storage",
})
EXACT_INDIRECT_CALLSITE_RE = re.compile(
    r"\[STIndirectCallsiteApplier\]\s+exact slot 0x"
    r"(?P<slot>[0-9A-Fa-f]+);\s+"
    r"(?:mode=(?P<mode>[A-Za-z0-9_-]+);\s+)?"
    r"signature=(?P<signature>[^\]\r\n]+)"
)
EXACT_CALLSITE_MARKER_RE = re.compile(
    r"ST_CALLSITE\[(?P<address>[0-9A-Fa-f]{8,16})\]"
)
RESERVED = {
    "alignas", "alignof", "and", "and_eq", "asm", "auto", "bitand",
    "bitor", "bool", "break", "case", "catch", "char", "char16_t",
    "char32_t", "class", "compl", "concept", "const", "consteval",
    "constexpr", "constinit", "const_cast", "continue", "co_await",
    "co_return", "co_yield", "decltype", "default", "delete", "do",
    "double", "dynamic_cast", "else", "enum", "explicit", "export",
    "extern", "false", "float", "for", "friend", "goto", "if", "inline",
    "int", "long", "mutable", "namespace", "new", "noexcept", "not",
    "not_eq", "nullptr", "operator", "or", "or_eq", "private", "protected",
    "public", "register", "reinterpret_cast", "requires", "return", "short",
    "signed", "sizeof", "static", "static_assert", "static_cast", "struct",
    "switch", "template", "this", "thread_local", "throw", "true", "try",
    "typedef", "typeid", "typename", "union", "unsigned", "using", "virtual",
    "void", "volatile", "wchar_t", "while", "xor", "xor_eq",
}
STANDARD_TYPE_NAMES = {
    "size_t", "ptrdiff_t", "intptr_t", "uintptr_t", "int8_t", "uint8_t",
    "int16_t", "uint16_t", "int32_t", "uint32_t", "int64_t", "uint64_t",
    "wchar_t", "max_align_t",
}
DECLARATION_NON_TYPES = {
    "auto", "break", "case", "continue", "delete", "do", "else", "for", "goto",
    "if", "new", "return", "sizeof", "switch", "throw", "while",
}


class GenerationError(RuntimeError):
    pass


@dataclass(frozen=True)
class Issue:
    kind: str
    detail: str
    address: str = ""
    source_file: str = ""

    def as_json(self) -> dict[str, str]:
        result = {"kind": self.kind, "detail": self.detail}
        if self.address:
            result["address"] = self.address
        if self.source_file:
            result["source_file"] = self.source_file
        return result


@dataclass(frozen=True)
class BoundaryValue:
    display_type: str
    kind: str
    address_storage: bool = False
    storage_member: str = ""


@dataclass(frozen=True)
class MemberWrapper:
    owner_path: str
    owner_name: str
    member_name: str
    return_type: str
    parameter_types: tuple[str, ...]
    parameters: tuple[str, ...]
    argument_names: tuple[str, ...]
    variadic: bool = False


@dataclass(frozen=True)
class ExactIndirectMemberWrapper:
    owner_path: str
    owner_name: str
    member_name: str
    return_type: str
    function_pointer_type: str
    parameter_types: tuple[str, ...]
    parameters: tuple[str, ...]
    argument_names: tuple[str, ...]
    callee_expression: str


@dataclass(frozen=True)
class SourceMemberWrapper:
    owner_path: str
    owner_name: str
    member_name: str
    address: str
    return_type: str
    parameter_types: tuple[str, ...]
    parameters: tuple[str, ...]
    argument_names: tuple[str, ...]


def json_dump(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as stream:
        return json.load(stream)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                result.append(json.loads(line))
            except json.JSONDecodeError as error:
                raise GenerationError(f"{path}:{number}: {error}") from error
    return result


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_identifier(value: str, prefix: str = "st") -> str:
    clean = re.sub(r"[^A-Za-z0-9_]", "_", value)
    if not clean or clean[0].isdigit():
        clean = f"{prefix}_{clean}"
    if clean in RESERVED:
        clean = f"{prefix}_{clean}"
    return clean


def global_alias_for_token(
    token: str, address: str, item: Mapping[str, Any]
) -> str | None:
    """Return an address-stable alias only for Ghidra's escaped invalid name."""
    actual = str(item["name"])
    if IDENTIFIER_RE.fullmatch(actual):
        return None
    rendered = safe_identifier(actual, "global")
    qualified_leaf = actual.rsplit("::", 1)[-1]
    if token not in {rendered, "_" + rendered, qualified_leaf}:
        return None
    return f"st_global_{address.upper()}"


def split_address_label(value: str) -> tuple[str, str]:
    address, separator, label = value.partition(" ")
    return address.upper(), label if separator else ""


def function_symbol(address: str) -> str:
    return f"st::fn_{address.upper()}"


def external_local_name(address: str) -> str:
    suffix = re.sub(r"[^A-Za-z0-9_]", "_", address.upper().split(":", 1)[-1])
    return f"external_{suffix}"


def address_symbol(address: str) -> str:
    normalized = address.upper()
    if normalized.startswith("EXTERNAL:"):
        return "st::" + external_local_name(normalized)
    return function_symbol(normalized)


def call_argument_count(
    masked: str, open_paren: int, source: str | None = None
) -> tuple[int, int] | None:
    """Return (arity, closing-paren offset) for one masked C++ call."""
    parsed = call_argument_spans(masked, open_paren, source)
    if parsed is None:
        return None
    spans, closing = parsed
    return len(spans), closing


def call_argument_spans(
    masked: str, open_paren: int, source: str | None = None
) -> tuple[list[tuple[int, int]], int] | None:
    """Return top-level argument spans and the closing parenthesis.

    ``masked`` must retain the original source geometry.  Leading and trailing
    whitespace is excluded from each span so a caller can insert one exact
    boundary expression without reformatting the surrounding decompilation.
    """
    if source is None:
        source = masked
    if len(source) != len(masked):
        return None
    if open_paren >= len(masked) or masked[open_paren] != "(":
        return None
    parens = brackets = braces = angles = 0
    spans: list[tuple[int, int]] = []
    argument_start = open_paren + 1
    index = open_paren + 1
    while index < len(masked):
        value = masked[index]
        if value == "(" : parens += 1
        elif value == ")":
            if parens == 0:
                start = argument_start
                end = index
                while start < end and source[start].isspace():
                    start += 1
                while end > start and source[end - 1].isspace():
                    end -= 1
                if start < end:
                    spans.append((start, end))
                elif spans:
                    return None
                return spans, index
            parens -= 1
        elif value == "[": brackets += 1
        elif value == "]" and brackets > 0: brackets -= 1
        elif value == "{": braces += 1
        elif value == "}" and braces > 0: braces -= 1
        elif value == "<" and parens == brackets == braces == 0:
            previous = masked[index - 1] if index > 0 else ""
            following = masked[index + 1] if index + 1 < len(masked) else ""
            if (previous.isalnum() or previous in "_>") and following not in "<=":
                angles += 1
        elif value == ">" and angles > 0 and parens == brackets == braces == 0:
            angles -= 1
        elif value == "," and parens == brackets == braces == angles == 0:
            start = argument_start
            end = index
            while start < end and source[start].isspace():
                start += 1
            while end > start and source[end - 1].isspace():
                end -= 1
            if start >= end:
                return None
            spans.append((start, end))
            argument_start = index + 1
            index += 1
            continue
        index += 1
    return None


def statement_expression_end(masked: str, start: int) -> int | None:
    """Return the first top-level semicolon after an expression start."""
    parens = brackets = braces = 0
    for index in range(start, len(masked)):
        value = masked[index]
        if value == "(": parens += 1
        elif value == ")":
            if parens == 0: return index
            parens -= 1
        elif value == "[": brackets += 1
        elif value == "]":
            if brackets == 0: return None
            brackets -= 1
        elif value == "{": braces += 1
        elif value == "}":
            if braces == 0: return None
            braces -= 1
        elif value == ";" and parens == brackets == braces == 0:
            return index
        elif value == "," and parens == brackets == braces == 0:
            return index
    return None


def relative_include(path: str) -> str:
    return path.replace("\\", "/")


def code_segments(text: str) -> Iterator[tuple[bool, str]]:
    """Yield (is_code, text) while preserving comments and literals exactly."""
    start = 0
    index = 0
    state = "code"
    quote = ""
    while index < len(text):
        char = text[index]
        pair = text[index:index + 2]
        if state == "code":
            if pair == "//" or pair == "/*":
                if start < index:
                    yield True, text[start:index]
                start = index
                state = "line_comment" if pair == "//" else "block_comment"
                index += 2
                continue
            if char in {'"', "'"}:
                if start < index:
                    yield True, text[start:index]
                start = index
                quote = char
                state = "literal"
        elif state == "line_comment":
            if char == "\n":
                yield False, text[start:index + 1]
                start = index + 1
                state = "code"
        elif state == "block_comment":
            if pair == "*/":
                index += 2
                yield False, text[start:index]
                start = index
                state = "code"
                continue
        elif state == "literal":
            if char == "\\":
                index += 2
                continue
            if char == quote:
                yield False, text[start:index + 1]
                start = index + 1
                state = "code"
        index += 1
    if start < len(text):
        yield state == "code", text[start:]


def transform_code(text: str, transform: Any) -> str:
    return "".join(transform(piece) if is_code else piece
                   for is_code, piece in code_segments(text))


def code_only(text: str) -> str:
    return "".join(piece for is_code, piece in code_segments(text) if is_code)


@functools.lru_cache(maxsize=8)
def code_mask(text: str) -> str:
    """Preserve line/column geometry while blanking comments and literals."""
    # The complete immutable text is the key. Adjacent spelling passes often
    # leave it untouched; retain only eight recent masks, never Program/type
    # decisions or the complete corpus. Any text edit necessarily misses.
    return "".join(
        piece if is_code else re.sub(r"[^\r\n]", " ", piece)
        for is_code, piece in code_segments(text)
    )


def rewrite_address_taken_globals(
    text: str, replacements: Mapping[str, str]
) -> tuple[str, int]:
    if not replacements:
        return text, 0
    pattern = re.compile(
        r"&\s*("
        + "|".join(
            re.escape(item) for item in sorted(replacements, key=len, reverse=True)
        )
        + r")\b"
    )
    return pattern.subn(
        lambda match: "&" + replacements[match.group(1)],
        text,
    )


def exact_exref_global_rewrites(
    referenced_globals: Iterable[Any],
) -> dict[str, str]:
    """Resolve Ghidra's undeclared ``name_exref`` through one exact IAT datum.

    The decompiler sometimes renders the external-location alias instead of the
    Listing symbol for the image word which holds it.  ``referenced_globals`` is
    address-authoritative, so a unique ``PTR_name_ADDRESS`` in that same function
    can restore the declaration without guessing an import prototype or creating
    a fake source global.  Ambiguous and escaped names deliberately stay alone.
    """
    candidates: dict[str, set[str]] = defaultdict(set)
    for item in referenced_globals:
        match = re.match(
            r"^[0-9A-Fa-f]+\s+"
            r"(?P<global>PTR_(?P<stem>[A-Za-z_][A-Za-z0-9_]*)_"
            r"[0-9A-Fa-f]{8})(?:\s+=|$)",
            str(item),
        )
        if match is None:
            continue
        candidates[match.group("stem") + "_exref"].add(match.group("global"))
    return {
        alias: next(iter(globals_))
        for alias, globals_ in candidates.items()
        if len(globals_) == 1
    }


def rewrite_exact_identifiers(
    text: str, replacements: Mapping[str, str]
) -> tuple[str, int]:
    if not replacements:
        return text, 0
    pattern = re.compile(
        r"\b(?:"
        + "|".join(
            re.escape(item) for item in sorted(replacements, key=len, reverse=True)
        )
        + r")\b"
    )
    return pattern.subn(lambda match: replacements[match.group(0)], text)

