#!/usr/bin/env python3
"""Receipt-bound linker surface and conservative PE-entry dependency closure.

No Program/source mutation, decompilation, provider substitution or dead-code
claim. Exact recorded edges form a least fixed point; unresolved computed
flows remain frontier rows, so absence from that fixed point is NOT dead code.
"""
from __future__ import annotations

import argparse
import bisect
import csv
import hashlib
import inspect
import json
import re
import shutil
import tempfile
from collections import Counter, defaultdict, deque
from pathlib import Path

SCHEMA = "st-link-surface-v1"
MACHINE_FILES = ("function_ranges.tsv", "data_ranges.tsv", "references.tsv",
                 "computed_flows.tsv", "indexed_data.tsv", "imports.tsv", "pe_imports.tsv", "roots.tsv", "relocations.tsv")
CORPUS_FILES = ("manifest.json", "program.json", "memory_map.json", "functions.json",
                "call_relations.jsonl", "globals.jsonl", "strings.jsonl", "symbols.jsonl",
                "imports.json", "exports.json", "unclaimed_ranges.jsonl")


class InventoryError(RuntimeError):
    pass


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_text())


def read_jsonl(path):
    with path.open() as stream:
        return [json.loads(line) for line in stream if line.strip()]


def read_tsv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def write_tsv(path, columns, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_ALL)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: re.sub(r"[\t\r\n]+", " ", str(row.get(k, ""))) for k in columns})


def tsv_writer_sha256():
    return hashlib.sha256(inspect.getsource(write_tsv).encode()).hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def address(value):
    return str(value).split(" ", 1)[0].upper()


def numeric(value):
    return bool(re.fullmatch(r"[0-9A-F]{8,16}", value))


class Intervals:
    """Disjoint Listing storage ranges. Function bodies need not be contiguous."""
    def __init__(self, ranges):
        self.ranges = sorted(ranges)
        self.starts = [row[0] for row in self.ranges]
        for left, right in zip(self.ranges, self.ranges[1:]):
            if left[1] >= right[0]:
                raise InventoryError(f"overlapping Listing ranges: {left} / {right}")

    def owner(self, addr):
        if not numeric(addr):
            return None
        value = int(addr, 16)
        i = bisect.bisect_right(self.starts, value) - 1
        if i >= 0 and value <= self.ranges[i][1]:
            return self.ranges[i][2]
        return None


def closure(roots, edges):
    graph = defaultdict(set)
    for source, target, *_ in edges:
        graph[source].add(target)
    seen = {root: ("", 0) for root in sorted(set(roots))}
    queue = deque(seen)
    while queue:
        source = queue.popleft()
        for target in sorted(graph[source]):
            if target not in seen:
                seen[target] = (source, seen[source][1] + 1)
                queue.append(target)
    return seen


def classify_function(function):
    tags = sorted(t for t in function.get("tags", []) if t.startswith("LIBRARY_"))
    if function.get("thunk"):
        return "thunk_alias", "Ghidra thunk entry; preserve identity and complete target chain", tags
    if "LIBRARY_MSVCRT" in tags:
        return "crt_startup_rtti_eh", "accepted LIBRARY_MSVCRT ownership; provider/contract not yet selected", tags
    if function.get("library") or tags:
        return "static_library_body", "accepted library ownership; excluded body remains excluded", tags
    return "game_body", "accepted non-library function body (not a claim about original source ownership)", tags


def mask_cpp(text):
    # Preserve source positions and ignore strings/comments, including raw strings.
    pattern = r'R"(?P<delim>[^ ()\\\t\r\n]{0,16})\(.*?\)(?P=delim)"|/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''
    return re.sub(pattern, lambda m: re.sub(r"[^\n]", " ", m.group()), text, flags=re.S)


def closed_computed_flow(row, owner, function_ranges, pe_slots):
    known = row["known_targets"].split("|") if row["known_targets"] else []
    internal = known and "CALL" not in row["kind"] and all(function_ranges.owner(a) == owner for a in known)
    absolute = re.fullmatch(r"(?:CALL|JMP) (?:dword ptr )?\[0x([0-9a-fA-F]+)\]", row["instruction"])
    iat = pe_slots.get(f"{int(absolute[1], 16):08X}") if absolute else None
    fixed_import = iat and known and set(known) == set(iat["external_targets"].split("|"))
    return bool(internal or fixed_import)


