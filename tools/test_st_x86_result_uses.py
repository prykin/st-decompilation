import unittest

import st_x86_result_uses as uses
from test_st_x86_memory_effects import code


def fixture(texts):
    rows = code(["CALL 0x2000", *texts])
    rows[0].update(flow="UNCONDITIONAL_CALL", targets="00002000")
    return rows


def analyze(rows):
    return uses.analyze("00001000", rows, "00001000", "00002000")


class ResultUseTests(unittest.TestCase):
    def test_exact_copies_and_member_stores_keep_root_but_reload_kills_it(self):
        rows = fixture(["MOV ECX,EAX", "MOV dword ptr [ECX + 0x8],0x1",
                        "MOV EAX,dword ptr [EAX + 0x4]", "XOR ECX,ECX", "RET"])
        r = analyze(rows)
        self.assertEqual(r["status"], "closed_register_slice")
        self.assertEqual([(a["offset"], a["width"], a["access"]) for a in r["accesses"]],
                         [(8, 4, "write"), (4, 4, "read")])
        self.assertEqual(r["return_forwards"], 0)
        self.assertEqual(r, analyze(list(reversed(rows))))

    def test_no_same_location_reload_identity(self):
        rows = fixture(["MOV EAX,dword ptr [EBP + 0x8]", "MOV ECX,dword ptr [EAX]", "RET"])
        self.assertEqual(analyze(rows)["dereferences"], 0)

    def test_null_and_register_equality_are_not_nonnull_pointer_proofs(self):
        r = analyze(fixture(["TEST EAX,EAX", "CMP EAX,ECX", "XOR EAX,EAX", "RET"]))
        self.assertEqual((r["null_tests"], r["equality_tests"], r["dereferences"]), (1, 1, 0))
        self.assertEqual(r["status"], "closed_register_slice")

    def test_full_memory_equality_is_not_a_scalar_use_or_pointer_proof(self):
        for compare in ("CMP dword ptr [ECX],EAX", "CMP EAX,dword ptr [ECX + 0x4]"):
            rows = fixture([compare, "JNZ 0x1004", "NOP", "XOR EAX,EAX", "RET"])
            rows[2].update(flow="CONDITIONAL_JUMP", targets="00001004")
            result = analyze(rows)
            self.assertEqual((result["equality_tests"], result["scalar_uses"], result["dereferences"]), (1, 0, 0))
            self.assertEqual(result["status"], "closed_register_slice")
        for branch in ("JGE 0x1004", "JNZ 0x1005", "NOP"):
            rows = fixture(["CMP EAX,dword ptr [ECX]", branch, "NOP", "XOR EAX,EAX", "RET"])
            rows[2].update(flow="CONDITIONAL_JUMP", targets="00001004")
            self.assertEqual(analyze(rows)["equality_tests"], 0, branch)
        rows = fixture(["CMP AX,word ptr [ECX]", "JNZ 0x1004", "NOP", "XOR EAX,EAX", "RET"])
        rows[2].update(flow="CONDITIONAL_JUMP", targets="00001004")
        self.assertEqual(analyze(rows)["scalar_uses"], 1)

    def test_every_branch_retains_its_own_exact_root(self):
        rows = fixture(["TEST EAX,EAX", "JZ 0x1005", "MOV ECX,EAX", "JMP 0x1006",
                        "MOV ECX,EDX", "MOV EAX,0x0", "MOV EDX,dword ptr [ECX + 0x4]",
                        "XOR ECX,ECX", "RET"])
        rows[2].update(flow="CONDITIONAL_JUMP", targets="00001005")
        rows[4].update(flow="UNCONDITIONAL_JUMP", targets="00001006", fallthrough="")
        r = analyze(rows)
        self.assertEqual(r["dereferences"], 1)
        self.assertEqual(r["cycles"], 0)
        self.assertEqual(r["status"], "closed_register_slice")

    def test_full_width_return_forward_is_not_a_caller_return_type(self):
        r = analyze(fixture(["POP EBP", "RET 0x4"]))
        self.assertEqual(r["return_forwards"], 1)
        self.assertEqual(r["flows"][0]["storage"], "EAX:4")
        self.assertIn("ABI acceptance remains separate", r["reason"])

    def test_exact_outgoing_arg_is_not_proof_of_callee_parameter_domain(self):
        rows = fixture(["PUSH 0x1", "PUSH EAX", "MOV ECX,ESI", "CALL 0x3000", "RET"])
        rows[4].update(flow="UNCONDITIONAL_CALL", targets="00003000")
        r = analyze(rows)
        self.assertEqual(r["status"], "review")
        self.assertEqual(r["flows"][0]["storage"], "stack:4")
        self.assertEqual(r["flows"][0]["push"], "00001002")
        self.assertEqual(r["issues"][0]["kind"], "call_boundary")

    def test_saved_register_across_call_requires_machine_preservation(self):
        rows = fixture(["MOV EDI,EAX", "CALL 0x3000", "MOV ECX,dword ptr [EDI]", "RET"])
        rows[2].update(flow="UNCONDITIONAL_CALL", targets="00003000")
        r = analyze(rows)
        self.assertEqual(r["dereferences"], 0)
        self.assertEqual(r["status"], "review")

    def test_dead_value_does_not_require_unrelated_whole_caller_cfg(self):
        rows = fixture(["XOR EAX,EAX", "JMP EDX"])
        rows[2].update(flow="COMPUTED_JUMP", targets="", fallthrough="")
        self.assertEqual(analyze(rows)["status"], "closed_register_slice")

    def test_live_cycle_not_misreported_as_terminated(self):
        rows = fixture(["MOV ECX,dword ptr [EAX]", "JMP 0x1001"])
        rows[2].update(flow="UNCONDITIONAL_JUMP", targets="00001001", fallthrough="")
        r = analyze(rows)
        self.assertEqual(r["status"], "review")
        self.assertGreater(r["cycles"], 0)

    def test_bad_edges_duplicate_rows_or_nonexact_call_refuse(self):
        rows = fixture(["RET"])
        for bad in (rows + [rows[1]], rows[1:]):
            self.assertEqual(analyze(bad)["status"], "review")
        rows[0]["instruction"] = "CALL EDX"
        self.assertEqual(analyze(rows)["status"], "review")
        rows = fixture(["JZ 0x1003", "XOR EAX,EAX", "RET"])
        rows[1].update(flow="CONDITIONAL_JUMP", targets="00001002")
        self.assertEqual(analyze(rows)["status"], "review")

    def test_invalid_origin_never_invokes_call_contract_or_loses_report_shape(self):
        def forbidden(*args):
            self.fail("invalid root must not consult an extension")
        result = uses.analyze("00001000", [], "00001000", "00002000", call_boundary=forbidden)
        self.assertEqual(result["call_crossings"], [])
        self.assertEqual(result["status"], "review")

    def test_call_extension_cannot_invent_register_identity(self):
        rows = fixture(["CALL 0x3000", "RET"])
        rows[1].update(flow="UNCONDITIONAL_CALL", targets="00003000")
        with self.assertRaisesRegex(ValueError, "invalid independent call-boundary"):
            uses.analyze("00001000", rows, "00001000", "00002000",
                         call_boundary=lambda *args: ({"ESI"}, 0, "invalid"))

    def test_narrow_arithmetic_escape_and_indexed_views_are_not_laundered(self):
        for text in ("CMP AL,0x1", "SHR EAX,0x2", "ADD EAX,0x4", "MOV dword ptr [EBP + -0x4],EAX",
                     "MOV ECX,dword ptr [EAX + EDI*0x4]", "LEA ECX,[EAX + 0x4]"):
            with self.subTest(text=text):
                self.assertEqual(analyze(fixture([text, "RET"]))["status"], "review")

    def test_unrelated_overwrite_is_not_a_scalar_consumer(self):
        for text in ("MOVSX EAX,word ptr [EDX]", "LEA EAX,[EBP + -0x4]", "MOV EAX,ECX"):
            self.assertEqual(analyze(fixture([text, "RET"]))["scalar_uses"], 0)
        self.assertEqual(analyze(fixture(["MOVSX EAX,AL", "RET"]))["scalar_uses"], 1)

    def test_argument_stack_surgery_refuses_instead_of_guessing_slot(self):
        rows = fixture(["PUSH EAX", "SUB ESP,0x4", "CALL 0x3000", "RET"])
        rows[3].update(flow="UNCONDITIONAL_CALL", targets="00003000")
        r = analyze(rows)
        self.assertEqual(r["flows"], [])
        self.assertEqual(r["status"], "review")

    def test_null_arm_does_not_fabricate_live_pointer_across_later_call(self):
        rows = fixture(["TEST EAX,EAX", "JZ 0x1005", "MOV ECX,dword ptr [EAX]",
                        "XOR EAX,EAX", "CALL 0x3000", "RET"])
        rows[2].update(flow="CONDITIONAL_JUMP", targets="00001005")
        rows[5].update(flow="UNCONDITIONAL_CALL", targets="00003000")
        self.assertEqual(analyze(rows)["status"], "closed_register_slice")
        rows[1]["instruction"] = "TEST AL,AL"
        self.assertEqual(analyze(rows)["status"], "review")

    def test_stale_flags_do_not_discharge_null_arm(self):
        rows = fixture(["TEST EAX,EAX", "XOR ECX,ECX", "JZ 0x1005", "XOR EAX,EAX",
                        "CALL 0x3000", "RET"])
        rows[3].update(flow="CONDITIONAL_JUMP", targets="00001005")
        rows[5].update(flow="UNCONDITIONAL_CALL", targets="00003000")
        self.assertEqual(analyze(rows)["status"], "review")


if __name__ == "__main__":
    unittest.main()
