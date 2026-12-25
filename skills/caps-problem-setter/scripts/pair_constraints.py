"""Descriptive, finite-state audit of constraint type versus target uniqueness."""
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import sys


def classify(axes, states):
    """Each legal state lists one or two input values, followed by the numeric target."""
    if (len(axes) not in (1, 2) or len(set(axes)) != len(axes)
            or not all(isinstance(a, str) and a.strip() for a in axes) or not states):
        raise ValueError("name one or two predeclared inputs and supply legal states")
    points = {}
    for s in states:
        if len(s) != len(axes) + 1:
            raise ValueError("input tuple and one target required")
        key = tuple(s[:-1])
        if key in points:
            raise ValueError("duplicate or unresolved input tuple")
        points[key] = Fraction(s[-1])
    sizes = [len({key[i] for key in points}) for i in range(len(axes))]
    if min(sizes) < 2:
        raise ValueError("a fixed input is not a second varying dimension")
    kind = "single"
    if len(sizes) == 2:
        kind = "full" if len(points) == sizes[0] * sizes[1] else "linked"
    return dict(kind=kind, shape=sizes, states=len(points), unique=len(set(points.values())) == 1,
                values=[str(x) for x in sorted(set(points.values()))])


def diagnose(rows):
    groups = ("linked", "full", "single")
    arms = ("positive", "control")
    records, axes = {}, {}
    for row in rows:
        code, arm = row["code"], row["arm"]
        if not code or arm not in arms or arm in records.get(code, {}):
            raise ValueError("invalid or repeated pair member")
        if axes.setdefault(code, row["axes"]) != row["axes"]:
            raise ValueError("inconsistent input definition across arms")
        records.setdefault(code, {})[arm] = classify(row["axes"], row["states"])
    if not records or any(set(v) != set(arms) for v in records.values()):
        raise ValueError("complete pairs required")
    flat = [(a, x) for pair in records.values() for a, x in pair.items()]
    counts = {}
    for key in (*arms, "all"):
        counts[key] = {}
        for kind in groups:
            c = Counter(x["unique"] for a, x in flat if x["kind"] == kind and key in (a, "all"))
            counts[key][kind] = [c[True], c[False]]
    eligible = [(a, x) for a, x in flat if x["kind"] != "single"]
    right = sum(x["unique"] == (x["kind"] == "linked") for _, x in eligible)
    both = [p for p in records.values() if all(t["kind"] != "single" for t in p.values())]
    return dict(counts=counts, linked_predicts_unique=[right, len(eligible)],
                mixed_pairs=sum(p["positive"]["kind"] != p["control"]["kind"] for p in both),
                same_answer_class=sum(p["positive"]["unique"] == p["control"]["unique"] for p in both),
                pairs=records)


if __name__ == "__main__":
    print(json.dumps(diagnose(json.loads(Path(sys.argv[1]).read_bytes())), ensure_ascii=False, indent=2))
