import unittest
import st_x86_forwarding as x86


def row(at, text, fallthrough="", targets="", flow="FALL_THROUGH"):
    return dict(address=at, instruction=text, mnemonic=text.split()[0], fallthrough=fallthrough, targets=targets, flow=flow)


class ForwardingTests(unittest.TestCase):
    def wrapper(self):
        texts = ["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]", "PUSH EAX",
                 "MOV ECX,dword ptr [ECX + 0xc]", "PUSH ECX", "CALL 0x2000", "ADD ESP,0x8", "POP EBP", "RET 0x4"]
        rows = [row(f"{0x1000+i:08X}", t, f"{0x1001+i:08X}" if i < len(texts)-1 else "") for i, t in enumerate(texts)]
        rows[6].update(targets="00002000", flow="UNCONDITIONAL_CALL")
        return rows

    def test_stack_order_and_receiver_member_are_physical_views(self):
        result = x86.linear_wrapper("00001000", self.wrapper())
        self.assertEqual(result["arguments"], "receiver_member:12|stack:4")
        self.assertEqual(result["caller_cleanup"], 8)
        self.assertIn("domain not inferred", result["return_forwarding"])

    def test_one_computed_reference_does_not_prove_a_direct_wrapper(self):
        rows = self.wrapper()
        rows[6].update(instruction="CALL dword ptr [EAX]", flow="COMPUTED_CALL")
        self.assertIsNone(x86.linear_wrapper("00001000", rows))
        rows[6]["flow"] = "UNCONDITIONAL_CALL"
        self.assertIsNone(x86.linear_wrapper("00001000", rows))

    def test_call_operand_and_reference_target_must_agree(self):
        rows = self.wrapper()
        rows[6]["instruction"] = "CALL 0x3000"
        self.assertIsNone(x86.linear_wrapper("00001000", rows))

    def test_changed_cleanup_or_accumulator_or_non_linear_path_rejected(self):
        for index, text in ((7, "ADD ESP,0x4"), (8, "XOR EAX,EAX"), (2, "ADD EAX,0x8"), (4, "MOV ECX,dword ptr [ECX + EAX]")):
            rows = self.wrapper()
            rows[index].update(instruction=text, mnemonic=text.split()[0])
            self.assertIsNone(x86.linear_wrapper("00001000", rows))
        rows = self.wrapper()
        rows[2]["fallthrough"] = "00001005"
        self.assertIsNone(x86.linear_wrapper("00001000", rows))

    def test_full_eax_constants_on_all_paths(self):
        rows = [row("00001000", "TEST ECX,ECX", "00001001"),
                row("00001001", "JZ 0x1004", "00001002", "00001004", "CONDITIONAL_JUMP"),
                row("00001002", "MOV EAX,0xfffffffc", "00001003"), row("00001003", "RET", flow="TERMINATOR"),
                row("00001004", "XOR EAX,EAX", "00001005"), row("00001005", "RET", flow="TERMINATOR")]
        result = x86.constant_eax_returns("00001000", rows)
        self.assertEqual(result["eax_values"], "00000000|FFFFFFFC")
        rows[4] = row("00001004", "MOV AX,0x0", "00001005")
        self.assertIsNone(x86.constant_eax_returns("00001000", rows))

    def test_store_does_not_define_its_base_register(self):
        rows = [row("00001000", "MOV EAX,0x7", "00001001"), row("00001001", "MOV dword ptr [EAX],ECX", "00001002"),
                row("00001002", "RET", flow="TERMINATOR")]
        self.assertEqual(x86.constant_eax_returns("00001000", rows)["eax_values"], "00000007")

    def test_callee_cleanup_requires_complete_machine_returns(self):
        rows = self.wrapper()
        rows[6]["fallthrough"] = rows[8]["address"]
        del rows[7]
        self.assertIsNone(x86.linear_wrapper("00001000", rows))
        machine = {"00002000": [row("00002000", "RET 0x8", flow="TERMINATOR")]}
        result = x86.linear_wrapper("00001000", rows, machine)
        self.assertEqual(result["caller_cleanup"], 0)
        self.assertEqual(result["callee_cleanup"], 8)
        self.assertEqual(result["callee_return_sites"], "00002000")
        machine["00002000"][0]["instruction"] = "RET 0x4"
        self.assertIsNone(x86.linear_wrapper("00001000", rows, machine))

    def test_ret_cleanup_cannot_ignore_a_branch_or_tail(self):
        rows = [row("00002000", "JZ 0x2002", "00002001", "00002002", "CONDITIONAL_JUMP"),
                row("00002001", "RET 0x8", flow="TERMINATOR"),
                row("00002002", "RET 0x8", flow="TERMINATOR")]
        self.assertEqual(x86.return_cleanup("00002000", rows)["cleanup"], 8)
        for text in ("RET 0x4", "RETF 0x8", "JMP EAX"):
            changed = [dict(r) for r in rows]
            changed[2].update(instruction=text, mnemonic=text.split()[0])
            self.assertIsNone(x86.return_cleanup("00002000", changed))
        self.assertIsNone(x86.return_cleanup("00002000", rows[:-1]))
        self.assertIsNone(x86.return_cleanup("00002000", rows + [rows[1]]))

    def test_cleanup_does_not_use_callee_call_target_as_cfg_successor(self):
        rows = [row("00002000", "CALL 0x9000", "00002001", "00009000", "UNCONDITIONAL_CALL"),
                row("00002001", "RET 0x8", flow="TERMINATOR")]
        self.assertEqual(x86.return_cleanup("00002000", rows)["cleanup"], 8)
        rows[0]["fallthrough"] = ""
        self.assertIsNone(x86.return_cleanup("00002000", rows))

    def test_caller_cleanup_must_not_double_a_callee_cleanup(self):
        machine = {"00002000": [row("00002000", "RET 0x8", flow="TERMINATOR")]}
        self.assertIsNone(x86.linear_wrapper("00001000", self.wrapper(), machine))
        machine["00002000"][0]["instruction"] = "RET"
        self.assertEqual(x86.linear_wrapper("00001000", self.wrapper(), machine)["callee_cleanup"], 0)
        self.assertIsNone(x86.linear_wrapper("00001000", self.wrapper(), {}))

    def test_missing_conditional_edge_does_not_prove_only_the_fallthrough(self):
        rows = [row("00001000", "MOV EAX,0x7", "00001001"),
                row("00001001", "JZ 0x2000", "00001002", "", "CONDITIONAL_JUMP"),
                row("00001002", "RET", flow="TERMINATOR")]
        self.assertIsNone(x86.constant_eax_returns("00001000", rows))

    def test_implicit_defs_calls_fp_and_missing_paths_fail_closed(self):
        for middle in (row("00001001", "MUL ECX", "00001002"), row("00001001", "CDQ", "00001002"),
                       row("00001001", "CALL 0x2000", "00001002", "00002000", "UNCONDITIONAL_CALL"),
                       row("00001001", "FLD1", "00001002"), row("00001001", "JMP 0x3000", "", "00003000", "UNCONDITIONAL_JUMP")):
            rows = [row("00001000", "MOV EAX,0x7", "00001001"), middle, row("00001002", "RET", flow="TERMINATOR")]
            self.assertIsNone(x86.constant_eax_returns("00001000", rows))


if __name__ == "__main__":
    unittest.main()
