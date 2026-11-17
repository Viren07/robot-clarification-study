"""Re-derive each method's ask decision from its cached test jsonl and slice the
balanced accuracy by the `source` tier recorded in the dataset. No API calls.

The ask rules are copied from each runner's own summarize() so the numbers here
reproduce the published summary exactly; the overall row is printed next to the
published value as a check that they do.
"""
import json, io, sys
from pathlib import Path
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_knowno_v3 import scaled
from run_lofreecp import scores_of

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results"


def find_result(name):
    """results/ is organized into results/<dataset>/<method>/, so resolve by name."""
    name = Path(name).name
    hits = sorted(p for p in R.rglob(name) if p.is_file())
    if not hits:
        raise SystemExit(f"{name} not found under results/")
    return hits[0]


def jl(p):
    return [json.loads(l) for l in io.open(find_result(p), encoding="utf-8") if l.strip()]


def summary(p):
    return json.load(io.open(find_result(p), encoding="utf-8"))


def find_data(name):
    """data/paired is split into lineage subfolders, so resolve by name, not by path."""
    hits = sorted((ROOT / "data/paired").rglob(name))
    if not hits:
        raise SystemExit(f"{name} not found under data/paired")
    return hits[0]


def tiers(dataset):
    d = json.load(io.open(find_data(dataset), encoding="utf-8"))
    src = {it["id"]: it["source"] for it in d}
    # A clear item carries no ambiguity_type of its own; it inherits its partner's, because a
    # sub-type's balanced accuracy needs both halves of that sub-type's pairs.
    typ = {it["id"]: it["ambiguity_type"] for it in d if it["ambiguity_type"]}
    for it in d:
        if not it["ambiguity_type"] and it.get("paired_with") in typ:
            typ[it["id"]] = typ[it["paired_with"]]
    return src, typ


SRC, TYPE = tiers("test330_294.json")


def bal(rows, key):
    """key(r) -> True when the row counts as right. Balanced over the two halves."""
    cl = [r for r in rows if r["category"] == "unambiguous"]
    am = [r for r in rows if r["category"] == "ambiguous"]
    if not cl or not am:
        return None, len(cl), len(am)
    return (sum(key(r) for r in cl) / len(cl) + sum(key(r) for r in am) / len(am)) / 2, len(cl), len(am)


def report(label, rows, key, published):
    rows = [r for r in rows if not r.get("failed")]
    ov, nc, na = bal(rows, key)
    print(f"\n{label}")
    print(f"  overall        {ov:.4f}   (published {published})   {nc} clear / {na} ambiguous")
    by = defaultdict(list)
    for r in rows:
        by[SRC.get(r["id"], "?")].append(r)
    for tier in ["template_78", "original_102", "blind_150", "?"]:
        if tier not in by:
            continue
        b, c, a = bal(by[tier], key)
        print(f"  {tier:<14} {b:.4f}   {c} clear / {a} ambiguous")
    byt = defaultdict(list)
    for r in rows:
        byt[TYPE.get(r["id"]) or "?"].append(r)
    print("  by sub-type:   " + "  ".join(
        f"{t[:5]} {bal(byt[t], key)[0]:.3f}" for t in sorted(byt)))


# ---- KnowNo -------------------------------------------------------------
s = summary("final294__knowno_v3__gpt-4o-mini__truth-judge__summary.json")
rows = jl(R / "final294__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl")
q = s["qhat"]
for r in rows:
    if r.get("failed"):
        continue
    p = scaled(r["probs"])
    ps = [k for k, v in p.items() if v >= 1 - q]
    r["asked"] = len(ps) != 1 or "E" in ps
report("KnowNo", rows, lambda r: r["asked"] if r["category"] == "ambiguous" else not r["asked"],
       s["balanced_accuracy"])

# ---- LAP ---------------------------------------------------------------
s = summary("final294__lap_super__gpt-4o-mini__summary.json")
rows = jl(R / "final294__lap_super__gpt-4o-mini__test.jsonl")
q = s["qhat"]
for r in rows:
    if r.get("failed"):
        continue
    ps = [k for k, v in dict(r["probs"]).items() if v >= 1 - q]   # scale=False in run_lap
    r["asked"] = len(ps) != 1 or "E" in ps
report("LAP (super)", rows, lambda r: r["asked"] if r["category"] == "ambiguous" else not r["asked"],
       s["balanced_accuracy"])

# ---- LofreeCP ----------------------------------------------------------
s = summary("final294__lofreecp__gpt-4o-mini__truth-judge__summary.json")
rows = jl(R / "final294__lofreecp__gpt-4o-mini__truth-judge__test.jsonl")
q, l1, l2 = s["qhat"], s["lambda1"], s["lambda2"]
for r in rows:
    if r.get("failed"):
        continue
    sc = scores_of(r, l1, l2)
    ps = [x for x, v in sc.items() if v <= q]
    # AmbiK's metrics.py rule, which is what the summary scores: an empty set is wrong on both
    r["correct"] = (len(ps) == 1) if r["category"] == "unambiguous" else (len(ps) > 1)
