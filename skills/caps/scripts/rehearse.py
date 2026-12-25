import contextlib
import io
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import agent
from caps.common import need
from caps.datasets import rows
from export import export

OPERATION = "Find the exposed boundary of adjacent rectangles from their side lengths."
FOCUS = "Outside tape length in metres"
POSITIVE = "Does the tape pass through P?"
NEGATIVE = "Does the tape pass through Q?"
DIMENSIONS = "A is 9 m wide and 7 m high. B is 8 m wide and 5 m high."
PLAN = dict(
    operation=OPERATION,
    shortcut="Sum all edges, treating each original side as exposed.",
    correction="Remove two copies of the internal seam.",
    divergence="Is the point Q on the shared edge exposed?",
    protect=DIMENSIONS + " B touches A on the right. Both bottoms are at zero.",
    positive=POSITIVE,
    negative=NEGATIVE,
    rubric="Explain exposure at both points and derive the total of 48 m.",
)


def perimeter(y):
    tiles = {(x, h) for x in range(9) for h in range(7)}
    tiles.update((x, h) for x in range(9, 17) for h in range(y, y + 5))
    return sum(
        (x + dx, h + dh) not in tiles
        for x, h in tiles
        for dx, dh in ((0, 1), (1, 0), (-1, 0), (0, -1))
    )


def design(data, case):
    return dict(
        id="1",
        operation=OPERATION,
        old="B starts at height 0 m.",
        new="B starts at height 4 m.",
        linked="none",
        protect=DIMENSIONS + " Keep P and Q at 2 m, contact line and outputs fixed.",
        relation="change",
        focus=FOCUS,
        prediction="48 m to 54 m" if case == "prediction" else "48 m to 52 m",
        parent_step="Subtract twice the shorter height when the shorter side is fully covered.",
        transfer="Still subtract twice 5 m when B extends above A.",
        correction="Intersect the two vertical intervals first.",
        rubric="Justify exposure of both points and calculate the exterior length.",
        parent_fp=data["parent_fp"],
    )


def draft(child, case):
    y = 4 if child else 0
    p = 3 if child and case == "extra-edit" else 2
    question = (
        "Two axis-aligned rectangular mats have disjoint interiors. "
        + DIMENSIONS
        + " B is immediately right of A, with its left edge on the line of A's right edge. "
        + f"A starts at height 0 m. B starts at height {y} m. "
        + f"P is on A's left side at height {p} m. Q is on A's right side at height 2 m. "
        + "Tape covers the outside boundary. Which points are taped? Justify each and find the length."
    )
    common = "P is exposed on the far left. The two perimeters total 32 + 26 = 58 m. "
    if child:
        common += "Q is below B, so it is taped. "
        weak = common + "The shorter height is 5 m. Removing it twice leaves 48 m."
        answer = common + "The overlap is [4,7], so 58 - 2(3) = 52 m."
    else:
        weak = common + "Q is on an original edge. Count every edge and use 58 m."
        if case == "unobserved":
            weak = common + "Use 58 m."
        answer = (
            common + "Q is inside the shared interval [0,5]. It is untaped. Use 58 - 2(5) = 48 m."
        )
    return dict(
        question=question,
        weak=weak,
        answer=answer,
        check=f"Enumerating the exposed unit edges gives {perimeter(y)} m.",
    )


