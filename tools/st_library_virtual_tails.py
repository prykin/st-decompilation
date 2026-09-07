#!/usr/bin/env python3
"""Receipt-bound physical table/tail-transfer inspection; never an ABI applier."""
import argparse
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path
import re
import shutil
import tempfile

import st_library_breakpoints as breakpoint
import st_library_continuations as continuation
import st_library_reference as reference
import st_library_scope as scope
import st_link_surface as link
from sttool.snapshot import verified
from sttool.producers import producer_digest
from st_x86_forwarding import operands, return_cleanup
from st_x86_virtual_tails import virtual_tail

SCHEMA = "st-library-virtual-tails-v1"
EXTRA_PLAN = ("dispatch_sites.tsv", "table_cells.tsv", "continuation_functions.tsv")
SITE_KEYS = ("function", "line", "callsite", "owner_type", "table_type", "slot_offset", "tables", "reason")
CELL_KEYS = ("table", "table_type", "table_length", "cell", "offset", "target", "chain")


def dispatch_sites(tokens, components, links, diagnostics, ranges):
    """Nominal paths discover candidate cells; they do not validate an ABI."""
    by_line, members, pointees, tables = defaultdict(list), defaultdict(list), defaultdict(set), defaultdict(list)
    for t in tokens:
        by_line[t["function"], t["line"]].append(t)
    for c in components:
        members[c["path"]].append(c)
    for edge in links:
        if edge["role"] == "pointee":
            pointees[edge["parent"]].add(edge["child"])
    for r in ranges:
        tables[r["type"]].append(r)
    rows = []
    wanted = {(d["address"], d["line"]) for d in diagnostics
              if d["severity"] == "error" and d["kind"] == "non_callable_value"}
    for function, line in sorted(wanted):
        ts = sorted(by_line[function, line], key=lambda t: int(t["index"]))
        calls = {t["anchor"] for t in ts if t["opcode"] == "CALLIND" and t["anchor"]}
        fields = [t for t in ts if t["kind"] == "ClangFieldToken"]
        variables = [t for t in ts if t["kind"] == "ClangVariableToken" and t["type"]]
        row = dict(function=function, line=line, callsite="|".join(sorted(calls)), owner_type="", table_type="",
                   slot_offset="", tables="", reason="not one exact two-member indirect-call discovery path")
        if len(calls) == 1 and len(fields) == 2 and variables:
            owners = pointees[variables[0]["type"]]
            if len(owners) == 1:
                owner = next(iter(owners))
                outer = [c for c in members[owner] if c["name"] == fields[0]["text"] and
                         c["offset"] == fields[0]["field_offset"] == "0" and c["length"] == "4"]
                if len(outer) == 1 and len(pointees[outer[0]["type"]]) == 1:
                    table_type = next(iter(pointees[outer[0]["type"]]))
                    slot = [c for c in members[table_type] if c["name"] == fields[1]["text"] and
                            c["offset"] == fields[1]["field_offset"] and c["length"] == "4"]
                    if len(slot) == 1 and int(slot[0]["offset"]) >= 0 and int(slot[0]["offset"]) % 4 == 0:
                        offset = int(slot[0]["offset"])
                        candidates = [r["address"] for r in tables[table_type] if int(r["length"]) >= offset + 4]
                        row.update(owner_type=owner, table_type=table_type, slot_offset=offset,
                                   tables="|".join(sorted(candidates)),
                                   reason="current nominal member path selects image-table candidates only; fresh cell, transfer and ABI proofs remain required")
        rows.append(row)
    return rows


