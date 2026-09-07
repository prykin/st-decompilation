from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import st_library_private_prefix_trial as trial
import st_library_private_prefixes as prefix
import st_link_surface as link
import test_st_library_private_prefixes as fixtures
import test_st_library_private_transports as transport_fixtures
from test_st_library_private_lifetimes import op
from test_st_x86_forwarding import row


class PrefixPlanTests(unittest.TestCase):
    def test_transport_records_are_private_neutral_and_physically_anchored(self):
        fixture = transport_fixtures.PrivateTransportTests()
        rows, machine, blocks, node = fixture.fixture()
        proof = dict(function="00001000", **fixture.prove(rows, machine, blocks))
        tokens = [dict(function="00001000", variable="cursor", node=node, type="/short *")]
        recs, fields, locals_ = trial.records([proof], tokens)
        self.assertEqual(len(recs), 1)
        self.assertEqual(recs[0]["kind"], "image_transport")
        self.assertEqual(recs[0]["name"], "PrivateTransport_00001000_00001006")
        self.assertEqual({f["kind"] for f in fields}, {"neutral_word"})
        self.assertEqual(locals_[0]["binding_anchor"], "00001006")
        self.assertEqual(locals_[0]["kind"], "image_word")
        self.assertEqual(locals_[0]["image"], "00008000")
        self.assertEqual(trial.records([proof, proof], tokens), ([], [], []))

    def fixture(self):
        fixture = fixtures.PrivatePrefixTests()
        rows, machine, blocks, _, cursor, next_ = fixture.fixture()
        alternative = "unique:ab:4@00001034:0"
        rows.append(op("00001034", "LOAD", alternative, "const:1:4", cursor))
        rows[1]["inputs"] += "|" + alternative
        machine["00001034"] = row("00001034", "MOV ESI,dword ptr [ESI]")
        proof = dict(function="00001000", **fixture.prove(rows, machine, blocks))
        tokens = [dict(function="00001000", variable=name, node=node, type="/short *")
                  for name, node in (("cursor", cursor), ("saved", next_), ("cursor", alternative))]
        return proof, tokens

    def test_separate_private_records_not_global_or_geometry_merges(self):
        proof, tokens = self.fixture()
        another = dict(proof, function="00002000")
        recs, fields, locals_ = trial.records([proof, another], tokens + [dict(t, function="00002000") for t in tokens])
        self.assertEqual(len(recs), 2)
        self.assertNotEqual(recs[0]["path"], recs[1]["path"])
        self.assertEqual(len(fields), 6)
        self.assertEqual(len(locals_), 4)
        self.assertEqual({r["kind"] for r in locals_}, {"link_word"})
        self.assertEqual({r["role"] for r in locals_}, {"loop_carried", "saved_link"})
        self.assertTrue(all(r["status"] == "trial_only" for r in recs + locals_))

    def test_nominal_aggregate_and_mixed_lifetime_refused(self):
        proof, tokens = self.fixture()
        changed = [dict(r, type="/NamedClass *") for r in tokens]
        self.assertEqual(trial.records([proof], changed), ([], [], []))
        changed = tokens + [dict(tokens[0], node="stack:4:4")]
        self.assertEqual(trial.records([proof], changed), ([], [], []))

    def test_ambiguous_image_load_or_missing_main_loop_symbol_refused(self):
        proof, tokens = self.fixture()
        changed = deepcopy(proof)
        changed["seeds"].append(changed["seeds"][0])
        self.assertEqual(trial.records([changed], tokens), ([], [], []))
        self.assertEqual(trial.records([proof], [t for t in tokens if t["variable"] == "saved"]), ([], [], []))

    def test_surviving_link_load_may_anchor_a_synthetic_loop_copy(self):
        proof, tokens = self.fixture()
        tokens = [t for t in tokens if t["node"] == proof["phi"] or t["variable"] == "saved"]
        records, _, locals_ = trial.records([proof], tokens)
        self.assertEqual(len(records), 1)
        self.assertEqual(len(locals_), 1)
        self.assertEqual(locals_[0]["role"], "saved_link")

    def test_canonical_retains_machine_offsets_and_consumers_not_ssa_spelling(self):
        proof, _ = self.fixture()
        changed = deepcopy(proof)
        changed["nodes"] = ["new SSA names"]
        changed["phi"] = "other SSA phi"
        self.assertEqual(trial.canonical(proof), trial.canonical(changed))
        changed["accesses"][0]["width"] = 2
        self.assertNotEqual(trial.canonical(proof), trial.canonical(changed))

    def test_duplicate_binding_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "binding.tsv"
            link.write_tsv(path, ["key", "value"], [dict(key="x", value="a"), dict(key="x", value="b")])
            with self.assertRaises(link.InventoryError):
                trial.mapping(path)

    def test_failed_full_export_never_reaches_source_writer_or_compiler(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            candidate = root / "trial"
            state = candidate / "candidate-state/ST.exe"
            state.mkdir(parents=True)
            (state / "program_semantic.sha256").write_text("candidate")
            def rows(path):
                if path.name == "files.tsv":
                    return [dict(path="bound", sha256="digest")]
                if path.name == "abi_regression_report.tsv":
                    return [dict(severity="info")]
                return [dict(key="program_semantic_sha256", value="accepted")]
            with patch.object(trial.link, "read_tsv", side_effect=rows), \
                    patch.object(trial.reference, "check_files"), \
                    patch.object(trial.link, "read_json", return_value=dict(status="failed")), \
                    patch.object(trial.source, "compile_game_controls") as compile_:
                with self.assertRaisesRegex(link.InventoryError, "genuine passed"):
                    trial.verify_source_controls(root, root / "plan", candidate)
                compile_.assert_not_called()

    def test_existing_abi_error_is_not_hidden_by_an_attachment_result(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def rows(path):
                return [dict(severity="error")] if path.name == "abi_regression_report.tsv" else [dict(path="bound", sha256="digest")]
            with patch.object(trial.link, "read_tsv", side_effect=rows), patch.object(trial.reference, "check_files"), \
                    patch.object(trial.source, "compile_game_controls") as compile_:
                with self.assertRaisesRegex(link.InventoryError, "ABI fixture"):
                    trial.verify_source_controls(root, root / "plan", root / "trial")
                compile_.assert_not_called()


if __name__ == "__main__":
    unittest.main()
