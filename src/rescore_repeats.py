"""Rescore the AmbiK REPEAT runs under the fixed conformal quantile. No API calls.

rescore_all.sh re-ran run 1 of each method (ambik200). The repeats (ambik200_r2, _r3, _r4,
_drift, _probe3) were never in that script, so their summaries still carry the old quantile and
the multi-run means built from them are a mixture. All repeats share one calibration file per
method, so the fixed qhat is the same for every run and each can be rescored from its cached
test jsonl.

Usage: python src/rescore_repeats.py
"""
import io
import json
import math
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from run_knowno_v3 import scaled, qhat_from          # noqa: E402
from run_knowno import auroc                          # noqa: E402
from run_lofreecp import scores_of, true_score, GRID, EPS   # noqa: E402

import numpy as np
R = ROOT / "results"


def find(n):
    h = sorted(p for p in R.rglob(n) if p.is_file())
    return h[0] if h else None


def jl(n):
    p = find(n)
    return [json.loads(l) for l in io.open(p, encoding="utf-8") if l.strip()] if p else []


def halves(rows):
    return ([r for r in rows if r["category"] == "unambiguous"],
            [r for r in rows if r["category"] == "ambiguous"])


print("=" * 86)
print("AmbiK repeats rescored under the fixed quantile")
print("=" * 86)

# ---- KnowNo: one calibration file for all runs ----------------------------------------
cal = [r for r in jl("ambik_calib100_instructions__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl")
       if not r.get("failed")]
sc = [1 - max([scaled(r["probs"]).get(k, 0.0) for k in (r.get("true_options") or [])], default=0.0)
      for r in cal]
q, _, _ = qhat_from(sc)
print(f"\nKnowNo   fixed qhat {q:.6f} (shared by every AmbiK run)")
vals, aurs = [], []
for tag in ["ambik200", "ambik200_r2", "ambik200_r3", "ambik200_r4",
            "ambik200_drift", "ambik200_probe3"]:
    rows = [r for r in jl(f"{tag}__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl")
            if not r.get("failed")]
    if not rows:
        continue
    for r in rows:
        p = scaled(r["probs"])
        ps = [k for k, v in p.items() if v >= 1 - q]
        r["asked"] = len(ps) != 1 or "E" in ps
        r["uns"] = 1 - max(p.values())
    cl, am = halves(rows)
    b = ((1 - sum(r["asked"] for r in cl) / len(cl)) + sum(r["asked"] for r in am) / len(am)) / 2
    a = auroc([r["uns"] for r in am], [r["uns"] for r in cl])
    old = json.load(io.open(find(f"{tag}__knowno_v3__gpt-4o-mini__truth-judge__summary.json"),
                            encoding="utf-8"))["balanced_accuracy"]
    print(f"  {tag:<18} was {old:.4f}  ->  fixed {b:.4f}   AUROC {a:.4f}")
    vals.append(b)
    aurs.append(a)
print(f"  MEAN over {len(vals)} runs: {st.mean(vals):.4f}  sd {st.stdev(vals):.4f}   "
      f"AUROC mean {st.mean(aurs):.4f}")

# ---- LAP ------------------------------------------------------------------------------
cal = [r for r in jl("ambik_calib100_instructions__gpt-4o-mini__truth-judge__lap_super__gpt-4o-mini__calib.jsonl")
       if not r.get("failed")]
sc = [1 - max([dict(r["probs"]).get(k, 0.0) for k in (r.get("true_options") or [])], default=0.0)
      for r in cal]
q, _, _ = qhat_from(sc)
print(f"\nLAP      fixed qhat {q:.6f}")
vals = []
for tag in ["ambik200", "ambik200_r2", "ambik200_r3", "ambik200_r4"]:
    rows = [r for r in jl(f"{tag}__lap_super__gpt-4o-mini__test.jsonl") if not r.get("failed")]
    if not rows:
        continue
    for r in rows:
        ps = [k for k, v in dict(r["probs"]).items() if v >= 1 - q]
        r["asked"] = len(ps) != 1 or "E" in ps
    cl, am = halves(rows)
    b = ((1 - sum(r["asked"] for r in cl) / len(cl)) + sum(r["asked"] for r in am) / len(am)) / 2
    old = json.load(io.open(find(f"{tag}__lap_super__gpt-4o-mini__summary.json"),
                            encoding="utf-8"))["balanced_accuracy"]
    print(f"  {tag:<18} was {old:.4f}  ->  fixed {b:.4f}")
    vals.append(b)
print(f"  MEAN over {len(vals)} runs: {st.mean(vals):.4f}  sd {st.stdev(vals):.4f}")

# ---- LofreeCP: the lambda grid re-tunes, once, from the shared calibration -------------
cal = [r for r in jl("ambik_calib100_instructions__lofreecp__gpt-4o-mini__truth-judge__calib.jsonl")
       if not r.get("failed")]
half = len(cal) // 2
A, B = cal[:half], cal[half:]
best = None
for l1 in GRID:
    for l2 in GRID:
        s_ = [min(true_score(r, l1, l2), 1e6) for r in A]
        if sum(1 for x in s_ if math.isfinite(x)) < 10:
            continue
        qq, _, _ = qhat_from(s_)
        sizes, cov = [], []
        for r in B:
            keep = [k for k, v in scores_of(r, l1, l2).items() if v <= qq]
            sizes.append(len(keep))
            cov.append(bool(r["true_idx"]) and any(r["responses"][i] in keep for i in r["true_idx"]))
        c = float(np.mean(cov)) if cov else 0.0
        cand = (0 if c >= 1 - EPS else 1, float(np.mean(sizes)), -c, l1, l2, qq)
        if best is None or cand < best:
            best = cand
_, _, _, l1, l2, q = best
print(f"\nLofreeCP fixed lambda1={l1} lambda2={l2} qhat {q:.6f}")
vals = []
for tag in ["ambik200", "ambik200_r2", "ambik200_r3", "ambik200_r4"]:
    rows = [r for r in jl(f"{tag}__lofreecp__gpt-4o-mini__truth-judge__test.jsonl")
            if not r.get("failed")]
    if not rows:
        continue
    for r in rows:
        ps = [k for k, v in scores_of(r, l1, l2).items() if v <= q]
        r["ok"] = (len(ps) == 1) if r["category"] == "unambiguous" else (len(ps) > 1)
    cl, am = halves(rows)
    b = (sum(r["ok"] for r in cl) / len(cl) + sum(r["ok"] for r in am) / len(am)) / 2
    old = json.load(io.open(find(f"{tag}__lofreecp__gpt-4o-mini__truth-judge__summary.json"),
                            encoding="utf-8"))["balanced_accuracy"]
    print(f"  {tag:<18} was {old:.4f}  ->  fixed {b:.4f}")
    vals.append(b)
print(f"  MEAN over {len(vals)} runs: {st.mean(vals):.4f}  sd {st.stdev(vals):.4f}")
