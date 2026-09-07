import unittest

from st_x86_frame_contracts import prove, infer


def program(lines):
    rows = []
    for index, text in enumerate(lines):
        at = f"{0x1000 + index:08X}"
        op = text.split()[0]
        branch = op.startswith("J")
        rows.append(dict(address=at, mnemonic=op, instruction=text,
            flow="UNCONDITIONAL_CALL" if op == "CALL" else "UNCONDITIONAL_JUMP" if op == "JMP" else
                 "CONDITIONAL_JUMP" if branch else "TERMINATOR" if op == "RET" else "FALL_THROUGH",
            fallthrough="" if op in {"JMP", "RET"} else f"{0x1001 + index:08X}",
            targets=f"{int(text.split()[1], 16):08X}" if branch or op == "CALL" else ""))
    return rows


LEAF = ["PUSH EBP", "MOV EBP,ESP", "PUSH EBX", "MOV EBX,dword ptr [EBP + 0x8]",
        "MOV EAX,dword ptr [EBX]", "POP EBX", "POP EBP", "RET 0x4"]
RECURSIVE = ["PUSH EBP", "MOV EBP,ESP", "PUSH ESI", "MOV ESI,dword ptr [EBP + 0x8]",
             "MOV EAX,dword ptr [ESI]", "TEST EAX,EAX", "JZ 0x0000100b", "PUSH EAX",
             "CALL 0x00001000", "MOV EAX,dword ptr [ESI]", "JMP 0x00001005",
             "POP ESI", "POP EBP", "RET 0x4"]


class FrameContractTests(unittest.TestCase):
    def test_exact_leaf_frame_not_nominal_abi(self):
        result = prove("00001000", program(LEAF))
        self.assertEqual(result["status"], "proved_frame_contract")
        self.assertEqual(result["preserved"], "EBX|ESI|EDI|EBP")
        self.assertEqual(result["cleanup"], 4)
        self.assertNotIn(":EAX", result["entry_reads"])
        self.assertNotIn("return_type", result)

    def test_recursive_preservation_requires_base_and_balanced_each_frame(self):
        result = prove("00001000", program(RECURSIVE))
        self.assertEqual(result["status"], "proved_frame_contract", result)
        self.assertEqual(result["recursive_calls"], "00001008")
        self.assertIn(":ESI", result["stack_restores"])
        changed = RECURSIVE[:]
        changed[6] = "JMP 0x00001007"
        self.assertEqual(prove("00001000", program(changed))["status"], "review")

    def test_changed_saved_word_or_partial_restore_refused(self):
        for text in ("MOV byte ptr [EBP + -0x4],0x0", "MOV dword ptr [EBP + -0x4],EAX",
                     "MOV BX,word ptr [EBP + -0x4]"):
            changed = LEAF[:]
            changed[4] = text
            result = prove("00001000", program(changed))
            # Partial register retype can still be restored by the exact POP;
            # a partial stack overwrite cannot.
            expected = "proved_frame_contract" if text.startswith("MOV BX") else "review"
            self.assertEqual(result["status"], expected, result)
        changed = LEAF[:]; changed[5] = "POP EAX"
        self.assertEqual(prove("00001000", program(changed))["status"], "review")

    def test_external_call_wrong_cleanup_and_escaping_frame_refused(self):
        for text in ("CALL 0x00002000", "CALL dword ptr [EAX]", "LEA EDX,[EBP + -0x4]",
                     "MOV EAX,EBP", "PUSH EBP", "AND ESP,-0x10", "INT3", "MUL EAX"):
            changed = program(RECURSIVE)
            changed[8].update(instruction=text, mnemonic=text.split()[0])
            self.assertEqual(prove("00001000", changed)["status"], "review", text)
        changed = RECURSIVE[:]; changed[-1] = "RET 0x8"
        self.assertEqual(prove("00001000", program(changed))["status"], "review")

    def test_entry_partial_reads_not_hidden_as_kills(self):
        changed = LEAF[:]; changed[4] = "MOV DL,AL"
        result = prove("00001000", program(changed))
        self.assertEqual(result["status"], "proved_frame_contract")
        self.assertIn("00001004:EAX", result["entry_reads"])

    def test_partial_stack_store_cannot_restore_the_full_saved_value(self):
        body = ["PUSH EBP", "MOV EBP,ESP", "PUSH EBX", "MOV word ptr [EBP + -0x2],0x0",
                "MOV [EBP + -0x4],BX", "POP EBX", "POP EBP", "RET"]
        self.assertEqual(prove("00001000", program(body))["status"], "review")

    def test_return_address_store_or_unknown_memory_width_refused(self):
        for text in ("MOV dword ptr [EBP + 0x4],EAX", "MOV byte ptr [EBP + 0x3],0x0",
                     "MOV [EBP + -0x4],0x0"):
            changed = LEAF[:]; changed[4] = text
            self.assertEqual(prove("00001000", program(changed))["status"], "review", text)

    def test_missing_path_and_duplicate_instruction_fail_closed(self):
        rows = program(RECURSIVE)
        self.assertEqual(prove("00001000", rows[:-1])["status"], "review")
        self.assertEqual(prove("00001000", rows + [rows[0]])["status"], "review")
        rows[6]["targets"] = "00001007"
        self.assertEqual(prove("00001000", rows)["status"], "review")

    def test_unchanged_eax_return_is_an_incoming_read(self):
        result = prove("00001000", program(["PUSH EBP", "MOV EBP,ESP", "POP EBP", "RET"]))
        self.assertEqual(result["status"], "proved_frame_contract")
        self.assertIn("00001003:EAX", result["entry_reads"])
        partial = prove("00001000", program(["PUSH EBP", "MOV EBP,ESP", "MOV AL,0x0", "POP EBP", "RET"]))
        self.assertIn("00001002:EAX", partial["entry_reads"])

    def test_external_contract_requires_independent_machine_base(self):
        wrapper = program(["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]",
                           "PUSH EAX", "CALL 0x00001020", "POP EBP", "RET 0x4"])
        leaf = program(LEAF)
        for row in leaf:
            row["address"] = f"{int(row['address'], 16) + 0x20:08X}"
            if row["fallthrough"]:
                row["fallthrough"] = f"{int(row['fallthrough'], 16) + 0x20:08X}"
        result = infer({"00001000": wrapper, "00001020": leaf})
        self.assertEqual([r["status"] for r in result.values()], ["proved_frame_contract"] * 2)
        leaf[4].update(mnemonic="CALL", instruction="CALL 0x00001000", targets="00001000", flow="UNCONDITIONAL_CALL")
        result = infer({"00001000": wrapper, "00001020": leaf})
        self.assertEqual([r["status"] for r in result.values()], ["review"] * 2)


if __name__ == "__main__":
    unittest.main()
