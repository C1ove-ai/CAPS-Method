import unittest
from pair_constraints import classify, diagnose


class ConstraintTests(unittest.TestCase):
    def test_same_support_changes_uniqueness(self):
        left = classify(["x", "y"], [(10, 6, 32), (12, 4, 32)])
        right = classify(["x", "y"], [(10, 4, 28), (12, 6, 36)])
        self.assertEqual(left["kind"], right["kind"])
        self.assertEqual(left["kind"], "linked")
        self.assertTrue(left["unique"])
        self.assertFalse(right["unique"])

    def test_full_grid_not_restricted_by_target(self):
        states = [(x, y, "4/2") for x in (1, 2) for y in (3, 4)]
        rows = [dict(code="a", arm=arm, axes=["x","y"], states=data)
                for arm, data in (("positive", states), ("control", states[:2] + states[3:]))]
        r = diagnose(rows)
        self.assertEqual(r["counts"]["all"]["full"], [1, 0])
        self.assertEqual(r["counts"]["all"]["linked"], [1, 0])
        self.assertEqual(r["same_answer_class"], 1)
        self.assertEqual(r["linked_predicts_unique"], [1, 2])
        self.assertEqual(r["mixed_pairs"], 1)

    def test_single_not_imputed(self):
        rows = [dict(code="b", arm=a, axes=["shift"], states=[[0,"1/2"], [1,"2/4"]])
                for a in ("positive", "control")]
        result = diagnose(rows)
        self.assertEqual(result["counts"]["all"]["single"], [2, 0])
        self.assertEqual(result["linked_predicts_unique"], [0, 0])

    def test_reject_incomplete_description(self):
        for bad in ([], [[1,2,0],[1,2,0]], [[1,2,0],[1,3,2]], [[1,2]]):
            self.assertRaises(ValueError, classify, ["x","y"], bad)
        item = dict(code="a", arm="positive", axes=["x"], states=[[1,3],[2,3]])
        self.assertRaises(ValueError, diagnose, [item])
        self.assertRaises(ValueError, diagnose, [item, item])
        self.assertRaises(ValueError, diagnose, [item, dict(item, arm="control", axes=["y"])])
