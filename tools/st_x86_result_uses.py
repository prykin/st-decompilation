"""Address-stable consumers of one exact full-EAX call result.

This is an intentionally bounded machine slice, not a pointee/type inference.
It follows exact register copies, not equal-looking loads or current Listing
types. A call, spill, adjusted value or unsupported instruction is an explicit
frontier whenever the result remains live. No frontier is treated as a kill.
"""
from collections import deque
import re

from st_x86_forwarding import PARTIAL, REGS, operands

GPRS = frozenset(REGS) - {"ESP", "EBP"}
NUMBER = r"-?(?:0x[0-9a-fA-F]+|[0-9]+)"
MEMORY = re.compile(r"(?:(byte|word|dword) ptr )?\[(EAX|ECX|EDX|EBX|ESI|EDI)(?: \+ (" + NUMBER + r"))?\]")


def direct_call(row, target):
    args = operands(row)
    return (row["mnemonic"] == "CALL" and "CALL" in row["flow"] and
            "COMPUTED" not in row["flow"] and row["targets"] == target and
            len(args) == 1 and re.fullmatch(r"0x[0-9a-fA-F]+", args[0]) is not None and
            int(args[0], 16) == int(target, 16))


def mentioned(operand, roots):
    return {PARTIAL.get(r, r) for r in re.findall(r"\b[A-Z][A-Z0-9]*\b", operand)} & roots


def access_width(args, index, explicit):
    if explicit:
        return {"byte": 1, "word": 2, "dword": 4}[explicit]
    # Ghidra omits the memory width only when the other register fixes it.
    other = args[1 - index] if len(args) == 2 else ""
    if other in REGS:
        return 4
    if other in PARTIAL:
        return 1 if other.endswith(("L", "H")) else 2
    return None


def analyze(function, rows, callsite, target, *, call_boundary=None):
    """Inspect every path while an exact returned word is still in a GPR.

    Root sets are path-sensitive; joining them by union would let a load on one
    branch borrow another branch's origin. Finite cycles are recorded, not
    assumed to terminate. First-level member accesses are facts about bytes,
    never proof of a complete record extent or a semantic field.
    """
    by_at = {r["address"]: r for r in rows}
    call = by_at.get(callsite)
    if len(by_at) != len(rows) or call is None or not direct_call(call, target) or not call["fallthrough"]:
        result = _empty(function, callsite, target, "missing/duplicate instructions or no exact direct call continuation")
        if call_boundary is not None:
            result["call_crossings"] = []
        return result
    return register_slice(function, rows, callsite, target, call["fallthrough"], "EAX", call_boundary=call_boundary)


def _empty(function, callsite, target, reason=""):
    return dict(function=function, callsite=callsite, target=target, status="review",
                  dereferences=0, null_tests=0, equality_tests=0, forwarded_calls=0,
                  scalar_uses=0, frontiers=0, return_forwards=0, cycles=0,
                  reason=reason, accesses=[], flows=[], issues=[])


