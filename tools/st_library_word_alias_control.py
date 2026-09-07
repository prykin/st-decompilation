"""Retain exact frozen diagnostics discharged by replayed word-cell views.

This is a comparison layer, never an inference source. The caller must first
replay source-view proofs from the receipt-bound machine and High evidence.
"""
from collections import Counter
import re

from st_library_diagnostic_views import key


def resolved(before, after, proofs, old_tokens, new_tokens, old_bodies, new_bodies, projected_bodies, machine):
    missing = Counter(map(key, before)) - Counter(map(key, after))
    results, used = [], set()
    spelling = {"int": "'int *'", "uint": "'uint *' (aka 'unsigned int *')",
                "undefined4": "'undefined4 *' (aka 'unsigned int *')"}
    compact = lambda text: re.sub(r"\s+", "", text)
    for d in before:
        if d["severity"] != "error" or not missing[key(d)]:
            continue
        address, line = d["address"], int(d["line"])
        candidates = []
        for p in proofs:
            if (p["address"] != address or p["kind"] not in {"word_alias_argument", "word_alias_assignment"} or
                    p["status"] != "apply" or int(p["width"]) != 4 or p["id"] in used):
                continue
            domain = re.search(r"from=/(int|uint|undefined4) to=/(int|uint|undefined4);", p["reason"])
            if not domain or (domain[1] == "int") == (domain[2] == "int"):
                continue
            a, b = spelling[domain[1]], spelling[domain[2]]
            assignment = p["kind"] == "word_alias_assignment"
            messages = ([f"assigning to {b} from {a} converts between pointers to integer types with different sign"] if assignment else
                        [f"cannot initialize a parameter of type {b} with an {category} of type {a}" for category in ("lvalue", "rvalue")])
            if d["kind"] != ("assignment_type" if assignment else "call_argument_type") or d["message"] not in messages:
                continue
            if p["replacement"] != f"STLibraryWordAlias<{domain[2]}>({p['original']})":
                continue
            opcode = "PTRSUB" if assignment else "CALL"
            lines, valid, target, callee = [], True, "", ""
            for tokens, bodies, n in ((old_tokens, old_bodies, line), (new_tokens, new_bodies, int(p["line"]))):
                ts = [t for t in tokens.get((address, n), ()) if t.get("anchor") == p["anchor"] and t.get("opcode") == opcode]
                raw = bodies.get(address, "").splitlines()
                if not ts or not 0 < n <= len(raw) or raw[n - 1].count(p["original"]) != 1:
                    valid = False
                    break
                if not assignment:
                    names = [t["text"] for t in ts if t.get("kind") == "ClangFuncNameToken"]
                    ins = machine.get((address, p["anchor"]), {})
                    target = ins.get("targets", "")
                    if len(names) != 1 or not target or ins.get("instruction") != "CALL 0x" + target.lower():
                        valid = False
                        break
                    if callee and callee != names[0]:
                        valid = False
                        break
                    callee = names[0]
                elif machine.get((address, p["anchor"]), {}).get("mnemonic") not in {"LEA", "ADD"}:
                    valid = False
                    break
                lines.append(raw[n - 1])
            if not valid or lines[0] != lines[1]:
                continue
            expected = lines[1].replace(p["original"], p["replacement"])
            if callee:
                expected = re.sub(rf"\b(?:\w+::)*{re.escape(callee)}(?=\s*\()", "st::fn_" + target, expected)
            if compact(projected_bodies.get(address, "")).count(compact(expected)) != 1:
                continue
            if any(a["address"] == address and a["severity"] == "error" and int(a.get("line", 0)) == int(p["line"]) for a in after):
                continue
            candidates.append(p)
        if len(candidates) == 1:
            p = candidates[0]
            used.add(p["id"])
            missing[key(d)] -= 1
            results.append(dict(address=address, anchor=p["anchor"], proof_id=p["id"], kind=p["kind"],
                before_line=line, before_message=d["message"], replacement=p["replacement"], diagnostic_key=list(key(d)),
                status="resolved_in_projection_only", reason="replayed exact corresponding signed/unsigned cell view; frozen diagnostic and public boundary obligations retained"))
    return results
