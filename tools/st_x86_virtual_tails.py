"""Exact receiver-preserving indirect tail transfers, not source ABI inference."""
import re

from st_x86_forwarding import operands


def virtual_tail(function, instructions):
    """Recognize only MOV volatile,[ECX]; JMP dword ptr [volatile+slot].

    Neither a generic return declaration nor the target slot's nominal type
    participates. The result describes the transfer and its clobber only;
    the delegated target still owns argument, return and preservation proofs.
    """
    rows = sorted(instructions, key=lambda r: r["address"])
    if len(rows) != 2 or rows[0]["address"] != function:
        return None
    load, jump = rows
    args = operands(load)
    if (load["mnemonic"] != "MOV" or len(args) != 2 or args[0] not in {"EAX", "EDX"} or
            args[1] != "dword ptr [ECX]" or load["flow"] != "FALL_THROUGH" or
            load["targets"] or load["fallthrough"] != jump["address"] or
            int(load["address"], 16) + int(load["length"]) != int(jump["address"], 16)):
        return None
    target = operands(jump)
    memory = re.fullmatch(r"dword ptr \[(EAX|EDX)(?: \+ (0x[0-9a-fA-F]+))?\]", target[0]) if len(target) == 1 else None
    if (jump["mnemonic"] != "JMP" or jump["flow"] != "COMPUTED_JUMP" or
            jump["fallthrough"] or jump["targets"] or not memory or memory[1] != args[0]):
        return None
    offset = int(memory[2], 16) if memory[2] else 0
    if offset % 4 or offset > 0x7fffffff:
        return None
    return dict(function=function, load=load["address"], transfer=jump["address"],
                receiver="ECX:4", vptr_offset=0, slot_offset=offset,
                clobbers=args[0] + ":4", stack_delta=0,
                status="proved_virtual_tail", abi_accepted=False,
                reason="exact unadjusted ECX vptr load and terminal slot jump; arguments, return domain and target preservation remain delegated obligations")
