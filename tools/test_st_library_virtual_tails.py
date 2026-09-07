import tempfile
import unittest
from pathlib import Path

import st_link_surface as link
from st_library_virtual_tails import dispatch_sites, table_family, results
from test_st_x86_virtual_tails import code


class VirtualTableDiscoveryTests(unittest.TestCase):
    def inputs(self):
        tokens = [dict(function="00004000", line="7", index=str(i), kind=kind, type=typ,
                       opcode=op, anchor=anchor, text=text, field_offset=offset)
                  for i, (kind, typ, op, anchor, text, offset) in enumerate([
                      ("ClangVariableToken", "/Owner *", "PTRSUB", "00004010", "object", "-1"),
                      ("ClangFieldToken", "", "PTRSUB", "00004010", "field0", "0"),
                      ("ClangFieldToken", "", "PTRSUB", "00004012", "field8", "8"),
                      ("ClangOpToken", "", "CALLIND", "00004012", "*", "-1")])]
        components = [dict(path="/Owner", name="field0", offset="0", length="4", type="/Table *"),
                      dict(path="/Table", name="field8", offset="8", length="4", type="/void *")]
        links = [dict(parent="/Owner *", child="/Owner", role="pointee"),
                 dict(parent="/Table *", child="/Table", role="pointee")]
        diagnostics = [dict(address="00004000", line="7", severity="error", kind="non_callable_value")]
        ranges = [dict(address="00002000", length="12", type="/Table"),
                  dict(address="00003000", length="12", type="/OtherTable")]
        return tokens, components, links, diagnostics, ranges

    def test_nominal_path_only_selects_candidates(self):
        rows = dispatch_sites(*self.inputs())
        self.assertEqual(rows[0]["tables"], "00002000")
        self.assertEqual(rows[0]["slot_offset"], 8)
        self.assertIn("only", rows[0]["reason"])
        self.assertNotIn("apply", rows[0])

    def test_ambiguous_pointee_or_member_keeps_refusal(self):
        tokens, components, links, diagnostics, ranges = self.inputs()
        links.append(dict(parent="/Owner *", child="/Foreign", role="pointee"))
        self.assertEqual(dispatch_sites(tokens, components, links, diagnostics, ranges)[0]["tables"], "")
        tokens, components, links, diagnostics, ranges = self.inputs()
        components.append(dict(components[0]))
        self.assertEqual(dispatch_sites(tokens, components, links, diagnostics, ranges)[0]["tables"], "")

    def family(self):
        args = self.inputs()
        sites, ranges = dispatch_sites(*args), args[-1]
        refs = [dict(**{"from": cell, "to": target}, kind="DATA") for cell, target in
                (("00002004", "00001200"), ("00002008", "00001100"),
                 ("00003004", "00001300"), ("00003008", "00001100"))]
        edges = [dict(source="fn:00001100", target="fn:00001000", kind="thunk")]
        nodes = {"fn:" + at: dict(address=at) for at in ("00001000", "00001100", "00001200", "00001300")}
        return sites, ranges, refs, edges, nodes

    def test_shared_exact_target_discovers_other_table_not_similar_name(self):
        cells = table_family(*self.family())
        self.assertEqual(len(cells), 4)
        self.assertEqual({c["table"] for c in cells}, {"00002000", "00003000"})
        self.assertEqual(cells[1]["chain"], "00001100|00001000")

    def test_conflicting_references_cycles_and_out_of_range_targets_refused(self):
        sites, ranges, refs, edges, nodes = self.family()
        refs.append(dict(**{"from": "00002008", "to": "00001300"}, kind="DATA"))
        self.assertEqual(table_family(sites, ranges, refs, edges, nodes), [])
        sites, ranges, refs, edges, nodes = self.family()
        edges.append(dict(source="fn:00001000", target="fn:00001100", kind="thunk"))
        self.assertEqual(table_family(sites, ranges, refs, edges, nodes), [])
        sites, ranges, refs, edges, nodes = self.family()
        ranges[1]["length"] = "10"
        self.assertEqual({c["table"] for c in table_family(sites, ranges, refs, edges, nodes)}, {"00002000"})

    def test_fresh_machine_chain_is_required_and_never_accepts_void(self):
        cells = table_family(*self.family())
        body = [dict(function="00001000", **r) for r in code()]
        body += [dict(function="00001100", address="00001100", length="5", mnemonic="JMP",
                      instruction="JMP 0x00001000", flow="UNCONDITIONAL_JUMP", fallthrough="", targets="00001000")]
        for at in ("00001200", "00001300"):
            body.append(dict(function=at, address=at, length="1", mnemonic="RET", instruction="RET",
                             flow="TERMINATOR", fallthrough="", targets=""))
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            link.write_tsv(root / "instructions.tsv", list(body[0]), body)
            raw = [dict(function="00001100", address="00001100", sequence="0",
                        pcode=" ---  BRANCH (ram, 0x1000, 4)")]
            link.write_tsv(root / "pcode.tsv", list(raw[0]), raw)
            tails, families = results(root, cells)
            self.assertEqual(len(tails), 1)
            self.assertEqual(len(families), 2)
            self.assertTrue(all(f["exact_unadjusted_aliases"] and f["cleanup"] == 0 for f in families))
            self.assertTrue(all(f["status"] == "review" and "return consumption" in f["reason"] for f in families))
            body[2]["flow"] = "CALL_TERMINATOR"
            link.write_tsv(root / "instructions.tsv", list(body[0]), body)
            self.assertEqual(results(root, cells), (tails, families))
            for changed in ([], [dict(raw[0], pcode=" ---  CALL (ram, 0x1000, 4)")],
                            [dict(raw[0], pcode=" ---  BRANCH (ram, 0x1400, 4)")],
                            [*raw, dict(raw[0], sequence="1")]):
                link.write_tsv(root / "pcode.tsv", list(raw[0]), changed)
                self.assertTrue(all(not f["exact_unadjusted_aliases"] for f in results(root, cells)[1]))
            link.write_tsv(root / "pcode.tsv", list(raw[0]), raw)
            body[2]["instruction"] = "JMP 0x00001400"
            link.write_tsv(root / "instructions.tsv", list(body[0]), body)
            _, families = results(root, cells)
            self.assertTrue(all(not f["exact_unadjusted_aliases"] and f["cleanup"] == "" for f in families))


if __name__ == "__main__":
    unittest.main()
