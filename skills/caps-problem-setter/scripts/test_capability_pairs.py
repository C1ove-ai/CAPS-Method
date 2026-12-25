import unittest
from capability_pairs import assess, digest, freeze


class Paired(unittest.TestCase):
    def setUp(self):
        self.plan = dict.fromkeys(("id", "root", "split", "version", "operation", "retained",
                                   "shortcut", "correction", "divergence", "protected",
                                   "contrast", "rubric"), "case")
        self.plan.update(profile="capability-pair", source_hash="a"*64)
        for k in ("positive", "control"):
            self.plan[k] = dict(condition=k, probes=["possible", "impossible"])
        self.frozen = freeze(self.plan)
        self.source = dict(source_hash="a"*64, scores="11", evidence="checked")
        self.rows = {}
        for k in ("positive", "control"):
            ctl = k == "control"
            self.rows[k] = dict(plan_hash=self.frozen, split="case", prompt=k,
                binding=digest([self.frozen, k, k, "ref"]), reference="ref", blind="sol",
                weak="a", strong="b", scores="11" if ctl else "01", reason="review",
                probes=["10" if ctl else "00", "10"], well_posed=True, reference_ok=True,
                blind_ok=True, screened=True, matched=True, attributable=not ctl, shortcut_valid=ctl)

    def result(self):
        return assess(self.plan, self.frozen, self.source, self.rows)

    def test_control_is_not_admitted(self):
        r = self.result()
        self.assertTrue(r["paired"] and r["positive"]["J"])
        self.assertFalse(r["control"]["E"] or r["control"]["J"])

    def test_no_automatic_negative(self):
        for k, v in (("scores", "01"), ("shortcut_valid", False), ("blind_ok", None),
                     ("matched", False), ("probes", ["00", "10"])):
            with self.subTest(k=k):
                old = self.rows["control"][k]
                self.rows["control"][k] = v
                self.assertFalse(self.result()["paired"])
                self.rows["control"][k] = old

    def test_reject_bad_positive(self):
        for k, v in (("scores", "11"), ("attributable", False), ("screened", False),
                     ("probes", ["10", "10"]), ("probes", ["00", "11"])):
            with self.subTest(k=k):
                old = self.rows["positive"][k]
                self.rows["positive"][k] = v
                self.assertFalse(self.result()["paired"])
                self.rows["positive"][k] = old

    def test_integrity(self):
        for target, k, v in [(self.plan, "operation", "new"), (self.source, "scores", "10"),
                             (self.source, "source_hash", "b"*64),
                             (self.rows["positive"], "reference", "revised"),
                             (self.rows["control"], "probes", [None, "10"]),
                             (self.rows["control"], "split", "test")]:
            old = target[k]
            target[k] = v
            with self.assertRaises(ValueError):
                self.result()
            target[k] = old


if __name__ == "__main__":
    unittest.main()