def response(packet, case, child):
    role, data = packet["role"], packet["inputs"]
    item = {"id": "task"}
    if role == "source":
        item.update(solution="Twice the sum of 6 and 4.", result="20 m", ambiguity="none")
    elif role == "certify":
        item.update(valid=True, evidence="6 + 4 + 6 + 4 = 20. All four sides are exterior.")
    elif role == "ce_plan":
        item.update(PLAN, id="1")
    elif role == "cf_plan":
        item = design(data, case)
    elif role in {"ce_write", "cf_write"}:
        item.update(draft(child, case))
    elif role == "blind":
        need(set(data) == {"question"}, "blind input leaked")
        points = "P outside, Q below B" if child else "P outside, Q flanked by both mats"
        length = perimeter(4 if child else 0)
        item.update(
            solution=f"{points}. Counting exterior unit edges gives {length} m.",
            result=f"{length} m",
            ambiguity="none",
        )
    elif role == "grade":
        for i, answer in enumerate(data["submissions"]):
            correct = answer == draft(child, case)["answer"]
            item[f"correct_{i}"] = correct
            item[f"reason_{i}"] = (
                "Exposure and overlap agree."
                if correct
                else (
                    "Uses full height instead of overlap." if child else "Counts the internal seam."
                )
            )
    elif role == "probe":
        item.update(difference="Exposure at Q.", other_error=False)
        for j, statement in enumerate(data["statements"]):
            item[f"gold_{j}"] = statement == POSITIVE
            for i, answer in enumerate(data["submissions"]):
                item[f"a{i}_{j}"] = (
                    True
                    if statement == POSITIVE
                    else False if "untaped" in answer else True if "Q" in answer else None
                )
    elif role == "state":
        need(set(data) == {"question", "answer", "focus"}, "state input leaked")
        upper = "B starts at height 4 m." in data["question"]
        item.update(
            value=data["answer"].split()[-2] + " m",
            evidence="3 m seam" if upper else "5 m seam",
            status="unique",
            obligation="Explain both points and length.",
        )
    elif role in {"ce_review", "cf_review"}:
        item.update(
            dispute=False,
            self_contained=True,
            solution_ok=True,
            matches_blind=True,
            isolation=True,
            feedback="none",
            evidence="Exterior unit edge count agrees.",
        )
        if child:
            original = data["parent"]["question"]
            edited = original.replace("B starts at height 0 m.", "B starts at height 4 m.")
            observed = data["prior"]["value"] + " to " + data["current"]["value"]
            item.update(
                faithful=edited == data["question"],
                parent_transfer=True,
                relation_ok=observed == data["plan"]["prediction"],
            )
            if not item["faithful"]:
                item.update(feedback="Restore P to 2 m.", evidence="P moved as well as B.")
            if not item["relation_ok"]:
                item.update(feedback="Retain the failed prediction.", evidence=observed)
        else:
            item.update(source_ok=True)
            if case == "unobserved":
                item.update(
                    isolation=False,
                    feedback="Classify Q explicitly.",
                    evidence="The shortcut omits Q.",
                )
    else:
        raise ValueError(role)
    return dict(request_id=packet["request_id"], items=[item])


def invoke(*args):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        need(agent.main([str(arg) for arg in args]) == 0)
    return json.loads(out.getvalue())


def rehearse(case):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp) / "practice"
        reply = Path(tmp) / "reply.json"
        status = invoke("init", "demo", 1, "--revisions", 0, "--output", folder)
        roles = []
        child = False
        while "request" in status:
            packet = json.loads(Path(status["request"]).read_bytes())
            roles.append(packet["role"])
            need(len(roles) <= 15)
            child = child or packet["role"] == "cf_plan"
            reply.write_text(json.dumps(response(packet, case, child)), encoding="utf-8")
            status = invoke("step", folder, "--reply", reply)
        need(invoke("step", folder, "--replay") == status)
        need(export(folder, Path(tmp) / "train.jsonl") == 0)
        decisions = list(rows(folder / "decisions.jsonl"))
        need(len(roles) == (8 if case == "unobserved" else 15))
        need(all(row["G"] for row in decisions))
        if case == "unobserved":
            need(not child and not decisions[0]["probes"]["valid"] and not decisions[0]["J"])
            need(decisions[0]["probes"]["weak"] == [True, None])
            verdict = "CE rejected on E. No child requested."
        else:
            parent, candidate = decisions
            need(parent["J"] and parent["signature"] == [1, 1, 0, 1])
            failed = "".join(k for k in "QFDL" if not candidate[k])
            need(failed == {"accepted": "", "extra-edit": "F", "prediction": "L"}[case])
            need(candidate["J"] == (not failed))
            verdict = "CE and CF accepted." if not failed else "CF rejected on " + failed + "."
        if case == "accepted":
            print(" -> ".join(roles))
            print("Source 20 m | Parent 48 m | Child 52 m")
        print(f"{case:12} {len(roles):2} handoffs | {verdict}")


if __name__ == "__main__":
    need((perimeter(0), perimeter(4)) == (48, 52))
    print("Scripted practice only. No model calls.")
    for scenario in ("accepted", "unobserved", "extra-edit", "prediction"):
        rehearse(scenario)
