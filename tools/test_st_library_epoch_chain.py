from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import st_library_epoch_chain as chain
from sttool.artifacts import write_json
from sttool.snapshot import file_digest


class DeclarationChainTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.scope = Path(self.temp.name)
        self.parent = dict(schema=chain.legacy.SCHEMA, status="accepted_return_only", candidate_program="before",
            signature_transitions={}, returns=[], frozen_controls={"source_views": {"frozen.tsv": "keep"}})
        write_json(self.scope / "accepted_return_epoch.json", self.parent)
        self.data = {k: self.parent.get(k) for k in chain.INHERITED}
        parameter = dict(function="00001000", ordinal="0", status="proposed", proposed_parameter_type="/void *")
        self.data.update(schema=chain.SCHEMA, status="accepted_parameter_transition",
            predecessor_epoch="accepted_return_epoch.json", predecessor_epoch_sha256=file_digest(self.scope / "accepted_return_epoch.json"),
            predecessor_program="before", candidate_program="after", library_abi_accepted=False, windows_provider_accepted=False,
            parameter_transition=[parameter], parameters=[parameter], parameter_signature_transitions={}, signature_transitions={})

    def test_exact_transition_preserves_parent_and_all_frozen_debt(self):
        before = deepcopy(self.data)
        self.assertEqual(chain.ancestry(self.scope, self.data), self.parent)
        self.assertEqual(before, self.data)

    def test_inherited_debt_provider_claim_and_disconnected_program_refuse(self):
        for delta in (dict(frozen_controls={}), dict(returns=[dict(function="00002000")]),
                      dict(predecessor_program="foreign"), dict(candidate_program="before"),
                      dict(library_abi_accepted=True), dict(windows_provider_accepted=True)):
            with self.subTest(delta=delta), self.assertRaises(chain.InventoryError):
                chain.ancestry(self.scope, dict(self.data, **delta))

    def test_parameters_cannot_appear_without_exact_neutral_proposals(self):
        for key, value in (("parameter_transition", []), ("parameters", []),
                          ("parameter_transition", [dict(self.data["parameters"][0], proposed_parameter_type="/GameClass *")]),
                          ("parameter_transition", self.data["parameters"] * 2)):
            with self.subTest(key=key), self.assertRaises(chain.InventoryError):
                chain.ancestry(self.scope, dict(self.data, **{key: value}))

    def test_parent_hash_path_and_cycles_are_checked(self):
        for delta in (dict(predecessor_epoch="../foreign.json"), dict(predecessor_epoch_sha256="0" * 64)):
            with self.assertRaises(chain.InventoryError):
                chain.ancestry(self.scope, dict(self.data, **delta))
        with self.assertRaises(chain.InventoryError):
            chain.ancestry(self.scope, self.data, {self.data["predecessor_epoch_sha256"]})

    def test_signature_composition_requires_exact_shared_boundary(self):
        a = dict(listing_signature="old", decompiler_signature="old", signature_source="ANALYSIS")
        b, c = dict(a, listing_signature="middle"), dict(a, listing_signature="new")
        result = chain.compose_signatures({"00001000": dict(before=a, after=b)}, {"00001000": dict(before=b, after=c)})
        self.assertEqual(result, {"00001000": dict(before=a, after=c)})
        for delta in (dict(before=a, after=c), dict(before=b, after=dict(c, errors=0))):
            with self.assertRaises(chain.InventoryError):
                chain.compose_signatures({"00001000": dict(before=a, after=b)}, {"00001000": delta})

    def test_unproposed_signature_delta_refuses(self):
        signature = {k: "same" for k in chain.legacy.SIGNATURE_KEYS}
        delta = {"00003000": dict(before=signature, after=signature)}
        with self.assertRaises(chain.InventoryError):
            chain.ancestry(self.scope, dict(self.data, parameter_signature_transitions=delta, signature_transitions=delta))

    def test_legacy_reader_remains_the_fallback_until_successor_exists(self):
        with patch.object(chain.legacy, "validated_epoch", return_value="legacy") as checked:
            self.assertEqual(chain.validated_epoch(self.scope, self.scope), "legacy")
            checked.assert_called_once()
        self.assertEqual(chain.epoch_binding(self.scope), file_digest(self.scope / "accepted_return_epoch.json"))


if __name__ == "__main__":
    unittest.main()
