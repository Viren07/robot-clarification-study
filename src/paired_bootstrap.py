"""Method-vs-method intervals that respect the paired design. No API calls.

src/report_final.py reports a margin as d = b1 - b2 with an interval built from
sqrt(se1^2 + se2^2). That treats the two methods as independent samples. They are not: every
method is scored on the SAME 444 pairs, so the two estimates are positively correlated and the
independent interval is too wide. Where two methods agree on most items, the honest interval is
much tighter.

This resamples PAIRS with replacement, recomputes both methods' balanced accuracy on each
resample, and takes the percentile interval of the difference. The pair is the unit because the
two halves of a pair are not independent of each other either.

Usage: python src/paired_bootstrap.py [--b 10000]
"""
import argparse
import io
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from run_knowno_v3 import scaled                                     # noqa: E402
from run_lofreecp import scores_of                                   # noqa: E402

R = ROOT / "results"
TAG = "final504"
EXCL = ("_superseded", "_dryrun")


def find(n):
    h = [p for p in R.rglob(n) if not any(e in str(p) for e in EXCL)]
    if not h:
        raise FileNotFoundError(n)
    return sorted(h, key=lambda p: p.stat().st_mtime, reverse=True)[0]


def jl(n):
    return [json.loads(l) for l in io.open(find(n), encoding="utf-8") if l.strip()]


def S(n):
    return json.load(io.open(find(n), encoding="utf-8"))


def knowno():
    s = S(f"{TAG}__knowno_v3__gpt-4o-mini__truth-judge__summary.json")
    out = {}
    for r in jl(f"{TAG}__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl"):
        if r.get("failed"):
            continue
        ps = [k for k, v in scaled(r["probs"]).items() if v >= 1 - s["qhat"]]
        a = len(ps) != 1 or "E" in ps
        out[r["id"]] = a if r["category"] == "ambiguous" else not a
    return out


def lap():
    s = S(f"{TAG}__lap_super__gpt-4o-mini__summary.json")
    out = {}
    for r in jl(f"{TAG}__lap_super__gpt-4o-mini__test.jsonl"):
        if r.get("failed"):
            continue
        ps = [k for k, v in dict(r["probs"]).items() if v >= 1 - s["qhat"]]
        a = len(ps) != 1 or "E" in ps
        out[r["id"]] = a if r["category"] == "ambiguous" else not a
    return out


def lofree():
    s = S(f"{TAG}__lofreecp__gpt-4o-mini__truth-judge__summary.json")
    out = {}
    for r in jl(f"{TAG}__lofreecp__gpt-4o-mini__truth-judge__test.jsonl"):
        if r.get("failed"):
            continue
        ps = [x for x, v in scores_of(r, s["lambda1"], s["lambda2"]).items() if v <= s["qhat"]]
        out[r["id"]] = (len(ps) > 1) if r["category"] == "ambiguous" else (len(ps) == 1)
    return out


def binary():
    out, seen = {}, set()
    for r in jl(f"{TAG}__gpt-4o-mini__planstep__binary__per_item.jsonl"):
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        a = r["binary_asked"]
        out[r["id"]] = a if r["category"] == "ambiguous" else not a
    return out


def ours():
    out = {}
    for r in jl(f"{TAG}__intervention__gpt-4o-mini__scope-step__test.jsonl"):
        if r.get("asked") is None:
            continue
        n = r.get("num_interpretations")
        a = (n != 1) if isinstance(n, int) and not isinstance(n, bool) else bool(r["asked"])
        out[r["id"]] = a if r["category"] == "ambiguous" else not a
    return out


def nohelp(ids):
    return {i: (False if i.startswith("amb_") else True) for i in ids}


ap = argparse.ArgumentParser()
ap.add_argument("--b", type=int, default=10000)
a = ap.parse_args()

ds = json.loads((ROOT / "data/paired/release/test_444.json").read_text(encoding="utf-8"))
pairs = [(x["id"], x["paired_with"]) for x in ds if x["category"] == "ambiguous"]
M = {"Binary": binary(), "KnowNo": knowno(), "LAP": lap(), "LofreeCP": lofree(),
     "OURS": ours()}
M["No Help"] = nohelp({i for p in pairs for i in p})
pairs = [p for p in pairs if all(p[0] in m and p[1] in m for m in M.values())]
print(f"{len(pairs)} pairs scored by every method\n")


def bal(m, idx):
    se = sum(m[pairs[i][0]] for i in idx) / len(idx)
    sp = sum(m[pairs[i][1]] for i in idx) / len(idx)
    return (se + sp) / 2


full = list(range(len(pairs)))
rnd = random.Random(0)
base = {k: bal(v, full) for k, v in M.items()}
print(f"{'method':<10} {'balanced':>9}")
for k, v in sorted(base.items(), key=lambda kv: -kv[1]):
    print(f"  {k:<8} {v:>9.4f}")

print(f"\nOURS minus each baseline, {a.b} bootstrap resamples over pairs")
print(f"  {'baseline':<10} {'diff':>8} {'paired 95%':>22} {'independent 95%':>20}")
for k in ("Binary", "KnowNo", "LAP", "LofreeCP", "No Help"):
    diffs = []
    for _ in range(a.b):
        idx = [rnd.randrange(len(pairs)) for _ in range(len(pairs))]
        diffs.append(bal(M["OURS"], idx) - bal(M[k], idx))
    diffs.sort()
    lo, hi = diffs[int(0.025 * a.b)], diffs[int(0.975 * a.b)]
    d = base["OURS"] - base[k]

    def se(m):
        s1 = sum(m[p[0]] for p in pairs) / len(pairs)
        s2 = sum(m[p[1]] for p in pairs) / len(pairs)
        return 0.5 * math.sqrt(s1 * (1 - s1) / len(pairs) + s2 * (1 - s2) / len(pairs))
    ind = 1.96 * math.sqrt(se(M["OURS"]) ** 2 + se(M[k]) ** 2)
    print(f"  {k:<10} {d:>+8.4f}   [{lo:+.4f}, {hi:+.4f}]   "
          f"[{d-ind:+.4f}, {d+ind:+.4f}]   width {hi-lo:.4f} vs {2*ind:.4f}")
