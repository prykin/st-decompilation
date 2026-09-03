#!/usr/bin/env python3
"""Receipt-bound library selection and read-only protected-evidence shadow audit.

No existing analyzer is silently opted in. A selected address is an eligible
future analysis target, NOT permission to mutate it or trust its current ABI.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import st_link_surface as link
from sttool.snapshot import verified

SCHEMA = "st-library-scope-v1"
MACHINE_FILES = ("functions.tsv", "slots.tsv", "types.tsv", "components.tsv", "type_links.tsv", "type_details.tsv",
                 "globals.tsv", "instructions.tsv", "pcode.tsv", "references.tsv", "strings.tsv")
PLAN_FILES = ("scope.json", "selection.tsv", "members.tsv", "inspect_functions.tsv",
              "inspect_globals.tsv", "dependencies.tsv", "frontiers.tsv", "binding.tsv")
PROTECTED = {"USER_DEFINED", "IMPORTED"}


def require_safe_output(repo, output):
    target = output.resolve()
    for name in ("src", "decomp", "ghidra", "proj", "bin", ".git", "recovery/ST.exe/link_surface"):
        protected = (repo / name).resolve()
        if target == protected or protected in target.parents or target in protected.parents:
            raise link.InventoryError(f"library audit cannot write into or above protected tree: {name}")


def family_name(value):
    value = value.removeprefix("library:")
    if not value.startswith("LIBRARY_"):
        value = "LIBRARY_" + value
    if not re.fullmatch(r"LIBRARY_[A-Z0-9]+(?:_[A-Z0-9]+)*", value):
        raise link.InventoryError("expected an exact LIBRARY_* family tag")
    return value


def selection(repo, inventory, families):
    link.verify_inventory(repo, inventory)
    families = sorted({family_name(f) for f in families})
    nodes = {r["id"]: r for r in link.read_tsv(inventory / "symbols.tsv")}
    edges = link.read_tsv(inventory / "edges.tsv")
    available = {r["family"] for r in link.read_tsv(inventory / "library_families.tsv")}
    if not families or set(families) - available:
        raise link.InventoryError("unknown or empty library selection")
    members, selected = [], {}
    for key, node in sorted(nodes.items()):
        tags = set(filter(None, node["library_tags"].split("|")))
        if not key.startswith("fn:") or not tags.intersection(families):
            continue
        eligible = len(tags) == 1 and node["closure"] in {"entry_observed", "source_required"}
        reason = ("accepted exact tag plus entry/source witness" if eligible else
                  "ambiguous library ownership; no automatic selection" if len(tags) != 1 else
                  "no recorded entry path; not proved unreachable")
        members.append(dict(address=node["address"], family="|".join(sorted(tags)), selected=int(eligible),
                            name=node["name"], closure=node["closure"], reason=reason))
        if eligible:
            selected[key] = next(iter(tags))
    if not selected:
        raise link.InventoryError("no unambiguous entry-observed members in selected families")
    inspected = {key: "selected" for key in selected}
    dependencies, globals_ = [], set()
    for row in edges:
        source, target = row["source"], row["target"]
        if source in selected or target in selected:
            dependencies.append({**row, "direction": "internal" if source in selected and target in selected else
                                 "outgoing" if source in selected else "incoming"})
            peer = target if source in selected else source
            if peer.startswith(("fn:", "external:")) and peer not in selected:
                inspected[peer] = "boundary_read_only"
            if peer.startswith(("data:", "image:")):
                globals_.add(peer)
    # Inspect full exact thunk chains, but do not add their bodies to the scope.
    changed = True
    while changed:
        changed = False
        for row in edges:
            if row["kind"] in {"thunk", "call_thunk_chain"} and row["source"] in inspected:
                if row["target"].startswith(("fn:", "external:")) and row["target"] not in inspected:
                    inspected[row["target"]] = "thunk_boundary_read_only"
                    changed = True
    reached = link.closure(selected, [(r["source"], r["target"]) for r in edges])
    frontiers = []
    for row in link.read_tsv(inventory / "frontiers.tsv"):
        if row["owner"] in reached:
            frontiers.append({**row, "scope_relation": "selected" if row["owner"] in selected else "transitive_boundary",
                              "disposition": "review; no complete runtime target/initializer assumption"})
    binding = dict(schema=SCHEMA, mode="audit_only", generator_sha256=link.sha(Path(__file__)),
                   scope_helper_sha256=link.sha(repo / "scripts/STLibraryScope.java"),
                   evidence_analyzer_sha256=link.sha(repo / "scripts/STLibraryEvidenceAnalyzer.java"),
                   library_inventory_sha256=link.sha(inventory / "manifest.json"),
                   **{key: link.read_json(inventory / "summary.json")[key] for key in
                      ("program_semantic_sha256", "corpus_manifest_sha256", "source_manifest_sha256")})
    return dict(families=families, nodes=nodes, selected=selected, inspected=inspected,
                members=members, dependencies=dependencies, globals=globals_, frontiers=frontiers,
                binding=binding)


def scope_path(repo, families):
    families = sorted({family_name(f) for f in families})
    if len(families) == 1:
        parts = families[0].removeprefix("LIBRARY_").split("_", 1)
        return repo / "recovery/ST.exe/libraries" / Path(*parts)
    digest = hashlib.sha256("|".join(families).encode()).hexdigest()[:16]
    return repo / "recovery/ST.exe/libraries/sets" / digest


def write_plan(data, output):
    output.mkdir(parents=True, exist_ok=True)
    nodes, selected = data["nodes"], data["selected"]
    link.write_tsv(output / "selection.tsv", ["address", "family"],
                   [dict(address=nodes[k]["address"], family=v) for k, v in sorted(selected.items())])
    link.write_tsv(output / "members.tsv", ["address", "family", "selected", "name", "closure", "reason"], data["members"])
    link.write_tsv(output / "inspect_functions.tsv", ["address", "role"],
                   [dict(address=nodes[k]["address"], role=v) for k, v in sorted(data["inspected"].items())])
    link.write_tsv(output / "inspect_globals.tsv", ["address", "id"],
                   [dict(address=nodes[k]["address"], id=k) for k in sorted(data["globals"])])
    link.write_tsv(output / "dependencies.tsv", ["source", "target", "kind", "anchor", "from_address", "to_address", "direction"], data["dependencies"])
    link.write_tsv(output / "frontiers.tsv", ["id", "owner", "address", "kind", "in_closure", "detail", "reason", "scope_relation", "disposition"], data["frontiers"])
    link.write_json(output / "scope.json", dict(schema=SCHEMA, mode="audit_only", families=data["families"],
        scope="library:" + data["families"][0].removeprefix("LIBRARY_") if len(data["families"]) == 1 else "library-set",
        member_rule="one authoritative LIBRARY tag and accepted entry/source closure",
        candidate_addresses=[nodes[k]["address"] for k in sorted(selected)],
        mutation_enabled=False, selected_analyzers=["STLibraryEvidenceAnalyzer"],
        automatic_application=False, legacy_analyzers_enabled=False,
        artifact_roots={f: {"decomp": "decomp/ST.exe/libraries/" + f.removeprefix("LIBRARY_").replace("_", "/", 1),
                           "source": "src/ST.exe/libraries/" + f.removeprefix("LIBRARY_").replace("_", "/", 1)} for f in data["families"]},
        artifact_roots_materialized=False))
    binding = {**data["binding"], **{name: link.sha(output / name) for name in PLAN_FILES if name != "binding.tsv"}}
    link.write_tsv(output / "binding.tsv", ["key", "value"], [dict(key=k, value=v) for k, v in sorted(binding.items())])


@verified
def verify_plan(repo, inventory, plan):
    scope = link.read_json(plan / "scope.json")
    data = selection(repo, inventory, scope["families"])
    # Recompute selection rather than trusting a caller-edited apply/address list.
    with tempfile.TemporaryDirectory(prefix="st-library-plan-") as temp:
        expected = Path(temp)
        write_plan(data, expected)
        for name in PLAN_FILES:
            if link.sha(plan / name) != link.sha(expected / name):
                raise link.InventoryError(f"scope differs from current deterministic selection: {name}")
    return data


def cfg_facts(function, rows):
    """Prove only reachable instruction coverage and RET cleanup, NOT a source ABI."""
    instructions = {r["address"]: r for r in rows}
    pending, visited, returns, unknown = [function], set(), [], []
    while pending:
        at = pending.pop()
        if at in visited:
            continue
        visited.add(at)
        r = instructions.get(at)
        if r is None:
            unknown.append(at)
            continue
        if r["mnemonic"] == "RET":
            match = re.fullmatch(r"RET(?: (0x[0-9a-fA-F]+|[0-9]+))?", r["instruction"])
            if match:
                returns.append((at, int(match[1], 0) if match[1] else 0))
            else:
                unknown.append(at)
            continue
        successors = []
        if r["fallthrough"]:
            successors.append(r["fallthrough"])
        if "CALL" not in r["flow"]:
            successors.extend(filter(None, r["targets"].split("|")))
        # Computed jump targets, even if enumerated, need a separate finite-target proof.
        if "COMPUTED" in r["flow"] and "CALL" not in r["flow"]:
            unknown.append(at)
        if not successors:
            unknown.append(at)
        pending.extend(successors)
    cleanup = {n for _, n in returns}
    complete = bool(returns) and not unknown
    return dict(complete=complete, reachable_instructions=len(visited), return_sites="|".join(a for a, _ in sorted(returns)),
                cleanup_bytes=next(iter(cleanup)) if complete and len(cleanup) == 1 else "",
                unresolved_exits="|".join(sorted(set(unknown))))


def source_policy_sites(repo):
    """Lexical review inventory, not a claim of complete Java semantic analysis."""
    rows = []
    method = re.compile(r"(?:private|protected|public)\s+(?:static\s+)?(?:final\s+)?[\w<>?, .\[\]]+\s+(\w+)\s*\([^;{}]*\)\s*(?:throws[^{}]+)?\{")
    for path in sorted((repo / "scripts").glob("ST*Analyzer.java")):
        raw = path.read_text()
        masked = link.mask_cpp(raw)
        methods = list(method.finditer(masked))
        for match in re.finditer(r"\bUSER_DEFINED\b", masked):
            candidates = [m for m in methods if m.start() < match.start()]
            owner = candidates[-1][1] if candidates else "<unknown>"
            line = raw.count("\n", 0, match.start()) + 1
            excerpt = raw.splitlines()[line - 1].strip()
            rows.append(dict(script=path.name, method=owner, line=line,
                source_sha256=link.sha(path), expression=excerpt,
                disposition="potential_trust_shortcut" if re.search(r"trust|anchor", owner, re.I) else "protection_or_trust_review",
                library_mode="not_enabled; bare source flag may never become ABI evidence"))
    return rows


def shadow_rows(functions, slots, strings, facts, pe_imports):
    """Separate evidence about names/cleanup from evidence for semantic types."""
    rows = []
    by_string = defaultdict(list)
    for s in strings:
        by_string[s["function"]].append(s)
    imported = defaultdict(list)
    for item in pe_imports:
        for target in filter(None, item["external_targets"].split("|")):
            imported[target].append(item)
    for f in functions:
        addr = f["address"]
        binary = by_string[addr]
        name_hits = [s for s in binary if s["value"].removesuffix("()") == f["name"]]
        paths = [s for s in binary if re.search(r"\.(?:c|cpp|cxx|h|hpp)$", s["value"], re.I)]
        pe = imported[addr]
        disposition = "independently_proved" if pe else "binary_provenance_only" if name_hits or paths else "legacy_unproven"
        evidence = "|".join(sorted({p["iat_address"] + ":" + p["library"] + "::" + p["name"] for p in pe} |
                                  {s["anchor"] + "->" + s["address"] for s in name_hits + paths}))
        rows.append(dict(id=addr + "/symbol", function=addr, role=f["role"], target="symbol", storage="",
            current_value=f["name"], source=f["symbol_source"], protected=int(f["symbol_source"] in PROTECTED),
            disposition=disposition, trusted_for_abi=0, anchor=evidence, shadow_value="",
            comparison="identity_only" if pe else "not_inferred",
            reason="PE import identity only; signature is not encoded by this proof" if pe else
                   "direct embedded name/path references only; no signature inference" if name_hits or paths else
                   "source flags, names and recovery markers are not independent proof"))
        fact = facts.get(addr, {})
        cleanup = fact.get("cleanup_bytes", "")
        rows.append(dict(id=addr + "/signature", function=addr, role=f["role"], target="signature", storage="",
            current_value=f["prototype"], source=f["signature_source"], protected=int(f["signature_source"] in PROTECTED),
            disposition="legacy_unproven", trusted_for_abi=0,
            anchor=fact.get("return_sites", ""), shadow_value="" if cleanup == "" else f"callee_cleanup_bytes={cleanup}",
            comparison="partial_fact_only" if cleanup != "" else "not_inferred",
            reason="RET cleanup does not prove ECX/EDX, argument types, return ABI, or caller consumption; full signature quarantined"))
    owners = {f["address"]: f for f in functions}
    for s in slots:
        f = owners[s["function"]]
        rows.append(dict(id=f"{s['function']}/{s['kind']}/{s['ordinal']}/{s['storage']}", function=s["function"], role=f["role"],
            target=s["kind"], storage=s["storage"], current_value=s["type"], source=s["source"],
            protected=int(s["source"] in PROTECTED or f["signature_source"] in PROTECTED and s["kind"] != "local"),
            disposition="legacy_unproven", trusted_for_abi=0, anchor="", shadow_value="",
            comparison="not_inferred",
            reason="current Listing storage/type retained; no complete independent per-slot def-use and caller/return evidence receipt"))
    return sorted(rows, key=lambda r: r["id"])


def verify_machine(repo, plan, machine):
    mm = {r["key"]: r["value"] for r in link.read_tsv(machine / "manifest.tsv")}
    binding = {r["key"]: r["value"] for r in link.read_tsv(plan / "binding.tsv")}
    expected = dict(schema="st-library-machine-v1", program_semantic_sha256=binding["program_semantic_sha256"],
        scope_binding_sha256=link.sha(plan / "binding.tsv"), analyzer_sha256=link.sha(repo / "scripts/STLibraryEvidenceAnalyzer.java"),
        scope_helper_sha256=link.sha(repo / "scripts/STLibraryScope.java"))
    for key, value in expected.items():
        if mm.get(key) != value:
            raise link.InventoryError(f"library evidence binding mismatch: {key}")
    for name in MACHINE_FILES:
        if mm.get(name) != link.sha(machine / name):
            raise link.InventoryError(f"library evidence file mismatch: {name}")
    functions = link.read_tsv(machine / "functions.tsv")
    required = {r["address"]: r["role"] for r in link.read_tsv(plan / "inspect_functions.tsv")}
    if len(functions) != len(required) or {r["address"]: r["role"] for r in functions} != required:
        raise link.InventoryError("incomplete scope function coverage")
    for r in link.read_tsv(plan / "selection.tsv"):
        f = next(f for f in functions if f["address"] == r["address"])
        if {t for t in f["tags"].split("|") if t.startswith("LIBRARY_")} != {r["family"]}:
            raise link.InventoryError("selected member changed library ownership")
    return functions


def audit(repo, inventory, plan, machine, output):
    require_safe_output(repo, output)
    data = verify_plan(repo, inventory, plan)
    functions = verify_machine(repo, plan, machine)
    insns = defaultdict(list)
    for row in link.read_tsv(machine / "instructions.tsv"):
        insns[row["function"]].append(row)
    facts = {f["address"]: cfg_facts(f["address"], insns[f["address"]]) for f in functions if not f["address"].startswith("EXTERNAL:")}
    shadow = shadow_rows(functions, link.read_tsv(machine / "slots.tsv"), link.read_tsv(machine / "strings.tsv"), facts,
                         link.read_tsv(inventory / "imports.tsv"))
    policy = source_policy_sites(repo)
    # Named types and their component geometry are protected facts, not ABI seeds.
    types = link.read_tsv(machine / "types.tsv")
    components = link.read_tsv(machine / "components.tsv")
    type_links = defaultdict(set)
    for r in link.read_tsv(machine / "type_links.tsv"):
        type_links[r["parent"]].add(r["child"])
    for r in components:
        type_links[r["path"]].add(r["type"])
    users = defaultdict(set)
    type_edges = [(p, c) for p, children in type_links.items() for c in children]
    type_closure = {}
    def related(path):
        if path not in type_closure:
            type_closure[path] = link.closure([path], type_edges)
        return type_closure[path]
    for s in link.read_tsv(machine / "slots.tsv"):
        for child in related(s["type"]):
            users[child].add(s["function"])
    for g in link.read_tsv(machine / "globals.tsv"):
        if g["type"]:
            for child in related(g["type"]):
                users[child].add("global:" + g["address"])
    type_audit = [dict(**t, users="|".join(sorted(users[t["path"]])), trusted_for_abi=0,
                       disposition="layout_snapshot_only",
                       reason="archive, nominal type and geometry do not independently prove semantic type or field ABI") for t in types]
    # Exact stored function references are roles, not inferred CRT initializer order.
    nodes = data["nodes"]
    tables = [dict(**r, role="function_entry_pointer" if r["to_address"] == nodes[r["target"]]["address"] else "interior_code_pointer",
                   disposition="stored_code_target_review",
                   reason="exact data/code reference; interior code is not an initializer/callback entry; registration and table extent remain unproved")
              for r in data["dependencies"] if r["source"].startswith(("data:", "image:")) and r["target"].startswith("fn:")]
    component_audit = [dict(**c, users="|".join(sorted(users[c["path"]])), trusted_for_abi=0,
                            disposition="preserved_unproved_component",
                            reason="component has no independent per-field SourceType; retain exact geometry without using it as inference evidence")
                       for c in components]
    global_audit = [dict(**g, protected=int(g["symbol_source"] in PROTECTED), trusted_for_abi=0,
                         disposition="preserved_listing_global",
                         reason="global label source is not pointee/layout evidence; definition and initialization are not inferred")
                    for g in link.read_tsv(machine / "globals.tsv")]
    startup = []
    for key in sorted(data["selected"]):
        path, at = [], key
        while at:
            if at in path:
                raise link.InventoryError("cycle in accepted entry witness")
            path.append(at)
            at = nodes[at]["parent"]
        startup.append(dict(function=nodes[key]["address"], witness="|".join(reversed(path)),
                            disposition="recorded_entry_path_only",
                            reason="dependency path does not prove global initializer execution order"))
    dynamic_nodes = {f["owner"] for f in data["frontiers"] if f["kind"] == "dynamic_resource_or_import"}
    all_edges = link.read_tsv(inventory / "edges.tsv")
    reached = link.closure(data["selected"], [(r["source"], r["target"]) for r in all_edges])
    dynamic = [dict(**r, disposition="dynamic_selection_review",
                    reason="exact import bridge; runtime DLL/symbol name or resource ID requires independent consumer evidence")
               for r in all_edges if r["target"] in dynamic_nodes and r["source"] in reached]
    selected_addresses = {nodes[k]["address"] for k in data["selected"]}
    summary = dict(schema=SCHEMA, status="passed", mode="audit_only", families=data["families"],
        selected_functions=len(selected_addresses), classified_family_members=len(data["members"]),
        inspected_functions=len(functions), boundary_functions=len(functions) - len(selected_addresses),
        outward_dependencies=len({r["target"] for r in data["dependencies"] if r["direction"] == "outgoing"}),
        instructions=sum(map(len, insns.values())), types=len(types), components=len(components),
        shadow_rows=len(shadow), protected_rows=sum(r["protected"] for r in shadow),
        selected_protected_rows=sum(r["protected"] for r in shadow if r["function"] in selected_addresses),
        shadow_dispositions=dict(sorted(Counter(r["disposition"] for r in shadow).items())),
        selected_symbol_sources=dict(sorted(Counter(f["symbol_source"] for f in functions if f["address"] in selected_addresses).items())),
        selected_signature_sources=dict(sorted(Counter(f["signature_source"] for f in functions if f["address"] in selected_addresses).items())),
        complete_cfg_cleanup_facts=sum(f["cleanup_bytes"] != "" for f in facts.values()),
        trusted_signature_or_type_anchors=0, automatically_applicable_changes=0,
        source_flag_sites=len(policy), potential_trust_shortcuts=sum(r["disposition"] == "potential_trust_shortcut" for r in policy),
        frontier_counts=dict(sorted(Counter(r["kind"] for r in data["frontiers"]).items())),
        direct_frontier_counts=dict(sorted(Counter(r["kind"] for r in data["frontiers"] if r["scope_relation"] == "selected").items())),
        stored_target_boundary_rows=len(tables), runtime_closure_complete=False,
        stored_target_roles=dict(sorted(Counter(r["role"] for r in tables).items())),
        global_review_rows=len(global_audit), dynamic_import_edges=len(dynamic),
        limitations=["shadow audit acceptance is not library ABI/body/compile acceptance",
                     "existing recovery tags and source flags are hints, not replayed evidence receipts",
                     "RET CFG facts do not prove signatures; no inference propagation through legacy signatures",
                     "source-policy scan inventories lexical flag sites, not complete Java dataflow",
                     "transitive frontiers do not imply scope expansion or proved dead code"])
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".library-audit-", dir=output.parent) as temp:
        stage = Path(temp)
        for name in PLAN_FILES:
            shutil.copyfile(plan / name, stage / name)
        (stage / "machine").mkdir()
        for name in (*MACHINE_FILES, "manifest.tsv"):
            shutil.copyfile(machine / name, stage / "machine" / name)
        link.write_tsv(stage / "shadow_audit.tsv", ["id", "function", "role", "target", "storage", "current_value", "source", "protected",
                       "disposition", "trusted_for_abi", "anchor", "shadow_value", "comparison", "reason"], shadow)
        link.write_tsv(stage / "type_audit.tsv", ["path", "kind", "length", "archive", "archive_kind", "users",
                       "trusted_for_abi", "disposition", "reason"], type_audit)
        link.write_tsv(stage / "component_audit.tsv", ["path", "offset", "length", "name", "type", "users", "trusted_for_abi", "disposition", "reason"], component_audit)
        link.write_tsv(stage / "global_audit.tsv", ["address", "name", "symbol_source", "type", "length", "protected", "trusted_for_abi", "disposition", "reason"], global_audit)
        link.write_tsv(stage / "startup_witnesses.tsv", ["function", "witness", "disposition", "reason"], startup)
        link.write_tsv(stage / "dynamic_import_review.tsv", ["source", "target", "kind", "anchor", "from_address", "to_address", "disposition", "reason"], dynamic)
        link.write_tsv(stage / "machine_facts.tsv", ["function", "complete", "reachable_instructions", "return_sites", "cleanup_bytes", "unresolved_exits"],
                       [dict(function=k, **v) for k, v in sorted(facts.items())])
        link.write_tsv(stage / "policy_sites.tsv", ["script", "method", "line", "source_sha256", "expression", "disposition", "library_mode"], policy)
        link.write_tsv(stage / "registration_review.tsv", ["source", "target", "kind", "anchor", "from_address", "to_address", "direction", "role", "disposition", "reason"], tables)
        link.write_json(stage / "summary.json", summary)
        manifest = dict(schema=SCHEMA, status="passed", mode="audit_only", binding=data["binding"],
                        policy_sources={p.name: link.producer_digest(p) for p in sorted((repo / "scripts").glob("ST*Analyzer.java"))},
                        files={str(p.relative_to(stage)): link.sha(p) for p in sorted(stage.rglob("*")) if p.is_file()})
        link.write_json(stage / "manifest.json", manifest)
        output.mkdir(exist_ok=True)
        for p in sorted(stage.rglob("*")):
            if p.is_file() and p.name != "manifest.json":
                target = output / p.relative_to(stage)
                target.parent.mkdir(exist_ok=True)
                p.replace(target)
        (stage / "manifest.json").replace(output / "manifest.json")
    return summary


@verified
def verify(repo, inventory, output):
    data = verify_plan(repo, inventory, output)
    manifest = link.read_json(output / "manifest.json")
    if manifest.get("binding") != data["binding"] or manifest.get("schema") != SCHEMA:
        raise link.InventoryError("library audit input binding changed")
    if manifest["policy_sources"] != {p.name: link.producer_digest(p) for p in sorted((repo / "scripts").glob("ST*Analyzer.java"))}:
        raise link.InventoryError("analyzer policy inventory changed")
    for name, digest in manifest["files"].items():
        path = Path(name)
        if path.is_absolute() or ".." in path.parts or link.sha(output / path) != digest:
            raise link.InventoryError(f"library audit file mismatch: {name}")
    verify_machine(repo, output, output / "machine")
    return link.read_json(output / "summary.json")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("plan", "audit", "verify"))
    p.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--inventory", type=Path)
    p.add_argument("--family", action="append", default=[])
    p.add_argument("--plan", type=Path)
    p.add_argument("--machine", type=Path)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    inventory = args.inventory or args.repo / "recovery/ST.exe/link_surface"
    try:
        if args.mode == "plan":
            if not args.output:
                raise link.InventoryError("plan needs an isolated --output staging directory")
            require_safe_output(args.repo, args.output)
            data = selection(args.repo, inventory, args.family)
            write_plan(data, args.output)
            print(f"Library scope: selected={len(data['selected'])}, inspection={len(data['inspected'])}, audit-only")
        elif args.mode == "audit":
            if not args.plan or not args.machine:
                raise link.InventoryError("audit requires --plan and --machine")
            families = link.read_json(args.plan / "scope.json")["families"]
            result = audit(args.repo, inventory, args.plan, args.machine, args.output or scope_path(args.repo, families))
            print(json.dumps(result, sort_keys=True))
        else:
            if not args.output:
                raise link.InventoryError("verify requires --output")
            result = verify(args.repo, inventory, args.output)
            print(f"Library scope verified: {result['selected_functions']} selected; audit-only, no mutations")
    except (link.InventoryError, OSError, ValueError, KeyError) as exc:
        p.exit(1, f"Library scope rejected: {exc}\n")


if __name__ == "__main__":
    main()
