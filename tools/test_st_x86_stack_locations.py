from copy import deepcopy
import unittest

import st_x86_stack_locations as stack
from test_st_x86_forwarding import row


def code(texts, start=0x1000):
    return [row(f"{start+i:08X}", text, f"{start+i+1:08X}" if i+1 < len(texts) else "",
                flow="TERMINATOR" if text.startswith("RET") else "FALL_THROUGH") for i, text in enumerate(texts)]


class StackLocationTests(unittest.TestCase):
    def fixture(self):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "SUB ESP,0x20", "CALL 0x3000",
                     "LEA EAX,[EBP + -0x8]", "PUSH EAX", "LEA EDX,[EBP + -0xc]", "PUSH EDX",
                     "MOV dword ptr [EBP + -0x10],EDX", "CALL 0x2000", "MOV ESP,EBP", "POP EBP", "RET"])
        rows[3].update(targets="00003000", flow="UNCONDITIONAL_CALL")
        rows[9].update(targets="00002000", flow="UNCONDITIONAL_CALL")
        machine = {"00003000": code(["PUSH ESI", "MOV EAX,dword ptr [ESP + 0x8]", "POP ESI", "RET"], 0x3000),
                   "00002000": code(["RET 0x8"], 0x2000)}
        return rows, machine

    def test_exact_frame_and_balanced_leaf_call(self):
        rows, machine = self.fixture()
        summary = stack.leaf_stack_contract("00003000", machine["00003000"])
        self.assertEqual(summary["cleanup"], 0)
        self.assertTrue(summary["ebp_preserved"])
        points = stack.locations("00001000", rows, {"00003000": summary})
        self.assertEqual(points["00001009"], (-44, -4))
        self.assertEqual(points["0000100A"], (None, None))

    def test_nonalias_local_spill_does_not_hide_the_address_push(self):
        rows, machine = self.fixture()
        before = deepcopy(rows)
        found, stores = stack.address_argument("00001000", rows, "00001009", "00002000", 8, machine)
        self.assertEqual(found["kind"], "stack_address")
        self.assertEqual((found["anchor"], found["offset"]), ("00001004", "-8"))
        self.assertEqual(stores, [dict(anchor="00001008", instruction="MOV dword ptr [EBP + -0x10],EDX",
            stack_start=-20, width=4, outgoing_start=-44, outgoing_end=-36)])
        self.assertEqual(rows, before)

    def test_overlapping_partial_indexed_or_esp_stores_remain_unknown(self):
        for text in ("MOV dword ptr [EBP + -0x24],EDX", "MOV word ptr [EBP + -0x25],DX",
                     "MOV byte ptr [EBP + -0x21],DL", "MOV dword ptr [ESP + 0x4],EDX",
                     "MOV dword ptr [EBP + EAX],EDX"):
            rows, machine = self.fixture()
            rows[8]["instruction"] = text
            found, stores = stack.address_argument("00001000", rows, "00001009", "00002000", 8, machine)
            self.assertEqual((found["kind"], stores), ("unknown", []), text)

    def test_unknown_call_or_unproved_callee_frame_is_not_a_stack_delta(self):
        for change in ("missing", "frame_write", "unbalanced", "nested"):
            rows, machine = self.fixture()
            if change == "missing":
                del machine["00003000"]
            elif change == "frame_write":
                machine["00003000"] = code(["MOV EBP,EAX", "RET"], 0x3000)
            elif change == "unbalanced":
                machine["00003000"] = code(["PUSH ESI", "RET"], 0x3000)
            else:
                machine["00003000"] = code(["CALL 0x4000", "RET"], 0x3000)
                machine["00003000"][0].update(targets="00004000", flow="UNCONDITIONAL_CALL")
            found, stores = stack.address_argument("00001000", rows, "00001009", "00002000", 8, machine)
            self.assertEqual((found["kind"], stores), ("unknown", []), change)

    def test_conflicting_join_kills_exact_stack_coordinate(self):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "TEST EAX,EAX", "JZ 0x1006", "PUSH EAX", "JMP 0x1007",
                     "NOP", "RET"])
        rows[3].update(targets="00001006", flow="CONDITIONAL_JUMP")
        rows[5].update(targets="00001007", flow="UNCONDITIONAL_JUMP", fallthrough="")
        self.assertEqual(stack.locations("00001000", rows)["00001007"], (None, -4))
        rows[5]["targets"] = "00001008"
        self.assertEqual(stack.locations("00001000", rows), {})

    def test_partial_stack_definitions_and_implicit_effects_fail_closed(self):
        for text in ("MOV SP,AX", "XCHG EAX,ESP", "ENTER 0x8,0x0", "PUSH AX"):
            rows = code([text, "RET"])
            self.assertIsNone(stack.leaf_stack_contract("00001000", rows), text)

    def test_contents_of_a_loaded_stack_word_are_not_address_proof(self):
        rows, machine = self.fixture()
        rows[4].update(instruction="MOV EAX,dword ptr [EBP + -0x8]", mnemonic="MOV")
        found, stores = stack.address_argument("00001000", rows, "00001009", "00002000", 8, machine)
        self.assertEqual((found["kind"], stores), ("unknown", []))

    def test_leaf_memory_base_is_not_a_register_write(self):
        rows = code(["MOV dword ptr [EBP + 0x8],EAX", "MOV dword ptr [ESP + 0x4],EBP", "RET"])
        self.assertIsNotNone(stack.leaf_stack_contract("00001000", rows))

    def test_exact_image_store_is_not_a_stack_argument_redefinition(self):
        rows, machine = self.fixture()
        rows[8]["instruction"] = "MOV [0x8000],EDX"
        blocks = [dict(start="00008000", end="00008FFF", write=True, execute=False)]
        found, stores = stack.address_argument("00001000", rows, "00001009", "00002000", 8, machine, image_blocks=blocks)
        self.assertEqual((found["kind"], found["offset"]), ("stack_address", "-8"))
        self.assertEqual((stores[0]["image_start"], stores[0]["width"]), (0x8000, 4))
        for bad in ([], [dict(blocks[0], write=False)], [dict(blocks[0], execute=True)],
                    [dict(blocks[0], end="00008002")], blocks * 2):
            self.assertEqual(stack.address_argument("00001000", rows, "00001009", "00002000", 8,
                machine, image_blocks=bad)[0]["kind"], "unknown")
        rows[8]["instruction"] = "MOV [EAX + 0x8000],EDX"
        self.assertIsNone(stack.image_store(rows[8], blocks))

    def test_closed_recursive_frame_proves_cleanup_not_a_return_type(self):
        rows = code(["PUSH EBP", "MOV EBP,ESP", "TEST EAX,EAX", "JZ 0x1007", "PUSH EAX",
                     "CALL 0x1000", "NOP", "POP EBP", "RET 0x4"])
        rows[3].update(targets="00001007", flow="CONDITIONAL_JUMP")
        rows[5].update(targets="00001000", flow="UNCONDITIONAL_CALL")
        proof = stack.frame_stack_contracts({"00001000": rows})
        self.assertEqual(proof["00001000"]["cleanup"], 4)
        self.assertNotIn("return_type", proof["00001000"])
        for index, text in ((4, "NOP"), (6, "MOV dword ptr [EBP],EAX"),
                            (6, "MOV BP,AX"), (7, "POP EAX")):
            broken = deepcopy(rows)
            broken[index].update(instruction=text, mnemonic=text.split()[0])
            self.assertNotIn("00001000", stack.frame_stack_contracts({"00001000": broken}))
        rows[5].update(instruction="CALL 0x2000", targets="00002000")
        self.assertNotIn("00001000", stack.frame_stack_contracts({"00001000": rows}))

    def test_only_exact_preverified_trap_continuation_is_accepted(self):
        rows = code(["INT3", "RET"])
        rows[0].update(flow="COMPUTED_JUMP", fallthrough="", bytes="cc")
        self.assertEqual(stack.locations("00001000", rows), {})
        self.assertEqual(stack.locations("00001000", rows, continuations={"00001000": "00001001"})["00001001"], (0, None))
        self.assertEqual(stack.locations("00001000", rows, continuations={"00001000": "00001002"}), {})
        rows[0]["bytes"] = "90"
        self.assertEqual(stack.locations("00001000", rows, continuations={"00001000": "00001001"}), {})


if __name__ == "__main__":
    unittest.main()
