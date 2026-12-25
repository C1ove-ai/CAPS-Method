import json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

from .common import encode, need, sha
from .client import InvalidReply
from .datasets import Screen


def freeze(path, contents, replay=False):
    data = contents.encode("utf-8")
    if path.exists() or replay:
        need(path.read_bytes() == data, "frozen input mismatch " + str(path))
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(data)


def decide(grade, review, order, arbitration, probe=None):
    need(review["dispute"] == (arbitration is not None), "missing or unexpected arbitration")
    weak, positive = order

    def scores(r):
        return [int(r[f"correct_{i}"]) for i in (weak, 1 - weak)]

    final = scores(arbitration or grade)
    quality = bool(final[1]) and all(
        r[key]
        for r in (review, arbitration or review)
        for key in ("self_contained", "solution_ok", "matches_blind")
    )
    pair = final == [0, 1] and review["isolation"]
    verdict = dict(original=scores(grade), signature=[1, 1] + final, quality=quality)
    if probe is not None:

        def observed(prefix):
            return [probe[prefix + str(i)] for i in (positive, 1 - positive)]

        gold = observed("gold_")
        weak_obs, strong_obs = observed(f"a{weak}_"), observed(f"a{1-weak}_")
        distinguish = any(x is not None and x != y for x, y in zip(weak_obs, gold))
        ok = gold == strong_obs == [True, False] and distinguish and not probe["other_error"]
        verdict.update(
            E=pair and review["source_ok"] and ok,
            probes=dict(gold=gold, weak=weak_obs, strong=strong_obs, valid=ok),
        )
    else:
        verdict.update(
            Q=quality,
            F=review["faithful"],
            D=pair and review["parent_transfer"],
            L=review["relation_ok"],
        )
    return verdict


@dataclass
class Slot:
    key: str
    root: dict
    base: dict
    plan: dict
    aim: str
    previous: dict | None = None

    @property
    def child(self):
        return "receipt" in self.base


def ce_packet(root, aims):
    return dict(
        domain=root["domain"],
        source=root["public"],
        benchmark_candidate=root["official"],
        slots={str(i): aim for i, aim in enumerate(aims, 1)},
    )


def prepare(api, entry):
    path, root = entry
    try:
        source = root["public"]
        solved = api.ask(path, "source", **source)
        cert = api.ask(
            path, "certify", source=source, submission=solved, benchmark_candidate=root["official"]
        )
        if not cert["valid"]:
            return [], dict(root=path, status="source_rejected", evidence=cert["evidence"])
        base = dict(source=source, submission=solved, certificate=cert)
        packet = ce_packet(root, api.config["ce"])
        plans = api.ask(path, "ce_plan", **packet)
        slots = [
            Slot(f"{path}/M{i}", root, base, plan, packet["slots"][i]) for i, plan in plans.items()
        ]
        return slots, dict(root=path, status="verified", source_evidence=sha(base))
    except InvalidReply as err:
        return [], dict(root=path, status="technical", evidence=str(err))


def branch(api, parent):
    slot, row = parent
    need(row["J"] and row["stage"] == "CE", "CF requires admitted CE")
    path = row["key"]
    plan, draft = row["plan"], row["draft"]
    base = dict(
        parent_id=row["task_id"],
        question=draft["question"],
        answer=draft["answer"],
        operation=plan["operation"],
        version=row["version"],
        receipt=sha(row),
        dimension=slot.aim,
    )
    aims = {str(i): aim for i, aim in enumerate(api.config["cf"], 1)}
    return plan_children(api, path, slot.root, base, aims)


def plan_children(api, path, root, base, aims):
    try:
        plans = api.ask(
            path, "cf_plan", domain=root["domain"], parent=base, parent_fp=sha(base), slots=aims
        )
        return [Slot(f"{path}/F{i}", root, base, plan, aims[i]) for i, plan in plans.items()], None
    except InvalidReply as err:
        return [], dict(parent=path, status="technical", evidence=str(err))


