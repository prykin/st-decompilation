"""Stable CLI and compatibility imports for the sole source writer."""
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

from sttool.source.common import *
from sttool.source.types import TypeEmitter
from sttool.source.generator import SourceTreeGenerator

def __getattr__(name):
    # Preserve explicit compatibility imports without loading the quarantined
    # library adapter during an ordinary game-source invocation.
    if name == "LibraryReferenceGenerator":
        from sttool.source.library import LibraryReferenceGenerator
        return LibraryReferenceGenerator
    raise AttributeError(name)


def __dir__():
    return sorted(set(globals()) | {"LibraryReferenceGenerator"})


def discover_repo(explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).resolve()
    candidate = Path(__file__).resolve().parent.parent
    if not (candidate / "AGENTS.md").is_file():
        raise GenerationError("cannot infer repository root; pass --repo")
    return candidate


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", help="repository root (inferred from this script)")
    parser.add_argument("--corpus", help="accepted corpus directory")
    parser.add_argument("--receipt", help="accepted export receipt")
    parser.add_argument("--output", help="generated source-tree directory")
    parser.add_argument("--library-reference", help="verified library scope; isolated reference-only source mode")
    parser.add_argument("--library-views", action="store_true", help="replay verified machine-bound library storage views")
    parser.add_argument("--library-declaration-probe", action="store_true", help="ignored, declaration-only compiler reachability control")
    parser.add_argument("--library-breakpoints", action="store_true", help="isolated machine-proved resumable INT3 source projection")
    return parser.parse_args(argv)


def main(argv: Sequence[str] = ()) -> int:
    arguments = parse_args(argv or sys.argv[1:])
    try:
        repo = discover_repo(arguments.repo)
        corpus = Path(arguments.corpus).resolve() if arguments.corpus else repo / "decomp" / "ST.exe"
        receipt = Path(arguments.receipt).resolve() if arguments.receipt else repo / "recovery" / "ST.exe" / "export_receipt.json"
        output = Path(arguments.output).resolve() if arguments.output else repo / "src" / "ST.exe"
        if arguments.library_reference:
            from sttool.source.library import LibraryReferenceGenerator
            if arguments.corpus or arguments.receipt or arguments.output:
                raise GenerationError("library-reference derives its exact bound input/output roots")
            if arguments.library_declaration_probe and not arguments.library_views:
                raise GenerationError("declaration probe requires verified library views")
            generator = LibraryReferenceGenerator(repo, Path(arguments.library_reference).resolve(), arguments.library_views,
                                                  arguments.library_declaration_probe, arguments.library_breakpoints)
            output = generator.output
        else:
            if arguments.library_views or arguments.library_declaration_probe or arguments.library_breakpoints:
                raise GenerationError("--library-views requires --library-reference")
            generator = SourceTreeGenerator(repo, corpus, output, receipt)
        generator.generate()
        summary = read_json(output / "audit" / "summary.json")
        statistics = summary["statistics"]
        print(
            "Source tree generated: "
            f"{output} ({statistics.get('body_functions', 0)} functions, "
            f"{statistics.get('translation_units', 0)} translation units, "
            f"{sum(summary['issue_counts'].values())} audit issues)"
        )
        return 0
    except GenerationError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


__all__ = [name for name in globals() if not name.startswith("_")] + ["LibraryReferenceGenerator"]


if __name__ == "__main__":
    raise SystemExit(main())