def register_slice(function, rows, anchor, target, continuation, register, *, call_boundary=None):
    """Shared exact-register engine; callers must independently prove the root.

    This primitive grants no entry/return ABI by itself. Public call-result and
    incoming-parameter adapters validate their own machine anchors first.
    """
    callsite = anchor
    result = _empty(function, callsite, target)
    if call_boundary is not None:
        result["call_crossings"] = []
    by_at = {r["address"]: r for r in rows}
    if len(by_at) != len(rows) or continuation not in by_at or register not in GPRS:
        result["reason"] = "missing/duplicate instructions or invalid exact register root"
        return result
    # Each pending PUSH retains its exact root flag until the next CALL. It
    # is not an ABI argument until that CALL is reached without stack surgery.
    pending = deque([(continuation, frozenset({register}), (), False)])
    seen, graph, accesses, flows, issues, tests, terminals = set(), {}, set(), set(), set(), set(), set()
    crossings = {}

    def issue(at, kind, detail):
        issues.add((at, kind, detail))

    while pending:
        key = pending.popleft()
        if key in seen:
            continue
        if len(seen) >= 10000:
            issue(key[0], "budget", "result-use slice exceeded the state budget")
            break
        seen.add(key)
        at, roots, pushes, zero_test = key
        next_zero_test = False
        if not roots and not any(flag for _, flag in pushes):
            terminals.add((at, "killed"))
            continue
        row = by_at.get(at)
        if row is None:
            issue(at, "missing_instruction", "live result reaches an uninspected instruction")
            continue
        op, args = row["mnemonic"], operands(row)
        roots = set(roots)
        if op == "RET":
            if row["targets"] or row["fallthrough"] or not re.fullmatch(r"RET(?: " + NUMBER + r")?", row["instruction"]):
                issue(at, "return_shape", "unsupported return encoding")
            elif any(flag for _, flag in pushes):
                issue(at, "stack_escape", "pushed result reaches RET without a proved call argument")
            elif "EAX" in roots:
                flows.add((at, "return", function, "EAX:4", ""))
                terminals.add((at, "return_forward"))
            else:
                terminals.add((at, "dead_at_return"))
            continue
        if op == "CALL":
            destinations = row["targets"].split("|")
            exact = len(destinations) == 1 and destinations[0] and direct_call(row, destinations[0])
            for index, (push, flag) in enumerate(reversed(pushes), 1):
                if flag:
                    flows.add((at, "argument", destinations[0] if exact else "", f"stack:{index * 4}", push))
            if "ECX" in roots:
                flows.add((at, "register_argument", destinations[0] if exact else "", "ECX:4", ""))
            if mentioned(" ".join(args), roots):
                issue(at, "callable_role", "the returned word itself participates in a computed callee")
            # Do not assume nonvolatile preservation from a convention label.
            # Even volatile copies might be implicit/custom ABI arguments.
            crossed = call_boundary(row, frozenset(roots), pushes) if exact and call_boundary is not None else None
            if crossed is None:
                issue(at, "call_boundary", "live result reaches a call; argument role, register preservation and memory effects require independent callee proof")
                continue
            # The extension can retain/kill exact register identities, never
            # invent one, add a pushed root, or choose a new CFG continuation.
            retained, count, proof = crossed
            if (not set(retained) <= roots or not isinstance(count, int) or
                    not 0 <= count <= len(pushes) or not row["fallthrough"]):
                raise ValueError("invalid independent call-boundary contract")
            roots = set(retained)
            pushes = pushes[:-count] if count else pushes
            crossings[at, tuple(sorted(retained)), count, proof] = dict(
                function=function, callsite=callsite, target=target, anchor=at,
                consumer=destinations[0], retained="|".join(sorted(retained)),
                consumed_words=count, evidence=proof)
            successors = [row["fallthrough"]]
        elif op.startswith("J"):
            targets = list(filter(None, row["targets"].split("|")))
            if ("COMPUTED" in row["flow"] or len(targets) != 1 or len(args) != 1 or
                not re.fullmatch(r"0x[0-9a-fA-F]+", args[0]) or int(args[0], 16) != int(targets[0], 16) or
                (op == "JMP" and row["fallthrough"]) or (op != "JMP" and not row["fallthrough"])):
                issue(at, "open_control_flow", "live result reaches an unresolved/malformed branch")
                continue
            successors = targets + ([row["fallthrough"]] if row["fallthrough"] else [])
        else:
            if row["flow"] != "FALL_THROUGH" or row["targets"] or not row["fallthrough"]:
                issue(at, "open_control_flow", "live result reaches an unsupported continuation")
                continue
            allowed = {"MOV", "MOVSX", "MOVZX", "LEA", "CMP", "TEST", "PUSH", "POP", "XOR", "SUB", "ADD",
                       "OR", "AND", "INC", "DEC", "NEG", "NOT", "NOP"}
            if op not in allowed and not (op == "IMUL" and len(args) in {2, 3}):
                issue(at, "unsupported_instruction", row["instruction"])
                continue
            stop = False
            for index, operand in enumerate(args):
                if "[" not in operand or not mentioned(operand, roots):
                    continue
                memory = MEMORY.fullmatch(operand)
                if op == "LEA" or not memory or memory[2] not in roots:
                    issue(at, "adjusted_or_indexed_root", operand)
                    stop = True
                    continue
                width = access_width(args, index, memory[1])
                if width is None:
                    issue(at, "unknown_access_width", operand)
                    stop = True
                    continue
                kind = "read" if index > 0 or op in {"CMP", "TEST", "PUSH"} else "write" if op == "MOV" else "read_write"
                accesses.add((at, int(memory[3], 0) if memory[3] else 0, width, kind, memory[2]))
            if stop:
                continue
            bare = {PARTIAL.get(a, a) for a in args if a in REGS or a in PARTIAL} & roots
            dest = PARTIAL.get(args[0], args[0]) if args else ""
            self_zero = op in {"XOR", "SUB"} and len(args) == 2 and args[0] == args[1] and args[0] in REGS
            if op in {"CMP", "TEST"} and bare:
                full = all(a not in PARTIAL for a in args)
                null = full and len(args) == 2 and (args[0] == args[1] and op == "TEST" or
                        op == "CMP" and re.fullmatch(NUMBER, args[1]) and int(args[1], 0) == 0)
                equal = full and op == "CMP" and len(args) == 2 and all(a in REGS for a in args)
                # A full word compared with a memory word by an adjacent
                # equality branch is not a scalar/narrow consumer. It also
                # does not type that memory word or prove a pointer domain.
                if full and op == "CMP" and len(args) == 2 and not equal:
                    for index, operand in enumerate(args):
                        memory = MEMORY.fullmatch(operand)
                        following = by_at.get(row["fallthrough"], {})
                        branch_args = operands(following) if following else []
                        if (memory and args[1-index] in roots and access_width(args, index, memory[1]) == 4 and
                                following.get("mnemonic") in {"JZ", "JE", "JNZ", "JNE"} and
                                len(branch_args) == 1 and re.fullmatch(r"0x[0-9a-fA-F]+", branch_args[0]) and
                                re.fullmatch(r"[0-9A-F]{8}", following.get("targets", "")) and
                                int(branch_args[0], 16) == int(following["targets"], 16) and following.get("fallthrough")):
                            equal = True
                if null or equal:
                    tests.add((at, "null" if null else "equality"))
                    next_zero_test = bool(null)
                else:
                    issue(at, "scalar_or_narrow_use", row["instruction"])
            elif op == "PUSH":
                if len(args) != 1 or args[0] in PARTIAL or not (args[0] in REGS or re.fullmatch(NUMBER, args[0])):
                    issue(at, "stack_shape", "unsupported push inside live-result slice")
                    continue
                pushes += ((at, args[0] in roots),)
                if len(pushes) > 32:
                    issue(at, "stack_shape", "unbounded push sequence")
                    continue
            elif op == "POP":
                if any(flag for _, flag in pushes):
                    issue(at, "stack_shape", "pushed result is not an exact outgoing call argument")
                    continue
                pushes = ()
            elif op == "MOV" and len(args) == 2:
                if args[1] in roots and args[0] not in GPRS:
                    issue(at, "storage_escape", "returned word stored outside a standalone full GPR: " + args[0])
                    continue
                if bare and any(a in PARTIAL for a in args):
                    issue(at, "scalar_or_narrow_use", row["instruction"])
            elif (bare - ({dest} if op in {"MOVSX", "MOVZX", "LEA"} else set()) or
                  any(a in PARTIAL and PARTIAL[a] in roots for a in args[1:])) and not self_zero:
                issue(at, "scalar_or_narrow_use", row["instruction"])
            # A memory destination never defines its base. A reload overwrites
            # the old identity even when it uses that identity as its address.
            if dest in REGS and op not in {"CMP", "TEST", "PUSH"}:
                copied = op == "MOV" and len(args) == 2 and args[0] in GPRS and args[1] in roots
                roots.discard(dest)
                if copied:
                    roots.add(dest)
                if dest in {"ESP", "EBP"} and any(flag for _, flag in pushes):
                    issue(at, "stack_shape", "outgoing argument origin invalidated by frame/stack change")
                    continue
            successors = [row["fallthrough"]]
        next_keys = []
        for successor in successors:
            # Only an adjacent exact full-word zero test may cut the null arm.
            # No inference from another register's guessed constant, flags
            # across an intervening instruction, or a nominal pointer type.
            zero_arm = zero_test and (op in {"JZ", "JE"} and successor in row["targets"].split("|") or
                                     op in {"JNZ", "JNE"} and successor == row["fallthrough"])
            if zero_arm:
                terminals.add((successor, "proved_zero"))
            else:
                next_keys.append((successor, frozenset(roots), pushes, next_zero_test))
        graph[key] = next_keys
        pending.extend(next_keys)
    # Detect genuine cycles, not a diamond's repeated state. Cycles preserve a
    # live machine value but do not by themselves prove a terminating consumer.
    indegree = {k: 0 for k in seen}
    for values in graph.values():
        for key in values:
            if key in indegree:
                indegree[key] += 1
    work = deque(k for k, count in indegree.items() if count == 0)
    while work:
        for key in graph.get(work.popleft(), []):
            if key in indegree:
                indegree[key] -= 1
                if indegree[key] == 0:
                    work.append(key)
    cycles = sum(n > 0 for n in indegree.values())
    common = dict(function=function, callsite=callsite, target=target)
    result["accesses"] = [dict(common, anchor=a, offset=o, width=w, access=k, register=r) for a, o, w, k, r in sorted(accesses)]
    result["flows"] = [dict(common, anchor=a, kind=k, consumer=t, storage=s, push=p) for a, k, t, s, p in sorted(flows)]
    result["issues"] = [dict(common, anchor=a, kind=k, reason=d) for a, k, d in sorted(issues)]
    if call_boundary is not None:
        result["call_crossings"] = [crossings[k] for k in sorted(crossings)]
    result.update(dereferences=len(accesses), null_tests=sum(k == "null" for _, k in tests),
                  equality_tests=sum(k == "equality" for _, k in tests),
                  forwarded_calls=sum(k == "argument" for _, k, _, _, _ in flows),
                  return_forwards=sum(k == "return" for _, k, _, _, _ in flows),
                  scalar_uses=sum(k == "scalar_or_narrow_use" for _, k, _ in issues),
                  frontiers=len(issues), cycles=cycles)
    result["status"] = "review" if issues or cycles else "closed_register_slice"
    result["reason"] = ("exact full-register origins only; byte accesses do not prove a semantic type or complete layout; " +
                        ("unresolved consumption/preservation frontiers remain" if issues or cycles else
                         "all inspected paths end in a kill, return forwarding or dead register; interprocedural ABI acceptance remains separate"))
    return result
