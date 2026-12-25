import argparse
import json
from pathlib import Path
from caps.common import encode, need, sha
from caps.datasets import rows
from caps.pipeline import freeze


def export(folder, target):
    manifest = json.loads((folder / "manifest.json").read_bytes())
    summary = json.loads((folder / "summary.json").read_bytes())
    roots = {s["source_id"]: s for s in manifest["roots"]}
    accepted = list(rows(folder / "accepted.jsonl"))
    decisions = {sha(row): row for row in rows(folder / "decisions.jsonl") if row["J"]}
    need(
        len(accepted) == len(decisions) == summary["CE"]["accepted"] + summary["CF"]["accepted"],
        "admission count mismatch",
    )
    parents = {}
    output = []
    for item in accepted:
        record = decisions.pop(item["receipt"])
        root = roots[record["source_id"]]
        need(
            record["source_fp"] == root["fp"]
            and record["split"] == root["split"] == item["split"]
            and record["task_id"] == item["task_id"]
            and item["source_id"] == record["source_id"],
            "lineage mismatch",
        )
        need(
            record["status"] == "accepted"
            and record["G"]
            and all(record[k] for k in ("E" if record["stage"] == "CE" else "QFDL")),
            "missing evidence",
        )
        if record["stage"] == "CE":
            parents[record["task_id"]] = root["fp"]
        else:
            need(parents.get(record["parent_task_id"]) == root["fp"], "missing parent")
        question, answer = record["draft"]["question"], record["draft"]["answer"]
        need(
            item["task"]["question"] == question
            and item["supervision"]["standard_answer"] == answer,
            "task content mismatch",
        )
        if root["split"] == "train":
            output.append(
                encode(
                    dict(
                        messages=[
                            dict(role="user", content=question),
                            dict(role="assistant", content=answer),
                        ]
                    )
                )
            )
    need(not decisions, "missing admissions")
    need(not target.exists(), "select a new output path")
    freeze(target, "".join(row + "\n" for row in output))
    return len(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export verified training roots to chat JSONL")
    parser.add_argument("folder", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    print(export(args.folder, args.target), "training examples")
