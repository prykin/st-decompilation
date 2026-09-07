#!/usr/bin/env python3
"""Retain frozen library debt across one exactly accepted return-only delta.

This is not a new baseline, an ABI proposal, or permission to edit a Program.
The capsule records the already reproduced rollback candidate, successful game
acceptance and the two *unchanged* old compiler controls. A later projection
must still pass their ordinary per-address nonincrease gates.
"""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

import st_link_surface as link
import st_library_reference as reference
from sttool.producers import producer_digest
from sttool.snapshot import file_digest
from st_library_epoch_guard import (SCHEMA, SIGNATURE_KEYS, epoch_binding,
    validated_epoch, retain_frozen_baseline, signature_control)



def pairs(path):
    rows = link.read_tsv(path)
    values = {r["key"]: r["value"] for r in rows}
    if len(values) != len(rows):
        raise link.InventoryError("duplicate epoch input keys")
    return values


def application_matches(trial, applied):
    old, new = pairs(trial / "manifest.tsv"), pairs(applied / "manifest.tsv")
    if (old.get("schema") != "st-library-return-trial-v1" or old.get("rollback_verified") != "true" or old.get("persistent_application") != "false" or
            old.get("datatype_definitions_unchanged") != "true" or old.keys() != new.keys()):
        raise link.InventoryError("not a complete rolled-back return trial")
    for key, value in old.items():
        expected = "false" if key == "rollback_verified" else "true" if key == "persistent_application" else value
        if new[key] != expected:
            raise link.InventoryError("application differs from the exact passed candidate: " + key)
        if key.startswith(("before/", "after/", "abi-gate/")):
            if file_digest(trial / key) != value or file_digest(applied / key) != value:
                raise link.InventoryError("changed return application artifact: " + key)
    return old["candidate_semantic_sha256"]


def compile_nonincrease(before, after, old_issues, new_issues):
    if (before["configuration"] != after["configuration"] or before["compiler"] != after["compiler"] or
            not after["configuration"].get("warnings_included") or
            before["statistics"]["translation_units"] != after["statistics"]["translation_units"]):
        raise link.InventoryError("game warning controls are not comparable")
    def counted(rows):
        return Counter((r.get("address", ""), r["translation_unit"], r["severity"], r["kind"], r["message"], r.get("option", ""))
                       for r in rows)
    for summary, issues in ((before, old_issues), (after, new_issues)):
        for kind in ("error", "warning"):
            if summary["statistics"][kind + "s"] != sum(r["severity"] == kind for r in issues):
                raise link.InventoryError("game compiler totals do not match complete diagnostics")
    growth = counted(new_issues) - counted(old_issues)
    if growth:
        raise link.InventoryError("new game diagnostic after accepted return: " + str(dict(growth)))


def accepted_game(repo, compile_root, before_compile, prior_source_hash):
    import st_source_reuse
    receipt = link.read_json(repo / "recovery/ST.exe/export_receipt.json")
    sm_path = repo / "src/ST.exe/source_manifest.json"
    sm = link.read_json(sm_path)
    checked = st_source_reuse.verify(repo, repo / "decomp/ST.exe",
        repo / "recovery/ST.exe/export_receipt.json", repo / "src/ST.exe")
    if not checked.reusable:
        raise link.InventoryError("accepted game tree is stale: " + checked.reason)
    audit = link.read_json(compile_root / "summary.json")
    prior = link.read_json(before_compile / "summary.json")
    if prior.get("source_manifest_sha256") != prior_source_hash or prior["statistics"]["errors"] != 0:
        raise link.InventoryError("missing warning-inclusive predecessor source control")
    compile_nonincrease(prior, audit,
        link.read_jsonl(before_compile / "issues.jsonl"), link.read_jsonl(compile_root / "issues.jsonl"))
    count = sum(r["path"].endswith(".cpp") for r in sm["files"])
    stats = audit["statistics"]
    if (receipt.get("status") != "passed" or receipt.get("hard_regression_count") != 0 or
            receipt.get("warning_count") != 0 or audit.get("source_manifest_sha256") != file_digest(sm_path) or
            audit.get("program_semantic_sha256") != receipt["program_semantic_sha256"] or
            not audit["configuration"].get("warnings_included") or
            stats["translation_units"] != count or stats["passing_translation_units"] != count or
            any(stats[k] != 0 for k in ("errors", "failing_translation_units"))):
        raise link.InventoryError("return epoch needs complete warning-inclusive accepted game control")
    snapshot = dict(line.split("\t", 1) for line in (repo / "ghidra/ST.exe.snapshot.tsv").read_text().splitlines())
    if (snapshot.get("semantic_sha256") != receipt["program_semantic_sha256"] or
            snapshot.get("packed_sha256") != file_digest(repo / "ghidra/ST.exe.gzf")):
        raise link.InventoryError("accepted return epoch lacks matching published snapshot")
    return receipt, count


