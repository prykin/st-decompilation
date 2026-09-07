import unittest

from st_x86_pointer_calls import PointerCalls, volatile_entry_kill
from st_x86_result_uses import analyze
from test_st_x86_frame_contracts import program, LEAF, RECURSIVE
from test_st_x86_result_uses import fixture


def callee_at(lines, start=0x3000):
    rows = program(lines)
    for r in rows:
        r["address"] = f"{int(r['address'], 16) + start - 0x1000:08X}"
        for k in ("fallthrough", "targets"):
            if r[k]:
                old = r[k]
                r[k] = f"{int(old, 16) + start - 0x1000:08X}"
                if k == "targets":
                    r["instruction"] = r["instruction"].replace("0x" + old.lower(), "0x" + r[k].lower())
    return rows


class PointerCallTests(unittest.TestCase):
    def test_fixed_frame_allocation_does_not_hide_a_volatile_definition(self):
        rows = program(["PUSH EBP", "MOV EBP,ESP", "SUB ESP,0x50",
                        "MOV EAX,dword ptr [EBP + 0x8]", "RET"])
        proof = volatile_entry_kill('00001000', rows, 'EAX')
        self.assertEqual(proof['kill'], rows[3]['address'])
        sibling = program(['SUB ESP,0x50', 'XOR EDI,EDI', 'LEA EDX,[EBP + -0x4c]', 'RET'])
        self.assertEqual(volatile_entry_kill('00001000', sibling, 'EDX')['kill'], sibling[2]['address'])
        for adjustment in ('SUB ESP,EAX', 'SUB SP,0x50', 'SUB ESP,0x80000000',
                           'AND ESP,0xfffffff0', 'PUSH EAX'):
            changed = [dict(r) for r in rows]
            changed[2].update(instruction=adjustment, mnemonic=adjustment.split()[0])
            self.assertIsNone(volatile_entry_kill('00001000', changed, 'EAX'))

    def test_stack_argument_requires_whole_independent_domain(self):
        proofs = PointerCalls({"00003000": callee_at(LEAF)})
        rows = fixture(["PUSH EAX", "CALL 0x00003000", "XOR EAX,EAX", "RET"])
        rows[2].update(flow="UNCONDITIONAL_CALL", targets="00003000")
        run = lambda: analyze("00001000", rows, "00001000", "00002000", call_boundary=proofs.cross)
        self.assertEqual(run()["status"], "review")
        proofs.infer_parameters({("00003000", 4)})
        self.assertEqual(run()["status"], "closed_register_slice")
        self.assertEqual(len(run()["call_crossings"]), 1)
        self.assertIn("stack:4@00001001", run()["call_crossings"][0]["evidence"])
        self.assertEqual(analyze("00001000", rows, "00001000", "00002000")["status"], "review")

    def test_recursive_loop_domain_does_not_assume_termination(self):
        proofs = PointerCalls({"00003000": callee_at(RECURSIVE)})
        result = proofs.infer_parameters({("00003000", 4)})["00003000", 4]
        self.assertGreater(result["cycles"], 0)
        self.assertIn("do not assert termination", result["reason"])

    def test_preserved_register_cannot_hide_an_implicit_input(self):
        body = LEAF[:]; body[4] = "MOV EAX,dword ptr [EDI]"
        proofs = PointerCalls({"00003000": callee_at(body)})
        rows = fixture(["MOV EDI,EAX", "PUSH 0x1", "CALL 0x00003000", "XOR EDI,EDI", "RET"])
        rows[3].update(flow="UNCONDITIONAL_CALL", targets="00003000")
        self.assertEqual(analyze("00001000", rows, "00001000", "00002000", call_boundary=proofs.cross)["status"], "review")

    def test_parameter_reload_scalar_use_escape_and_forwarded_return_refuse(self):
        variants = [LEAF[:5] + ["MOV ECX,dword ptr [EBP + 0x8]"] + LEAF[5:],
                    LEAF[:5] + ["ADD EBX,0x1"] + LEAF[5:],
                    LEAF[:5] + ["MOV dword ptr [EBP + -0x8],EBX"] + LEAF[5:],
                    LEAF[:5] + ["MOV EAX,EBX"] + LEAF[5:]]
        for lines in variants:
            proofs = PointerCalls({"00003000": callee_at(lines)})
            self.assertEqual(proofs.infer_parameters({("00003000", 4)}), {}, lines)

    def test_partial_or_unknown_frame_prevents_composition(self):
        lines = LEAF[:]; lines[4] = "MOV AL,0x1"
        proofs = PointerCalls({"00003000": callee_at(lines)})
        rows = fixture(["PUSH 0x1", "CALL 0x00003000", "RET"])
        rows[2].update(flow="UNCONDITIONAL_CALL", targets="00003000")
        self.assertIsNone(proofs.cross(rows[2], {"EAX"}, (("00001001", False),)))
        self.assertIsNone(proofs.cross(rows[2], {"EDI"}, ()))  # missing outgoing word

    def test_extra_live_push_cannot_be_discarded_as_a_callee_argument(self):
        proofs = PointerCalls({"00003000": callee_at(LEAF)})
        rows = fixture(["CALL 0x00003000", "RET"])
        rows[1].update(flow="UNCONDITIONAL_CALL", targets="00003000")
        self.assertIsNone(proofs.cross(rows[1], {"EDI"}, (("a", True), ("b", False))))

    def test_volatile_dead_input_needs_no_unrelated_callee_return_proof(self):
        rows = callee_at(["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]",
                          "CALL 0x00001000", "RET"])
        proofs = PointerCalls({"00003000": rows})
        caller = fixture(["CALL 0x00003000", "RET"])
        caller[1].update(flow="UNCONDITIONAL_CALL", targets="00003000")
        result = analyze("00001000", caller, "00001000", "00002000", call_boundary=proofs.cross)
        self.assertEqual(result["status"], "closed_register_slice")
        self.assertIn("entry-kill:", result["call_crossings"][0]["evidence"])
        self.assertIsNone(proofs.cross(caller[1], {"EAX"}, (("a", True),)))
        self.assertIsNone(proofs.cross(caller[1], {"EAX", "EDI"}, ()))

    def test_partial_saved_forwarded_and_branched_volatile_input_refuse(self):
        for first in ("MOV AL,0x0", "MOV CL,AL", "PUSH EAX", "MOV ESI,EAX",
                      "MOV dword ptr [EBP + -0x4],EAX", "CALL 0x00001000", "JZ 0x00001002"):
            rows = program([first, "XOR EAX,EAX", "RET"])
            self.assertIsNone(volatile_entry_kill("00001000", rows, "EAX"), first)
        self.assertIsNone(volatile_entry_kill("00001000", program(["XOR EDI,EDI", "RET"]), "EDI"))


if __name__ == "__main__":
    unittest.main()
