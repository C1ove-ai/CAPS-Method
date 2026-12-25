import unittest
from pair_wording import diagnose, features


def items():
    return [dict(code=k,arm=a,prompt=phrase,values=list(v)) for k in ("A","B")
            for a,phrase,v in [("positive","两车晚点。","1"),("control","任意搭配，任选。","12")]]


class WordingTests(unittest.TestCase):
    def test_presence_and_label(self):
        out=diagnose(items())
        self.assertEqual(out["base"]["all"]["hits"],2)
        self.assertEqual(out["base"]["all"]["guess_many"],4)
        self.assertEqual(out["base"]["unique"]["hits"],0)
        self.assertEqual(out["arm_grams"]["vote"]["correct"],4)
        self.assertNotIn("配任",features("搭配，任选"))

    def test_reversed_and_substitute(self):
        src=items()
        for r in src:
            r["prompt"]="自由搭配。" if r["arm"]=="positive" else "两车晚点。"
        out=diagnose(src)
        self.assertEqual(out["base"]["all"]["hits"],0)
        self.assertEqual(out["wide"]["all"]["guess_many"],0)
        self.assertEqual(out["terms"]["搭配"],[2,0])

    def test_group_and_ties(self):
        src=items()
        for r in src:
            r["root"]="one"
        self.assertEqual(diagnose(src)["arm_grams"]["vote"]["untested"],4)
        for r in src:
            r.pop("root")
            r["prompt"]="时间相差多少？"
        self.assertEqual(diagnose(src)["arm_grams"]["vote"]["tie"],4)

    def test_bad_receipts(self):
        for rows in ([],items()[1:],items()+items()):
            with self.assertRaises(ValueError):
                diagnose(rows)
