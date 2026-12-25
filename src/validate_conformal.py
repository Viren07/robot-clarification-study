"""Offline conformal audit of all three methods. No API calls.

Two questions, both raised when the AmbiK validation found an off-by-one in qhat_from:

  ITEM 4  qhat_from is shared by KnowNo, LAP and LofreeCP. np.quantile(level, method="higher")
          indexes by ceil(level*(n-1)); split conformal wants the ceil((n+1)(1-eps))-th smallest.
          The impact was measured for KnowNo only. Measure it for LAP and LofreeCP too.

  ITEM 5  LofreeCP's lambda search and its deliberate calibration half-split were never checked
          independently. Recompute both from the cached calibration file and confirm the
          published lambda1, lambda2 and qhat come back.

Usage: python src/validate_conformal.py
"""
import io
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from run_knowno_v3 import scaled                              # noqa: E402
from run_lofreecp import scores_of, true_score, GRID, EPS     # noqa: E402

R = ROOT / "results"


def find(n):
    h = sorted(p for p in R.rglob(n) if p.is_file())
    return h[0] if h else None


def jl(n):
    p = find(n)
    return [json.loads(l) for l in io.open(p, encoding="utf-8") if l.strip()] if p else []


def S(n):
    p = find(n)
    return json.load(io.open(p, encoding="utf-8")) if p else None


def q_runner(scores):
    n = len(scores)
    level = min(1.0, math.ceil((n + 1) * (1 - EPS)) / n)
    return float(np.quantile(scores, level, method="higher"))


def q_textbook(scores):
    n = len(scores)
    k = math.ceil((n + 1) * (1 - EPS))
    return sorted(scores)[min(k - 1, n - 1)]


def bal_from(test, qhat, keyfn):
    """keyfn returns CORRECTNESS for that item, so both halves are averaged directly.
    An earlier version also applied `1 -` to the clear half, inverting it twice; that is why
    the reproduction check below exists before any conclusion is drawn."""
    cl, am = [], []
    for r in test:
        (am if r["category"] == "ambiguous" else cl).append(bool(keyfn(r, qhat)))
    return (sum(cl) / len(cl) + sum(am) / len(am)) / 2, sum(cl), sum(am)


print("=" * 88)
print("ITEM 4. The qhat off-by-one, measured for every conformal method")
print("=" * 88)
print("The 'runner' column must reproduce the published balanced accuracy. If it does not,")
print("nothing else in this table can be trusted.")
print()
print(f"{'method':<10} {'set':<10} {'qhat runner':>12} {'qhat textbook':>14} "
      f"{'bal runner':>11} {'published':>10} {'bal textbook':>13} {'delta':>7}")

# ---- KnowNo and LAP share the ask rule; LofreeCP has its own ----------------------------
KL = [
    ("KnowNo", "AmbiK",
     "ambik_calib100_instructions__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl",
     "ambik200__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl", True),
    ("KnowNo", "ours294",
     "calib330_36__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl",
     "final294__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl", True),
    ("LAP", "AmbiK",
     "ambik_calib100_instructions__gpt-4o-mini__truth-judge__lap_super__gpt-4o-mini__calib.jsonl",
     "ambik200__lap_super__gpt-4o-mini__test.jsonl", False),
    ("LAP", "ours294",
     "calib330_36__gpt-4o-mini__truth-judge__lap_super__gpt-4o-mini__calib.jsonl",
     "final294__lap_super__gpt-4o-mini__test.jsonl", False),
]
for name, dset, calf, tstf, do_scale in KL:
    cal = [r for r in jl(calf) if not r.get("failed")]
    tst = [r for r in jl(tstf) if not r.get("failed")]
    if not cal or not tst:
        print(f"{name:<10} {dset:<10} files missing")
        continue
    sc = []
    for r in cal:
        p = scaled(r["probs"]) if do_scale else dict(r["probs"])
        sc.append(1 - max([p.get(k, 0.0) for k in (r.get("true_options") or [])], default=0.0))
    qr, qt = q_runner(sc), q_textbook(sc)

    def ask(r, q, do_scale=do_scale):
        p = scaled(r["probs"]) if do_scale else dict(r["probs"])
        ps = [k for k, v in p.items() if v >= 1 - q]
        a = len(ps) != 1 or "E" in ps
        return a if r["category"] == "ambiguous" else not a

    br, _, _ = bal_from(tst, qr, ask)
    bt, _, _ = bal_from(tst, qt, ask)
    tag = ("ambik200" if dset == "AmbiK" else "final294")
    meth = "knowno_v3__gpt-4o-mini__truth-judge" if name == "KnowNo" else "lap_super__gpt-4o-mini"
    pub = S(f"{tag}__{meth}__summary.json")
    pv = pub["balanced_accuracy"] if pub else float("nan")
    flag = "" if abs(pv - br) < 5e-4 else "  <- DOES NOT REPRODUCE"
    print(f"{name:<10} {dset:<10} {qr:>12.6f} {qt:>14.6f} {br:>11.4f} {pv:>10.4f} "
          f"{bt:>13.4f} {bt-br:>+7.4f}{flag}")