def inspect(api, slot, version):
    stage = "cf" if slot.child else "ce"
    key = f"{slot.key}/v{version}"
    root, base = slot.root, slot.base
    plan = dict(slot.plan, id="task")
    row = dict(
        key=key,
        stage=stage.upper(),
        version=version,
        source_id=root["source_id"],
        source_fp=root["fp"],
        split=root["split"],
        aim=slot.aim,
        upstream=sha(base),
        parent_task_id=base.get("parent_id", root["source_id"]),
        J=False,
    )
    try:
        if slot.previous and not slot.child:
            plan = api.ask(
                key,
                "repair",
                domain=root["domain"],
                source=base["source"],
                aim=slot.aim,
                plan=plan,
                previous=slot.previous,
            )
        row["plan"] = plan
        design = dict(domain=root["domain"], plan=plan, feedback=slot.previous)
        if slot.child:
            need(plan["parent_fp"] == sha(base), "direct parent drift")
            design["parent"] = base
        else:
            design["source"] = base["source"]
        draft = api.ask(key, stage + "_write", **design)
        row["draft"] = draft
        row["task_id"] = "caps-" + sha([root["fp"], key, draft])[:24]
        q = draft["question"]
        order = [int(sha([api.config["seed"], key, field])[0], 16) % 2 for field in ("weak", "pos")]
        weak, pos = order
        submissions = [draft["weak"], draft["answer"]]
        if weak:
            submissions.reverse()
        anon = dict(question=q, submissions=submissions)
        blind = api.ask(key, "blind", question=q)
        grade = api.ask(key, "grade", **anon)
        review_input = dict(
            **anon,
            ref_index=1 - weak,
            plan=plan,
            author_check=draft["check"],
            blind=blind,
            grade=grade,
        )
        probe = None
        if slot.child:
            for name, side in (("prior", base), ("current", draft)):
                review_input[name] = api.ask(
                    key + "/" + name,
                    "state",
                    question=side["question"],
                    answer=side["answer"],
                    focus=plan["focus"],
                )
            review_input["parent"] = base
        else:
            statements = [plan["positive"], plan["negative"]]
            if pos:
                statements.reverse()
            probe = api.ask(key, "probe", **anon, statements=statements)
            review_input.update(**base, statements=statements, probe=probe)
        review = api.ask(key, stage + "_review", **review_input)
        arb = api.ask(key, "arbitrate", **anon, blind=blind) if review["dispute"] else None
        row.update(
            order=order,
            review=review,
            arbitration=arb,
            basis=sha(review_input),
            **decide(grade, review, order, arb, probe),
        )
    except InvalidReply as err:
        row.update(status="technical", evidence=str(err))
    return row


def supervision(api, slot, row):
    root, draft, plan = slot.root, row["draft"], row["plan"]
    child = slot.child
    out = dict(
        task_id=row["task_id"],
        parent_task_id=row["parent_task_id"],
        split=root["split"],
        source_id=root["source_id"],
        source_fp=root["fp"],
        original_split=root["original_split"],
        version=row["version"],
        receipt=sha(row),
        generation=dict(
            generator_model=api.config["author"],
            mode=api.config["mode"],
            stage="fuzz" if child else "derivation",
            derivation_dimension=slot.base.get("dimension", slot.aim),
            fuzz_strategy=slot.aim if child else None,
        ),
        task=dict(
            question=draft["question"], domain=root["domain"], capability_tags=[plan["operation"]]
        ),
        supervision=dict(
            solution_strategy=plan["correction"],
            standard_answer=draft["answer"],
            expected_deliverable="written response",
            acceptance_criteria=[plan["rubric"]],
        ),
        verification=dict(
            verifier=api.config["review"],
            verification_result="verified",
            verification_method=api.config["mode"]
            + " blind solution, anonymous grading and review",
            evidence=[row["key"], row["review"]["evidence"]],
        ),
    )
    if child:
        out["fuzz_metadata"] = dict(
            parent_problem_id=row["parent_task_id"],
            changed_condition=slot.aim,
            old_condition=plan["old"],
            new_condition=plan["new"],
            expected_behavior_change=plan["prediction"],
            relation=plan["relation"],
            discriminative_cases=[dict(input=plan["focus"], transfer_error=plan["transfer"])],
        )
    return out


