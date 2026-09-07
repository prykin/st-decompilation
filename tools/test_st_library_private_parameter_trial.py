from copy import deepcopy
import unittest

import st_library_private_parameter_trial as trial
import st_link_surface as link


class PrivateParameterGateTests(unittest.TestCase):
    def fixture(self):
        old = [dict(function="00001000", locals=trial.encode_variables([
            ["old", "/uint", "Stack[-0x4]:4", "USER_DEFINED", "0"]]))]
        additions = [["byte_cursor_test", "/byte *", "ESI:4", "ANALYSIS", "16"]]
        new = [dict(old[0], locals=old[0]["locals"] + "|" + trial.encode_variables(additions))]
        proposals = [dict(function="00001000", new_name="byte_cursor_test", proposed_type="/byte *", binding_anchor="00001010", storage="ESI:4",
                         kind="private_byte_cursor", first_use_anchors="00001010")]
        return old, new, proposals

    def test_anchored_local_is_added_without_changing_old_declaration(self):
        old, new, proposals = self.fixture()
        normalized, changes = trial.local_delta(old, new, proposals)
        self.assertEqual(normalized, old)
        self.assertEqual(changes[0]["anchor"], "00001010")

    def test_whole_register_stack_type_source_and_pc_changes_refused(self):
        for index, value in ((1, "/void *"), (2, "EAX:4"), (2, "Stack[-0x8]:4"),
                             (2, "HASH:1234:8"), (3, "DEFAULT"), (3, "USER_DEFINED"), (4, "17")):
            old, new, proposals = self.fixture()
            rows = trial.parameters.parameter_rows(new[0]["locals"])
            rows[1][index] = value
            new[0]["locals"] = trial.encode_variables(rows)
            with self.assertRaises(link.InventoryError):
                trial.local_delta(old, new, proposals)

    def test_missing_extra_duplicate_renamed_or_changed_old_local_refused(self):
        for kind in range(6):
            old, new, proposals = self.fixture()
            rows = trial.parameters.parameter_rows(new[0]["locals"])
            if kind == 0:
                rows = rows[:1]
            elif kind == 1:
                rows += [["surprise", "/int", "ECX:4", "ANALYSIS", "0"]]
            elif kind == 2:
                rows += [rows[1]]
            elif kind == 3:
                rows[0][0] = "renamed"
            elif kind == 4:
                rows[0][1] = "/undefined4"
            else:
                rows = rows[1:]
            new[0]["locals"] = trial.encode_variables(rows)
            with self.assertRaises(link.InventoryError):
                trial.local_delta(old, new, proposals)

    def test_proposal_collision_or_absent_function_refused(self):
        old, new, proposals = self.fixture()
        for bad in (proposals * 2, [dict(proposals[0], new_name="old")], [dict(proposals[0], function="00002000")]):
            with self.assertRaises(link.InventoryError):
                trial.local_delta(old, new, bad)

    def test_local_encoding_round_trip(self):
        rows = [["a", "/name with spaces *", "HASH:1234:4", "ANALYSIS", "10"]]
        self.assertEqual(trial.parameters.parameter_rows(trial.encode_variables(rows)), rows)

    def test_early_word_hash_still_requires_exact_machine_pc(self):
        old, new, proposals = self.fixture()
        proposals[0].update(kind="private_word_cell", proposed_type="/void * *", storage="ECX:4")
        rows = trial.parameters.parameter_rows(new[0]["locals"])
        rows[1][1:3] = ["/void * *", "HASH:1234:4"]
        new[0]["locals"] = trial.encode_variables(rows)
        self.assertEqual(trial.local_delta(old, new, proposals)[0], old)
        for storage, pc in (("ECX:4", "16"), ("HASH:0:8", "16"), ("HASH:1234:4", "17")):
            changed = deepcopy(rows)
            changed[1][2], changed[1][4] = storage, pc
            new[0]["locals"] = trial.encode_variables(changed)
            with self.assertRaises(link.InventoryError):
                trial.local_delta(old, new, proposals)

    def stack_fixture(self):
        old = [dict(function="00001000", locals=trial.encode_variables([
            ["local_8", "/undefined", "Stack[-0x8]:1", "DEFAULT", "0"],
            ["neighbor", "/uint", "Stack[-0x4]:4", "USER_DEFINED", "0"]]))]
        new = [dict(old[0], locals=trial.encode_variables([
            ["local_8", "/void *", "Stack[-0x8]:4", "DEFAULT", "0"],
            ["neighbor", "/uint", "Stack[-0x4]:4", "USER_DEFINED", "0"]]))]
        cells = [dict(function="00001000", name="local_8", expected_type="/undefined",
            expected_storage="Stack[-0x8]:1", expected_source="DEFAULT", expected_first_use="0",
            stack_offset=-8, proposed_type="/void *", status="trial_only")]
        return old, new, cells

    def test_only_exact_default_stack_cell_is_normalized(self):
        old, new, cells = self.stack_fixture()
        normalized, changes = trial.stack_delta(old, new, cells)
        self.assertEqual(normalized, old)
        self.assertEqual(changes[0]["storage"], "Stack[-0x8]:4")

    def test_stack_cell_source_storage_width_name_or_type_drift_refused(self):
        for i, value in ((0, "renamed"), (1, "/uint *"), (2, "Stack[-0x8]:8"),
                         (2, "Stack[-0xc]:4"), (3, "USER_DEFINED"), (4, "1")):
            old, new, cells = self.stack_fixture()
            rows = trial.parameters.parameter_rows(new[0]["locals"])
            rows[0][i] = value
            new[0]["locals"] = trial.encode_variables(rows)
            with self.assertRaises(link.InventoryError):
                trial.stack_delta(old, new, cells)
        old, new, cells = self.stack_fixture()
        cells[0]["expected_source"] = "USER_DEFINED"
        with self.assertRaises(link.InventoryError):
            trial.stack_delta(old, new, cells)

    def test_stack_normalization_does_not_hide_unrelated_neighbor_change(self):
        old, new, cells = self.stack_fixture()
        rows = trial.parameters.parameter_rows(new[0]["locals"])
        rows[1][1] = "/int"
        new[0]["locals"] = trial.encode_variables(rows)
        normalized, _ = trial.stack_delta(old, new, cells)
        with self.assertRaises(link.InventoryError):
            trial.parameters.gate(old, normalized, [])


if __name__ == "__main__":
    unittest.main()