def predecessor_declarations(functions, slots, before, after, proposals):
    """Recreate only the proven return delta in memory for proof replay.

    Machine instructions remain from the exact accepted candidate. No current
    parameter, local, type or body is rewritten, even in the temporary view.
    The all-Program gate and semantic fingerprint bind everything else.
    """
    proposed = {r["function"]: r for r in proposals}
    old = {r["function"]: r for r in before}
    new = {r["function"]: r for r in after}
    result, returns = [dict(r) for r in functions], [dict(r) for r in slots]
    for address, p in proposed.items():
        f = next(r for r in result if r["address"] == address)
        ret = next(r for r in returns if r["function"] == address and r["kind"] == "return")
        for key in ("name", "prototype", "signature_source"):
            if f[key] != new[address][key]:
                raise link.InventoryError("accepted declaration changed before return replay")
        for key in ("type", "source", "storage"):
            if ret[key] != new[address]["return_" + key]:
                raise link.InventoryError("accepted return storage changed before replay")
            if p["expected_return_" + key] != old[address]["return_" + key]:
                raise link.InventoryError("proposal differs from predecessor ABI control")
            ret[key] = old[address]["return_" + key]
        if (p["expected_prototype"] != old[address]["prototype"] or
                p["expected_source"] != old[address]["signature_source"] or
                p["expected_name"] != old[address]["name"]):
            raise link.InventoryError("proposal differs from predecessor declaration control")
        f.update(prototype=old[address]["prototype"], signature_source=old[address]["signature_source"])
    return result, returns


def resolved_word_stores(before, after, proofs, old_tokens, new_tokens, old_bodies, new_bodies, projected_bodies):
    """Locate an actually repaired old error at one independently replayed store.

    A lower counter is not evidence. Require the complete old assignment, both
    exact STORE token anchors, the existing four-byte proof and the exact helper
    statement in the sealed current projection. No diagnostic file is edited.
    """
    import re
    from st_library_diagnostic_views import key
    missing = Counter(map(key, before)) - Counter(map(key, after))
    result, used = [], set()
    for diagnostic in before:
        if (not missing[key(diagnostic)] or diagnostic["severity"] != "error" or
                diagnostic["kind"] != "assignment_type" or not re.fullmatch(
                    r"incompatible pointer to integer conversion assigning to 'undefined4' \(aka 'unsigned int'\) from '[^']+ \*'",
                    diagnostic["message"])):
            continue
        address, line = diagnostic["address"], int(diagnostic.get("line", 0))
        candidates = []
        for proof in proofs:
            if (proof["address"] != address or proof["kind"] != "pointer_word_store" or
                    proof["status"] != "apply" or int(proof["width"]) != 4 or proof["id"] in used):
                continue
            old_lines, new_lines = old_bodies.get(address, "").splitlines(), new_bodies.get(address, "").splitlines()
            new_line = int(proof["line"])
            if (not 0 < line <= len(old_lines) or not 0 < new_line <= len(new_lines) or
                    old_lines[line - 1] != proof["original"] or new_lines[new_line - 1] != proof["original"]):
                continue
            if any(d["address"] == address and d["severity"] == "error" and int(d.get("line", 0)) == new_line for d in after):
                continue
            assignment = re.fullmatch(r"\s*(\w+)->(\w+) = (\w+);", proof["original"])
            if not assignment:
                continue
            expected = f"STLibraryStoreWord<{hex(int(proof['offset']))}>(*{assignment[1]},{assignment[3]});"
            statements = [s.strip() for s in projected_bodies.get(address, "").splitlines()]
            if proof["replacement"].strip() != expected or statements.count(expected) != 1:
                continue
            valid = True
            for tokens, at_line in ((old_tokens, line), (new_tokens, new_line)):
                matches = [t for t in tokens.get((address, at_line), ()) if t.get("opcode") == "STORE" and t.get("text") == "="]
                if len(matches) != 1 or matches[0]["anchor"] != proof["anchor"]:
                    valid = False
            if valid:
                candidates.append(proof)
        if len(candidates) == 1:
            proof = candidates[0]
            missing[key(diagnostic)] -= 1
            used.add(proof["id"])
            result.append(dict(address=address, anchor=proof["anchor"], proof_id=proof["id"],
                before_line=line, before_message=diagnostic["message"], kind="pointer_word_store",
                status="resolved_in_projection_only", replacement=proof["replacement"],
                reason="independently replayed four-byte STORE view at the exact historical diagnostic; frozen compiler control retained",
                diagnostic_key=list(key(diagnostic))))
    return result