def verify_inputs(repo, machine):
    corpus, source = repo / "decomp/ST.exe", repo / "src/ST.exe"
    receipt_path = repo / "recovery/ST.exe/export_receipt.json"
    receipt = read_json(receipt_path)
    sm_path = source / "source_manifest.json"
    sm = read_json(sm_path)
    if receipt.get("status") != "passed":
        raise InventoryError("link inventory requires a passed export receipt")
    manifest = sha(corpus / "manifest.json")
    semantic = receipt["program_semantic_sha256"]
    if receipt["current_manifest_sha256"] != manifest or sm["input_manifest_sha256"] != manifest:
        raise InventoryError("receipt/corpus/source manifest mismatch")
    if sm["program_semantic_sha256"] != semantic:
        raise InventoryError("source Program mismatch")
    mm = {r["key"]: r["value"] for r in read_tsv(machine / "manifest.tsv")}
    if mm.get("schema") != "st-link-machine-v1" or mm.get("program_semantic_sha256") != semantic:
        raise InventoryError("machine graph is not from the accepted Program")
    if mm.get("executable_sha256") != read_json(corpus / "program.json")["sha256"]:
        raise InventoryError("machine image identity mismatch")
    if mm.get("analyzer_sha256") != sha(repo / "scripts/STLinkSurfaceAnalyzer.java"):
        raise InventoryError("machine graph analyzer version mismatch")
    for name in MACHINE_FILES:
        if mm.get(name) != sha(machine / name):
            raise InventoryError(f"machine evidence hash mismatch: {name}")
    inputs = {"export_receipt.json": sha(receipt_path),
              "source_manifest.json": sha(sm_path),
              "machine/manifest.tsv": sha(machine / "manifest.tsv")}
    for name in CORPUS_FILES:
        inputs["corpus/" + name] = sha(corpus / name)
    # The source manifest pins its input projections, not just the corpus counts.
    for name, digest in sm["input_files"].items():
        path = repo / name if name.startswith("recovery/") else corpus / name
        if name.startswith("recovery/"):
            path = repo / "recovery/ST.exe" / name.removeprefix("recovery/")
        if sha(path) != digest:
            raise InventoryError(f"source input hash mismatch: {name}")
    for item in sm["files"]:
        relative = Path(item["path"])
        if relative.is_absolute() or ".." in relative.parts:
            raise InventoryError("unsafe source manifest path")
        if sha(source / relative) != item["sha256"]:
            raise InventoryError(f"source file hash mismatch: {relative}")
    return receipt, sm, inputs


def object_symbol_identity(demangled, tokens):
    match = re.match(r"st::fn_([A-Fa-f0-9]{8})\(", demangled)
    if match:
        return "fn:" + match[1].upper()
    match = re.match(r"st::external_([A-Fa-f0-9]{8})\(", demangled)
    if match:
        return "external:EXTERNAL:" + match[1].upper()
    matches = tokens.get(demangled.split("(", 1)[0], set())
    return next(iter(matches)) if len(matches) == 1 else ""


def verify_object_inputs(repo, objects, source_hash):
    manifest = read_json(objects / "manifest.json")
    if (manifest.get("schema") != "st-object-surface-v1" or
        manifest.get("source_manifest_sha256") != source_hash or
        manifest.get("tsv_writer_sha256") != tsv_writer_sha256() or
        manifest.get("generator_sha256") != sha(repo / "tools/st_object_surface.py") or
        manifest.get("compiler_audit_sha256") != sha(repo / "tools/st_compile_audit.py")):
        raise InventoryError("object probe source/tool binding mismatch")
    for name, digest in manifest["files"].items():
        if name not in {"symbols.tsv", "units.tsv"} or sha(objects / name) != digest:
            raise InventoryError("object probe evidence hash mismatch")
    return manifest