def table_family(sites, ranges, references, edges, nodes):
    """Close exact recorded aliases and same-target image tables, not runtime reachability."""
    ordered = sorted((int(r["address"], 16), r) for r in ranges)
    starts = [start for start, _ in ordered]
    def containing(address):
        value = int(address, 16)
        index = bisect_right(starts, value) - 1
        if index < 0:
            return None
        start, item = ordered[index]
        return item if value + 4 <= start + int(item["length"]) else None
    aliases = defaultdict(set)
    for edge in edges:
        if edge["kind"] == "thunk":
            aliases[edge["source"]].add(edge["target"])
    def chain(address):
        result, key = [], "fn:" + address
        while key in nodes and key.startswith("fn:") and nodes[key]["address"] not in result:
            result.append(nodes[key]["address"])
            outgoing = aliases[key]
            if not outgoing:
                return result
            if len(outgoing) != 1:
                return []
            key = next(iter(outgoing))
        return []
    data_refs = defaultdict(set)
    for ref in references:
        if ref["kind"] == "DATA" and "fn:" + ref["to"] in nodes and containing(ref["from"]):
            data_refs[ref["from"]].add(ref["to"])
    roots, selected_tables = set(), set()
    for site in sites:
        for table in filter(None, site["tables"].split("|")):
            cell = f"{int(table, 16) + int(site['slot_offset']):08X}"
            if len(data_refs[cell]) != 1:
                continue
            path = chain(next(iter(data_refs[cell])))
            if path:
                roots.add(path[-1]); selected_tables.add(table)
    for cell, targets in data_refs.items():
        if len(targets) == 1:
            path = chain(next(iter(targets)))
            if path and path[-1] in roots:
                table = containing(cell)
                if (int(cell, 16) - int(table["address"], 16)) % 4 == 0:
                    selected_tables.add(table["address"])
    cells = []
    for cell, targets in sorted(data_refs.items()):
        table = containing(cell)
        if table["address"] not in selected_tables or len(targets) != 1:
            continue
        offset = int(cell, 16) - int(table["address"], 16)
        path = chain(next(iter(targets)))
        if offset % 4 or not path:
            continue
        cells.append(dict(table=table["address"], table_type=table["type"], table_length=table["length"],
                          cell=cell, offset=offset, target=path[0], chain="|".join(path)))
    return cells


def make_plan(repo, parent, output):
    scope.require_safe_output(repo, output)
    breakpoint.verify_debt(repo, parent)
    inventory = repo / "recovery/ST.exe/link_surface"
    data = scope.verify_plan(repo, inventory, parent)
    ranges = link.read_tsv(inventory / "machine/data_ranges.tsv")
    sites = dispatch_sites(link.read_tsv(parent / "breakpoint_view/machine/tokens.tsv"),
        link.read_tsv(parent / "machine/components.tsv"), link.read_tsv(parent / "machine/type_links.tsv"),
        link.read_tsv(parent / "breakpoint_debt/diagnostics.tsv"), ranges)
    edges = link.read_tsv(inventory / "edges.tsv")
    cells = table_family(sites, ranges, link.read_tsv(inventory / "machine/references.tsv"), edges, data["nodes"])
    targets = {"fn:" + a for c in cells for a in c["chain"].split("|")}
    for key in sorted(targets):
        data["inspected"].setdefault(key, "table_target_read_only")
    for edge in edges:
        if edge["kind"] in {"call", "call_thunk_chain"} and edge["target"] in targets and edge["source"].startswith("fn:"):
            data["inspected"].setdefault(edge["source"], "table_target_caller_read_only")
    for cell in cells:
        key = "data:" + cell["table"]
        if key not in data["nodes"]:
            raise link.InventoryError("table lacks an address-authoritative inventory node")
        data["globals"].add(key)
    output.mkdir(parents=True, exist_ok=True)
    link.write_tsv(output / EXTRA_PLAN[0], SITE_KEYS, sites)
    link.write_tsv(output / EXTRA_PLAN[1], CELL_KEYS, cells)
    link.write_tsv(output / EXTRA_PLAN[2], ("function", "reason"), continuation.targets(cells))
    data["binding"].update(parent_scope_sha256=link.sha(parent / "manifest.json"),
        diagnostic_manifest_sha256=link.sha(parent / "breakpoint_debt/manifest.json"),
        virtual_tail_producer_sha256=link.sha(Path(__file__)),
        table_collector_sha256=link.sha(repo / "scripts/STLibraryTableCells.java"),
        continuation_collector_sha256=producer_digest(repo / "scripts/STLibraryContinuationAudit.java"),
        **{name: link.sha(output / name) for name in EXTRA_PLAN})
    scope.write_plan(data, output)
    return sites, cells


