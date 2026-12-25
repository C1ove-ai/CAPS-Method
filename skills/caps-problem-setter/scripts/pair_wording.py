"""Descriptive Chinese prompt diagnostics for matched sets. Never computes admission."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sys
from unicodedata import normalize

BASE = ("任选", "任意", "任一", "无论")
WIDE = BASE + ("任取", "自由", "随意", "均可", "都可", "都能", "均能", "不受", "不论",
               "不管", "互不", "独立", "无关", "不限", "搭配", "组合", "不影响")
ARMS = ("positive", "control")


def features(text):
    """Document presence of contiguous Chinese 2-4 grams. Do not bridge punctuation."""
    return {run[i:i+n] for run in re.findall(r"[\u4e00-\u9fff]+", text)
            for n in (2, 3, 4) for i in range(len(run)-n+1)}


def prepare(rows):
    seen = set()
    entries = []
    for row in rows:
        key = row["code"], row["arm"]
        values = row["values"]
        if (key in seen or key[1] not in ARMS or not row["prompt"].strip()
                or not isinstance(values, list) or not values or len(set(values)) != len(values)):
            raise ValueError(key)
        seen.add(key)
        text = normalize("NFKC", row["prompt"])
        entries.append(dict(code=key[0], arm=key[1], root=row.get("root", key[0]),
                            text=text, grams=features(text), many=len(values)>1,
                            control=key[1]=="control"))
    roots = defaultdict(set)
    for r in entries:
        roots[r["code"]].add(r["root"])
    if not roots or len(entries)!=2*len(roots) or any(len(v)!=1 for v in roots.values()):
        raise ValueError("Supply one complete pair per code with consistent roots.")
    return entries


def rule(entries, terms):
    """Presence predicts control or nonuniqueness. Count a prompt at most once."""
    def scores(items):
        bits = [any(t in r["text"] for t in terms) for r in items]
        return dict(n=len(items), hits=sum(bits),
                    guess_many=sum(h==r["many"] for r,h in zip(items,bits)),
                    guess_control=sum(h==r["control"] for r,h in zip(items,bits)),
                    hit_ids=[r["code"]+"/"+r["arm"] for r,h in zip(items,bits) if h])
    groups = {"all": entries}
    for arm in ARMS:
        groups[arm] = [r for r in entries if r["arm"]==arm]
    for name, flag in (("unique",False),("multiple",True)):
        groups[name] = [r for r in entries if r["many"]==flag]
    return {g:scores(items) for g,items in groups.items()}


def contrast(entries, target):
    """Largest presence gaps and a fixed, leave-root-out frequency vote."""
    classes = [Counter(),Counter()]
    by_root = defaultdict(lambda:[Counter(),Counter()])
    totals = Counter()
    sizes = defaultdict(Counter)
    for r in entries:
        flag, root = int(r[target]), r["root"]
        classes[flag].update(r["grams"])
        by_root[root][flag].update(r["grams"])
        totals[flag] += 1
        sizes[root][flag] += 1
    if min(totals[0],totals[1])==0:
        return None
    keys = set(classes[0]) | set(classes[1])
    def gap(t):
        return abs(classes[1][t]/totals[1] - classes[0][t]/totals[0])
    ranked = sorted(keys,key=lambda x:(-gap(x),len(x),x))
    examples = [[t,classes[0][t],classes[1][t]] for t in ranked[:10] if gap(t)]
    votes = Counter()
    for r in entries:
        root = r["root"]
        n,m = (totals[i]-sizes[root][i] for i in (0,1))
        if min(n,m)==0:
            votes["untested"] += 1
            continue
        a,b = by_root[root]
        score = sum(n*(classes[1][t]-b[t])-m*(classes[0][t]-a[t]) for t in r["grams"])
        if score==0:
            votes["tie"] += 1
        else:
            votes["correct" if (score>0)==r[target] else "wrong"] += 1
    return dict(top=examples, vote={k:votes[k] for k in ("correct","wrong","tie","untested")})


def diagnose(rows):
    entries = prepare(rows)
    return dict(pairs=len(entries)//2, base=rule(entries,BASE), wide=rule(entries,WIDE),
                terms={t:[sum(t in r["text"] for r in entries if r["arm"]==a)
                          for a in ARMS] for t in WIDE},
                arm_grams=contrast(entries,"control"), answer_grams=contrast(entries,"many"))


if __name__=="__main__":
    for name in sys.argv[1:]:
        print(json.dumps(diagnose(json.loads(Path(name).read_bytes())),ensure_ascii=False))