def resolved_terminal_outputs(before, after, proofs, old_tokens, new_tokens,
                              old_bodies, new_bodies, projected_bodies, machine_calls):
    """Exact disappearing argument diagnostic, not a relaxed counter baseline.

    Proofs have already been regenerated against sealed machine/High inputs.
    Here the historical diagnostic, both call anchors, exact original call,
    direct target and emitted helper must additionally agree one-to-one.
    """
    import re
    from st_library_diagnostic_views import key
    from st_x86_result_uses import direct_call
    missing = Counter(map(key, before)) - Counter(map(key, after))
    result, used = [], set()
    for diagnostic in before:
        message = re.fullmatch(
            r"cannot initialize a parameter of type '(undefined4|uint|int) \*'(?: \(aka '[^']+'\))? "
            r"with an rvalue of type '[^']+ \*\*'(?: \(aka '[^']+'\))?", diagnostic["message"])
        if (not missing[key(diagnostic)] or diagnostic["severity"] != "error" or
                diagnostic["kind"] != "call_argument_type" or not message):
            continue
        address, line = diagnostic["address"], int(diagnostic.get("line", 0))
        candidates = []
        for proof in proofs:
            if (proof["address"] != address or proof["kind"] != "terminal_word_output" or
                    proof["status"] != "apply" or int(proof["width"]) != 4 or proof["id"] in used):
                continue
            old, new = old_bodies.get(address, ""), new_bodies.get(address, "")
            original = proof["original"]
            if not original or old.count(original) != 1 or new.count(original) != 1:
                continue
            first = old.count("\n", 0, old.index(original)) + 1
            last = first + original.count("\n")
            new_line = new.count("\n", 0, new.index(original)) + 1
            if not first <= line <= last or new_line != int(proof["line"]):
                continue
            if any(d["address"] == address and d["severity"] == "error" and
                   new_line <= int(d.get("line", 0)) <= new_line + original.count("\n") for d in after):
                continue
            call = machine_calls.get((address, proof["anchor"]), {})
            target = call.get("targets", "")
            callee = re.match(r"[A-Za-z_]\w*(?:::[A-Za-z_]\w*)*(?=\s*\()", original)
            if not call or not direct_call(call, target) or not callee:
                continue
            replacement = proof["replacement"]
            prefix = f"STLibraryWordOutput<{message[1]}>(&{proof['storage']}, "
            if not replacement.startswith(prefix) or replacement.count("return " + callee[0] + "(") != 1:
                continue
            expected = replacement.replace("return " + callee[0] + "(", "return st::fn_" + target + "(", 1)
            compact = lambda text: re.sub(r"\s+", "", text)
            if compact(projected_bodies.get(address, "")).count(compact(expected)) != 1:
                continue
            valid = True
            for tokens, at_line in ((old_tokens, first), (new_tokens, new_line)):
                matches = [t for n in range(at_line, at_line + original.count("\n") + 1)
                           for t in tokens.get((address, n), ()) if t.get("kind") == "ClangFuncNameToken" and
                           t.get("opcode") == "CALL" and t.get("text") == callee[0].split("::")[-1]]
                if len(matches) != 1 or matches[0]["anchor"] != proof["anchor"]:
                    valid = False
            if valid:
                candidates.append(proof)
        if len(candidates) == 1:
            proof = candidates[0]
            used.add(proof["id"])
            missing[key(diagnostic)] -= 1
            result.append(dict(address=address, anchor=proof["anchor"], proof_id=proof["id"],
                before_line=line, before_message=diagnostic["message"], kind="terminal_word_output",
                status="resolved_in_projection_only", replacement=proof["replacement"],
                reason="replayed terminal-word/caller proof and exact current helper resolve this historical argument error; frozen control and public ABI retained",
                diagnostic_key=list(key(diagnostic))))
    return result


