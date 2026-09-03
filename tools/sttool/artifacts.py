"""Explicit artifact codecs, preserving the existing quoted-table dialect."""
from copy import deepcopy
import csv
import io
import json
from pathlib import Path
import re

from .errors import InventoryError
from .snapshot import decoded, digest


def read_json(path):
    return deepcopy(decoded(path, "json-utf8", json.loads))


def read_jsonl(path):
    return deepcopy(decoded(path, "jsonl-utf8", lambda raw: [json.loads(line) for line in raw.splitlines() if line.strip()]))


def _tsv(raw):
    # Tuple backing is immutable; callers receive independent dictionaries.
    rows = csv.reader(io.StringIO(raw.decode("utf-8"), newline=""), delimiter="\t")
    header = next(rows, None)
    if header is None:
        return (), ()
    if len(header) != len(set(header)):
        raise InventoryError("duplicate TSV column")
    values = []
    for row in rows:
        if not row:
            continue
        if len(row) != len(header):
            raise InventoryError("TSV row width differs from header")
        values.append(tuple(row))
    return tuple(header), tuple(values)


def read_tsv(path):
    header, rows = decoded(path, "quoted-tsv-v1", _tsv)
    return [dict(zip(header, row)) for row in rows]


def write_tsv(path, columns, rows):
    with Path(path).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_ALL)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: re.sub(r"[\t\r\n]+", " ", str(row.get(k, ""))) for k in columns})


def write_json(path, data):
    Path(path).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def legacy_unescape(value):
    result, escape = [], False
    for character in value:
        if escape:
            result.append({"t": "\t", "r": "\r", "n": "\n"}.get(character, character))
            escape = False
        elif character == "\\":
            escape = True
        else:
            result.append(character)
    if escape:
        result.append("\\")
    return "".join(result)
