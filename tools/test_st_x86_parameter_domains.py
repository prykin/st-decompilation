import unittest

import st_x86_parameter_domains as domains
from test_st_x86_memory_effects import code


class ParameterDomainTests(unittest.TestCase):
    def analyze(self, texts, offset=4):
        return domains.analyze("00001000", code(["PUSH EBP", "MOV EBP,ESP", *texts]), offset)

    def test_address_transfer_is_not_a_scalar_parameter(self):
        r = self.analyze(["MOV EDX,dword ptr [EBP + 0xc]", "MOV EAX,dword ptr [EBP + 0x8]",
                          "MOV dword ptr [EDX],0x0", "MOV dword ptr [EAX],EDX", "POP EBP", "RET 0x8"], 8)
        self.assertEqual(r["status"], "proved_opaque_pointer_domain")
        self.assertEqual(r["domain"], "opaque_address")
        self.assertEqual(len(r["transfers"]), 1)

    def test_load_then_dereference_proves_pointer_storage_not_integer_pointee(self):
        r = self.analyze(["MOV EAX,dword ptr [EBP + 0x8]", "MOV EDX,dword ptr [EAX]",
                          "MOV ECX,dword ptr [EDX]", "MOV EAX,0x0", "POP EBP", "RET 0x4"])
        self.assertEqual(r["domain"], "address_of_pointer_storage")
        plain = self.analyze(["MOV EDX,dword ptr [EBP + 0x8]", "MOV EAX,dword ptr [EDX]", "RET 0x4"])
        self.assertEqual(plain["domain"], "opaque_address")

    def test_partial_or_scalar_lifetime_cannot_be_hidden_by_pointer_use(self):
        for instruction in ("ADD EAX,0x4", "MOV AL,0x1", "CMP EAX,0x7", "PUSH EAX"):
            r = self.analyze(["MOV EAX,dword ptr [EBP + 0x8]", "MOV EDX,dword ptr [EAX]",
                              instruction, "MOV EAX,0x0", "RET 0x4"])
            self.assertEqual(r["status"], "review", instruction)

    def test_slot_reuse_and_possible_alias_reload_refuse(self):
        for write in ("MOV dword ptr [EBP + 0x8],EDX", "MOV byte ptr [EBP + 0x9],DL", "MOV dword ptr [ECX],EDX"):
            r = self.analyze(["MOV EAX,dword ptr [EBP + 0x8]", "MOV EDX,dword ptr [EAX]", write,
                              "MOV ECX,dword ptr [EBP + 0x8]", "MOV EAX,0x0", "RET 0x4"])
            self.assertEqual(r["status"], "review", write)

    def test_scalar_branch_survives_cfg_join(self):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0x8]", "JZ 0x1006",
                     "MOV EDX,dword ptr [EAX]", "JMP 0x1007", "ADD EAX,0x1", "MOV EAX,0x0", "RET 0x4"])
        rows[3].update(targets="00001006", flow="CONDITIONAL_JUMP")
        rows[5].update(targets="00001007", fallthrough="", flow="UNCONDITIONAL_JUMP")
        self.assertEqual(domains.analyze("00001000", rows, 4)["status"], "review")

    def test_memory_destination_does_not_define_its_base(self):
        r = self.analyze(["MOV EDX,dword ptr [EBP + 0x8]", "MOV dword ptr [EDX],0x0",
                          "MOV ECX,dword ptr [EDX + 0x4]", "RET 0x4"])
        self.assertEqual(r["status"], "proved_opaque_pointer_domain")
        self.assertEqual(len(r["accesses"]), 2)

    def test_return_forwarding_is_recorded_without_a_new_return_contract(self):
        r = self.analyze(["MOV EAX,dword ptr [EBP + 0x8]", "MOV ECX,dword ptr [EAX]", "RET 0x4"])
        self.assertEqual(r["status"], "proved_opaque_pointer_domain")
        self.assertEqual(r["forwarded_returns"], ["00001004"])

    def test_calls_and_unknown_effects_remain_review(self):
        for tail in ("CALL EDX", "FLD1", "MUL ECX"):
            r = self.analyze(["MOV EAX,dword ptr [EBP + 0x8]", "MOV ECX,dword ptr [EAX]", tail])
            self.assertEqual(r["status"], "review", tail)

    def test_explicit_multiply_kills_only_its_full_destination(self):
        for op in ("IMUL ECX,EDX", "IMUL ECX,EDX,0x10"):
            r = self.analyze([op, "MOV EAX,dword ptr [EBP + 0x8]",
                              "MOV dword ptr [EAX],0x0", "MOV EAX,0x0", "POP EBP", "RET"])
            self.assertEqual(r["status"], "proved_opaque_pointer_domain", op)
        for op in ("IMUL EAX", "IMUL AX,CX", "IMUL EDX,EAX", "IMUL ECX,EAX,0x10",
                   "IMUL ECX,EDX,EAX"):
            r = self.analyze(["MOV EAX,dword ptr [EBP + 0x8]", op,
                              "MOV dword ptr [EAX],0x0", "MOV EAX,0x0", "POP EBP", "RET"])
            self.assertEqual(r["status"], "review", op)

    def test_isolated_frame_is_reproved_and_does_not_erase_slot_reuse(self):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "MOV dword ptr [EDX],0x0",
                     "MOV EAX,dword ptr [EBP + 0x8]", "MOV dword ptr [EAX],0x0",
                     "MOV EAX,0x0", "POP EBP", "RET"])
        self.assertEqual(domains.analyze("00001000", rows, 4)["status"], "review")
        checked = domains.analyze("00001000", rows, 4, isolated_frame=True)
        self.assertEqual(checked["status"], "proved_opaque_pointer_domain")
        self.assertEqual(checked["frame_contract"]["status"], "proved_frame_contract")
        for instruction in ("MOV dword ptr [EBP + 0x8],0x0", "LEA ECX,[EBP + -0x4]",
                            "MOV EDX,EBP"):
            changed = [dict(r) for r in rows]
            changed[2].update(instruction=instruction, mnemonic=instruction.split()[0])
            self.assertEqual(domains.analyze("00001000", changed, 4, isolated_frame=True)["status"], "review")

    def test_pointer_and_scalar_distinct_redefinitions_are_not_whole_local_typing(self):
        r = self.analyze(["MOV EAX,dword ptr [EBP + 0x8]", "MOV ECX,dword ptr [EAX]",
                          "MOV EAX,0x2", "ADD EAX,0x1", "RET 0x4"])
        self.assertEqual(r["status"], "proved_opaque_pointer_domain")

    def test_loaded_word_cannot_hide_partial_or_scalar_uses(self):
        for op in ("ADD ECX,0x4", "MOV CL,0x1", "CMP ECX,0x10"):
            r = self.analyze(["MOV EDX,dword ptr [EBP + 0x8]", "MOV ECX,dword ptr [EDX]",
                              "MOV EAX,dword ptr [ECX]", op, "RET 0x4"])
            self.assertEqual(r["status"], "review", op)

    def test_reentered_frame_missing_edge_and_budget_fail_closed(self):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "MOV EDX,dword ptr [EBP + 0x8]", "MOV ECX,dword ptr [EDX]",
                     "JNZ 0x1001", "RET 0x4"])
        rows[4].update(targets="00001001", flow="CONDITIONAL_JUMP")
        self.assertEqual(domains.analyze("00001000", rows, 4)["status"], "review")
        rows[4].update(targets="00002000", instruction="JNZ 0x2000")
        self.assertEqual(domains.analyze("00001000", rows, 4)["status"], "review")
        self.assertEqual(domains.analyze("00001000", rows, 4, budget=1)["status"], "review")


if __name__ == "__main__":
    unittest.main()