def resolved_stack_word_arguments(before, after, proofs, old_tokens, new_tokens, old_bodies, new_bodies, projected_bodies, machine_calls):
    """Exact removed carrier error; retain frozen debt and semantic review."""
    import re
    from st_library_diagnostic_views import key, ALIASES
    from st_x86_result_uses import direct_call
    missing = Counter(map(key, before)) - Counter(map(key, after))
    result, used = [], set()
    for diagnostic in before:
        domain = re.fullmatch(r"cannot initialize a parameter of type 'undefined4' \(aka 'unsigned int'\) with an lvalue of type '(undefined[124])\[(\d+)\]' \(aka '(unsigned char|unsigned short|unsigned int)\[(\d+)\]'\)", diagnostic["message"])
        if (not missing[key(diagnostic)] or diagnostic["severity"] != "error" or diagnostic["kind"] != "call_argument_type" or
                not domain or ALIASES[domain[1]] != domain[3] or domain[2] != domain[4]):
            continue
        address, line = diagnostic["address"], int(diagnostic["line"])
        candidates = []
        for proof in proofs:
            if (proof["address"] != address or proof["kind"] != "stack_address_word_argument" or proof["status"] != "apply" or
                    int(proof["width"]) != 4 or proof["id"] in used):
                continue
            declaration = rf"(?m)^\s*({re.escape(domain[1])})\s+{re.escape(proof['storage'])}\s*\[\s*(0x[0-9a-fA-F]+|\d+)\s*\]\s*;"
            old_declarations = re.findall(declaration, old_bodies.get(address, ""))
            spans = [r for r in proofs if r["address"] == address and r["kind"] == "stack_span_declaration" and
                     r["status"] == "apply" and r["storage"] == proof["storage"]]
            if (len(old_declarations) != 1 or int(old_declarations[0][1], 0) != int(domain[2]) or len(spans) != 1 or
                    re.findall(declaration, spans[0]["original"]) != old_declarations):
                continue
            call = machine_calls.get((address, proof["anchor"]), {})
            target = call.get("targets", "")
            if not call or not direct_call(call, target):
                continue
            lines, valid = [], True
            for tokens, bodies, expected_line in ((old_tokens, old_bodies, line), (new_tokens, new_bodies, int(proof["line"]))):
                ts = tokens.get((address, expected_line), ())
                names = [t for t in ts if t.get("kind") == "ClangFuncNameToken" and t.get("opcode") == "CALL" and t["anchor"] == proof["anchor"]]
                body_lines = bodies.get(address, "").splitlines()
                if len(names) != 1 or not 0 < expected_line <= len(body_lines):
                    valid = False
                    break
                text = body_lines[expected_line - 1]
                name = proof["storage"]
                if len(re.findall(rf"\b{re.escape(name)}\b", text)) != 1 or not re.search(rf"[,\(]\s*{re.escape(name)}\s*[,\)]", text):
                    valid = False
                    break
                lines.append((text, names[0]["text"]))
            if not valid or lines[0] != lines[1] or proof["original"] != proof["storage"] or proof["replacement"] != f"STLibraryStackAddressWord<undefined4>({proof['storage']})":
                continue
            expected = re.sub(rf"\b(?:\w+::)*{re.escape(lines[1][1])}(?=\s*\()", "st::fn_" + target, lines[1][0])
            expected = re.sub(rf"\b{re.escape(proof['storage'])}\b", proof["replacement"], expected)
            compact = lambda text: re.sub(r"\s+", "", text)
            if compact(projected_bodies.get(address, "")).count(compact(expected)) != 1:
                continue
            if any(d["address"] == address and d["severity"] == "error" and int(d.get("line", 0)) == int(proof["line"]) for d in after):
                continue
            candidates.append(proof)
        if len(candidates) == 1:
            proof = candidates[0]
            used.add(proof["id"])
            missing[key(diagnostic)] -= 1
            result.append(dict(address=address, anchor=proof["anchor"], proof_id=proof["id"], kind="stack_address_word_argument",
                before_line=line, before_message=diagnostic["message"], replacement=proof["replacement"],
                status="resolved_in_projection_only", diagnostic_key=list(key(diagnostic)),
                reason="replayed neutral carrier and exact LEA/PUSH/High call preserve address bits; frozen compiler debt and public parameter-domain obligation retained"))
    return result


def compare_compiler_control(before, after, proofs, old_tokens, new_tokens, old_bodies, new_bodies, projected_bodies=None, machine_calls=None):
    """Replay only exact carrier changes and independently proved store repairs."""
    from st_library_diagnostic_views import match, key
    comparable, admissions = match(before, after, proofs, old_tokens, new_tokens, old_bodies, new_bodies)
    resolved = resolved_word_stores(before, comparable, proofs, old_tokens, new_tokens, old_bodies, new_bodies,
                                    projected_bodies or {})
    resolved += resolved_terminal_outputs(before, comparable, proofs, old_tokens, new_tokens, old_bodies, new_bodies,
                                         projected_bodies or {}, machine_calls or {})
    resolved += resolved_stack_word_arguments(before, comparable, proofs, old_tokens, new_tokens, old_bodies, new_bodies,
                                             projected_bodies or {}, machine_calls or {})
    from st_library_word_alias_control import resolved as resolved_aliases
    resolved += resolved_aliases(before, comparable, proofs, old_tokens, new_tokens, old_bodies, new_bodies,
                                projected_bodies or {}, machine_calls or {})
    if Counter(map(key, before)) != Counter(map(key, comparable)) + Counter(tuple(r["diagnostic_key"]) for r in resolved):
        raise link.InventoryError("predecessor compiler control differs beyond an exact replayed storage view")
    return admissions + resolved


