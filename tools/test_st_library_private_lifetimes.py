from copy import deepcopy
import unittest

import st_library_private_lifetimes as private
import st_link_surface as link
from test_st_x86_forwarding import row


def op(at, kind, output, *inputs):
    return dict(function="00001000", anchor=at, sequence="0", opcode=kind,
                output=output, inputs="|".join(inputs))


class PrivateLifetimeTests(unittest.TestCase):
    def cells(self):
        a, b = "register:0:4@00001010:0", "register:4:4@00001020:0"
        rows = [op("00001010", "LOAD", a, "const:1:4", "stack:4:4"),
                op("00001020", "LOAD", b, "const:1:4", a),
                op("00001030", "STORE", "", "const:1:4", a, "const:0:4"),
                op("00001040", "INT_NOTEQUAL", "unique:1:1@00001040:0", b, "const:0:4")]
        machine = {at: row(at, text) for at, text in (
            ("00001010", "MOV EAX,dword ptr [ECX]"), ("00001020", "MOV EDX,dword ptr [EAX]"),
            ("00001030", "MOV dword ptr [EAX],0x0"))}
        return rows, machine, a, b

    def test_exact_closed_first_word_family(self):
        rows, machine, a, b = self.cells()
        self.assertEqual(private.cell_graph(private.Graph(rows), machine, {4}), {a, b})

    def test_no_geometry_only_partial_or_nonzero_offset_proof(self):
        rows, machine, _, _ = self.cells()
        self.assertFalse(private.cell_graph(private.Graph(rows), machine, set()))
        for text in ("MOV EDX,word ptr [EAX]", "MOV EDX,dword ptr [EAX + 0x4]",
                     "MOV EDX,dword ptr [ESP]", "MOV EDX,dword ptr [EAX + ECX]"):
            changed = dict(machine, **{"00001020": row("00001020", text)})
            self.assertFalse(private.cell_graph(private.Graph(rows), changed, {4}))

    def test_scalar_call_return_and_unproved_join_refused(self):
        rows, machine, a, _ = self.cells()
        for kind, args in (("INT_ADD", [a, "const:4:4"]), ("CALL", ["ram:2000:4", a]),
                           ("RETURN", ["const:0:4", a]),
                           ("MULTIEQUAL", [a, "register:10:4"])):
            changed = rows + [op("00001050", kind, "unique:3:4@00001050:0", *args)]
            self.assertFalse(private.cell_graph(private.Graph(changed), machine, {4}))

    def test_partial_high_transport_and_narrow_zero_refused(self):
        rows, machine, a, _ = self.cells()
        for kind, out, args in (("CAST", "unique:1:2@00001050:0", [a]),
                               ("MULTIEQUAL", "unique:1:4@00001050:0", [a, "const:0:1"]),
                               ("INT_EQUAL", "unique:1:1@00001050:0", [a, "const:0:2"])):
            self.assertFalse(private.cell_graph(private.Graph(rows + [op("00001050", kind, out, *args)]), machine, {4}))
        changed = deepcopy(rows)
        changed[2]["inputs"] = "const:1:4|" + a + "|const:0:1"
        self.assertFalse(private.cell_graph(private.Graph(changed), machine, {4}))

    def test_unrooted_load_cycle_cannot_prove_itself(self):
        rows, machine, _, _ = self.cells()
        x, y = "unique:8:4@00001060:0", "unique:9:4@00001070:0"
        rows += [op("00001060", "LOAD", x, "const:1:4", y), op("00001070", "LOAD", y, "const:1:4", x)]
        machine.update({at: row(at, "MOV EDX,dword ptr [EAX]") for at in ("00001060", "00001070")})
        self.assertFalse(private.cell_graph(private.Graph(rows), machine, {4}))

    def cursors(self):
        a, b, c = "unique:1:4@00001010:0", "unique:2:4@00001020:1", "unique:3:4@00001030:1"
        rows = [op("00001010", "COPY", a, "register:0:4"),
                op("00001020", "LOAD", "unique:10:4@00001020:0", "const:1:4", a),
                op("00001020", "INT_ADD", b, a, "const:4:4"),
                op("00001030", "LOAD", "unique:11:1@00001030:0", "const:1:4", b),
                op("00001030", "INT_ADD", c, b, "const:1:4")]
        machine = {"00001020": row("00001020", "MOVSD.REP ES:EDI,ESI"),
                   "00001030": row("00001030", "MOVSB.REP ES:EDI,ESI")}
        return rows, machine, a, b, c

    def test_paired_rep_is_private_byte_cursor_not_semantic_record(self):
        rows, machine, a, b, c = self.cursors()
        self.assertEqual(private.cursor_graph(private.Graph(rows), machine, {a}), {a, b, c})

    def test_cursor_requires_both_widths_exact_stride_and_raw_rep(self):
        rows, machine, a, _, _ = self.cursors()
        self.assertFalse(private.cursor_graph(private.Graph(rows[:3]), machine, {a}))
        for i, value in ((2, "const:8:4"), (4, "const:2:4")):
            changed = deepcopy(rows)
            changed[i]["inputs"] = changed[i]["inputs"].rsplit("|", 1)[0] + "|" + value
            self.assertFalse(private.cursor_graph(private.Graph(changed), machine, {a}))
        machine["00001020"] = row("00001020", "MOV EAX,dword ptr [ESI]")
        self.assertFalse(private.cursor_graph(private.Graph(rows), machine, {a}))

    def test_cursor_escape_mixed_phi_or_read_write_domain_refused(self):
        rows, machine, a, b, _ = self.cursors()
        for extra in (op("00001040", "CALL", "", "ram:2000:4", b),
                      op("00001040", "MULTIEQUAL", "unique:8:4@00001040:0", b, "register:8:4"),
                      op("00001030", "STORE", "", "const:1:4", b, "const:0:1")):
            self.assertFalse(private.cursor_graph(private.Graph(rows + [extra]), machine, {a}))

    def test_duplicate_ssa_definition_refused(self):
        rows, _, _, _, _ = self.cursors()
        with self.assertRaises(link.InventoryError):
            private.Graph(rows + [rows[0]])

    def test_word_cell_anchor_is_load_not_synthetic_branch_copy(self):
        rows, machine, a, b = self.cells()
        g = private.Graph(rows)
        proved = private.cell_graph(g, machine, {4})
        found = private.physical_anchor(g, machine, {b}, "private_word_cell", proved)
        self.assertEqual(found[:3], ("00001020", "EDX", b))
        changed = dict(machine, **{"00001020": row("00001020", "JNZ 0x1010")})
        self.assertIsNone(private.physical_anchor(g, changed, {b}, "private_word_cell", proved))

    def test_byte_binding_matches_independent_rep_register_role(self):
        rows, machine, a, b, c = self.cursors()
        rows[0] = op("00001010", "LOAD", a, "const:1:4", "register:8:4")
        machine["00001010"] = row("00001010", "MOV ESI,dword ptr [ECX]")
        graph = private.Graph(rows)
        proved = private.cursor_graph(graph, machine, {a})
        self.assertEqual(private.physical_anchor(graph, machine, {b, c}, "private_byte_cursor", proved)[:2],
                         ("00001010", "ESI"))
        machine["00001010"] = row("00001010", "MOV EDI,dword ptr [ECX]")
        self.assertIsNone(private.physical_anchor(graph, machine, {b, c}, "private_byte_cursor", proved))


if __name__ == "__main__":
    unittest.main()
