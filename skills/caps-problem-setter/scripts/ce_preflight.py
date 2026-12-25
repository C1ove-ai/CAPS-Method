"""Optional planning check. This module never scores or admits a problem."""

from hashlib import sha256
import json


def digest(obj):
    return sha256(
        json.dumps(
            obj, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")
        ).encode()
    ).hexdigest()


def selected(spec, phase, root, split, source_hash):
    """Only exact, explicitly selected CE inputs take this path."""
    return bool(
        spec
        and phase == "CE"
        and spec.get("profile") == "source-first"
        and spec.get("scope", {}).get(root) == [split, source_hash]
    )


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def authorize(spec, root, prompt, split, plan, evidence, review):
    """Bind a planning receipt to the exact source, executed pair and reviewed card."""
    fingerprint = sha256(prompt.encode()).hexdigest()
    require(selected(spec, "CE", root, split, fingerprint), "source outside selected CE scope")
    require(plan.get("root") == root and plan.get("source_hash") == fingerprint, "stale plan")
    require(evidence.get("plan_digest") == digest(plan), "source replay mismatch")
    require(review.get("evidence_digest") == digest(evidence), "review mismatch")
    for k in ("evidence", "weak_source", "strong_source"):
        require(isinstance(plan.get(k), str) and plan[k].strip(), "missing " + k)
    card = plan["card"]
    for k in (
        "retained",
        "assumption",
        "weak",
        "corrected",
        "first_difference",
        "invariants",
        "required",
        "positive",
        "negative",
    ):
        require(isinstance(card.get(k), str) and card[k].strip(), "missing " + k)
    require(
        card["weak"] != card["corrected"] and card["positive"] != card["negative"],
        "identical rules or probes",
    )
    require(
        all(review.get(k) is True for k in ("weak_ok", "strong_ok", "grounded"))
        and isinstance(review.get("why"), str)
        and review["why"].strip(),
        "source review failed",
    )
    require(
        evidence.get("source_match") is True and evidence.get("source_receipt"),
        "no source evidence",
    )
    cases = evidence["controls"]
    require(
        all(
            isinstance(cases.get(k), dict) and cases[k].get("input") is not None
            for k in ("base", "change")
        ),
        "missing control",
    )
    base, change = cases["base"], cases["change"]
    require(base["input"] != change["input"], "identical inputs")
    for case in (base, change):
        require(
            all(case.get(k) is not None for k in ("weak", "strong", "expected")),
            "incomplete control",
        )
    require(base["weak"] == base["strong"] == base["expected"], "base disagreement")
    require(change["weak"] != change["strong"] == change["expected"], "no isolated prediction")
    return {
        "root": root,
        "source_hash": fingerprint,
        "plan_digest": digest(plan),
        "card_digest": digest(card),
        "review_digest": digest(review),
        "status": "ready_to_draft",
    }