def recompile_control_locations(repo, stage, trial, original, compiler_version):
    """Recover omitted legacy locations by recompiling the exact sealed source.

    The old four-column report is never edited or guessed from current lines.
    The entire historical diagnostic multiset must reproduce on the same driver.
    """
    from concurrent.futures import ThreadPoolExecutor
    import st_library_trial_compile as compiler
    source = repo / ".st-local/library-return-inputs" / file_digest(trial / "manifest.tsv") / "before-source"
    output = stage / "epoch-location-control"
    audit = compiler.TrialCompiler(source, output, "clang++", 4, 0, True)
    units = audit.validate()
    if audit.compiler_version != compiler_version:
        raise link.InventoryError("historical location replay changed compiler version")
    with ThreadPoolExecutor(max_workers=4) as pool:
        compiled = list(pool.map(audit.compile_one, units))
    rows = [compiler.diagnostic_row(repo, Path(result.translation_unit).stem, d)
            for result in compiled for d in result.diagnostics]
    if Counter(map(compiler.diagnostic_key, rows)) != Counter(map(compiler.diagnostic_key, original)):
        raise link.InventoryError("historical compiler control no longer reproduces exactly")
    output.mkdir(exist_ok=True)
    link.write_tsv(output / "diagnostics.tsv", ["address", "severity", "kind", "message", "line", "column", "location"], rows)
    link.write_json(output / "manifest.json", dict(schema="st-epoch-diagnostic-location-control-v1", status="passed",
                    source_manifest_sha256=file_digest(source / "source_manifest.json"),
                    original_report_sha256=file_digest(stage / "compiler-gate/before_diagnostics.tsv"),
                    compiler=compiler_version, diagnostics_sha256=file_digest(output / "diagnostics.tsv")))
    return rows


def same_candidate_view_machine(sealed, current, families):
    """Require exact passed-trial facts; row order is not a second machine epoch."""
    for name in ("tokens.tsv", "high_ops.tsv", "blocks.tsv", "breakpoints.tsv", "image_spans.tsv"):
        rows = lambda root: Counter(tuple(sorted(r.items())) for r in link.read_tsv(root / name))
        if rows(sealed) != rows(current):
            raise link.InventoryError("compiler projection differs from sealed candidate machine: " + name)
    old = {r["address"]: r for r in link.read_tsv(sealed / "functions.tsv")}
    new = link.read_tsv(current / "functions.tsv")
    if len(new) != len(old) or {r["address"] for r in new} != set(old):
        raise link.InventoryError("compiler projection changed sealed candidate coverage")
    for row in new:
        expected = old[row["address"]]
        if (set(row) != set(expected) | {"family", "trust"} or row["trust"] != "reference_only" or
                row["family"] != families.get(row["address"]) or any(row[k] != v for k, v in expected.items())):
            raise link.InventoryError("compiler projection changed a sealed candidate declaration")
        name = "functions/" + row["address"] + "/decomp.c"
        if (sealed / name).read_bytes() != (current / name).read_bytes():
            raise link.InventoryError("compiler projection changed sealed candidate C: " + row["address"])


def replay_historical_adapters(historical, current):
    """Reprove every sealed old edit, without applying newly discovered views.

    Current discovery can be a strict extension. That does not rewrite any
    historical source, baseline or diagnostic. A missing/modified old proof,
    duplicate identity or changed declaration is still a hard refusal.
    """
    if set(historical) != {"edits", "declarations"} or set(current) != set(historical):
        raise link.InventoryError("invalid historical view inventory")
    if historical["declarations"] != current["declarations"]:
        raise link.InventoryError("historical image declarations no longer replay")
    old = {r["id"]: r for r in historical["edits"]}
    now = {r["id"]: r for r in current["edits"]}
    if len(old) != len(historical["edits"]) or len(now) != len(current["edits"]):
        raise link.InventoryError("duplicate historical/current view proof")
    if any(now.get(key) != value for key, value in old.items()):
        raise link.InventoryError("existing compiler-control views no longer independently replay")
    return historical


