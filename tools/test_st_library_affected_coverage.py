import copy
import unittest

import st_library_affected_coverage as coverage


class AffectedCoverageTests(unittest.TestCase):
    def fixture(self):
        functions = [dict(address="00001000", library=True, tags=["LIBRARY", "LIBRARY_A"]),
                     dict(address="00002000", library=False, tags=[]),
                     dict(address="00003000", library=True, tags=["LIBRARY_B"])]
        inspected = [dict(address=f["address"]) for f in functions]
        return functions, copy.deepcopy(functions), inspected, [inspected[0]]

    def test_all_shared_libraries_survive_without_expanding_selected_members(self):
        args = self.fixture()
        rows = coverage.partition(*args)
        self.assertEqual([(r["kind"], r["family"], r["selected"]) for r in rows],
                         [("library", "LIBRARY_A", 1), ("game", "", 0), ("library", "LIBRARY_B", 0)])
        self.assertEqual(rows, coverage.partition(args[0][::-1], args[1][::-1], args[2][::-1], args[3]))

    def test_missing_duplicate_and_foreign_members_refuse(self):
        for change in ("duplicate", "missing", "foreign", "selection", "invalid"):
            with self.subTest(change=change):
                old, new, inspection, selection = self.fixture()
                if change == "duplicate": new.append(new[0])
                if change == "missing": new.pop()
                if change == "foreign": inspection.append(dict(address="00004000"))
                if change == "selection": selection.append(dict(address="00004000"))
                if change == "invalid": inspection[0]["address"] = "fn_1000"
                with self.assertRaises(coverage.link.InventoryError):
                    coverage.partition(old, new, inspection, selection)

    def test_changed_ambiguous_or_inconsistent_ownership_refuses(self):
        for change in ("changed", "multiple", "absent", "game", "unknown"):
            with self.subTest(change=change):
                old, new, inspection, selection = self.fixture()
                if change == "changed": new[0]["tags"] = ["LIBRARY_C"]
                if change == "multiple": new[0]["tags"].append("LIBRARY_C")
                if change == "absent": new[0]["tags"] = []
                if change == "game": new[1]["tags"] = ["LIBRARY_C"]
                if change == "unknown": new[1].pop("library")
                with self.assertRaises(coverage.link.InventoryError):
                    coverage.partition(old, new, inspection, selection)

    def test_signature_change_does_not_supply_ownership_or_remove_caller(self):
        old, new, inspection, selection = self.fixture()
        new[0]["signature"] = "void * changed(void *)"
        self.assertEqual(len(coverage.partition(old, new, inspection, selection)), 3)


if __name__ == "__main__":
    unittest.main()
