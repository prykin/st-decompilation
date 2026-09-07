"""Composition of fresh frame, incoming-register and stack-domain proofs.

This is inspection of exact value domains, not source ABI/type acceptance.
Calls are crossed only with complete independent contracts. A finite closed
state graph may contain loops: domain invariance does not assert termination.
"""
import re

from st_x86_forwarding import operands
from st_x86_result_uses import direct_call, mentioned
from st_x86_parameter_uses import analyze, SLOT
from st_x86_frame_contracts import infer as frame_infer
from st_x86_entry_registers import infer as entry_infer


def volatile_entry_kill(function, rows, register):
    """An unforwarded volatile input dies before any read, save or call.

    Unlike a nonvolatile save/restore proof this needs no return contract:
    the original bits have no remaining machine transport after the kill.
    Only a linear exact entry prefix is admitted; no branch or call can hide
    an alternate consumer. This does not prove cleanup or callee completion.
    """
    if register not in {"EAX", "ECX", "EDX"}:
        return None
    code = {r["address"]: r for r in rows}
    if len(code) != len(rows):
        return None
    at, checked = function, []
    for _ in range(64):
        row = code.get(at)
        if row is None or at in checked:
            return None
        op, args = row["mnemonic"], operands(row)
        if row["flow"] != "FALL_THROUGH" or row["targets"] or not row["fallthrough"]:
            return None
        checked.append(at)
        zero = op in {"XOR", "SUB"} and args == [register, register]
        defined = op in {"MOV", "MOVSX", "MOVZX", "LEA"} and len(args) == 2 and args[0] == register
        if not zero and any(mentioned(a, {register}) for a in (args[1:] if defined else args)):
            return None
        if zero or defined:
            return dict(function=function, register=register, kill=at,
                        checked="|".join(checked), status="proved_untransported_entry_kill",
                        reason="exact linear entry prefix overwrites every input bit before any read/save/call; no return, cleanup or semantic ABI inferred")
        # A fixed stack adjustment does not transport any volatile input.
        # Keep register-dependent sizes, partial ESP writes and unknown
        # arithmetic out of this deliberately prefix-only proof.
        fixed_stack = (op in {"ADD", "SUB"} and len(args) == 2 and args[0] == "ESP" and
                       re.fullmatch(r"0x[0-9a-fA-F]+", args[1]) is not None and
                       0 < int(args[1], 16) <= 0x7fffffff)
        other_zero = (op in {"XOR", "SUB"} and len(args) == 2 and args[0] == args[1] and
                      args[0] in {"EAX", "ECX", "EDX", "EBX", "ESI", "EDI"})
        if op not in {"PUSH", "MOV", "MOVSX", "MOVZX", "LEA", "NOP"} and not fixed_stack and not other_zero:
            return None
        at = row["fallthrough"]
    return None


class PointerCalls:
    def __init__(self, machine):
        self.machine = machine
        self.frames = frame_infer(machine)
        self.inputs = {(r["function"], r["register"]): r
                       for r in entry_infer(machine, self.frames)}
        self.parameters = {}
        self.entry_kills = {}

    def cross(self, row, roots, pushes):
        target = row["targets"]
        if not direct_call(row, target) or row["flow"] != "UNCONDITIONAL_CALL":
            return None
        # When no copy was passed or saved and every live volatile copy dies
        # in the exact entry prefix, this lifetime ends inside the call. No
        # callee cleanup/preservation or later exception behavior is assumed.
        if roots and not any(flag for _, flag in pushes) and roots <= {"EAX", "ECX", "EDX"}:
            kills = [volatile_entry_kill(target, self.machine.get(target, []), r) for r in sorted(roots)]
            if all(kills):
                for proof in kills:
                    self.entry_kills[target, proof["register"]] = proof
                return frozenset(), 0, ";".join("entry-kill:" + target + ":" + p["register"] + "@" + p["kill"] for p in kills)
        frame = self.frames.get(target, {})
        if (frame.get("status") != "proved_frame_contract" or
                any((target, r) not in self.inputs for r in roots)):
            return None
        cleanup = frame["cleanup"]
        if not isinstance(cleanup, int) or cleanup < 0 or cleanup % 4 or cleanup // 4 > len(pushes):
            return None
        count = cleanup // 4
        unconsumed = pushes[:-count] if count else pushes
        if any(flag for _, flag in unconsumed):
            return None
        bindings = []
        for i, (push, flag) in enumerate(reversed(pushes[-count:] if count else ()), 1):
            if not flag:
                continue
            parameter = self.parameters.get((target, i * 4))
            if parameter is None:
                return None
            bindings.append(f"stack:{i * 4}@{push}->load:{parameter['load']}")
        retained = roots & set(frame["preserved"].split("|"))
        proof = ";".join(["frame:" + target,
                          "no-input:" + ",".join(sorted(roots)), *bindings])
        return retained, count, proof

    def parameter(self, function, offset):
        frame = self.frames.get(function, {})
        if frame.get("status") != "proved_frame_contract":
            return None
        rows = self.machine[function]
        result = analyze(function, rows, offset, call_boundary=self.cross)
        if not result["load"] or not result["dereferences"] or result["issues"] or result["flows"]:
            return None
        # The first-load slice is a whole incoming value contract only if no
        # second, partial or address-taking read of that slot exists. EBP/ESP
        # alias/escape paths are independently refused by the frame proof.
        for row in rows:
            for operand in operands(row):
                if "[" not in operand:
                    continue
                if re.search(r"\bESP\b", operand):
                    return None
                match = SLOT.fullmatch(operand)
                if not match:
                    continue
                width = {"byte": 1, "word": 2, "dword": 4}.get(match[1])
                start = int(match[2] or "0", 0)
                if width is None:
                    return None
                if start < offset + 8 and offset + 4 < start + width and row["address"] != result["load"]:
                    return None
        return dict(result, status="proved_pointer_parameter_domain",
                    reason="one exact entry load; complete frame and register-state graph; only address/equality uses with independently proved call crossings; loops do not assert termination; no source pointee or ABI inferred")

    def infer_parameters(self, candidates):
        pending = set(candidates)
        while pending:
            ready = {key: result for key in sorted(pending)
                     if (result := self.parameter(*key)) is not None}
            if not ready:
                break
            self.parameters.update(ready)
            pending.difference_update(ready)
        return self.parameters
