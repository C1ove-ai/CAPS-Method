"""Reconcile one frozen strategy pair and its matched control. No semantic scoring."""
from ce_preflight import digest


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def label(value):
    return isinstance(value, str) and bool(value.strip())


def freeze(plan):
    require(plan["profile"] == "capability-pair", "explicit mode required")
    for k in ("id", "root", "split", "version", "operation", "retained", "shortcut",
              "correction", "divergence", "protected", "contrast", "rubric"):
        require(label(plan[k]), k)
    h = plan["source_hash"]
    require(len(h) == 64 and all(c in "0123456789abcdef" for c in h), "source_hash")
    for arm in ("positive", "control"):
        card = plan[arm]
        require(label(card["condition"]), "condition")
        probes = card["probes"]
        require(len(probes) == 2 and all(map(label, probes)) and probes[0] != probes[1],
                "ordered true / false probes")
    require(plan["positive"]["condition"] != plan["control"]["condition"], "same condition")
    return digest(plan)


def assess(plan, frozen, source, responses):
    """Pass only complete, version-bound receipts. None means not tested."""
    require(freeze(plan) == frozen, "changed plan")
    require(set(responses) == {"positive", "control"}, "missing arm")
    require(source["source_hash"] == plan["source_hash"], "wrong root")
    require(source["scores"] == "11" and label(source["evidence"]), "source")
    report = {}
    for arm, rec in responses.items():
        require(rec["plan_hash"] == frozen and rec["split"] == plan["split"], "lineage")
        for field in ("prompt", "reference", "blind", "weak", "strong", "reason"):
            require(label(rec[field]), field)
        require(rec["binding"] == digest([frozen, arm, rec["prompt"], rec["reference"]]),
                "stale task or reference")
        require(rec["scores"] in ("00", "01", "10", "11"), "unscored pair")
        probes = rec["probes"]
        require(len(probes) == 2 and all(v in ("00", "01", "10", "11") for v in probes),
                "unknown probe")
        quality = all(rec[k] is True for k in
                      ("well_posed", "reference_ok", "blind_ok", "screened"))
        sequence = source["scores"] + rec["scores"]
        isolated = rec["attributable"] is True
        e = isolated and sequence == "1101" and probes[0] != "10" and probes[1] == "10"
        control_ok = (quality and sequence == "1111" and list(probes) == ["10", "10"]
                      and rec.get("shortcut_valid") is True)
        report[arm] = dict(G=quality, E=e, J=quality and e, sequence=sequence,
                          matches=(quality and e if arm == "positive" else control_ok))
    a, b = responses["positive"], responses["control"]
    different = "".join(a["prompt"].split()) != "".join(b["prompt"].split())
    matched = different and all(rec["matched"] is True for rec in responses.values())
    report["paired"] = matched and all(report[arm]["matches"] for arm in responses)
    return report
