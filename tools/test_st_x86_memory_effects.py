import unittest

import st_x86_memory_effects as effects
from test_st_x86_forwarding import row


def code(texts):
    result = []
    for i, text in enumerate(texts):
        at = f"{0x1000 + i:08X}"
        if text.startswith("RET"):
            result.append(row(at, text, flow="TERMINATOR"))
        else:
            result.append(row(at, text, f"{0x1001 + i:08X}"))
    return result


class MemoryEffectsTests(unittest.TestCase):
    def analyze(self, texts):
        return effects.analyze("00001000", code(["PUSH EBP", "MOV EBP,ESP", *texts]))

    def test_same_machine_value_proves_pointer_output_without_nominal_type(self):
        result = self.analyze(["MOV EAX,dword ptr [EBP + 0x8]", "MOV ECX,dword ptr [EBP + 0xc]",
                               "MOV EDX,dword ptr [ECX + 0x8]", "MOV dword ptr [EAX],ECX", "POP EBP", "RET"])
        effect = result["effects"][0]
        self.assertEqual(result["status"], "analyzed")
        self.assertEqual((effect["stack_offset"], effect["width"], effect["domain"]), (4, 4, "pointer_word"))
        self.assertEqual(effect["source"], "parameter:8")
        self.assertEqual(effect["pointer_uses"], "00001004")

    def test_four_byte_write_does_not_prove_pointer_depth(self):
        result = self.analyze(["MOV EAX,dword ptr [EBP + 0x8]", "MOV ECX,dword ptr [EBP + 0xc]",
                               "MOV dword ptr [EAX],ECX", "POP EBP", "RET"])
        self.assertEqual(result["effects"][0]["domain"], "opaque_word")

    def test_later_frame_reset_cannot_recreate_incoming_arguments(self):
        result = self.analyze(["SUB ESP,0x20", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]",
                               "MOV dword ptr [EAX],0x0", "RET"])
        self.assertEqual(result["status"], "review")
        self.assertEqual(result["effects"], [])
        self.assertIn("frame reset", result["reason"])

    def test_branch_back_into_prologue_does_not_preserve_original_frame(self):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "SUB ESP,0x20", "JZ 0x1001", "RET"])
        rows[3].update(targets="00001001", flow="CONDITIONAL_JUMP")
        result = effects.analyze("00001000", rows)
        self.assertEqual(result["status"], "review")
        self.assertIn("reentered", result["reason"])

    def test_store_does_not_kill_its_embedded_base_register(self):
        result = self.analyze(["MOV EAX,dword ptr [EBP + 0x8]", "MOV ECX,dword ptr [EBP + 0xc]",
                               "MOV dword ptr [ECX],0x0", "MOV dword ptr [EAX],ECX", "POP EBP", "RET"])
        self.assertEqual(result["effects"][-1]["domain"], "pointer_word")

    def test_reloaded_field_is_not_same_value_pointer_proof(self):
        result = self.analyze(["MOV EAX,dword ptr [EBP + 0x8]", "MOV EDX,dword ptr [EBP + 0xc]",
                               "MOV ECX,dword ptr [EDX + 0x4]", "CMP dword ptr [ECX + 0x8],0x0",
                               "MOV dword ptr [EAX],0x0", "MOV ECX,dword ptr [EDX + 0x4]",
                               "MOV dword ptr [EAX],ECX", "POP EBP", "RET"])
        self.assertEqual(result["effects"][-1]["domain"], "opaque_word")
        self.assertEqual(result["effects"][-1]["reload_role_witnesses"], "00001004")

    def test_overwritten_incoming_slot_is_not_retyped_as_entry(self):
        result = self.analyze(["MOV dword ptr [EBP + 0x8],ECX", "MOV EAX,dword ptr [EBP + 0x8]",
                               "MOV dword ptr [EAX],0x0", "POP EBP", "RET"])
        self.assertEqual(result["effects"], [])
        partial = self.analyze(["MOV byte ptr [EBP + 0x9],0x0", "MOV EAX,dword ptr [EBP + 0x8]",
                                "MOV dword ptr [EAX],0x0", "POP EBP", "RET"])
        self.assertEqual(partial["effects"], [])

    def test_missing_cfg_edge_and_implicit_definition_fail_closed(self):
        for middle in ["MUL ECX", "CALL EAX", "FLD1", "REP MOVSD"]:
            self.assertEqual(self.analyze([middle, "RET"])["status"], "review")
        rows = code(["PUSH EBP", "MOV EBP,ESP", "JZ 0x2000", "RET"])
        rows[2]["flow"] = "CONDITIONAL_JUMP"
        self.assertEqual(effects.analyze("00001000", rows)["status"], "review")
        rows[2]["targets"] = "00002000"
        self.assertEqual(effects.analyze("00001000", rows)["status"], "review")

    def test_partial_register_write_breaks_exact_value_origin(self):
        result = self.analyze(["MOV EAX,dword ptr [EBP + 0x8]", "MOV ECX,dword ptr [EBP + 0xc]",
                               "MOV EDX,dword ptr [ECX]", "MOV CL,0x1", "MOV dword ptr [EAX],ECX", "RET"])
        self.assertEqual(result["effects"][0]["domain"], "opaque_word")

    def test_join_keeps_disagreeing_value_domains_unknown(self):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]", "JZ 0x1006",
                     "MOV ECX,dword ptr [EBP + 0xc]", "JMP 0x1007", "MOV ECX,0x1",
                     "MOV dword ptr [EAX],ECX", "RET"])
        rows[3].update(targets="00001006", flow="CONDITIONAL_JUMP")
        rows[5].update(targets="00001007", fallthrough="", flow="UNCONDITIONAL_JUMP")
        result = effects.analyze("00001000", rows)
        self.assertEqual(result["effects"][0]["source"], "unknown")

    def test_optional_output_is_not_reported_as_full_write_on_every_return(self):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]", "TEST EAX,EAX",
                     "JZ 0x1006", "MOV dword ptr [EAX],0x0", "RET"])
        rows[4].update(targets="00001006", flow="CONDITIONAL_JUMP")
        self.assertEqual(effects.analyze("00001000", rows)["effects"][0]["write_guarantee"], "conditional_or_path_dependent")

    def test_write_before_branch_is_proven_on_every_return(self):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]",
                     "MOV dword ptr [EAX],0x0", "JZ 0x1006", "RET", "RET"])
        rows[4].update(targets="00001006", flow="CONDITIONAL_JUMP")
        self.assertEqual(effects.analyze("00001000", rows)["effects"][0]["write_guarantee"], "every_return")


if __name__ == "__main__":
    unittest.main()
