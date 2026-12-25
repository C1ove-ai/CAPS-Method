import unittest
from hashlib import sha256
from ce_preflight import authorize, digest, selected


class Planning(unittest.TestCase):
    def setUp(self):
        self.h = sha256(b"source").hexdigest()
        self.spec = {"profile": "source-first", "scope": {"r": ["train", self.h]}}
        self.plan = dict(
            root="r",
            source_hash=self.h,
            evidence="rule t",
            weak_source="two by count",
            strong_source="two by sum",
            card=dict(
                retained="sum",
                assumption="unit",
                weak="count",
                corrected="sum",
                first_difference="weight",
                invariants="set",
                required="total",
                positive="include weight",
                negative="ignore weight",
            ),
        )
        self.e = dict(
            source_match=True,
            source_receipt=[2, 2],
            controls={
                "base": dict(input=[1, 1], weak=2, strong=2, expected=2),
                "change": dict(input=[1, 2], weak=2, strong=3, expected=3),
            },
        )
        self.r = dict(weak_ok=True, strong_ok=True, grounded=True, why="unit weights")
        self.bind()

    def bind(self):
        self.e["plan_digest"] = digest(self.plan)
        self.r["evidence_digest"] = digest(self.e)

    def run_gate(self):
        return authorize(self.spec, "r", "source", "train", self.plan, self.e, self.r)

    def test_opt_in(self):
        for spec in (None, {}, {"scope": self.spec["scope"]}):
            self.assertFalse(selected(spec, "CE", "r", "train", self.h))
        for key in (
            ("CF", "r", "train", self.h),
            ("CE", "other", "train", self.h),
            ("CE", "r", "test", self.h),
            ("CE", "r", "train", "stale"),
        ):
            self.assertFalse(selected(self.spec, *key))

    def test_ready_only(self):
        self.assertEqual(self.run_gate()["status"], "ready_to_draft")

    def test_unverified_shortcut(self):
        for k in ("weak_ok", "strong_ok", "grounded"):
            self.r[k] = False
            self.assertRaises(ValueError, self.run_gate)
            self.r[k] = True

    def test_modified_rule(self):
        self.plan["card"]["first_difference"] = "other"
        self.assertRaises(ValueError, self.run_gate)

    def test_wrong_review(self):
        self.e["source_receipt"] = [3, 3]
        self.assertRaises(ValueError, self.run_gate)

    def test_non_discriminating(self):
        self.e["controls"]["change"]["weak"] = 3
        self.bind()
        self.assertRaises(ValueError, self.run_gate)

    def test_invalid_negative_control(self):
        self.e["controls"]["base"]["weak"] = 0
        self.bind()
        self.assertRaises(ValueError, self.run_gate)


if __name__ == "__main__":
    unittest.main()
