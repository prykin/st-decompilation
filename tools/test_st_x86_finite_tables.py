from copy import deepcopy
import unittest
import st_x86_finite_tables as tables
from test_st_x86_forwarding import row


class FiniteTableTests(unittest.TestCase):
    def fixture(self):
        rows = [row("00001000", "CMP EAX,0x2", "00001001"),
                row("00001001", "MOV dword ptr [ESI + 0x8],ECX", "00001002"),
                row("00001002", "JA 0x1100", "00001003", "00001100", "CONDITIONAL_JUMP"),
                row("00001003", "XOR EDX,EDX", "00001004"),
                row("00001004", "MOV DL,byte ptr [EAX + 0x4000]", "00001005"),
                row("00001005", "JMP dword ptr [EDX*0x4 + 0x3000]", "", "00001100|00001110", "COMPUTED_JUMP"),
                row("00001100", "RET", flow="TERMINATOR"), row("00001110", "RET", flow="TERMINATOR")]
        memory = {0x4000: bytes([0, 1, 1]), 0x3000: (0x1100).to_bytes(4, "little") + (0x1110).to_bytes(4, "little")}
        return rows, memory

    def proof(self, rows, memory):
        return tables.derive("00001000", rows, lambda at, size: memory.get(at, b"")[:size])

    def test_unsigned_bound_and_all_selector_values_prove_complete_edges(self):
        rows, memory = self.fixture()
        p, = self.proof(rows, memory)
        self.assertEqual(p["targets"], "00001100|00001110")
        self.assertEqual(p["bound"], 2)
        self.assertEqual(p["selector_hex"], "000101")
        self.assertEqual(p["machine_anchors"], "00001000|00001001|00001002|00001003|00001004|00001005")

    def test_nominal_targets_do_not_replace_guard_or_zero_extend_proof(self):
        for index, text in ((0, "CMP EAX,ECX"), (0, "CMP EAX,0x1000"), (1, "MOV EAX,ECX"),
                            (1, "MOV AL,CL"), (1, "ADD ECX,0x1"), (2, "JG 0x1100"),
                            (3, "XOR DL,DL"), (4, "MOV DH,byte ptr [EAX + 0x4000]"),
                            (5, "JMP dword ptr [EDX*0x8 + 0x3000]")):
            rows, memory = self.fixture()
            rows[index].update(instruction=text, mnemonic=text.split()[0])
            self.assertFalse(self.proof(rows, memory), text)

    def test_no_alternative_entry_may_bypass_guard(self):
        for target in ("00001003", "00001004", "00001005"):
            rows, memory = self.fixture()
            rows.append(row("00002000", "JMP 0x" + target.lower(), "", target, "UNCONDITIONAL_JUMP"))
            self.assertFalse(self.proof(rows, memory))

    def test_truncation_outside_target_or_changed_reference_refuses(self):
        for kind in ("selector_missing", "selector_short", "targets_short", "outside", "reference", "middle"):
            rows, memory = self.fixture()
            if kind == "selector_missing":
                del memory[0x4000]
            elif kind == "selector_short":
                memory[0x4000] = bytes([0, 1])
            elif kind == "targets_short":
                memory[0x3000] = memory[0x3000][:4]
            elif kind == "outside":
                memory[0x3000] = memory[0x3000][:4] + (0x1234).to_bytes(4, "little")
            elif kind == "reference":
                rows[5]["targets"] = "00001100"
            else:
                memory[0x3000] = (0x1101).to_bytes(4, "little") + memory[0x3000][4:]
            self.assertFalse(self.proof(rows, memory), kind)


if __name__ == "__main__":
    unittest.main()
