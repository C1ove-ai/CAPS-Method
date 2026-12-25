import hashlib
import json
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELATIONS = ("change", "invariance", "reasoning", "determinacy")
TYPES = [
    "representation and modeling",
    "evidence sufficiency",
    "strategy selection and decomposition",
    "constraint composition",
    "construction and refutation",
    "error diagnosis",
    "conditional updates",
    "transfer and generalization",
]
CHANGES = [
    "structural assumption",
    "constraint or boundary",
    "quantifier or scope",
    "object or domain",
    "objective",
    "available evidence",
    "candidate inference",
    "representation",
]


def encode(value):
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":")
    )


def sha(value):
    return hashlib.sha256(encode(value).encode()).hexdigest()


def need(condition, message="invalid response"):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def norm(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def implementation(mode):
    paths = [ROOT / (mode + ".py"), *sorted((ROOT / "caps").glob("*.py"))]
    if mode == "agent":
        paths.append(ROOT / "skills/caps/SKILL.md")
    return sha([path.read_text(encoding="utf-8") for path in paths])
