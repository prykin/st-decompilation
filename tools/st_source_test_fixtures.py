#!/usr/bin/env python3
"""Focused regression tests for deterministic source-tree assembly views."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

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


def primitive(path: str, name: str, length: int) -> dict:
    return {"path": path, "name": name, "class": "BuiltInDataType",
            "length": length, "detail": {}}


def pointer(path: str, target: str) -> dict:
    return {"path": path, "name": path.rsplit("/", 1)[-1], "class": "PointerDB",
            "length": 4, "detail": {"points_to": target}}


def component(ordinal: int, offset: int, length: int, field_name: str, type_path: str) -> dict:
    return {"ordinal": ordinal, "offset": offset, "length": length,
            "field_name": field_name, "type": type_path, "comment": ""}


class SourceTypeFixtures:
    def records(self) -> list[dict]:
        records = [
            primitive("/int", "int", 4),
            primitive("/undefined", "undefined", 1),
            pointer("/int *", "/int"),
            pointer("/Owner *", "/Owner"),
            pointer("/Child *", "/Child"),
            pointer("/OwnerVTable *", "/OwnerVTable"),
            pointer("/Owner_method *", "/Owner_method"),
            {
                "path": "/Owner_method",
                "name": "Owner_method",
                "class": "FunctionDefinitionDB",
                "length": 1,
                "detail": {
                    "return_type": "/int",
                    "calling_convention": "__thiscall",
                    "varargs": False,
                    "arguments": [
                        {"name": "this", "type": "/Owner *"},
                        {"name": "value", "type": "/int"},
                    ],
                },
            },
            {
                "path": "/OwnerVTable",
                "name": "OwnerVTable",
                "class": "StructureDB",
                "length": 4,
                "detail": {
                    "components": [
                        component(0, 0, 4, "method", "/Owner_method *")
                    ]
                },
            },
            {
                "path": "/Child",
                "name": "Child",
                "class": "StructureDB",
                "length": 4,
                "detail": {
                    "components": [
                        component(index, index, 1, "", "/undefined")
                        for index in range(4)
                    ]
                },
            },
            {
                "path": "/Owner",
                "name": "Owner",
                "class": "StructureDB",
                "length": 8,
                "detail": {
                    "components": [
                        component(0, 0, 4, "vtable", "/OwnerVTable *"),
                        component(1, 4, 4, "child", "/Child *"),
                    ]
                },
            },
        ]
        return records