# ---- LofreeCP ---------------------------------------------------------------------------
for dset, calf, tstf in [
    ("AmbiK", "ambik_calib100_instructions__lofreecp__gpt-4o-mini__truth-judge__calib.jsonl",
     "ambik200__lofreecp__gpt-4o-mini__truth-judge__test.jsonl"),
    ("ours294", "calib330_36__lofreecp__gpt-4o-mini__truth-judge__calib.jsonl",
     "final294__lofreecp__gpt-4o-mini__truth-judge__test.jsonl"),
]:
    s = S(f"{'ambik200' if dset=='AmbiK' else 'final294'}__lofreecp__gpt-4o-mini__truth-judge__summary.json")
    cal = [r for r in jl(calf) if not r.get("failed")]
    tst = [r for r in jl(tstf) if not r.get("failed")]
    if not cal or not tst or not s:
        print(f"{'LofreeCP':<10} {dset:<10} files missing")
        continue
    l1, l2 = s["lambda1"], s["lambda2"]
    half = len(cal) // 2
    sc = [true_score(r, l1, l2) for r in cal[:half]]
    sc = [min(x, 1e6) for x in sc]
    qr, qt = q_runner(sc), q_textbook(sc)

    def correct(r, q):
        ps = [k for k, v in scores_of(r, l1, l2).items() if v <= q]
        return (len(ps) == 1) if r["category"] == "unambiguous" else (len(ps) > 1)

    br, _, _ = bal_from(tst, qr, lambda r, q: correct(r, q))
    bt, _, _ = bal_from(tst, qt, lambda r, q: correct(r, q))
    pv = s["balanced_accuracy"]
    flag = "" if abs(pv - br) < 5e-4 else "  <- DOES NOT REPRODUCE"
    print(f"{'LofreeCP':<10} {dset:<10} {qr:>12.6f} {qt:>14.6f} {br:>11.4f} {pv:>10.4f} "
          f"{bt:>13.4f} {bt-br:>+7.4f}{flag}")

print()
print("=" * 88)
print("ITEM 5. LofreeCP's lambda search and half-split, recomputed from the cached calibration")
print("=" * 88)
for dset, calf in [
    ("AmbiK", "ambik_calib100_instructions__lofreecp__gpt-4o-mini__truth-judge__calib.jsonl"),
    ("ours294", "calib330_36__lofreecp__gpt-4o-mini__truth-judge__calib.jsonl"),
]:
    pub = S(f"{'ambik200' if dset=='AmbiK' else 'final294'}__lofreecp__gpt-4o-mini__truth-judge__summary.json")
    cal = [r for r in jl(calf) if not r.get("failed")]
    if not cal or not pub:
        print(f"  {dset}: files missing")
        continue
    half = len(cal) // 2
    A, B = cal[:half], cal[half:]
    best = None
    for l1 in GRID:
        for l2 in GRID:
            s_ = [min(true_score(r, l1, l2), 1e6) for r in A]
            if sum(1 for x in s_ if math.isfinite(x)) < 10:
                continue
            q = q_runner(s_)
            sizes, cov = [], []
            for r in B:
                keep = [k for k, v in scores_of(r, l1, l2).items() if v <= q]
                sizes.append(len(keep))
                cov.append(bool(r["true_idx"]) and
                           any(r["responses"][i] in keep for i in r["true_idx"]))
            c = float(np.mean(cov)) if cov else 0.0
            sz = float(np.mean(sizes)) if sizes else 1e9
            cand = (0 if c >= 1 - EPS else 1, sz, -c, l1, l2, q)
            if best is None or cand < best:
                best = cand
    _, sz, negc, l1, l2, q = best
    ok = (abs(l1 - pub["lambda1"]) < 1e-9 and abs(l2 - pub["lambda2"]) < 1e-9
          and abs(q - pub["qhat"]) < 1e-6)
    print(f"  {dset}")
    print(f"    recomputed  lambda1={l1}  lambda2={l2}  qhat={q:.6f}  "
          f"val coverage={-negc:.3f}  mean set size={sz:.2f}")
    print(f"    published   lambda1={pub['lambda1']}  lambda2={pub['lambda2']}  "
          f"qhat={pub['qhat']:.6f}")
    print(f"    calibration pool {len(cal)} items, split {len(A)} to fit qhat / {len(B)} to tune "
          f"lambda; summary reports calibration_items_used={pub['calibration_items_used']}")
    print(f"    {'MATCH' if ok else 'MISMATCH, investigate'}")
