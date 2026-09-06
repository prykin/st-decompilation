"""Match an unchanged argument error across a proved neutral carrier extent.

Keep actual diagnostics and frozen controls untouched. Only an exact surviving
error at the same machine argument anchor may compare through a replayed stack
span proof; this is not a diagnostic suppression or a type/ABI acceptance.
"""
from collections import Counter
from pathlib import Path
import re

DECL = re.compile(r"\s*(undefined[124])\s+(\w+)\s*\[\s*(0x[\da-fA-F]+|\d+)\s*\]\s*;\s*")
ARGUMENT = re.compile(r"(cannot initialize a parameter of type .+ with an lvalue of type )"
                     r"'(undefined[124])\[(\d+)\]' \(aka '([^'\[\]]+)\[(\d+)\]'\)")
ALIASES = {"undefined1": "unsigned char", "undefined2": "unsigned short", "undefined4": "unsigned int"}


def key(d):
    return d["address"], d["severity"], d["kind"], d["message"]


def match(before, after, proofs, old_tokens, new_tokens, old_bodies, new_bodies):
    """Inputs must come from a fully replayed view, never a user allow-list."""
    old_counts, new_counts = Counter(map(key, before)), Counter(map(key, after))
    unmatched_old, unmatched_new = old_counts - new_counts, new_counts - old_counts
    result, admissions = [], []

    def argument_anchor(d, name, tokens, bodies):
        line = int(d.get("line", 0))
        lines = bodies.get(d["address"], "").splitlines()
        if not 0 < line <= len(lines):
            return None
        # Complete bare argument only; a member, cast, address or expression
        # is not licensed by a carrier declaration's larger byte extent.
        if len(re.findall(rf"\b{re.escape(name)}\b", lines[line - 1])) != 1 or not re.search(
                rf"[,\(]\s*{re.escape(name)}\s*[,\)]", lines[line - 1]):
            return None
        ts = [t for t in tokens.get((d["address"], line), ()) if t["text"] == name and t.get("anchor")]
        return ts[0]["anchor"] if len(ts) == 1 else None

    for d in after:
        candidates = []
        m = ARGUMENT.fullmatch(d["message"])
        if unmatched_new[key(d)] and d["severity"] == "error" and d["kind"] == "call_argument_type" and m:
            for proof in proofs:
                if proof["address"] != d["address"] or proof["status"] != "apply" or proof["kind"] != "stack_span_declaration":
                    continue
                old, new = DECL.fullmatch(proof["original"]), DECL.fullmatch(proof["replacement"])
                if not old or not new or (old[1], old[2]) != (new[1], new[2]):
                    continue
                old_n, new_n = int(old[3], 0), int(new[3], 0)
                if (not 0 < old_n < new_n or m[2] != old[1] or int(m[3]) != new_n or
                        int(m[5]) != new_n or m[4] != ALIASES[old[1]] or
                        int(proof["width"]) != new_n * int(old[1][-1])):
                    continue
                anchor = argument_anchor(d, old[2], new_tokens, new_bodies)
                expected = f"{m[1]}'{m[2]}[{old_n}]' (aka '{m[4]}[{old_n}]')"
                for prior in before:
                    if (prior["address"] == d["address"] and prior["severity"] == d["severity"] and
                            prior["kind"] == d["kind"] and prior["message"] == expected and unmatched_old[key(prior)] and
                            anchor and argument_anchor(prior, old[2], old_tokens, old_bodies) == anchor):
                        candidates.append((prior, proof, anchor, old[2], old_n, new_n))
        if len(candidates) == 1:
            prior, proof, anchor, storage, old_n, new_n = candidates[0]
            unmatched_old[key(prior)] -= 1
            unmatched_new[key(d)] -= 1
            result.append(dict(d, message=prior["message"]))
            admissions.append(dict(address=d["address"], anchor=anchor, storage=storage,
                span_anchor=proof["anchor"], before_count=old_n, after_count=new_n,
                before_line=int(prior["line"]), after_line=int(d["line"]),
                before_message=prior["message"], after_message=d["message"],
                reason="same surviving argument error and machine anchor; only the independently proved neutral carrier extent changed"))
        else:
            result.append(d)
    return result, admissions


def comparison(scope, before, after, *, projected=False, repo=None):
    if not any(d["severity"] == "error" and d["kind"] == "call_argument_type" and
               ARGUMENT.fullmatch(d["message"]) for d in after if key(d) not in {key(x) for x in before}):
        return after, []
    import st_library_reference as reference
    import st_library_views as views
    from st_source_tree import code_mask
    repo = repo or Path(__file__).resolve().parents[1]
    _, roots, _ = reference.context(repo, scope)
    old_raw = roots["decomp"]
    if projected:
        import st_library_breakpoints as bp
        bp.verify(repo, scope)
        new_raw = scope / "breakpoint_view/machine"
        _, adapters = bp.replay(scope, new_raw)
    else:
        adapters = views.verify(repo, scope)
        new_raw = old_raw
    selected = {d["address"] for d in after}
    bodies = lambda raw: {a: code_mask((raw / "functions" / a / "decomp.c").read_text()) for a in selected}
    old_facts = views.Facts(scope, old_raw)
    new_facts = old_facts if old_raw == new_raw else views.Facts(scope, new_raw)
    return match(before, after, adapters["edits"], old_facts.tokens, new_facts.tokens, bodies(old_raw), bodies(new_raw))