class Serial:
    map = staticmethod(map)

    def shutdown(self, **kwargs):
        pass


def run(api, sources, held):
    screen = Screen(sources, held)
    records, accepted, public, roots, errors = [], [], [], [], []
    folder = api.folder

    def collect_plans(fn, entries):
        slots = []
        for group, status in pool.map(lambda entry: fn(api, entry), entries):
            slots.extend(group)
            if status:
                (errors if status["status"] == "technical" else roots).append(status)
        return slots

    def assess(slots):
        admitted = []
        for version in range(api.config["revisions"] + 1):
            if not slots:
                break
            retry = []
            for slot, row in zip(slots, pool.map(lambda s: inspect(api, s, version), slots)):
                if row.get("status") == "technical":
                    errors.append(
                        dict(key=row["key"], status="technical", evidence=row["evidence"])
                    )
                else:
                    blocked = screen.check(slot.key, row["draft"]["question"])
                    g = row["quality"] and not blocked
                    passed = g and all(row[k] for k in ("QFDL" if slot.child else "E"))
                    row.update(
                        G=g, J=passed, blocked=blocked, status="accepted" if passed else "rejected"
                    )
                    if passed:
                        admitted.append((slot, row))
                        accepted.append(supervision(api, slot, row))
                        public.append(
                            dict(task_id=row["task_id"], question=row["draft"]["question"])
                        )
                    else:
                        slot.plan = row["plan"]
                        slot.previous = {
                            k: row[k] for k in ("draft", "review", "blocked", "signature")
                        }
                        if not slot.child:
                            slot.previous["probes"] = row["probes"]
                        retry.append(slot)
                freeze(folder / "records" / row["key"] / "result.json", encode(row), api.replay)
                records.append(row)
            slots = retry
        return admitted

    pool = ThreadPoolExecutor(max_workers=api.workers) if api.workers else Serial()
    try:
        entries = [(f"R{i:05}", s) for i, s in enumerate(sources, 1)]
        parents = assess(collect_plans(prepare, entries))
        if api.workers:
            print(f"CE {len(parents)}/{len(entries)*len(api.config['ce'])}", flush=True)
        children = assess(collect_plans(branch, parents)) if api.config["cf"] else []
        target_cf = len(parents) * len(api.config["cf"])
    except BaseException:
        api.halt.set()
        raise
    finally:
        pool.shutdown(wait=True, cancel_futures=True)
    summary = dict(sources=len(sources), roots=roots, requests=api.count, technical=errors)
    need(api.cached == api.initial_count, "unused receipts in replay")
    for stage, group, target in (
        ("CE", parents, len(sources) * len(api.config["ce"])),
        ("CF", children, target_cf),
    ):
        attempts = [r for r in records if r["stage"] == stage and "draft" in r]
        summary[stage] = dict(
            target=target,
            first_drafts=sum(r["version"] == 0 for r in attempts),
            revisions=sum(r["version"] > 0 for r in attempts),
            first_accepted=sum(r.get("J", False) and not r["version"] for r in attempts),
            accepted=len(group),
            unfilled=target - len(group),
        )
    for name, rows in (("public", public), ("accepted", accepted), ("decisions", records)):
        freeze(folder / (name + ".jsonl"), "".join(encode(r) + "\n" for r in rows), api.replay)
    freeze(folder / "summary.json", json.dumps(summary, ensure_ascii=False, indent=2), api.replay)
    return summary
