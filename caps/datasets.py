import json
import hashlib
from pathlib import Path

from .common import need, norm, sha, text


def compact(s):
    return "".join(norm(s).split())


def fingerprint(s):
    return hashlib.sha256(compact(s).encode()).hexdigest()


def grams(s):
    s = compact(s)
    return {hashlib.sha256(s[i : i + 5].encode()).hexdigest()[:16] for i in range(len(s) - 4)}


def rows(path):
    if path.is_dir():
        path = path / "sources.jsonl"
    with path.open(encoding="utf-8-sig") as stream:
        if path.suffix.lower() == ".json":
            data = json.load(stream)
            yield from data if isinstance(data, list) else [data]
        else:
            for line in stream:
                if line.strip():
                    yield json.loads(line)


def load(dataset, count, holdout=None):
    if dataset == "demo":
        data = [
            dict(
                source_id="demo-01",
                domain="math",
                split="dev",
                question="A rectangle is 6 m long and 4 m wide. Find its perimeter and explain.",
                official_answer="20 m",
            )
        ]
    else:
        data = rows(Path(dataset).expanduser())
    held_ids = set()
    held = []
    if holdout:
        for row in rows(Path(holdout)):
            need(text(row.get("question")), "holdout requires question")
            held.append(row["question"])
            if "source_id" in row:
                held_ids.add(str(row["source_id"]).strip())
    held_text = {fingerprint(q) for q in held}
    held_grams = [grams(q) for q in held]
    sources, used = [], set()
    for row in data:
        need(
            isinstance(row, dict) and text(row.get("question")), "nonempty source question required"
        )
        sid = row.get("source_id", row.get("id"))
        need(type(sid) in (str, int) and str(sid).strip(), "missing source_id or id")
        sid = str(sid).strip()
        need(sid not in used, f"duplicate source_id {sid}")
        used.add(sid)
        split = row.get("split", "unspecified")
        kind = row.get("domain", "general")
        need(text(split) and text(kind), "split and domain must be nonempty strings")
        kind = {"medical_evidence": "pubmed", "medical": "pubmed", "taco": "code"}.get(kind, kind)
        reserved_root = sid in held_ids or fingerprint(row["question"]) in held_text
        if not reserved_root and held:
            g = grams(row["question"])
            reserved_root = bool(g) and any(similar(g, h) for h in held_grams)
        sources.append(
            dict(
                source_id=sid,
                domain=kind,
                version=row.get("version"),
                fp=sha(row),
                split="test" if reserved_root else split,
                original_split=split,
                public=dict(question=row["question"], materials=row.get("materials", {})),
                official=row.get("official_answer", row.get("answer")),
            )
        )
        if len(sources) == count:
            break
    need(len(sources) == count, f"requested {count} sources, found {len(sources)}")
    return sources, held


def similar(g, other):
    return (
        bool(g and other)
        and 5 * min(len(g), len(other)) >= 4 * max(len(g), len(other))
        and 9 * len(g & other) >= 4 * (len(g) + len(other))
    )


class Screen:
    def __init__(self, sources, held):
        self.seen = {fingerprint(s["public"]["question"]): "source" for s in sources}
        self.held = [(fingerprint(q), grams(q)) for q in held]

    def check(self, slot, question):
        fp = fingerprint(question)
        owner = self.seen.setdefault(fp, slot)
        if owner != slot:
            return "duplicate:" + owner
        if self.held:
            g = grams(question)
            for h, other in self.held:
                if h == fp or similar(g, other):
                    return "holdout:" + h
        return None
