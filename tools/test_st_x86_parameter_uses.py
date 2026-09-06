import unittest

import st_x86_parameter_uses as uses
from test_st_x86_memory_effects import code


def fixture(body):
    return code(["PUSH EBP", "MOV EBP,ESP", *body])


class ParameterUseTests(unittest.TestCase):
    def test_exact_first_parameter_load_and_independent_field_use(self):
        rows = fixture(["PUSH ESI", "MOV ESI,dword ptr [EBP + 0x8]",
                        "MOV EAX,dword ptr [ESI + 0x8]", "POP ESI", "POP EBP", "RET 0x4"])
        r = uses.analyze("00001000", rows, 4)
        self.assertEqual(r["status"], "pointer_use_in_closed_slice")
        self.assertEqual((r["load"], r["register"]), ("00001003", "ESI"))
        self.assertEqual((r["accesses"][0]["offset"], r["accesses"][0]["width"]), (8, 4))
        self.assertEqual(r, uses.analyze("00001000", list(reversed(rows)), 4))

    def test_later_reloaded_parameter_is_not_same_value(self):
        rows = fixture(["MOV EAX,dword ptr [EBP + 0x8]", "MOV EAX,dword ptr [EBP + 0x8]",
                        "MOV ECX,dword ptr [EAX]", "RET"])
        self.assertEqual(uses.analyze("00001000", rows, 4)["dereferences"], 0)

    def test_same_width_copy_and_store_keep_exact_pointer(self):
        rows = fixture(["MOV EAX,dword ptr [EBP + 0x8]", "MOV ECX,EAX",
                        "MOV dword ptr [ECX],0x1", "XOR EAX,EAX", "XOR ECX,ECX", "RET"])
        r = uses.analyze("00001000", rows, 4)
        self.assertEqual(r["status"], "pointer_use_in_closed_slice")
        self.assertEqual(r["accesses"][0]["access"], "write")

    def test_exact_call_boundary_is_not_implicitly_crossed(self):
        rows = fixture(["MOV EAX,dword ptr [EBP + 0x8]", "MOV ECX,dword ptr [EAX]",
                        "PUSH EAX", "CALL 0x3000", "RET"])
        rows[5].update(targets="00003000", flow="UNCONDITIONAL_CALL")
        r = uses.analyze("00001000", rows, 4)
        self.assertEqual(r["status"], "pointer_use_with_frontiers")
        self.assertEqual(r["flows"][0]["storage"], "stack:4")
        self.assertEqual(r["flows"][0]["incoming_storage"], "stack:4")
        self.assertEqual(r["issues"][0]["kind"], "call_boundary")

    def test_preload_unknown_store_or_partial_effect_refuses(self):
        for text in ("MOV dword ptr [EBP + 0x8],ECX", "MOV byte ptr [EBP + 0x9],0x0",
                     "MOV dword ptr [ECX],EDX", "MOV AL,0x0", "LEA EAX,[EBP + 0x8]",
                     "MOV EBP,ESP", "MUL ECX", "MOV EAX,dword ptr [ECX]"):
            with self.subTest(text=text):
                rows = fixture([text, "MOV EAX,dword ptr [EBP + 0x8]", "MOV ECX,dword ptr [EAX]", "RET"])
                r = uses.analyze("00001000", rows, 4)
                self.assertEqual(r["status"], "review")
                self.assertEqual(r["load"], "")

    def test_wrong_frame_join_or_duplicate_row_refuses(self):
        rows = fixture(["MOV EAX,dword ptr [EBP + 0x8]", "MOV ECX,dword ptr [EAX]", "RET"])
        for bad in (rows[1:], rows + [rows[2]], [dict(rows[0], instruction="PUSH EBX"), *rows[1:]]):
            self.assertEqual(uses.analyze("00001000", bad, 4)["load"], "")
        rows.append(dict(rows[-1], address="00009000", mnemonic="JMP", instruction="JMP 0x1002",
                         flow="UNCONDITIONAL_JUMP", targets="00001002", fallthrough=""))
        self.assertEqual(uses.analyze("00001000", rows, 4)["load"], "")

    def test_narrow_or_arithmetic_domain_is_never_hidden(self):
        rows = fixture(["MOV EAX,dword ptr [EBP + 0x8]", "MOV ECX,dword ptr [EAX]", "CMP AL,0x1", "RET"])
        r = uses.analyze("00001000", rows, 4)
        self.assertEqual(r["status"], "pointer_and_scalar_review")
        self.assertEqual(r["scalar_uses"], 1)

    def test_later_parameter_number_and_invalid_storage(self):
        rows = fixture(["SUB ESP,0x20", "MOV EAX,dword ptr [EBP + 0xc]",
                        "MOV EAX,dword ptr [EAX]", "RET"])
        self.assertEqual(uses.analyze("00001000", rows, 8)["dereferences"], 1)
        for slot in (0, 1, 6, -4):
            self.assertEqual(uses.analyze("00001000", rows, slot)["load"], "")


if __name__ == "__main__":
    unittest.main()
