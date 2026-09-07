from copy import deepcopy
import unittest

import st_library_stack_cells as cells
import st_library_private_lifetimes as private
import st_library_parameter_trial as parameters
import st_x86_parameter_domains as domains
from test_st_x86_stack_locations import code


def op(anchor, opcode, output, *inputs):
    return dict(function="00001000", anchor=anchor, sequence="0", opcode=opcode, output=output, inputs="|".join(inputs))


class StackCellTests(unittest.TestCase):
    def fixture(self):
        caller = code(["PUSH EBP", "MOV EBP,ESP", "SUB ESP,0x10", "LEA EAX,[EBP + -0x8]", "PUSH EAX",
            "PUSH ECX", "CALL 0x2000", "LEA EAX,[EBP + -0x8]", "PUSH EAX", "PUSH ECX", "CALL 0x2000",
            "MOV ESP,EBP", "POP EBP", "RET"])
        for i in (6, 10):
            caller[i].update(flow="UNCONDITIONAL_CALL", targets="00002000")
        callee = code(["PUSH EBP", "MOV EBP,ESP", "MOV EAX,dword ptr [EBP + 0xc]", "MOV ECX,dword ptr [EAX]",
            "MOV EDX,dword ptr [ECX]", "POP EBP", "RET 0x8"], 0x2000)
        machine = {"00001000": caller, "00002000": callee}
        nodes = ["unique:1:4@00001003:0", "unique:2:4@00001007:0"]
        high = [op("00001003", "PTRSUB", nodes[0], "register:10:4", "const:fffffff4:4"),
                op("00001006", "CALL", "", "ram:2000:8", "register:8:4", nodes[0]),
                op("00001007", "PTRSUB", nodes[1], "register:10:4", "const:fffffff4:4"),
                op("0000100A", "CALL", "", "ram:2000:8", "register:8:4", nodes[1])]
        contracts = {("00002000", 8): dict(kind="pointer_cell", arguments=2)}
        return machine, high, contracts

    def test_complete_family_of_exact_address_calls(self):
        machine, high, contracts = self.fixture()
        proof = cells.family("00001000", private.Graph(high), machine, -12, contracts, {}, [])
        self.assertEqual(proof["anchors"], "00001003|00001007")
        self.assertEqual(len(proof["calls"].split("|")), 2)

    def test_machine_pointer_cell_contract_not_current_nominal_type(self):
        machine, _, _ = self.fixture()
        proof = domains.analyze("00002000", machine["00002000"], 8)
        proof["pointer_cell_evidence"] = parameters.pointer_cells("00002000", machine["00002000"])[8]
        self.assertEqual(cells.cell_contracts([proof], machine)[("00002000", 8)]["kind"], "pointer_cell")
        for change in ("absent_evidence", "interior", "partial"):
            broken = deepcopy(proof)
            if change == "absent_evidence":
                broken["pointer_cell_evidence"] = ""
            elif change == "interior":
                broken["accesses"][0]["offset"] = 1
            else:
                broken["accesses"][0]["width"] = 2
            self.assertFalse(cells.cell_contracts([broken], machine))

    def test_scalar_dereference_escape_or_mixed_alias_rejects_whole_word(self):
        for extra in (op("00001003", "LOAD", "unique:3:4", "const:1:4", "unique:1:4@00001003:0"),
                      op("00001003", "RETURN", "", "const:0:4", "unique:1:4@00001003:0"),
                      op("00001003", "MULTIEQUAL", "unique:3:4", "unique:1:4@00001003:0", "register:4:4"),
                      op("00001003", "COPY", "unique:3:4", "stack:fffffffffffffff4:4")):
            machine, high, contracts = self.fixture()
            high.append(extra)
            self.assertIsNone(cells.family("00001000", private.Graph(high), machine, -12, contracts, {}, []))

    def test_unknown_callee_wrong_arity_or_stack_word_read_is_not_a_view(self):
        for change in ("target", "arity", "read"):
            machine, high, contracts = self.fixture()
            if change == "target":
                high[1]["inputs"] = high[1]["inputs"].replace("ram:2000", "ram:3000")
            elif change == "arity":
                high[1]["inputs"] += "|const:0:4"
            else:
                machine["00001000"][3].update(instruction="MOV EAX,dword ptr [EBP + -0x8]", mnemonic="MOV")
            self.assertIsNone(cells.family("00001000", private.Graph(high), machine, -12, contracts, {}, []))

    def test_raw_overlap_unknown_esp_and_unmatched_lea_refuse(self):
        for text in ("MOV AX,word ptr [EBP + -0x7]", "MOV EAX,dword ptr [ESP + 0x8]",
                     "LEA EAX,[EBP + -0x7]", "LEA EAX,[EBP + -0x8]", "MOV EAX,dword ptr [EBP + ECX]"):
            machine, high, contracts = self.fixture()
            machine["00001000"] += code([text], 0x1100)
            self.assertIsNone(cells.family("00001000", private.Graph(high), machine, -12, contracts, {}, []), text)

    def test_zero_only_use_family_is_not_pointer_evidence(self):
        machine, high, contracts = self.fixture()
        contracts[("00002000", 8)]["kind"] = "zero_word_only"
        self.assertIsNone(cells.family("00001000", private.Graph(high), machine, -12, contracts, {}, []))

    def test_default_word_proposal_preserves_all_concrete_or_overlapping_storage(self):
        from st_library_private_parameter_trial import encode_variables
        machine, high, _ = self.fixture()
        proof = domains.analyze("00002000", machine["00002000"], 8)
        proof["pointer_cell_evidence"] = parameters.pointer_cells("00002000", machine["00002000"])[8]
        for rows, count in (([["local", "/undefined", "Stack[-0xc]:1", "DEFAULT", "0"]], 1),
                            ([["local", "/uint", "Stack[-0xc]:4", "DEFAULT", "0"]], 0),
                            ([["local", "/undefined", "Stack[-0xc]:1", "USER_DEFINED", "0"]], 0),
                            ([["local", "/undefined", "Stack[-0xc]:1", "IMPORTED", "0"]], 0),
                            ([["local", "/undefined", "Stack[-0xc]:1", "DEFAULT", "1"]], 0),
                            ([["local", "/undefined", "Stack[-0xc]:1", "DEFAULT", "0"],
                              ["neighbor", "/undefined", "Stack[-0xb]:1", "DEFAULT", "0"]], 0)):
            instructions = [dict(r, function=a) for a, rs in machine.items() for r in rs]
            result = cells.derive(instructions, [proof], high,
                [dict(function="00001000", locals=encode_variables(rows))], [], [])
            self.assertEqual(len(result), count)


if __name__ == "__main__":
    unittest.main()