def verify_inventory(repo, output):
    manifest = read_json(output / "manifest.json")
    if manifest.get("schema") != SCHEMA or manifest.get("generator_sha256") != sha(Path(__file__)):
        raise InventoryError("inventory schema/generator mismatch")
    receipt, _, inputs = verify_inputs(repo, output / "machine")
    if (output / "objects/manifest.json").exists():
        verify_object_inputs(repo, output / "objects", inputs["source_manifest.json"])
        inputs["objects/manifest.json"] = sha(output / "objects/manifest.json")
    if manifest["inputs"] != inputs or manifest["program_semantic_sha256"] != receipt["program_semantic_sha256"]:
        raise InventoryError("inventory inputs no longer match accepted snapshot")
    for name, digest in manifest["files"].items():
        relative = Path(name)
        if relative.is_absolute() or ".." in relative.parts or sha(output / name) != digest:
            raise InventoryError(f"inventory file mismatch: {name}")
    rows = read_tsv(output / "symbols.tsv")
    nodes = {r["id"]: r for r in rows}
    if len(nodes) != len(rows):
        raise InventoryError("duplicate symbol identity")
    edges = read_tsv(output / "edges.tsv")
    pairs = {(r["source"], r["target"]) for r in edges}
    for row in rows:
        if row["parent"]:
            parent = nodes[row["parent"]]
            if (row["parent"], row["id"]) not in pairs or int(row["depth"]) != int(parent["depth"]) + 1:
                raise InventoryError("invalid entry-closure witness")
    return read_json(output / "summary.json")