def validate(repo, parent, plan, machine):
    with tempfile.TemporaryDirectory(prefix="st-virtual-tail-plan-") as temporary:
        make_plan(repo, parent, Path(temporary))
        for name in (*scope.PLAN_FILES, *EXTRA_PLAN):
            if link.sha(plan / name) != link.sha(Path(temporary) / name):
                raise link.InventoryError("virtual-tail discovery plan changed: " + name)
    scope.verify_machine(repo, plan, machine)
    cell_manifest = {r["key"]: r["value"] for r in link.read_tsv(machine / "table_cells_manifest.tsv")}
    expected = dict(schema=SCHEMA, producer=link.sha(repo / "scripts/STLibraryTableCells.java"),
                    plan=link.sha(plan / "binding.tsv"), table_cells=link.sha(machine / "table_cells.tsv"))
    if cell_manifest != expected:
        raise link.InventoryError("unbound table-cell capture")
    wanted = link.read_tsv(plan / "table_cells.tsv")
    actual = link.read_tsv(machine / "table_cells.tsv")
    if [{k: r[k] for k in CELL_KEYS} for r in actual] != wanted:
        raise link.InventoryError("fresh image table cells differ from recorded discovery")
    if any(r["initialized"] != "true" or r["word"] != r["target"] for r in actual):
        raise link.InventoryError("recorded target is not the actual initialized image word")
    proofs = continuation.validate(repo, plan, machine, machine / "continuations")
    return actual, proofs


def results(machine, cells, continuations=(), entry_kills=()):
    instructions = defaultdict(list)
    raw_ops = defaultdict(list)
    for row in link.read_tsv(machine / "instructions.tsv"):
        instructions[row["function"]].append(row)
    for row in link.read_tsv(machine / "pcode.tsv"):
        raw_ops[row["function"], row["address"]].append(row)
    def exact_chain(path):
        entries = path.split("|")
        for entry, target in zip(entries, entries[1:]):
            body = instructions[entry]
            if len(body) != 1:
                return False
            op = body[0]
            # Listing may carry CALL_RETURN on a machine JMP. It cannot
            # establish or disprove the raw transfer: require the independent
            # no-override instruction p-code, with no hidden register effects.
            raw = raw_ops[entry, entry]
            branch = re.fullmatch(r"\s*---\s+BRANCH \(ram, 0x([0-9a-fA-F]+), 4\)", raw[0]["pcode"]) if len(raw) == 1 else None
            if (op["address"] != entry or op["mnemonic"] != "JMP" or
                    op["fallthrough"] or op["targets"] != target or operands(op) != ["0x" + target.lower()]):
                return False
            if not branch or raw[0]["sequence"] != "0" or int(branch[1], 16) != int(target, 16):
                return False
        return True
    roots = {a for row in cells for a in row["chain"].split("|")}
    tails = {a: proof for a in sorted(roots) if (proof := virtual_tail(a, instructions[a]))}
    by_cell = {r["cell"]: r for r in cells}
    delegations = []
    for cell in cells:
        root = cell["chain"].split("|")[-1]
        if root not in tails:
            continue
        tail = tails[root]
        destination = f"{int(cell['table'], 16) + tail['slot_offset']:08X}"
        target = by_cell.get(destination)
        aliases_proved = exact_chain(cell["chain"]) and target is not None and exact_chain(target["chain"])
        destination_root = target["chain"].split("|")[-1] if target else ""
        raw_cleanup = return_cleanup(destination_root, instructions[destination_root]) if aliases_proved else None
        cleanup = continuation.cleanup(destination_root, instructions[destination_root], continuations) if aliases_proved else None
        delegations.append(dict(table=cell["table"], source_cell=cell["cell"], entry_chain=cell["chain"],
            tail=root, destination_cell=destination, destination_chain=target["chain"] if target else "",
            exact_unadjusted_aliases=aliases_proved,
            raw_cleanup=raw_cleanup["cleanup"] if raw_cleanup else "",
            resumable_traps="|".join(p["address"] for p in continuations if p["function"] == destination_root),
            incoming_volatile_kills="|".join(p["register"] + "@" + p["kill"] for p in entry_kills if p["function"] == destination_root),
            cleanup=cleanup["cleanup"] if cleanup else "", returns=cleanup["return_sites"] if cleanup else "",
            status="review", reason=("exact transfer only; receiver/table origin, delegated incoming registers, full return consumption and independently proved target ABI still required" if aliases_proved else
                                     "recorded alias chain is adjusted, ambiguous, incomplete or lacks a captured destination cell; no same-receiver delegation proved")))
    return list(tails.values()), delegations


