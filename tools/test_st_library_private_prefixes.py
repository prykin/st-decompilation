from copy import deepcopy
import unittest

import st_library_private_prefixes as prefix
from test_st_library_private_lifetimes import op
from test_st_x86_forwarding import row


class PrivatePrefixTests(unittest.TestCase):
    def fixture(self):
        seed, cursor, link = ("unique:1:4@00001002:1", "unique:2:4@00001010:2", "unique:3:4@00001030:3")
        a, b = "unique:4:4@00001020:4", "unique:5:4@00001025:5"
        rows = [op("00001002", "COPY", seed, "ram:8000:4@00000FF0:0"),
                op("00001010", "MULTIEQUAL", cursor, seed, link),
                op("00001020", "PTRADD", "unique:6:4@00001020:6", cursor, "const:1a:4", "const:2:4"),
                op("00001020", "LOAD", a, "const:1:4", "unique:6:4@00001020:6"),
                op("00001021", "INT_SLESS", "unique:7:1@00001021:7", a, "const:0:4"),
                op("00001025", "INT_ADD", "unique:8:4@00001025:8", cursor, "const:38:4"),
                op("00001025", "LOAD", b, "const:1:4", "unique:8:4@00001025:8"),
                op("00001026", "INT_SLESSEQUAL", "unique:9:1@00001026:9", b, "const:a:4"),
                op("00001030", "LOAD", link, "const:1:4", cursor),
                op("00001031", "INT_NOTEQUAL", "unique:a:1@00001031:10", link, "const:0:4")]
        machine = {at: row(at, text, following, targets, flow) for at, text, following, targets, flow in (
            ("00001000", "MOV ESI,dword ptr [0x00008000]", "00001001", "", "FALL_THROUGH"),
            ("00001001", "TEST ESI,ESI", "00001002", "", "FALL_THROUGH"),
            ("00001002", "JZ 0x00001040", "00001010", "00001040", "CONDITIONAL_JUMP"),
            ("00001020", "MOV EAX,dword ptr [ESI + 0x34]", "00001021", "", "FALL_THROUGH"),
            ("00001021", "TEST EAX,EAX", "00001022", "", "FALL_THROUGH"),
            ("00001022", "JL 0x00001040", "00001025", "00001040", "CONDITIONAL_JUMP"),
            ("00001025", "MOV EDX,dword ptr [ESI + 0x38]", "00001026", "", "FALL_THROUGH"),
            ("00001026", "CMP EDX,0xa", "00001027", "", "FALL_THROUGH"),
            ("00001027", "JLE 0x00001040", "00001030", "00001040", "CONDITIONAL_JUMP"),
            ("00001030", "MOV ESI,dword ptr [ESI]", "00001031", "", "FALL_THROUGH"))}
        blocks = [dict(start="00008000", end="00008FFF", read=True, write=True, execute=False)]
        return rows, machine, blocks, seed, cursor, link

    def prove(self, rows, machine, blocks):
        return prefix.family(prefix.Graph(rows), machine, rows[1], blocks)

    def test_private_recursive_prefix_from_exact_image_load_and_signed_accesses(self):
        rows, machine, blocks, *_ = self.fixture()
        proof = self.prove(rows, machine, blocks)
        self.assertEqual(proof["status"], "proved_private_prefix_shape")
        self.assertEqual(proof["fields"], [(0, 4, "link"), (52, 4, "signed_word"), (56, 4, "signed_word")])
        self.assertEqual(proof["extent"], 60)
        self.assertEqual(proof["image"], "00008000")

    def test_name_or_pointee_scale_is_not_a_geometry_proof(self):
        rows, machine, blocks, *_ = self.fixture()
        for tail in ("const:1a:4|const:4:4", "register:0:4|const:2:4"):
            changed = deepcopy(rows)
            changed[2]["inputs"] = changed[2]["inputs"].split("|")[0] + "|" + tail
            self.assertEqual(self.prove(changed, machine, blocks)["status"], "review")

    def test_partial_link_and_adjusted_recursion_refused(self):
        rows, machine, blocks, *_ = self.fixture()
        for text in ("MOV ESI,word ptr [ESI]", "MOV ESI,dword ptr [ESI + 4]", "MOV ESI,dword ptr [ESP]"):
            changed = dict(machine, **{"00001030": row("00001030", text)})
            self.assertEqual(self.prove(rows, changed, blocks)["status"], "review")

    def test_scalar_and_indirect_call_escapes_refused(self):
        rows, machine, blocks, _, cursor, _ = self.fixture()
        for kind, args in (("RETURN", ["const:0:4", cursor]), ("CALLIND", [cursor]),
                           ("INT_MULT", [cursor, "const:4:4"]), ("SUBPIECE", [cursor, "const:0:4"]),
                           ("MULTIEQUAL", [cursor, "stack:4:4"])):
            extra = op("00001035", kind, "unique:b:4@00001035:11", *args)
            self.assertEqual(self.prove(rows + [extra], machine, blocks)["status"], "review")

    def test_foreign_root_and_ram_effect_are_not_transparent_lifetimes(self):
        rows, machine, blocks, _, cursor, _ = self.fixture()
        for extra in ("stack:4:4", "ram:9000:4", "register:0:4"):
            changed = deepcopy(rows)
            changed[1]["inputs"] += "|" + extra
            self.assertEqual(self.prove(changed, machine, blocks)["status"], "review")
        changed = rows + [op("00001035", "INDIRECT", "ram:8000:4@00001035:11", cursor, "const:1:4")]
        self.assertEqual(self.prove(changed, machine, blocks)["status"], "review")

    def test_machine_global_anchor_and_complete_image_word_required(self):
        rows, machine, blocks, *_ = self.fixture()
        for replacement in ("CALL 0x00002000", "TEST EAX,EAX"):
            changed = dict(machine, **{"00001001": row("00001001", replacement, "00001002")})
            self.assertEqual(self.prove(rows, changed, blocks)["status"], "review")
        for bad in ([dict(blocks[0], execute=True)], [dict(blocks[0], end="00008002")], blocks * 2):
            self.assertEqual(self.prove(rows, machine, bad)["status"], "review")

    def test_exact_direct_call_is_retained_as_unaccepted_boundary(self):
        rows, machine, blocks, _, cursor, _ = self.fixture()
        rows += [op("00001035", "CALL", "", "ram:2000:8", cursor)]
        machine["00001035"] = row("00001035", "CALL 0x00002000", "00001040", "00002000", "UNCONDITIONAL_CALL")
        proof = self.prove(rows, machine, blocks)
        self.assertEqual(proof["status"], "proved_private_prefix_shape")
        self.assertEqual(proof["calls"][0]["operand"], 1)
        self.assertIn("not inferred", proof["calls"][0]["reason"])
        machine["00001035"]["instruction"] = "CALL 0x00003000"
        self.assertEqual(self.prove(rows, machine, blocks)["status"], "review")

    def test_signedness_requires_all_uses_and_physical_flags_consumer(self):
        rows, machine, blocks, *_ = self.fixture()
        for extra in (op("00001035", "FLOAT_INT2FLOAT", "unique:11:8@00001035:0", rows[3]["output"]),
                      op("00001035", "LOAD", "unique:11:4@00001035:0", "const:1:4", rows[3]["output"])):
            self.assertEqual(self.prove(rows + [extra], machine, blocks)["status"], "review")
        machine["00001022"]["mnemonic"] = "JB"
        self.assertEqual(self.prove(rows, machine, blocks)["status"], "review")

    def test_high_flags_anchor_at_jcc_is_exact_adjacent_proof(self):
        rows, machine, blocks, *_ = self.fixture()
        rows[4]["anchor"] = "00001022"
        self.assertEqual(self.prove(rows, machine, blocks)["status"], "proved_private_prefix_shape")
        machine["00001021"]["instruction"] = "TEST AX,AX"
        self.assertEqual(self.prove(rows, machine, blocks)["status"], "review")

    def test_signed_comparison_cannot_borrow_an_unrelated_register_definition(self):
        rows, machine, blocks, *_ = self.fixture()
        machine["00001021"]["instruction"] = "TEST ECX,ECX"
        self.assertEqual(self.prove(rows, machine, blocks)["status"], "review")
        rows, machine, blocks, *_ = self.fixture()
        machine["00001020"]["fallthrough"] = "000010F0"
        machine["000010F0"] = row("000010F0", "MOV AX,0x0", "00001021")
        self.assertEqual(self.prove(rows, machine, blocks)["status"], "review")

    def test_full_register_copy_is_allowed_but_unknown_call_does_not_preserve_it(self):
        rows, machine, blocks, *_ = self.fixture()
        machine["00001020"]["fallthrough"] = "000010F0"
        machine["000010F0"] = row("000010F0", "MOV ECX,EAX", "00001021")
        machine["00001021"]["instruction"] = "TEST ECX,ECX"
        self.assertEqual(self.prove(rows, machine, blocks)["status"], "proved_private_prefix_shape")
        machine["000010F0"] = row("000010F0", "CALL 0x00002000", "00001021", "00002000", "UNCONDITIONAL_CALL")
        self.assertEqual(self.prove(rows, machine, blocks)["status"], "review")

    def test_overlap_and_partial_storage_refused(self):
        rows, machine, blocks, *_ = self.fixture()
        rows[5]["inputs"] = rows[5]["inputs"].replace("const:38:4", "const:36:4")
        machine["00001025"]["instruction"] = "MOV EDX,dword ptr [ESI + 0x36]"
        self.assertEqual(self.prove(rows, machine, blocks)["status"], "review")


if __name__ == "__main__":
    unittest.main()