def build(repo, machine, output, objects=None):
    receipt, sm, inputs = verify_inputs(repo, machine)
    corpus, source = repo / "decomp/ST.exe", repo / "src/ST.exe"
    functions = {f["address"]: f for f in read_json(corpus / "functions.json")}
    fr = read_tsv(machine / "function_ranges.tsv")
    dr = read_tsv(machine / "data_ranges.tsv")
    fi = Intervals((int(r["start"], 16), int(r["end"], 16), "fn:" + r["function"]) for r in fr)
    di = Intervals((int(r["address"], 16), int(r["address"], 16) + int(r["length"]) - 1,
                    "data:" + r["address"]) for r in dr)
    blocks = read_json(corpus / "memory_map.json")
    bi = Intervals((int(b["start"], 16), int(b["end"], 16), b["name"]) for b in blocks
                   if numeric(b["start"]))
    block_by_name = {b["name"]: b for b in blocks}
    nodes, edges, frontiers = {}, set(), []

    def node(addr):
        addr = address(addr)
        key = fi.owner(addr) or di.owner(addr) or ("external:" if addr.startswith("EXTERNAL:") else "image:") + addr
        if key not in nodes:
            base = key.split(":", 1)[1]
            block = block_by_name.get(bi.owner(base), {})
            category = ("dll_import" if addr.startswith("EXTERNAL:") else
                        "resource" if block.get("name") == ".rsrc" else
                        "callback_table_target" if block.get("execute") and not key.startswith("data:") else
                        "image_mutable_data" if block.get("write") else "image_immutable_data")
            if not block and not addr.startswith("EXTERNAL:"):
                category = "unmapped_review"
            nodes[key] = dict(id=key, address=base, name="", category=category, roles=set(),
                              library_tags=set(), block=block.get("name", ""),
                              provider="unassigned", reason="Listing storage/reference target; definition not supplied")
        return key

    for addr, function in sorted(functions.items()):
        key = node(addr)
        if key != "fn:" + addr:
            raise InventoryError(f"function range mismatch: {addr}")
        category, reason, tags = classify_function(function)
        nodes[key].update(name=function["qualified_name"], category=category,
                          library_tags=set(tags), reason=reason,
                          provider="generated_cpp" if function["body_exported"] else "unassigned")
    for r in dr:
        key = node(r["address"])
        nodes[key]["type"] = r["type"]
        nodes[key]["length"] = int(r["length"])
    for item in read_jsonl(corpus / "globals.jsonl") + read_jsonl(corpus / "strings.jsonl"):
        key = node(item["address"])
        if item.get("name"):
            nodes[key]["name"] = item["name"]
    import_rows = read_tsv(machine / "imports.tsv")
    pe_imports = read_tsv(machine / "pe_imports.tsv")
    pe_slots = {r["iat_address"]: r for r in pe_imports}
    for r in import_rows:
        key = node(r["external"])
        nodes[key].update(category="dll_data_import" if r["kind"] == "data" else "dll_import",
                          name=r["library"] + "::" + r["name"], library_tags={r["library"]},
                          reason="ExternalManager import identity; associated_address is NOT assumed to be an IAT slot",
                          provider="dll_binding_required")
    for r in pe_imports:
        slot = node(r["iat_address"])
        nodes[slot]["roles"].add("pe_iat_cell")
        if not r["external_targets"]:
            frontiers.append(dict(id=slot + "/import", owner=slot, address=r["iat_address"],
                                  kind="import_identity", detail=r["library"] + "::" + r["name"],
                                  reason="PE import has no ExternalManager reference bridge"))

    def edge(source_addr, target_addr, kind, anchor):
        source_key, target_key = node(source_addr), node(target_addr)
        if source_key != target_key:
            edges.add((source_key, target_key, kind, anchor, source_addr, target_addr))
        return source_key, target_key

    for r in read_tsv(machine / "references.tsv"):
        sk, tk = edge(r["from"], r["to"], "listing:" + r["kind"], r["from"] + ":" + r["operand"])
        if tk.startswith("fn:") and "DATA" in r["kind"]:
            nodes[tk]["roles"].add("address_taken_callback_or_table_target" if r["to"] == nodes[tk]["address"] else "interior_code_address_taken")
        if sk.startswith("data:") and tk.startswith("fn:"):
            nodes[sk]["roles"].add("function_pointer_table_or_cell" if r["to"] == nodes[tk]["address"] else "interior_code_pointer_table_or_cell")
        if tk.startswith("external:"):
            nodes[sk]["roles"].add("import_reference_or_iat")
    for r in pe_imports:
        for target in filter(None, r["external_targets"].split("|")):
            edge(r["iat_address"], target, "pe_import_binding", r["iat_address"])
    for r in read_tsv(machine / "relocations.tsv"):
        # Base relocations inside code do NOT mean an instruction immediate is
        # a reachable separate data object. Only Listing-owned data participates.
        if di.owner(r["address"]) and r["mapped"] == "true":
            edge(r["address"], r["target"], "pe_highlow_data", r["address"])
    for f in functions.values():
        if f["thunk_target"]:
            edge(f["address"], address(f["thunk_target"]), "thunk", f["address"])
    for r in read_jsonl(corpus / "call_relations.jsonl"):
        chain = [address(r["direct"])] + [address(v) for v in r["thunk_chain"]] + [address(r["resolved_target"])]
        edge(address(r["caller"]), chain[0], "call_relation", r["call_site"])
        for left, right in zip(chain, chain[1:]):
            if left != right:
                edge(left, right, "call_thunk_chain", r["call_site"])

    roots = []
    root_rows = read_tsv(machine / "roots.tsv")
    for r in root_rows:
        key = node(r["address"])
        roots.append(key)
        nodes[key]["roles"].add(r["role"])
    if not any(r["role"] == "pe_entry" for r in root_rows):
        raise InventoryError("no PE entry root")
    machine_closure = closure(roots, edges)

    # Join generated source symbol identities to original addresses. This is a
    # potential linker surface, not an object-file undefined-symbol claim.
    tokens = defaultdict(set)
    for key, n in nodes.items():
        if key.startswith("fn:"):
            tokens["fn_" + n["address"]].add(key)
        elif key.startswith("external:"):
            tokens["external_" + n["address"].split(":")[-1]].add(key)
        if numeric(n["address"]):
            tokens["st_global_" + n["address"]].add(key)
    global_header = mask_cpp((source / "include/st/recovered_globals.hpp").read_text()) if (source / "include/st/recovered_globals.hpp").exists() else ""
    declared_globals = set(re.findall(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*(?:\[[^;\n]*\])?\s*;", global_header))
    import_header = mask_cpp((source / "include/st/recovered_imports.hpp").read_text()) if (source / "include/st/recovered_imports.hpp").exists() else ""
    declared_imports = set(re.findall(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*\(", import_header))
    # These spellings are deliberately emitted by st_source_tree._emit_globals:
    # overlap views and opaque image roots need not have a SymbolTable label.
    # Their declared address is identity evidence, never type/array evidence.
    for token in declared_globals:
        match = re.fullmatch(r"(?:_?(?:DAT|PTR)|st_(?:global|image|string))_([0-9a-fA-F]{8})", token)
        if match:
            tokens[token].add(node(match[1].upper()))
    for r in read_jsonl(corpus / "globals.jsonl"):
        if r.get("name") in declared_globals:
            tokens[r["name"]].add(node(r["address"]))
    for r in read_jsonl(corpus / "symbols.jsonl"):
        if r["type"] not in {"Label", "Function"}:
            continue
        # Function names in C++ have address identities; only imported spelling
        # and data labels require a name bridge.
        if r["type"] == "Label" or r["external"]:
            key = node(r["address"])
            for name in (r["name"], r["qualified_name"]):
                token = re.sub(r"[^A-Za-z0-9_]", "_", name)
                # A type name equal to a physical table label is not a value
                # use. Only actual generated extern declarations enter this map.
                if token in declared_globals or token in declared_imports:
                    tokens[token].add(key)
    source_usage = defaultdict(lambda: {"body": set(), "header": set()})
    source_unmapped = set()
    source_definitions = set()
    for item in sm["files"]:
        path = item["path"]
        if not path.endswith((".cpp", ".hpp")):
            continue
        raw = (source / path).read_text()
        scope = "body" if path.endswith(".cpp") else "header"
        parts = re.split(r'(#line \d+ "decomp/ST\.exe/functions/([A-Fa-f0-9]{8})/decomp\.c")', raw)
        chunks = [(None, raw)] if scope == "header" else []
        if scope == "body":
            if len(parts) == 1:
                raise InventoryError(f"unmapped source TU: {path}")
            for i in range(1, len(parts), 3):
                owner = "fn:" + parts[i + 1].upper()
                source_definitions.add(owner)
                chunks.append((owner, parts[i + 2]))
        for owner, chunk in chunks:
            for token in set(re.findall(r"\b[A-Za-z_][A-Za-z0-9_]*\b", mask_cpp(chunk))):
                matches = tokens.get(token, set())
                if matches:
                    for key in matches:
                        source_usage[(token, key)][scope].add(path)
                        if owner and owner != key:
                            edges.add((owner, key, "source_symbol" if len(matches) == 1 else "source_name_ambiguous",
                                       owner.split(":")[1], owner.split(":")[1], nodes[key]["address"]))
                elif re.fullmatch(r"(?:fn_|external_|st_global_)[A-Fa-f0-9]{8}", token):
                    source_unmapped.add((path, token))
    if source_unmapped:
        raise InventoryError(f"unmapped address symbols: {sorted(source_unmapped)[:10]}")
    expected = {"fn:" + f["address"] for f in functions.values() if f["body_exported"]}
    if source_definitions != expected:
        raise InventoryError("source definition set differs from accepted body set")
    reached = closure(roots, edges)

    for r in read_tsv(machine / "computed_flows.tsv"):
        key = node(r["function"] or r["address"])
        # A finite non-call jump with all destinations inside its own function
        # does not add a linker boundary. Other computed flows remain open.
        if closed_computed_flow(r, key, fi, pe_slots):
            continue
        frontiers.append(dict(id=key + "/computed/" + r["address"], owner=key,
                              address=r["address"], kind="computed_flow", detail=r["instruction"],
                              reason="recorded targets retained; runtime target set not proved complete"))
    for r in read_tsv(machine / "indexed_data.tsv"):
        key = node(r["address"])
        target = node(r["data"])
        if "function_pointer_table_or_cell" in nodes[target]["roles"]:
            frontiers.append(dict(id=key + "/table_extent/" + r["address"] + "/" + r["data"],
                                  owner=key, address=r["address"], kind="indexed_function_table_extent",
                                  detail=r["operand"],
                                  reason="indexed function-pointer storage; Listing extent retained, no bound proving neighboring cells"))
    for key, n in sorted(nodes.items()):
        if n["category"] == "unmapped_review":
            frontiers.append(dict(id=key + "/unmapped", owner=key, address=n["address"],
                                  kind="unmapped_reference", detail=n["name"],
                                  reason="reference lies outside accepted image and import map"))
        if n["category"] == "callback_table_target" and key.startswith("image:"):
            frontiers.append(dict(id=key + "/unclaimed", owner=key, address=n["address"],
                                  kind="unclaimed_executable_target", detail=n["name"],
                                  reason="executable reference without a recovered function; not an invented body"))
    # Resource APIs may select arbitrary resources. Record a dynamic frontier;
    # do not make every .rsrc object a falsely mandatory startup dependency.
    for r in import_rows:
        if re.search(r"(?:Resource|LoadString|GetProcAddress|LoadLibrary)", r["name"]):
            key = node(r["external"])
            frontiers.append(dict(id=key + "/dynamic", owner=key, address=r["external"],
                                  kind="dynamic_resource_or_import", detail=r["library"] + "::" + r["name"],
                                  reason="resource ID or dynamic symbol selection requires bounded consumer evidence"))

    symbol_rows = []
    for key, n in sorted(nodes.items()):
        witness, depth = reached.get(key, ("", ""))
        symbol_rows.append({**n, "roles": "|".join(sorted(n["roles"])),
                            "library_tags": "|".join(sorted(n["library_tags"])),
                            "closure": "entry_observed" if key in machine_closure else "source_required" if key in reached else "not_observed",
                            "parent": witness, "depth": depth,
                            "exclusion_reason": "" if key in reached else "no recorded path from PE/TLS roots; NOT proven unreachable"})
    for r in frontiers:
        r["in_closure"] = int(r["owner"] in reached)
    families = defaultdict(list)
    for key, f in functions.items():
        if f["library"]:
            tags = [t for t in f["tags"] if t.startswith("LIBRARY_")] or ["LIBRARY_UNSPECIFIED"]
            for tag in tags:
                families[tag].append("fn:" + key)
    family_rows = []
    for family, members in sorted(families.items()):
        included = sorted(k for k in members if k in reached)
        outbound = sorted({t for s, t, *_ in edges if s in included and t not in members})
        family_rows.append(dict(family=family, excluded_bodies=len(members),
                                entry_observed=sum(k in machine_closure for k in members),
                                source_required=sum(k in reached and k not in machine_closure for k in members),
                                closure_bodies=len(included), outbound_dependencies=len(outbound),
                                members="|".join(included)))
    edge_rows = [dict(source=s, target=t, kind=k, anchor=a, from_address=f, to_address=v)
                 for s, t, k, a, f, v in sorted(edges)]
    usage_rows = [dict(symbol=t, id=k, body_tus=len(v["body"]), header_files=len(v["header"]),
                       files="|".join(sorted(v["body"] | v["header"])))
                  for (t, k), v in sorted(source_usage.items())]
    object_rows, object_summary, object_diagnostics = [], {}, []
    if objects:
        om = verify_object_inputs(repo, objects, inputs["source_manifest.json"])
        object_units = read_tsv(objects / "units.tsv")
        expected_units = {f["path"] for f in sm["files"] if f["path"].endswith(".cpp")}
        if ({r["translation_unit"] for r in object_units} != expected_units or
            len(object_units) != len(expected_units) or om["translation_units"] != len(expected_units) or
            om["passed"] != sum(r["return_code"] == "0" for r in object_units)):
            raise InventoryError("object probe does not cover the exact accepted TU set")
        inputs["objects/manifest.json"] = sha(objects / "manifest.json")
        obj_symbols = read_tsv(objects / "symbols.tsv")
        defined = {r["symbol"] for r in obj_symbols if r["kind"] not in {"U", "w", "v"}}
        needs = defaultdict(set)
        symbols = {}
        for r in obj_symbols:
            symbols[r["symbol"]] = r["demangled"]
            if r["kind"] in {"U", "w", "v"}:
                needs[r["symbol"]].add(r["translation_unit"])
        for symbol, tus in sorted(needs.items()):
            key = object_symbol_identity(symbols[symbol], tokens)
            n = nodes.get(key, {})
            # A compiler-created support symbol is not an original game address.
            # Its exact unmapped name stays review-only, never a fabricated body.
            category = n.get("category", "crt_startup_rtti_eh" if re.match(
                r"(?:__|_Unwind_|llvm\.|st::pcode_|(?:memcpy|memmove|memset|memcmp|(?:sqrt|sin|cos|atan2|pow|fabs)[fl]?|strlen|strcmp|strcpy|strcat|malloc|free|abort)$)",
                symbols[symbol]) else "compiler_symbol_review")
            object_rows.append(dict(symbol=symbol, demangled=symbols[symbol], id=key,
                                    category=category, defined_in_objects=int(symbol in defined),
                                    closure=n.get("closure", "entry_observed" if key in machine_closure else "source_required" if key in reached else "not_observed"),
                                    referencing_tus=len(tus), files="|".join(sorted(tus)),
                                    reason="exact ELF32 symbol inventory; Windows decoration/provider not selected"))
            if not key:
                object_rows[-1]["id"] = "support:" + symbols[symbol].split("(", 1)[0]
                object_rows[-1]["closure"] = "object_union_only"
                object_rows[-1]["reason"] = "compiler/generated-runtime support with no original image address; per-function Windows provider remains unselected"
        for unit in object_units:
            diagnostics = unit["diagnostics"]
            pattern = r"(?P<location>(?:decomp/|<repo>/)[^ ]+):(?P<line>\d+):(?P<column>\d+): (?P<severity>warning|error|note): (?P<message>.*?)(?= (?:decomp/|<repo>/)[^ ]+:\d+:\d+: (?:warning|error|note):|$)"
            for match in re.finditer(pattern, diagnostics):
                if match["severity"] == "note":
                    continue
                address_match = re.search(r"/functions/([0-9a-fA-F]{8})/", match["location"])
                option = re.search(r"\[(-W[^]]+)\]", match["message"])
                object_diagnostics.append(dict(translation_unit=unit["translation_unit"],
                    function=address_match[1].upper() if address_match else "",
                    location=match["location"], line=match["line"], severity=match["severity"],
                    option=option[1] if option else "", message=match["message"],
                    disposition="discovery_only; no inferred semantic/ABI change"))
        raw_warning_count = sum(r["diagnostics"].count("warning:") for r in object_units)
        if raw_warning_count != sum(r["severity"] == "warning" for r in object_diagnostics):
            raise InventoryError("object diagnostic parser did not cover every warning")
        object_summary = dict(translation_units=om["translation_units"], passed=om["passed"],
                              profile=om["target"], compiler=om["compiler"],
                              undefined_symbol_union=len(needs),
                              resolved_by_other_objects=sum(s in defined for s in needs),
                              unresolved_after_object_union=sum(s not in defined for s in needs),
                              warning_count=sum(r["severity"] == "warning" for r in object_diagnostics),
                              warning_families=dict(sorted(Counter(r["option"] for r in object_diagnostics if r["severity"] == "warning").items())),
                              unresolved_categories=dict(sorted(Counter(r["category"] for r in object_rows if not r["defined_in_objects"]).items())))
    frontier_counts = Counter(r["kind"] for r in frontiers if r["in_closure"])
    summary = dict(schema=SCHEMA, status="passed", closure_is_runtime_complete=False,
                   program_semantic_sha256=receipt["program_semantic_sha256"],
                   corpus_manifest_sha256=receipt["current_manifest_sha256"],
                   source_manifest_sha256=inputs["source_manifest.json"],
                   translation_units=sum(f["path"].endswith(".cpp") for f in sm["files"]),
                   roots=root_rows, symbols=len(nodes), edges=len(edges),
                   categories=dict(sorted(Counter(n["category"] for n in nodes.values()).items())),
                   closure_categories=dict(sorted(Counter(nodes[k]["category"] for k in reached).items())),
                   machine_closure_symbols=len(machine_closure), closure_symbols=len(reached),
                   generated_body_definitions=len(source_definitions),
                   excluded_library_bodies=sum(f["library"] for f in functions.values()),
                   required_excluded_library_bodies=sum(f["library"] and "fn:" + a in reached for a, f in functions.items()),
                   pe_import_count=len(pe_imports),
                   pe_import_dlls=dict(sorted(Counter(r["library"] for r in pe_imports).items())),
                   export_import_count=len(read_json(corpus / "imports.json")),
                   object_probe=object_summary,
                   source_surface_symbols=len({k for _, k in source_usage}),
                   frontier_rows=len(frontiers), closure_frontiers=dict(sorted(frontier_counts.items())),
                   proven_unreachable_symbols=0,
                   scope="PE32 entry + TLS roots; all recorded branches/tables; no guessed startup-only cut",
                   limitations=["least fixed point of recorded machine and source edges, not path-feasible runtime reachability",
                                "computed flows, dynamic resources/imports and unknown targets remain explicit frontiers",
                                "no object linker was run; header mentions are potential surface, not emitted relocations",
                                "indexed access beyond a defined data object is not a proved neighboring-table dependency",
                                "LIBRARY tags preserved; no runtime/provider compatibility inferred from names"])
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".link-stage-", dir=output.parent) as temp:
        stage = Path(temp)
        (stage / "machine").mkdir()
        for name in (*MACHINE_FILES, "manifest.tsv"):
            shutil.copyfile(machine / name, stage / "machine" / name)
        if objects:
            (stage / "objects").mkdir()
            for name in ("symbols.tsv", "units.tsv", "manifest.json"):
                shutil.copyfile(objects / name, stage / "objects" / name)
            write_tsv(stage / "object_surface.tsv", ["symbol", "demangled", "id", "category", "defined_in_objects", "closure", "referencing_tus", "files", "reason"], object_rows)
            write_tsv(stage / "object_diagnostics.tsv", ["translation_unit", "function", "location", "line", "severity", "option", "message", "disposition"], object_diagnostics)
        write_tsv(stage / "symbols.tsv", ["id", "address", "name", "category", "roles", "library_tags", "block", "type", "length", "provider", "closure", "parent", "depth", "reason", "exclusion_reason"], symbol_rows)
        write_tsv(stage / "edges.tsv", ["source", "target", "kind", "anchor", "from_address", "to_address"], edge_rows)
        write_tsv(stage / "frontiers.tsv", ["id", "owner", "address", "kind", "in_closure", "detail", "reason"], sorted(frontiers, key=lambda r: r["id"]))
        write_tsv(stage / "library_families.tsv", ["family", "excluded_bodies", "entry_observed", "source_required", "closure_bodies", "outbound_dependencies", "members"], family_rows)
        write_tsv(stage / "imports.tsv", ["iat_address", "library", "name", "external_targets", "closure"],
                  [{**r, "closure": "entry_observed" if node(r["iat_address"]) in machine_closure else
                    "source_required" if node(r["iat_address"]) in reached else "not_observed"} for r in pe_imports])
        write_tsv(stage / "source_surface.tsv", ["symbol", "id", "body_tus", "header_files", "files"], usage_rows)
        write_json(stage / "summary.json", summary)
        manifest = dict(schema=SCHEMA, program_semantic_sha256=receipt["program_semantic_sha256"],
                        inputs=inputs, generator_sha256=sha(Path(__file__)),
                        files={str(p.relative_to(stage)): sha(p) for p in sorted(stage.rglob("*")) if p.is_file()})
        write_json(stage / "manifest.json", manifest)
        # Commit receipt last. A interrupted replacement is detected by file hashes.
        output.mkdir(exist_ok=True)
        for p in sorted(stage.rglob("*")):
            if p.is_file() and p != stage / "manifest.json":
                target = output / p.relative_to(stage)
                target.parent.mkdir(exist_ok=True)
                p.replace(target)
        (stage / "manifest.json").replace(output / "manifest.json")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--machine", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--objects", type=Path, help="optional receipt-bound ELF32 discovery probe")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    try:
        output = args.output or args.repo / "recovery/ST.exe/link_surface"
        result = verify_inventory(args.repo, output) if args.verify_only else build(args.repo, args.machine, output, args.objects)
    except (InventoryError, OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"Link inventory rejected: {exc}\n")
    print(f"Link surface: {result['symbols']} symbols, {result['closure_symbols']} in observed/source closure; "
          f"{result['required_excluded_library_bodies']} excluded library bodies; "
          f"open frontiers={result['closure_frontiers']}")


if __name__ == "__main__":
    main()