def revalidate_compiler_control(repo, scope, trial, before, after):
    """Validate machine/view/source inputs without assuming the new epoch.

    The ordinary projection verifier requires the *old* source binding and
    cannot validate a capsule which is currently being recaptured. Reprove the
    exact existing adapters here, retaining all frozen files and diagnostics.
    This is publisher-only; source consumers do not depend on this machinery.
    """
    import st_library_scope as scope_tools
    import st_library_breakpoints as bp
    import st_library_views as views
    from st_source_tree import code_mask
    # capture() has already checked the exact reserved family root. Do not
    # traverse the current linker/source binding through reference.context().
    suffix = scope.relative_to(repo / "recovery/ST.exe/libraries")
    projected, source = scope / "breakpoint_view", repo / "src/library-projections" / suffix
    if source.resolve() != source.absolute():
        raise link.InventoryError("symlink in historical compiler projection")
    raw = projected / "machine"
    scope_tools.verify_machine(repo, scope, scope / "machine")
    if pairs(scope / "binding.tsv")["program_semantic_sha256"] != pairs(trial / "manifest.tsv")["candidate_semantic_sha256"]:
        raise link.InventoryError("compiler-control Listing facts belong to another Program")
    same_candidate_view_machine(trial / "after", raw, {r["address"]: r["family"] for r in link.read_tsv(scope / "selection.tsv")})
    pm = link.read_json(projected / "manifest.json")
    reference.check_files(projected, pm["files"], ("manifest.json",))
    if pm.get("accepted_return_epoch_sha256") != file_digest(scope / "accepted_return_epoch.json"):
        raise link.InventoryError("projection is not bound to the preceding accepted epoch")
    # Reprove against the immutable passed candidate, avoiding a circular
    # dependency on a linker inventory for the not-yet-recaptured source epoch.
    proofs, adapters = bp.replay(scope, trial / "after")
    if link.read_tsv(projected / "continuations.tsv") != [{k: str(v) for k, v in r.items()} for r in proofs]:
        raise link.InventoryError("existing compiler-control views no longer independently replay")
    adapters = replay_historical_adapters(link.read_json(projected / "views.json"), adapters)
    debt = scope / "breakpoint_debt"
    dm = link.read_json(debt / "manifest.json")
    reference.check_files(debt, dm["files"], ("manifest.json",))
    sm = link.read_json(source / "source_manifest.json")
    if (dm["projection_sha256"] != file_digest(projected / "manifest.json") or
            dm["source_sha256"] != file_digest(source / "source_manifest.json") or
            sm.get("library_breakpoints_sha256") != dm["projection_sha256"]):
        raise link.InventoryError("compiler control changed its source/projection binding")
    reference.check_files(source, {r["path"]: r["sha256"] for r in sm["files"]},
                          ("source_manifest.json", ".st-generated-source-tree.json"))
    addresses = {r["address"] for r in before + after}
    bodies = lambda root: {a: code_mask((root / "functions" / a / "decomp.c").read_text()) for a in addresses}
    old_raw = trial / "before"  # already sealed by application_matches()
    projected_bodies = {a: code_mask((source / "source" / (a + ".cpp")).read_text()) for a in addresses}
    return compare_compiler_control(before, after, adapters["edits"], views.Facts(scope, old_raw).tokens,
        views.Facts(scope, raw).tokens, bodies(old_raw), bodies(raw), projected_bodies,
        {(r["function"], r["address"]): r for r in link.read_tsv(scope / "machine/instructions.tsv")})