def summary(plan, cells, tails, delegations, continuations, entry_kills):
    return dict(schema=SCHEMA, status="passed", mode="audit_only", abi_accepted=False, mutation_enabled=False,
                dispatch_sites=len(link.read_tsv(plan / "dispatch_sites.tsv")), table_cells=len(cells),
                physical_tables=len({r["table"] for r in cells}), virtual_tails=len(tails),
                continuation_functions=len(link.read_tsv(plan / "continuation_functions.tsv")),
                resumable_traps=len(continuations),
                volatile_entry_kills=len(entry_kills),
                normal_return_cleanup_families=sum(d["cleanup"] != "" for d in delegations),
                delegated_families=len(delegations), automatically_applicable=0)


def publish(repo, parent, plan, machine):
    cells, continuations = validate(repo, parent, plan, machine)
    kills = continuation.entry_kills(machine, {r["function"] for r in continuation.targets(cells)})
    tails, delegations = results(machine, cells, continuations, kills)
    output = parent / "virtual_tail_audit"
    if output.exists() and not (output / "manifest.json").is_file():
        raise link.InventoryError("refusing to replace a non-owned virtual-tail audit")
    with tempfile.TemporaryDirectory(prefix="st-virtual-tail-", dir=repo / ".st-local") as temp:
        staging = Path(temp) / "report"
        staging.mkdir()
        shutil.copytree(plan, staging / "plan")
        shutil.copytree(machine, staging / "machine")
        link.write_tsv(staging / "tails.tsv", list(tails[0]) if tails else ["function", "status", "reason"], tails)
        link.write_tsv(staging / "delegations.tsv", list(delegations[0]) if delegations else ["table", "tail", "status", "reason"], delegations)
        link.write_tsv(staging / "continuations.tsv", list(continuations[0]) if continuations else ["function", "address", "status", "reason"], continuations)
        link.write_tsv(staging / "entry_register_kills.tsv", list(kills[0]) if kills else ["function", "register", "status", "reason"], kills)
        stats = summary(plan, cells, tails, delegations, continuations, kills)
        link.write_json(staging / "summary.json", stats)
        manifest = dict(schema=SCHEMA, producer=link.sha(Path(__file__)), parent_scope=link.sha(parent / "manifest.json"),
                        diagnostics=link.sha(parent / "breakpoint_debt/manifest.json"), files=reference.file_hashes(staging))
        link.write_json(staging / "manifest.json", manifest)
        # Revalidate the complete input epoch immediately before publication.
        validate(repo, parent, plan, machine)
        reference.promote(staging, output, "manifest.json")
    return stats


@verified
def verify(repo, parent):
    output = parent / "virtual_tail_audit"
    manifest = link.read_json(output / "manifest.json")
    if (manifest.get("schema") != SCHEMA or manifest.get("producer") != link.sha(Path(__file__)) or
            manifest.get("parent_scope") != link.sha(parent / "manifest.json") or
            manifest.get("diagnostics") != link.sha(parent / "breakpoint_debt/manifest.json")):
        raise link.InventoryError("stale virtual-tail audit")
    reference.check_files(output, manifest["files"], ("manifest.json",))
    cells, continuations = validate(repo, parent, output / "plan", output / "machine")
    kills = continuation.entry_kills(output / "machine", {r["function"] for r in continuation.targets(cells)})
    tails, delegations = results(output / "machine", cells, continuations, kills)
    for name, rows in (("tails.tsv", tails), ("delegations.tsv", delegations), ("continuations.tsv", continuations), ("entry_register_kills.tsv", kills)):
        if link.read_tsv(output / name) != [{k: str(v) for k, v in r.items()} for r in rows]:
            raise link.InventoryError("virtual-tail proof changed: " + name)
    stats = summary(output / "plan", cells, tails, delegations, continuations, kills)
    if link.read_json(output / "summary.json") != stats:
        raise link.InventoryError("virtual-tail summary changed or claims ABI acceptance")
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("plan", "publish", "verify"))
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--machine", type=Path)
    args = parser.parse_args()
    if args.command == "plan":
        if not args.plan:
            parser.error("plan requires --plan")
        sites, cells = make_plan(args.repo, args.scope, args.plan)
        print(f"Virtual-tail inspection: {len(sites)} dispatch sites; {len(cells)} recorded table cells; no mutation")
    elif args.command == "publish":
        if not args.plan or not args.machine:
            parser.error("publish requires --plan and --machine")
        print(publish(args.repo, args.scope, args.plan, args.machine))
    else:
        print(verify(args.repo, args.scope))
