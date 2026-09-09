"""Retain reviewed word-view boundaries when an accepted declaration removes a cast.

The caller supplies a validated declaration epoch and fresh bound machine facts.
This is historical review continuity, never a new storage or public ABI proof.
"""
from sttool.artifacts import InventoryError
from st_x86_result_uses import direct_call


WORD_VIEWS = {"word_alias_argument": "CALL", "word_alias_assignment": "PTRSUB"}


def retained_word_views(facts, epoch, current):
    if not epoch:
        return []
    active = {(r["address"], r["machine_anchors"], r["kind"]): r["proof_id"]
              for r in current if r["kind"] in WORD_VIEWS}
    rows, seen = [], set()
    for proof in sorted(epoch.get("compiler_control_word_alias_transitions", []),
                        key=lambda r: (r["address"], r["anchor"], r["kind"], r["proof_id"])):
        address, anchor, kind = proof["address"], proof["anchor"], proof["kind"]
        key = (address, anchor, kind)
        if (kind not in WORD_VIEWS or key in seen or not proof["proof_id"] or
                proof.get("status") != "resolved_in_projection_only"):
            raise InventoryError("unsupported or duplicate retained word-view obligation")
        seen.add(key)
        if key in active:
            if active[key] != proof["proof_id"]:
                raise InventoryError("active word view differs from its accepted historical proof")
            continue
        instruction = facts.ins.get((address, anchor))
        if not instruction:
            raise InventoryError("retained word view lost its current machine anchor")
        target = instruction.get("targets", "") if kind == "word_alias_argument" else ""
        if kind == "word_alias_argument" and (not target or not direct_call(instruction, target)):
            raise InventoryError("retained word-view argument is no longer an exact direct call")
        lines = sorted(line for (owner, line), tokens in facts.tokens.items()
                       if owner == address and any(t.get("anchor") == anchor and
                          t.get("opcode") == WORD_VIEWS[kind] for t in tokens))
        # Do not borrow an unrelated line if normalization erased/split markup.
        # The immutable epoch and actual instruction still retain the review root.
        line = lines[0] if len(lines) == 1 else 0
        tokens = facts.tokens.get((address, line), []) if line else []
        reason = ("retained accepted word-view history after declaration change; "
                  "missing rendered adapter does not close public pointee, recursive-node or return obligations")
        if not line:
            reason += "; no unique current markup: machine-only review, no inferred High lifetime"
        rows.append(dict(id="epoch-view:" + ":".join((*key, proof["proof_id"])),
            diagnostic_id="", address=address, line=line, kind=kind,
            message="historical representation boundary remains review after accepted parameter transport",
            machine_anchors=anchor, direct_callees=target, machine_covered_callees=target,
            recorded_required_callers="", missing_machine_callers="",
            coverage="recorded edges only; accepted parameter transport is not pointee/whole-library ABI acceptance",
            consumed_storage="|".join(sorted({t["node"] for t in tokens if t.get("node")})),
            observed_domains="|".join(sorted({t["type"] for t in tokens if t.get("type")})),
            cfg_complete="review", status="review", automatic_apply=0,
            reason=reason, origin="source_representation", proof_id=proof["proof_id"]))
    return rows