def capture(repo, scope, stage, applied, compile_root, before_compile):
    # Delayed imports avoid a cycle: the projection writers consume capsules,
    # whereas only this explicit publisher needs the return inference driver.
    import st_library_return_trial as machine
    import st_library_trial_compile as compiler
    import st_library_scope as scope_tools
    spec = link.read_json(scope / "scope.json")
    families = spec.get("families", [])
    if len(families) != 1:
        raise link.InventoryError("one exact library scope is required")
    expected = repo / "recovery/ST.exe/libraries" / families[0].removeprefix("LIBRARY_").replace("_", "/", 1)
    if scope.absolute() != expected.absolute() or scope.resolve() != scope.absolute():
        raise link.InventoryError("epoch output is not the exact reserved scope")
    trial, plan = stage / "trial", stage / "plan"
    candidate = application_matches(trial, applied)
    binding = pairs(plan / "binding.tsv")
    if pairs(trial / "manifest.tsv")["plan_sha256"] != file_digest(plan / "binding.tsv"):
        raise link.InventoryError("return epoch plan changed")
    for name in ("proposals.tsv", "review.tsv", "functions.tsv"):
        if binding.get(name) != file_digest(plan / name):
            raise link.InventoryError("return epoch proposal payload changed")
    old = scope / "boundary_audit"
    reference.check_files(old, link.read_json(old / "manifest.json")["files"], ("manifest.json",))
    proposals = link.read_tsv(plan / "proposals.tsv")
    before_abi, after_abi = (link.read_tsv(trial / phase / "abi.tsv") for phase in ("before", "after"))
    machine.gate(before_abi, after_abi, proposals)
    out = scope / "accepted_return_epoch.json"
    previous = link.read_json(out) if out.is_file() else None
    facts = [link.read_tsv(old / "machine" / (name + ".tsv")) for name in
             ("functions", "slots", "instructions", "references")]
    if previous is not None:
        if (previous.get("schema") != SCHEMA or previous.get("status") != "accepted_return_only" or
                previous.get("candidate_program") != candidate or
                previous.get("predecessor_program") != binding["program_semantic_sha256"] or
                previous.get("trial_manifest_sha256") != file_digest(trial / "manifest.tsv") or
                previous.get("applied_manifest_sha256") != file_digest(applied / "manifest.tsv") or
                previous.get("returns") != proposals):
            raise link.InventoryError("different return epoch needs an explicit composed-transition protocol")
        # Replaying tooling on the same accepted Program does not require the
        # old live database. Validate the fresh machine snapshot, then invert
        # exactly the already accepted declaration delta for independent proof.
        scope_tools.verify_machine(repo, old / "plan", old / "machine")
        if pairs(old / "machine/manifest.tsv")["program_semantic_sha256"] != candidate:
            raise link.InventoryError("return revalidation needs the exact accepted machine epoch")
        facts[:2] = predecessor_declarations(*facts[:2], before_abi, after_abi, proposals)
    elif binding["boundary_sha256"] != file_digest(old / "manifest.json"):
        raise link.InventoryError("predecessor boundary evidence is no longer available")
    recorded = {f["address"]: {str(c).split(" ", 1)[0] for c in f.get("callers", [])}
                for f in link.read_json(repo / "decomp/ST.exe/functions.json")}
    selected = {r["address"] for r in link.read_tsv(scope / "selection.tsv")}
    derived, _ = machine.infer(*facts, recorded, selected)
    if not proposals or proposals != derived:
        raise link.InventoryError("accepted return facts do not independently rederive")
    report = stage / "compiler-gate"
    gate = link.read_json(report / "gate.json")
    if gate.get("status") != "passed" or gate["trial_sha256"] != file_digest(trial / "manifest.tsv"):
        raise link.InventoryError("missing exact passed return compiler trial")
    compiler.verify_report(report, gate)
    base = repo / ".st-local/library-return-inputs" / gate["trial_sha256"]
    for phase in ("before", "after"):
        source = base / (phase + "-source")
        sm = link.read_json(source / "source_manifest.json")
        if file_digest(source / "source_manifest.json") != gate["source_manifests"][phase]:
            raise link.InventoryError("changed compiled return control")
        reference.check_files(source, {r["path"]: r["sha256"] for r in sm["files"]},
                              ("source_manifest.json", ".st-generated-source-tree.json"))
    for a in selected:
        compiler.readability_gate((base / "before-source/source" / (a + ".cpp")).read_text(),
                                  (base / "after-source/source" / (a + ".cpp")).read_text())
    prior_source = link.read_json(scope / "return_trial_audit/manifest.json")["binding"]["accepted_source_manifest_sha256"]
    receipt, count = accepted_game(repo, compile_root, before_compile, prior_source)
    if len(link.read_tsv(trial / "before/abi.tsv")) != receipt["function_count"]:
        raise link.InventoryError("return control does not cover every Program declaration")
    if candidate != receipt["program_semantic_sha256"] or candidate == binding["program_semantic_sha256"]:
        raise link.InventoryError("accepted Program is not the exact new return candidate")
    current_diagnostics = link.read_tsv(scope / "breakpoint_debt/diagnostics.tsv")
    original_diagnostics = link.read_tsv(report / "before_diagnostics.tsv")
    extent_transitions = []
    if Counter(map(compiler.diagnostic_key, current_diagnostics)) != Counter(map(compiler.diagnostic_key, original_diagnostics)):
        if previous is None:
            raise link.InventoryError("predecessor compiler control differs from return trial")
        if any("line" not in row for row in original_diagnostics):
            original_diagnostics = recompile_control_locations(repo, stage, trial, original_diagnostics, gate["compiler"])
        extent_transitions = revalidate_compiler_control(repo, scope, trial, original_diagnostics, current_diagnostics)
    original = repo / "decomp/ST.exe/libraries" / scope.relative_to(repo / "recovery/ST.exe/libraries")
    old_reference = previous["predecessor_reference"] if previous else file_digest(original / "reference_manifest.json")
    controls = {}
    for name in ("source_views", "breakpoint_view"):
        manifest = link.read_json(scope / name / "manifest.json")
        baseline = scope / name / "baseline"
        expected = (previous["frozen_controls"][name] if previous else
                    {p.removeprefix("baseline/"): h for p, h in manifest["files"].items() if p.startswith("baseline/")})
        reference.check_files(baseline, expected)
        if previous is None and manifest["reference_sha256"] != old_reference:
            raise link.InventoryError("predecessor baseline belongs to a different raw reference")
        controls[name] = expected
    signature_keys = sorted(SIGNATURE_KEYS)
    old_functions = {r["address"]: r for r in link.read_tsv(trial / "before/functions.tsv")}
    new_functions = {r["address"]: r for r in link.read_tsv(trial / "after/functions.tsv")}
    signatures = {a: {phase: {k: f[k] for k in signature_keys} for phase, f in
                     (("before", old_functions[a]), ("after", new_functions[a]))}
                  for a in selected if any(old_functions[a][k] != new_functions[a][k] for k in signature_keys)}
    if set(signatures) - {r["function"] for r in proposals}:
        raise link.InventoryError("unproposed decompiler signature transition")
    if previous is not None and previous.get("signature_transitions") != signatures:
        raise link.InventoryError("accepted signature transitions changed during revalidation")
    result = dict(schema=SCHEMA, status="accepted_return_only", library_abi_accepted=False,
        predecessor_program=binding["program_semantic_sha256"], candidate_program=candidate,
        predecessor_reference=old_reference, frozen_controls=controls,
        trial_manifest_sha256=file_digest(trial / "manifest.tsv"),
        applied_manifest_sha256=file_digest(applied / "manifest.tsv"),
        trial_compiler_gate_sha256=file_digest(report / "gate.json"),
        accepted_receipt_sha256=file_digest(repo / "recovery/ST.exe/export_receipt.json"),
        accepted_source_sha256=file_digest(repo / "src/ST.exe/source_manifest.json"),
        accepted_snapshot_sha256=file_digest(repo / "ghidra/ST.exe.snapshot.tsv"),
        warning_inclusive_game_tus=count, returns=proposals, signature_transitions=signatures,
        compiler_control_extent_transitions=[r for r in extent_transitions if r.get("kind") not in {"pointer_word_store", "terminal_word_output", "stack_address_word_argument", "word_alias_argument", "word_alias_assignment"}],
        compiler_control_storage_transitions=[r for r in extent_transitions if r.get("kind") == "pointer_word_store"],
        compiler_control_output_transitions=[r for r in extent_transitions if r.get("kind") == "terminal_word_output"],
        compiler_control_argument_transitions=[r for r in extent_transitions if r.get("kind") == "stack_address_word_argument"],
        compiler_control_word_alias_transitions=[r for r in extent_transitions if r.get("kind") in {"word_alias_argument", "word_alias_assignment"}],
        game_compile_controls={phase: {name: file_digest(root / name) for name in ("summary.json", "issues.jsonl")}
                               for phase, root in (("before", before_compile), ("after", compile_root))},
        game_warnings={phase: link.read_json(root / "summary.json")["statistics"]["warnings"]
                       for phase, root in (("before", before_compile), ("after", compile_root))},
        reason="exact independently rederived return delta; retain predecessor debt unchanged; ordinary per-address gates remain mandatory",
        validation_sha256=producer_digest(repo / "tools/st_library_epoch_guard.py"),
        producer_sha256=producer_digest(Path(__file__)))
    link.write_json(out, result)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--scope", type=Path, required=True)
    p.add_argument("--stage", type=Path, required=True)
    p.add_argument("--applied", type=Path, required=True)
    p.add_argument("--game-compile", type=Path, required=True)
    p.add_argument("--prior-game-compile", type=Path, required=True)
    a = p.parse_args()
    try:
        print(capture(a.repo, a.scope, a.stage, a.applied, a.game_compile, a.prior_game_compile)["status"])
    except (link.InventoryError, OSError, ValueError, KeyError) as exc:
        p.exit(1, f"Library epoch rejected: {exc}\n")


if __name__ == "__main__":
    main()
