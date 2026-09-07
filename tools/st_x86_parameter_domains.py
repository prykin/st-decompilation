"""Closed call-free x86 entry-word domains, independent of Listing types.

States are path-sensitive: a scalar branch cannot disappear in an origin
intersection. Incoming storage is invalid after any possibly aliasing store;
the already loaded value remains live. No semantic pointee, return contract,
call effect or recursive record is inferred by this layer.
"""
from collections import deque
import re

from st_x86_forwarding import PARTIAL, REGS, operands
from st_x86_memory_effects import MEMORY, _successors
from st_x86_result_uses import GPRS, NUMBER, access_width, mentioned


def analyze(function, rows, stack_offset, budget=20000, *, isolated_frame=False):
    result = dict(function=function, storage=f"stack:{stack_offset}", status="review",
                  loads=[], accesses=[], transfers=[], conflicts=[], returns=[], forwarded_returns=[], states=0,
                  domain="unknown", comparisons=[], reason="")
    # Opt-in only: the independent saved-frame proof excludes private frame
    # escape and explicit incoming-slot writes. It does not equate two heap
    # reloads across a store, or prove any pointee / output value domain.
    if isolated_frame:
        from st_x86_frame_contracts import prove
        frame_contract = prove(function, rows)
        if frame_contract["status"] != "proved_frame_contract":
            result["reason"] = "incoming frame isolation unproved: " + frame_contract["reason"]
            return result
        result["frame_contract"] = frame_contract
    code = {r["address"]: r for r in rows}
    entry = code.get(function, {})
    frame = entry.get("fallthrough", "")
    if (len(code) != len(rows) or stack_offset < 4 or stack_offset % 4 or
            entry.get("instruction") != "PUSH EBP" or code.get(frame, {}).get("instruction") != "MOV EBP,ESP"):
        result["reason"] = "missing/duplicate instructions or no exact incoming frame word"
        return result
    # roots: exact entry aliases; children: loads from that exact root's word.
    # Child identities only establish that a transported word is an address;
    # they never propagate a recursive type or equate successive heap reloads.
    todo = deque([(function, frozenset(), frozenset(), True, False)])
    seen, loads, accesses, transfers, failures, returns, forwards, comparisons = (set() for _ in range(8))
    while todo:
        key = todo.popleft()
        if key in seen:
            continue
        if len(seen) >= budget:
            failures.add((key[0], "state budget exhausted"))
            break
        seen.add(key)
        at, roots, children, incoming_valid, framed = key
        row = code.get(at)
        if row is None:
            failures.add((at, "reachable edge leaves inspected function"))
            continue
        op, args = row["mnemonic"], operands(row)
        roots, children = set(roots), set(children)
        try:
            successors = _successors(row)
            if at == function:
                pass
            elif at == frame:
                if framed:
                    raise ValueError("reentered incoming frame")
                framed = True
            elif op == "RET":
                if "EAX" in roots:
                    forwards.add(at)
                returns.add(at)
            elif op.startswith("J"):
                if (len(args) != 1 or not re.fullmatch(r"0x[0-9a-fA-F]+", args[0]) or
                        int(args[0], 16) != int(row["targets"], 16)):
                    raise ValueError("branch operand and recorded edge disagree")
            else:
                if op not in {"MOV", "MOVSX", "MOVZX", "LEA", "CMP", "TEST", "PUSH", "POP", "NOP",
                              "XOR", "SUB", "ADD", "AND", "OR", "INC", "DEC", "IMUL"}:
                    raise ValueError("unsupported implicit/register effect: " + op)
                if op == "IMUL" and (len(args) not in {2, 3} or args[0] not in GPRS or
                        len(args) == 3 and not re.fullmatch(NUMBER, args[2])):
                    raise ValueError("implicit/partial/unknown multiply effect")
                if op == "NOP":
                    if args:
                        raise ValueError("unsupported NOP operands")
                elif not args:
                    raise ValueError("missing instruction operands")
                dest = PARTIAL.get(args[0], args[0]) if args else ""
                copied = op == "MOV" and len(args) == 2 and args[0] in GPRS and args[1] in roots
                copied_child = op == "MOV" and len(args) == 2 and args[0] in GPRS and args[1] in children
                incoming_load, child_load = False, False
                for index, operand in enumerate(args):
                    if "[" not in operand:
                        continue
                    mem = MEMORY.fullmatch(operand)
                    if not mem:
                        raise ValueError("indexed/segment/unknown memory operand requires separate proof")
                    base, offset = mem[2], int(mem[3], 0) if mem[3] else 0
                    width = access_width(args, index, mem[1])
                    if op == "LEA":
                        if base in roots | children:
                            raise ValueError("adjusted entry address requires separate domain proof")
                        continue
                    if width is None:
                        raise ValueError("unknown machine access width")
                    read = index > 0 or op in {"CMP", "TEST", "PUSH"}
                    if base == "EBP" and framed and offset < stack_offset + 8 and offset + width > stack_offset + 4:
                        if not read:
                            raise ValueError("incoming ABI slot reused by a later lifetime")
                        if (not incoming_valid or offset != stack_offset + 4 or width != 4 or op != "MOV" or
                                index != 1 or args[0] not in GPRS):
                            raise ValueError("partial/post-write/non-copy incoming word use")
                        incoming_load = True
                        loads.add(at)
                    if base in roots | children:
                        level = 1 if base in roots else 2
                        accesses.add((at, level, offset, width, "read" if read else "write"))
                        child_load = (level == 1 and offset == 0 and width == 4 and op == "MOV" and
                                      index == 1 and args[0] in GPRS)
                    if not read:
                        # Do not assume arbitrary heap writes cannot alias an
                        # escaped incoming stack word. Later reloads refuse.
                        if not isolated_frame:
                            incoming_valid = False
                # A loaded pointer cell must not hide a competing scalar use.
                # These are still distinct SSA values; a full overwrite kills
                # the old value, while a partial write does not.
                words = roots | children
                bare = {PARTIAL.get(a, a) for a in args if a in REGS or a in PARTIAL} & words
                if bare:
                    overwrite = (op == "MOV" and args[0] in GPRS and args[1] not in words | set(PARTIAL))
                    zero = op in {"XOR", "SUB"} and len(args) == 2 and args[0] == args[1] and args[0] in GPRS
                    equal = op == "CMP" and len(args) == 2 and all(a in GPRS for a in args)
                    null = (op == "TEST" and len(args) == 2 and args[0] == args[1] and args[0] in GPRS or
                            op == "CMP" and len(args) == 2 and args[0] in GPRS and args[1] in {"0", "0x0"})
                    store = (op == "MOV" and len(args) == 2 and args[1] in words and
                             (m := MEMORY.fullmatch(args[0])) is not None and access_width(args, 0, m[1]) == 4)
                    if store:
                        transfers.add((at, args[1], args[0]))
                    elif not (copied or copied_child or overwrite or zero or equal or null or op == "POP" and args[0] in GPRS):
                        raise ValueError("scalar/partial/arithmetic/stack escape of incoming pointer word")
                    if equal or null:
                        comparisons.add((at, "null" if null else "equality"))
                        follow = code.get(row["fallthrough"], {})
                        if follow.get("mnemonic") not in {"JZ", "JNZ", "JE", "JNE"}:
                            raise ValueError("incoming address comparison has no exact adjacent equality consumer")
                if dest in REGS and op not in {"CMP", "TEST", "PUSH"}:
                    if dest in {"EBP", "ESP"}:
                        if row["instruction"] == "POP EBP":
                            framed = False
                        elif row["instruction"] == "MOV ESP,EBP" and framed:
                            pass
                        elif dest == "ESP" and op == "SUB" and len(args) == 2 and re.fullmatch(NUMBER, args[1]):
                            pass
                        else:
                            raise ValueError("unproved frame/stack definition")
                    roots.discard(dest)
                    children.discard(dest)
                    if copied or incoming_load:
                        roots.add(dest)
                    if copied_child or child_load:
                        children.add(dest)
                elif args and "[" not in args[0] and dest not in REGS and op not in {"PUSH", "NOP"}:
                    raise ValueError("unsupported destination effect")
            for nxt in successors:
                if nxt == function or nxt == frame and at != function:
                    raise ValueError("reentered incoming frame prologue")
                todo.append((nxt, frozenset(roots), frozenset(children), incoming_valid, framed))
        except (ValueError, KeyError) as exc:
            failures.add((at, str(exc)))
    result.update(loads=sorted(loads), accesses=[dict(anchor=a, level=l, offset=o, width=w, access=k)
                  for a, l, o, w, k in sorted(accesses)],
                  transfers=[dict(anchor=a, source=s, destination=d) for a, s, d in sorted(transfers)],
                  conflicts=[dict(anchor=a, reason=r) for a, r in sorted(failures)],
                  comparisons=[dict(anchor=a, kind=k) for a, k in sorted(comparisons)],
                  returns=sorted(returns), forwarded_returns=sorted(forwards), states=len(seen))
    if not failures and loads and returns and any(a[1] == 1 for a in accesses):
        result.update(status="proved_opaque_pointer_domain", domain="address_of_pointer_storage" if
                      any(a[1] == 2 for a in accesses) else "opaque_address",
                      reason="all reachable call-free entry-word uses are exact address/copy/equality/full-word transfer; machine EAX forwarding is recorded, never used to infer a return contract; no semantic pointee or public ABI accepted")
    else:
        result["reason"] = "open/conflicting entry use or no independent direct dereference"
    return result