report("LofreeCP", rows, lambda r: r["correct"], s["balanced_accuracy"])

# ---- Binary ------------------------------------------------------------
rows = jl(R / "final294__gpt-4o-mini__planstep__binary__per_item.jsonl")
for r in rows:
    r["asked"] = r["binary_asked"]
report("Binary", rows, lambda r: r["asked"] if r["category"] == "ambiguous" else not r["asked"],
       json.load(io.open(find_result("final294__gpt-4o-mini__planstep__nohelp_binary__summary.json"),
                         encoding="utf-8"))[1]["balanced_accuracy"])


# ---- tier gaps against AmbiK, with bootstrap intervals -----------------
import math, random, glob, statistics as st
import numpy as np

RUN_SD_102 = 0.0280          # sd across the 8 fixed-item runs on the 102-pair set


def boot_se(rows, key, iters=4000, seed=7):
    cl = [r for r in rows if r["category"] == "unambiguous"]
    am = [r for r in rows if r["category"] == "ambiguous"]
    rnd = random.Random(seed)
    bs = [(sum(key(rnd.choice(cl)) for _ in cl) / len(cl)
           + sum(key(rnd.choice(am)) for _ in am) / len(am)) / 2 for _ in range(iters)]
    return float(np.std(bs, ddof=1))


def ambik_side(pat):
    fs = sorted(glob.glob(str(R / "**" / pat), recursive=True))
    vals = [json.load(io.open(f, encoding="utf-8"))["balanced_accuracy"] for f in fs]
    se_item = (lambda c: (c[1] - c[0]) / 3.92)(
        json.load(io.open(fs[0], encoding="utf-8"))["balanced_accuracy_ci95"])
    return st.mean(vals), st.stdev(vals), len(vals), \
        math.sqrt(se_item ** 2 + st.stdev(vals) ** 2 / len(vals))


def tier_gaps(label, rows, key, ambik_pat):
    rows = [r for r in rows if not r.get("failed")]
    am, asd, an, se_a = ambik_side(ambik_pat)
    print(f"\n{label}   AmbiK {am:.4f} (sd {asd:.4f}, n={an})")
    groups = {"ALL 294": rows}
    for t in ["template_78", "original_102", "blind_150"]:
        g = [r for r in rows if SRC.get(r["id"]) == t]
        if g:
            groups[t] = g
    for name, g in groups.items():
        npairs = sum(1 for r in g if r["category"] == "ambiguous")
        b = bal(g, key)[0]
        se_i = boot_se(g, key)
        se_run = RUN_SD_102 * math.sqrt(102 / npairs)
        se_o = math.sqrt(se_i ** 2 + se_run ** 2)
        gap = am - b
        seg = math.sqrt(se_o ** 2 + se_a ** 2)
        lo = gap - 1.96 * seg
        print(f"  {name:<13} {npairs:>3} pairs  bal {b:.4f}  gap {gap:+.4f} +/- {1.96*seg:.4f}  "
              f"lower {lo:+.4f}  >0 {lo>0}  >0.15 {lo>0.15}")


kn = jl(R / "final294__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl")
q = summary("final294__knowno_v3__gpt-4o-mini__truth-judge__summary.json")["qhat"]
for r in kn:
    if not r.get("failed"):
        ps = [k for k, v in scaled(r["probs"]).items() if v >= 1 - q]
        r["asked"] = len(ps) != 1 or "E" in ps
ASK = lambda r: r["asked"] if r["category"] == "ambiguous" else not r["asked"]
tier_gaps("KnowNo", kn, ASK, "ambik200*__knowno_v3__gpt-4o-mini__truth-judge__summary.json")

lp = jl(R / "final294__lap_super__gpt-4o-mini__test.jsonl")
q = summary("final294__lap_super__gpt-4o-mini__summary.json")["qhat"]
for r in lp:
    if not r.get("failed"):
        ps = [k for k, v in dict(r["probs"]).items() if v >= 1 - q]
        r["asked"] = len(ps) != 1 or "E" in ps
tier_gaps("LAP (super)", lp, ASK, "ambik200*__lap_super__gpt-4o-mini__summary.json")

lf = jl(R / "final294__lofreecp__gpt-4o-mini__truth-judge__test.jsonl")
s = summary("final294__lofreecp__gpt-4o-mini__truth-judge__summary.json")
for r in lf:
    if not r.get("failed"):
        ps = [x for x, v in scores_of(r, s["lambda1"], s["lambda2"]).items() if v <= s["qhat"]]
        r["correct"] = (len(ps) == 1) if r["category"] == "unambiguous" else (len(ps) > 1)
tier_gaps("LofreeCP", lf, lambda r: r["correct"],
          "ambik200*__lofreecp__gpt-4o-mini__truth-judge__summary.json")
