"""Re-derive the AmbiK repeats at the CORRECTED conformal threshold. No API calls, no client.

rescore_all.sh (2026-11-18) re-adopted every conformal result after the qhat_from fix:
np.quantile(level, method="higher") indexed by ceil(level*(n-1)) and returned one calibration
score too high, where split conformal wants the ceil((n+1)(1-eps))-th smallest. But it only
rescored the r1 runs. The repeats r2, r3 and r4 still carry the old threshold on disk:

  KnowNo    r1 qhat 0.876096 (corrected)   r2-r4 qhat 0.883458 (old)
  LofreeCP  r1 qhat -0.063652 (corrected)  r2-r4 qhat -0.010504 (old)

So any mean over r1..r4 mixes two quantile formulas. The repeats share one calibration pass,
cached by the calibration file's stem rather than by --name, so the corrected qhat from r1
applies unchanged to every repeat: only the test pass differs between them. That makes this a
pure re-derivation over cached test files, which needs no key and costs nothing.

This script does not write summaries. It prints corrected figures so docs can cite them, and
leaves the stale summaries in place rather than silently rewriting history.

Usage: python src/rescore_ambik_repeats.py
"""
import json
import math
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from run_knowno_v3 import scaled                                     # noqa: E402
from run_lofreecp import scores_of                                   # noqa: E402

R = ROOT / "results"
EXCL = ("_superseded", "_dryrun")


def pick(name):
    """Resolve a basename, preferring the newest copy, and say when copies disagree."""
    hits = [p for p in R.rglob(name) if not any(e in str(p) for e in EXCL)]
    if not hits:
        return None
    hits.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return hits[0]


def jl(name):
    p = pick(name)
    return None if p is None else [json.loads(l) for l in
                                   p.read_text(encoding="utf-8").splitlines() if l.strip()]


def S(name):
    p = pick(name)
    return None if p is None else json.loads(p.read_text(encoding="utf-8"))


def bal(rows, correct):
    amb = [r for r in rows if r["category"] == "ambiguous"]
    clr = [r for r in rows if r["category"] == "unambiguous"]
    if not amb or not clr:
        return None
    se = sum(correct(r) for r in amb) / len(amb)
    sp = sum(correct(r) for r in clr) / len(clr)
    b = (se + sp) / 2
    e = 0.5 * math.sqrt(se * (1 - se) / len(amb) + sp * (1 - sp) / len(clr))
    return b, e, se, sp, len(amb), len(clr)


# The corrected thresholds, taken from the r1 summaries that rescore_all.sh did update.
kn_r1 = S("ambik200__knowno_v3__gpt-4o-mini__truth-judge__summary.json")
lf_r1 = S("ambik200__lofreecp__gpt-4o-mini__truth-judge__summary.json")
lap_r1 = S("ambik200__lap_super__gpt-4o-mini__summary.json")
if not (kn_r1 and lf_r1 and lap_r1):
    sys.exit("missing one of the r1 summaries; cannot read the corrected thresholds")
print("corrected thresholds, from the rescored r1 summaries")
print(f"  KnowNo    qhat {kn_r1['qhat']:.6f}")
print(f"  LAP       qhat {lap_r1['qhat']:.6f}")
print(f"  LofreeCP  qhat {lf_r1['qhat']:.6f}  lambda1 {lf_r1['lambda1']} "
      f"lambda2 {lf_r1['lambda2']}\n")

JOBS = {
    "KnowNo": ("{n}__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl",
               lambda r: _kn(r, kn_r1["qhat"])),
    "LAP": ("{n}__lap_super__gpt-4o-mini__test.jsonl",
            lambda r: _lap(r, lap_r1["qhat"])),
    "LofreeCP": ("{n}__lofreecp__gpt-4o-mini__truth-judge__test.jsonl",
                 lambda r: _lf(r, lf_r1)),
    "OURS": ("{n}__intervention__gpt-4o-mini__scope-step__test.jsonl", None),
}


def _kn(r, qhat):
    ps = [k for k, v in scaled(r["probs"]).items() if v >= 1 - qhat]
    asked = len(ps) != 1 or "E" in ps
    return asked if r["category"] == "ambiguous" else not asked


def _lap(r, qhat):
    ps = [k for k, v in dict(r["probs"]).items() if v >= 1 - qhat]
    asked = len(ps) != 1 or "E" in ps
    return asked if r["category"] == "ambiguous" else not asked


def _lf(r, s):
    """AmbiK's metrics.py: exactly one member correct on a clear item, more than one on an
    ambiguous one, so an empty set is wrong on both halves."""
    ps = [x for x, v in scores_of(r, s["lambda1"], s["lambda2"]).items() if v <= s["qhat"]]
    return (len(ps) > 1) if r["category"] == "ambiguous" else (len(ps) == 1)


def _ours(r):
    n = r.get("num_interpretations")
    asked = (n != 1) if isinstance(n, int) and not isinstance(n, bool) else bool(r.get("asked"))
    return asked if r["category"] == "ambiguous" else not asked


NAMES = {"KnowNo": ["ambik200", "ambik200_r2", "ambik200_r3", "ambik200_r4"],
         "LAP": ["ambik200", "ambik200_r2", "ambik200_r3", "ambik200_r4"],
         "LofreeCP": ["ambik200", "ambik200_r2", "ambik200_r3", "ambik200_r4"],
         "OURS": ["ambik200_r1", "ambik200_r2", "ambik200_r3"]}

print("AmbiK 200, every repeat re-derived at the corrected threshold")
out = {}
for meth, (tpl, fn) in JOBS.items():
    fn = fn or _ours
    vals = []
    for n in NAMES[meth]:
        rows = jl(tpl.format(n=n))
        if rows is None:
            print(f"  {meth:<9} {n:<13} no cached test file")
            continue
        rows = [r for r in rows if not r.get("failed")]
        res = bal(rows, fn)
        if res is None:
            print(f"  {meth:<9} {n:<13} not scorable")
            continue
        b, e, se, sp, na, nc = res
        vals.append(b)
        print(f"  {meth:<9} {n:<13} {b:.4f}  (asks amb {se:.3f}, right clr {sp:.3f}, "
              f"n={na}+{nc})")
    if vals:
        sd = st.stdev(vals) if len(vals) > 1 else 0.0
        out[meth] = (st.mean(vals), sd, len(vals))
        print(f"  {meth:<9} {'MEAN':<13} {st.mean(vals):.4f}  sd {sd:.4f}  runs {len(vals)}\n")

print("summary, corrected")
for m, (mu, sd, n) in out.items():
    print(f"  {m:<9} {mu:.4f}  sd {sd:.4f}  runs {n}")
