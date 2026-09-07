"""Read-only resumable-trap facts for separately inspected library boundaries.

The scope's selected bodies are never expanded. These facts permit only a
normal-return cleanup audit, not a signature, source body or termination claim.
"""
from collections import defaultdict
from types import SimpleNamespace
import re

import st_library_breakpoints as breakpoint
import st_link_surface as link
from sttool.producers import producer_digest
from st_x86_forwarding import return_cleanup
from st_x86_pointer_calls import volatile_entry_kill

SCHEMA = "st-library-continuation-machine-v1"
FILES = ("functions.tsv", "tokens.tsv", "high_ops.tsv", "blocks.tsv", "breakpoints.tsv")


def entry_kills(machine, functions):
    """Independent discarded incoming-bit proofs, never an argument list."""
    instructions = defaultdict(list)
    for row in link.read_tsv(machine / "instructions.tsv"):
        instructions[row["function"]].append(row)
    return [proof for function in sorted(functions) for register in ("EAX", "ECX", "EDX")
            if (proof := volatile_entry_kill(function, instructions[function], register))]


def targets(cells):
    if any(not re.fullmatch(r"[0-9A-F]{8}(?:\|[0-9A-F]{8})*", row["chain"]) for row in cells):
        raise link.InventoryError("invalid exact table-target chain")
    return [dict(function=a, reason="exact table-cell target; read-only continuation inspection")
            for a in sorted({row["chain"].split("|")[-1] for row in cells})]


def prove(instructions, raw_pcode, high_ops, tokens, blocks, sites, functions):
    """Reuse the exact session-callback/High-CFG rule; no address-only edge."""
    ins, raw, ops = {}, defaultdict(list), defaultdict(list)
    for row in instructions:
        key = row["function"], row["address"]
        if key in ins:
            raise link.InventoryError("duplicate continuation instruction")
        ins[key] = row
    for row in raw_pcode:
        raw[row["function"], row["address"]].append(row["pcode"])
    for row in high_ops:
        item = dict(row, args=row["inputs"].split("|") if row["inputs"] else [])
        ops[row["function"], row["anchor"]].append(item)
    facts = SimpleNamespace(ins=ins, raw_ops=raw, ops=ops)
    expected = {(a, at) for (a, at), r in ins.items() if a in functions and r["mnemonic"] == "INT3"}
    actual = {(s["function"], s["address"].upper()) for s in sites}
    if len(actual) != len(sites) or actual != expected:
        raise link.InventoryError("missing, duplicate or foreign continuation trap")
    if any(r["function"] not in functions for rows in (high_ops, tokens, blocks, sites) for r in rows):
        raise link.InventoryError("foreign function in continuation projection")
    helpers = {(t["function"], t["anchor"]) for t in tokens if t["text"] == "STLibraryBreakpoint"}
    if helpers != expected:
        raise link.InventoryError("unproved continuation helper")
    return [breakpoint.continuation_proof(site, facts, blocks, tokens) for site in sites]


def validate(repo, plan, machine, capture):
    pairs = link.read_tsv(capture / "manifest.tsv")
    manifest = {r["key"]: r["value"] for r in pairs}
    binding = {r["key"]: r["value"] for r in link.read_tsv(plan / "binding.tsv")}
    expected = dict(schema=SCHEMA, program_semantic_sha256=binding["program_semantic_sha256"],
                    plan_sha256=link.sha(plan / "binding.tsv"),
                    producer_sha256=producer_digest(repo / "scripts/STLibraryContinuationAudit.java"))
    if (len(manifest) != len(pairs) or set(manifest) != set(expected) | set(FILES) or
            any(manifest[k] != v for k, v in expected.items()) or
            any(manifest[name] != link.sha(capture / name) for name in FILES)):
        raise link.InventoryError("stale/incomplete continuation capture")
    selection = link.read_tsv(plan / "continuation_functions.tsv")
    functions = {r["function"] for r in selection}
    actual = link.read_tsv(capture / "functions.tsv")
    if len(actual) != len(functions) or {r["function"] for r in actual} != functions:
        raise link.InventoryError("continuation coverage differs from exact targets")
    listing = {r["address"]: r for r in link.read_tsv(machine / "functions.tsv")}
    for r in actual:
        before = listing.get(r["function"], {})
        if (r["signature_source"] != before.get("signature_source") or
                r["listing_signature"] != before.get("prototype")):
            raise link.InventoryError("continuation capture changed Listing declaration")
    return prove(link.read_tsv(machine / "instructions.tsv"), link.read_tsv(machine / "pcode.tsv"),
        link.read_tsv(capture / "high_ops.tsv"), link.read_tsv(capture / "tokens.tsv"),
        link.read_tsv(capture / "blocks.tsv"), link.read_tsv(capture / "breakpoints.tsv"), functions)


def cleanup(function, instructions, proofs):
    """Normal RET cleanup after separately validated resumable continuations.

    The raw instruction table remains untouched. No call result, cleanup of a
    callee, exception effect, non-return contract or semantic type is invented.
    """
    by_at = {}
    for proof in proofs:
        if proof["function"] != function:
            continue
        at = proof["address"]
        if at in by_at or proof["status"] != "proved":
            return None
        by_at[at] = proof
    rows, consumed = [], set()
    for row in instructions:
        item = dict(row)
        proof = by_at.get(row["address"])
        if proof:
            if (row["function"] != function or row["mnemonic"] != "INT3" or row["length"] != "1" or
                    proof["continuation"] != f"{int(row['address'], 16) + 1:08X}"):
                return None
            item.update(flow="FALL_THROUGH", fallthrough=proof["continuation"], targets="")
            consumed.add(row["address"])
        rows.append(item)
    if consumed != set(by_at):
        return None
    return return_cleanup(function, rows)
