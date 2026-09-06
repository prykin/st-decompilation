import copy
import unittest

import st_library_diagnostic_views as diagnostic
import st_library_stack_views as stack
from st_source_tree import code_mask
import test_st_library_stack_views as fixtures


class CarrierDiagnosticTests(unittest.TestCase):
    def fixture(self):
        facts, body = fixtures.StackViewTests().fixture()
        proofs = stack.generate(facts, "00001000", body, code_mask(body))
        old = dict(address="00001000", line=12, column=9, severity="error", kind="call_argument_type",
                   message="cannot initialize a parameter of type 'undefined4' (aka 'unsigned int') with an lvalue of type 'undefined4[4]' (aka 'unsigned int[4]')")
        new = dict(old, message=old["message"].replace("[4]", "[8]"))
        return old, new, proofs, facts.tokens, {"00001000": code_mask(body)}

    def test_same_error_retained_through_exact_proved_extent(self):
        old, new, proofs, tokens, bodies = self.fixture()
        original = copy.deepcopy(new)
        normalized, changes = diagnostic.match([old], [new], proofs, tokens, tokens, bodies, bodies)
        self.assertEqual(normalized, [old])
        self.assertEqual(new, original)
        self.assertEqual(len(changes), 1)
        self.assertEqual(changes[0]["anchor"], "00001015")
        self.assertEqual((changes[0]["before_count"], changes[0]["after_count"]), (4, 8))
        self.assertEqual(changes[0]["after_message"], new["message"])

    def test_changed_line_requires_same_machine_argument_anchor(self):
        old, new, proofs, tokens, bodies = self.fixture()
        new["line"] += 1
        shifted = {"00001000": "\n" + bodies["00001000"]}
        shifted_tokens = {(a, n + 1): ts for (a, n), ts in tokens.items()}
        normalized, changes = diagnostic.match([old], [new], proofs, tokens, shifted_tokens, bodies, shifted)
        self.assertEqual(normalized[0]["message"], old["message"])
        self.assertEqual(len(changes), 1)
        shifted_tokens = copy.deepcopy(shifted_tokens)
        shifted_tokens["00001000", 13][0]["anchor"] = "00002000"
        self.assertEqual(diagnostic.match([old], [new], proofs, tokens, shifted_tokens, bodies, shifted), ([new], []))

    def test_no_proof_or_unproved_size_never_normalizes(self):
        old, new, proofs, tokens, bodies = self.fixture()
        for rows in ([], [dict(p, status="review") for p in proofs], [dict(p, width=64) for p in proofs]):
            self.assertEqual(diagnostic.match([old], [new], rows, tokens, tokens, bodies, bodies), ([new], []))
        new["message"] = new["message"].replace("[8]", "[16]")
        self.assertEqual(diagnostic.match([old], [new], proofs, tokens, tokens, bodies, bodies), ([new], []))

    def test_different_type_domain_or_diagnostic_is_not_an_extent_change(self):
        old, new, proofs, tokens, bodies = self.fixture()
        variants = [dict(new, kind="assignment_type"), dict(new, severity="warning"),
                    dict(new, message=new["message"].replace("parameter of type 'undefined4'", "parameter of type 'int *'")),
                    dict(new, message=new["message"].replace("unsigned int[8]", "unsigned short[8]"))]
        for candidate in variants:
            self.assertEqual(diagnostic.match([old], [candidate], proofs, tokens, tokens, bodies, bodies), ([candidate], []))

    def test_cast_address_or_expression_argument_cannot_use_carrier_proof(self):
        old, new, proofs, tokens, bodies = self.fixture()
        for argument in ("&buffer", "buffer + 1", "(void *)buffer", "buffer[0]"):
            changed = {a: b.replace("consume(buffer)", f"consume({argument})") for a, b in bodies.items()}
            self.assertEqual(diagnostic.match([old], [new], proofs, tokens, tokens, bodies, changed), ([new], []))

    def test_duplicate_diagnostic_cannot_be_hidden_by_one_old_error(self):
        old, new, proofs, tokens, bodies = self.fixture()
        normalized, changes = diagnostic.match([old], [new, new], proofs, tokens, tokens, bodies, bodies)
        self.assertEqual(normalized, [old, new])
        self.assertEqual(len(changes), 1)

    def test_ambiguous_anchor_or_baseline_stays_a_new_diagnostic(self):
        old, new, proofs, tokens, bodies = self.fixture()
        ambiguous = copy.deepcopy(tokens)
        ambiguous["00001000", 12] *= 2
        for baseline, before_tokens in (([old, old], tokens), ([old], ambiguous)):
            self.assertEqual(diagnostic.match(baseline, [new], proofs, before_tokens, tokens, bodies, bodies), ([new], []))


if __name__ == "__main__":
    unittest.main()
