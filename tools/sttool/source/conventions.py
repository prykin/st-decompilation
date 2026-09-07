"""Preserve an exported calling convention on an exact own declaration.

Ghidra omits its default convention in C text. That default is not the C++
compiler default. This module transports metadata; it does not infer an ABI.
"""
from __future__ import annotations
import re

from .common import GenerationError, code_mask

CONVENTIONS = frozenset({"__cdecl", "__stdcall", "__thiscall", "__fastcall", "__vectorcall"})
CONVENTION_RE = re.compile(r"\b__(?:cdecl|stdcall|thiscall|fastcall|vectorcall)\b")


def declaration_convention(text: str, symbol: str) -> tuple[str, int]:
    """Return the own convention and exact insertion offset, never a call's.

    The input is one declaration/body, not an entire translation unit. Comments,
    literals and preprocessor lines cannot supply either the symbol or ABI.
    Nested function-pointer return declarators are intentionally refused.
    """
    masked = code_mask(text)
    masked = re.sub(r"(?m)^\s*#[^\n]*", lambda m: " " * len(m[0]), masked)
    match = re.search(r"(?<![\w:])" + re.escape(symbol) + r"(?=\s*\()", masked)
    if match is None:
        raise GenerationError("missing own declaration for calling convention: " + symbol)
    prefix = masked[:match.start()]
    if any(c in prefix for c in "{};") or not prefix.strip():
        raise GenerationError("not an own declaration for calling convention: " + symbol)
    depth = 0
    for character in prefix:
        if character == "(":
            depth += 1
        elif character == ")":
            depth -= 1
        if depth < 0:
            raise GenerationError("malformed return declarator: " + symbol)
    if depth:
        raise GenerationError("nested return declarator requires ABI review: " + symbol)
    conventions = CONVENTION_RE.findall(prefix)
    if len(conventions) > 1:
        raise GenerationError("ambiguous own calling convention: " + symbol)
    return conventions[0] if conventions else "", match.start()


def restore_convention(text: str, symbol: str, expected: str | None) -> str:
    if expected not in CONVENTIONS:
        # An unknown/custom Listing ABI is not permission to invent cdecl or
        # erase a more explicit decompiler spelling. Keep it in the review audit.
        return text
    actual, position = declaration_convention(text, symbol)
    if actual and actual != expected:
        raise GenerationError(f"calling convention mismatch for {symbol}: Listing={expected}, C={actual}")
    if actual:
        return text
    return text[:position] + expected + " " + text[position:]
