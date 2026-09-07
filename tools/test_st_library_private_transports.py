from copy import deepcopy
import unittest

import st_library_private_transports as transport
from test_st_library_private_lifetimes import op
from test_st_x86_forwarding import row


class PrivateTransportTests(unittest.TestCase):
    def fixture(self):
        root = "unique:1:4@00001000:1"
        rows = [op("00001000", "COPY", root, "ram:8000:4")]
        machine = {
            "00001000": row("00001000", "MOV EAX,[0x00009000]", "00001005", "", "FALL_THROUGH"),
            "00001005": row("00001005", "PUSH EBX", "00001006", "", "FALL_THROUGH"),
            "00001006": row("00001006", "MOV EBX,dword ptr [0x00008000]", "00001010", "", "FALL_THROUGH"),
        }
        for index, offset in enumerate((4, 8, 12)):
            anchor = f"{0x1010 + index * 4:08X}"
            address, value = f"unique:{2 + index * 2:x}:4@{anchor}:0", f"unique:{3 + index * 2:x}:4@{anchor}:1"
            rows.extend([op(anchor, "PTRADD", address, root, f"const:{offset // 2:x}:4", "const:2:4"),
                         op(anchor, "LOAD", value, "const:1:4", address)])
            machine[anchor] = row(anchor, f"MOV EAX,dword ptr [EBX + 0x{offset:x}]")
        blocks = [dict(start="00008000", end="00008FFF", read=True, execute=False)]
        return rows, machine, blocks, root

    def prove(self, rows, machine, blocks):
        graph = transport.Graph(rows)
        return transport.family(graph, machine, graph.rows[0], blocks)

    def test_neutral_fields_not_guessed_pointer_or_signedness(self):
        rows, machine, blocks, _ = self.fixture()
        proof = self.prove(rows, machine, blocks)
        self.assertEqual(proof["status"], "proved_private_transport_span")
        self.assertEqual(proof["fields"], [(4, 4, "neutral_word"), (8, 4, "neutral_word"), (12, 4, "neutral_word")])
        self.assertEqual(proof["extent"], 16)
        self.assertEqual(proof["seeds"][0][1], "00001006")

    def test_entry_hoist_cannot_cross_call_branch_or_memory_assignment(self):
        for replacement in ("CALL 0x00002000", "MOV dword ptr [EAX],ECX", "ADD EAX,0x4", "MOV EAX,EBX"):
            rows, machine, blocks, _ = self.fixture()
            machine["00001000"]["instruction"] = replacement
            machine["00001000"]["mnemonic"] = replacement.split()[0]
            self.assertEqual(self.prove(rows, machine, blocks)["status"], "review")
        rows, machine, blocks, _ = self.fixture()
        machine["00001000"]["targets"] = "00001006"
        self.assertEqual(self.prove(rows, machine, blocks)["status"], "review")

    def test_partial_scaled_indexed_and_overlapping_access_refused(self):
        rows, machine, blocks, _ = self.fixture()
        changed = deepcopy(rows)
        changed[1]["inputs"] = changed[1]["inputs"].replace("const:2:4|const:2:4", "const:2:4|const:4:4")
        self.assertEqual(self.prove(changed, machine, blocks)["status"], "review")
        for value in ("MOV AX,word ptr [EBX + 0x4]", "MOV EAX,dword ptr [EBX + EDX*4]"):
            changed_machine = deepcopy(machine)
            changed_machine["00001010"]["instruction"] = value
            self.assertEqual(self.prove(rows, changed_machine, blocks)["status"], "review")
        changed = deepcopy(rows)
        changed[3]["inputs"] = changed[3]["inputs"].replace("const:4:4", "const:3:4")
        machine["00001014"]["instruction"] = "MOV EAX,dword ptr [EBX + 0x6]"
        self.assertEqual(self.prove(changed, machine, blocks)["status"], "review")

    def test_scalar_return_phi_and_stored_root_refused(self):
        rows, machine, blocks, root = self.fixture()
        for opcode, args in (("RETURN", ["const:0:4", root]), ("INT_MULT", [root, "const:2:4"]),
                             ("MULTIEQUAL", [root, "stack:4:4"]), ("CALLIND", [root]),
                             ("COPY", [root])):
            output = "ram:9000:4@00001030:0" if opcode == "COPY" else "unique:20:4@00001030:0"
            extra = op("00001030", opcode, output, *args)
            self.assertEqual(self.prove(rows + [extra], machine, blocks)["status"], "review")

    def test_calls_keep_exact_existing_boundary_without_semantic_type_inference(self):
        rows, machine, blocks, root = self.fixture()
        rows.append(op("00001030", "CALL", "", "ram:2000:8", root))
        machine["00001030"] = row("00001030", "CALL 0x00002000", "00001035", "00002000", "UNCONDITIONAL_CALL")
        proof = self.prove(rows, machine, blocks)
        self.assertEqual(proof["status"], "proved_private_transport_span")
        self.assertEqual(proof["calls"][0]["operand"], 1)
        machine["00001030"]["targets"] = "00003000"
        self.assertEqual(self.prove(rows, machine, blocks)["status"], "review")

    def test_missing_duplicate_or_code_image_range_refused(self):
        rows, machine, blocks, _ = self.fixture()
        for bad in ([], blocks * 2, [dict(blocks[0], execute=True)], [dict(blocks[0], end="00008002")]):
            self.assertEqual(self.prove(rows, machine, bad)["status"], "review")

    def test_post_call_ram_version_is_not_an_initial_image_word(self):
        rows, machine, blocks, _ = self.fixture()
        rows[0]["inputs"] = "ram:8000:4@00001000:0"
        self.assertEqual(self.prove(rows, machine, blocks)["status"], "review")

    def test_selected_scope_only_and_no_geometry_merge(self):
        rows, machine, blocks, _ = self.fixture()
        instructions = [dict(r, function="00001000") for r in machine.values()]
        high = [dict(r, function="00001000") for r in rows]
        self.assertEqual(transport.derive(instructions, high, blocks, set()), [])
        proof = transport.derive(instructions, high, blocks, {"00001000"})
        self.assertEqual(len(proof), 1)
        self.assertEqual(proof[0]["function"], "00001000")


if __name__ == "__main__":
    unittest.main()
