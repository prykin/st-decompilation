from collections import defaultdict
from copy import deepcopy
from types import SimpleNamespace
import unittest

from st_library_epoch_obligations import retained_word_views, InventoryError


class EpochObligationTests(unittest.TestCase):
    def setUp(self):
        self.facts = SimpleNamespace(ins={}, tokens=defaultdict(list))
        self.proof = dict(address="00001000", anchor="00001010", kind="word_alias_argument",
                          proof_id="historical", status="resolved_in_projection_only")
        self.epoch = dict(compiler_control_word_alias_transitions=[self.proof])
        self.facts.ins["00001000", "00001010"] = dict(mnemonic="CALL", instruction="CALL 0x2000",
            operands="0x2000", targets="00002000", flow="UNCONDITIONAL_CALL")
        self.facts.tokens["00001000", 12] = [dict(anchor="00001010", opcode="CALL", node="word", type="/void *")]

    def test_absent_adapter_retains_review_and_actual_callee_without_new_type_proof(self):
        before = deepcopy(self.epoch)
        row, = retained_word_views(self.facts, self.epoch, [])
        self.assertEqual((row["status"], row["automatic_apply"], row["direct_callees"]), ("review", 0, "00002000"))
        self.assertEqual((row["origin"], row["proof_id"]), ("source_representation", "historical"))
        self.assertEqual(self.epoch, before)

    def test_line_changes_do_not_change_review_identity(self):
        first, = retained_word_views(self.facts, self.epoch, [])
        self.facts.tokens["00001000", 20] = self.facts.tokens.pop(("00001000", 12))
        second, = retained_word_views(self.facts, self.epoch, [])
        self.assertEqual(first["id"], second["id"])
        self.assertEqual((first["line"], second["line"]), (12, 20))

    def test_missing_or_ambiguous_markup_retains_machine_only_frontier(self):
        self.facts.tokens["00001000", 13] = self.facts.tokens["00001000", 12]
        for clear in (False, True):
            if clear:
                self.facts.tokens.clear()
            row, = retained_word_views(self.facts, self.epoch, [])
            self.assertEqual((row["line"], row["consumed_storage"], row["observed_domains"]), (0, "", ""))
            self.assertIn("machine-only review", row["reason"])

    def test_changed_or_missing_machine_call_refuses(self):
        self.facts.ins["00001000", "00001010"]["instruction"] = "CALL EAX"
        with self.assertRaises(InventoryError):
            retained_word_views(self.facts, self.epoch, [])
        self.facts.ins.clear()
        with self.assertRaises(InventoryError):
            retained_word_views(self.facts, self.epoch, [])

    def test_active_proof_is_not_duplicated_or_silently_replaced(self):
        active = dict(address="00001000", machine_anchors="00001010", kind="word_alias_argument", proof_id="historical")
        self.assertEqual(retained_word_views(self.facts, self.epoch, [active]), [])
        with self.assertRaises(InventoryError):
            retained_word_views(self.facts, self.epoch, [dict(active, proof_id="other")])

    def test_duplicate_unknown_or_closed_history_refuses(self):
        for proofs in ([self.proof, self.proof], [dict(self.proof, kind="invented")],
                       [dict(self.proof, status="abi_accepted")], [dict(self.proof, proof_id="")]):
            with self.assertRaises(InventoryError):
                retained_word_views(self.facts, dict(compiler_control_word_alias_transitions=proofs), [])

    def test_assignment_anchor_does_not_invent_a_direct_call(self):
        self.proof["kind"] = "word_alias_assignment"
        self.facts.ins["00001000", "00001010"] = dict(mnemonic="LEA", instruction="LEA EAX,[EDI+0x30]", targets="")
        self.facts.tokens["00001000", 12][0]["opcode"] = "PTRSUB"
        row, = retained_word_views(self.facts, self.epoch, [])
        self.assertEqual(row["direct_callees"], "")
        self.assertEqual(row["status"], "review")
        self.assertEqual(retained_word_views(self.facts, None, []), [])


if __name__ == "__main__":
    unittest.main()
