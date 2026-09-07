"""Content-bound no-op gate for the accepted generated game source tree."""
from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Mapping

from sttool.source_identity import source_producer_digest


SCHEMA = "st-source-tree"
SCHEMA_VERSION = 1
MARKER = ".st-generated-source-tree.json"
MANIFEST = "source_manifest.json"
INPUTS = (
    "manifest.json",
    "functions.json",
    "types.jsonl",
    "globals.jsonl",
    "strings.jsonl",
    "imports.json",
    "call_relations.jsonl",
    "pseudocode_runtime.h",
)


@dataclass(frozen=True)
class Decision:
    reusable: bool
    reason: str


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def safe_relative(value: object) -> str | None:
    text = str(value or "")
    if not text or "\\" in text:
        return None
    path = PurePosixPath(text)
    if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
        return None
    return path.as_posix()


def expected_binding(repo: Path, corpus: Path, receipt_path: Path) -> tuple[dict, dict]:
    required = [corpus / name for name in INPUTS]
    lifetime = receipt_path.parent / "local_lifetime_proposals.tsv"
    required.extend((receipt_path, lifetime, repo / "tools/st_source_tree.py"))
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise ValueError("missing input: " + ", ".join(missing))

    receipt = read_json(receipt_path)
    if receipt.get("status") != "passed":
        raise ValueError("export receipt is not passed")
    current_manifest = sha256_file(corpus / "manifest.json")
    if receipt.get("current_manifest_sha256") != current_manifest:
        raise ValueError("receipt/corpus manifest mismatch")

    functions = read_json(corpus / "functions.json")
    if len(functions) != int(receipt.get("function_count", -1)):
        raise ValueError("receipt/function count mismatch")
    body_count = sum(bool(function.get("body_exported")) for function in functions)
    if body_count != int(receipt.get("body_function_count", -1)):
        raise ValueError("receipt/body count mismatch")

    input_files = {name: sha256_file(corpus / name) for name in INPUTS}
    input_files["recovery/local_lifetime_proposals.tsv"] = sha256_file(lifetime)
    binding = {
        "schema": SCHEMA,
        "schema_version": SCHEMA_VERSION,
        "input_manifest_sha256": current_manifest,
        "program_semantic_sha256": str(receipt.get("program_semantic_sha256") or ""),
        "generator_sha256": source_producer_digest(repo / "tools/st_source_tree.py"),
        "input_files": dict(sorted(input_files.items())),
        "function_identity": "entry_address",
    }
    marker = {
        "schema": SCHEMA,
        "schema_version": SCHEMA_VERSION,
        "input_manifest_sha256": current_manifest,
        "generator_sha256": binding["generator_sha256"],
    }
    return binding, marker


def verify(repo: Path, corpus: Path, receipt_path: Path, output: Path) -> Decision:
    try:
        binding, marker_binding = expected_binding(repo, corpus, receipt_path)
    except (OSError, RuntimeError, TypeError, ValueError, json.JSONDecodeError) as error:
        return Decision(False, str(error))
    if not output.is_dir() or output.is_symlink():
        return Decision(False, "generated output is missing or unsafe")
    manifest_path, marker_path = output / MANIFEST, output / MARKER
    if not manifest_path.is_file() or not marker_path.is_file():
        return Decision(False, "generated manifest or ownership marker is missing")
    try:
        manifest, marker = read_json(manifest_path), read_json(marker_path)
    except (OSError, json.JSONDecodeError) as error:
        return Decision(False, "generated metadata is unreadable: " + str(error))
    for key, value in binding.items():
        if manifest.get(key) != value:
            return Decision(False, "binding mismatch: " + key)
    for key, value in marker_binding.items():
        if marker.get(key) != value:
            return Decision(False, "ownership marker mismatch: " + key)

    rows = manifest.get("files")
    if not isinstance(rows, list) or not rows:
        return Decision(False, "generated file inventory is empty")
    expected: dict[str, Mapping[str, object]] = {}
    for row in rows:
        if not isinstance(row, Mapping):
            return Decision(False, "invalid generated file row")
        relative = safe_relative(row.get("path"))
        if relative is None or relative in {MANIFEST, MARKER} or relative.startswith("libraries/"):
            return Decision(False, "unsafe generated file path")
        if relative in expected:
            return Decision(False, "duplicate generated file path: " + relative)
        expected[relative] = row

    actual: set[str] = set()
    for path in output.rglob("*"):
        relative = path.relative_to(output).as_posix()
        if relative == "libraries" or relative.startswith("libraries/"):
            continue
        if path.is_symlink():
            return Decision(False, "symlink in generated tree: " + relative)
        if not path.is_file():
            continue
        if relative not in {MANIFEST, MARKER}:
            actual.add(relative)
    if actual != set(expected):
        return Decision(False, "generated file set mismatch")
    for relative, row in expected.items():
        path = output / relative
        try:
            if path.stat().st_size != int(row.get("size", -1)):
                return Decision(False, "generated file size mismatch: " + relative)
            if sha256_file(path) != str(row.get("sha256") or ""):
                return Decision(False, "generated file digest mismatch: " + relative)
        except (OSError, TypeError, ValueError) as error:
            return Decision(False, "generated file verification failed: " + str(error))
    return Decision(True,
        f"receipt, producer, inputs and {len(expected)}-file inventory match")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--corpus", required=True)
    parser.add_argument("--receipt", required=True)
    parser.add_argument("--output", required=True)
    return parser.parse_args()


def main() -> int:
    arguments = parse_args()
    decision = verify(
        Path(arguments.repo).resolve(),
        Path(arguments.corpus).resolve(),
        Path(arguments.receipt).resolve(),
        Path(arguments.output).resolve(),
    )
    print("source_tree_cache=" + ("reused" if decision.reusable else "miss") +
          " reason=" + decision.reason)
    return 0 if decision.reusable else 1


if __name__ == "__main__":
    raise SystemExit(main())
