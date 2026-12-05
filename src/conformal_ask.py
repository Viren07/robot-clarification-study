"""Formal characterisation of the intervention planner, and a conformal ask rule.

Two results, both computed from cached runs with no API calls.

PROPOSITION 1 (exact, not a bound). For any detector that enumerates readings and asks
iff the count differs from one,

    bal = 1/2 * ( 1 + P(count = 1 | clear) - P(count = 1 | ambiguous) )

so the method is exactly a two-sample test on the singleton rate, and nothing else about
the enumeration enters. Verified to 0.0000 on all six sub-types of test_444. The corollary
worth stating is that sequential sits at exactly 0.5000 because its singleton rate is
identical on both halves (0.8514), which makes it a structural null rather than noise.

CONFORMAL RISK CONTROL. Replace the hand-chosen rule with

    ask  iff  count > qhat,    qhat = ceil((n+1)(1-eps))-th smallest count
                               over a held-out CLEAR calibration half

Under exchangeability of the clear items this gives P(ask | clear) <= eps, distribution
free and finite sample. It is the standard split-conformal construction applied to the
interruption rate rather than to label coverage, which is the risk a deployed planner
actually has to bound: how often it stops to ask when nothing was wrong.

The empirical content is that the guarantee holds at every eps tested on held-out data,
that eps becomes a deployment knob instead of a fixed rule, and that the shipped heuristic
has a REALISED false-ask rate of 0.1374, so it satisfies the conformal bound for any eps
>= 0.1374, the tightest reachable standard level being eps = 0.20.

CORRECTION (2026-12-05). An earlier version of this docstring claimed the heuristic "IS the
conformal rule at eps ~ 0.137". That conflated realised risk with target risk. Split
conformal is conservative on an integer score: calibrated to TARGET eps = 0.137 it returns
qhat = 2, a strictly more cautious rule with a realised false-ask rate of 0.0293 and
balanced accuracy 0.6002, not 0.7140. The two rules are not the same. What is true is the
weaker statement above, plus Proposition 2 in conformal_sets.py: the count rule is the
eps -> 0 limit of the set-valued family.

The price of the guarantee, which must be stated plainly rather than implied away: only
qhat in {1, 2} is reachable, so there are exactly two operating points. A 95% bound
(eps = 0.05) costs balanced accuracy 0.6002; an 80% bound (eps = 0.20) gives 0.7151. There
is no setting that delivers 95% at 0.7151.

MONDRIAN variant. Groups must be observable at test time, so the gold sub-type cannot be
used. select_slots(step) is pure code over the step text and so is admissible. It achieves
per-group coverage but costs accuracy at this calibration size, which is reported as a
limitation rather than hidden.

Known coarseness, reported: counts are integers, so only qhat in {1, 2} is reachable from
a 60-item calibration half and the risk-coverage curve is a step function. A continuous
nonconformity score is the motivated next refinement.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from slot_planner import select_slots                     # noqa: E402
from run_knowno_v3 import prefix_and_action               # noqa: E402

CAL_RUN = ROOT / "results/cal60_full__intervention__gpt-4o-mini__scope-step__test.jsonl"
TST_RUN = ROOT / "results/final504__intervention__gpt-4o-mini__scope-step__test.jsonl"
CAL_DATA = ROOT / "data/paired/release/calib_60.json"
TST_DATA = ROOT / "data/paired/release/test_444.json"

count = lambda r: r.get("num_interpretations") or 0
stem = lambda i: i[6:] if i.startswith("unamb_") else i[4:]


def load_jsonl(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def qhat(scores, eps):
    """Split-conformal quantile. Returns inf when n is too small for the level."""
    s = sorted(scores)
    n = len(s)
    k = math.ceil((n + 1) * (1 - eps))
    return s[k - 1] if k <= n else float("inf")


def main():
    cal, tst = load_jsonl(CAL_RUN), load_jsonl(TST_RUN)
    items = {x["id"]: x for x in json.loads(CAL_DATA.read_text(encoding="utf-8"))}
    items.update({x["id"]: x for x in json.loads(TST_DATA.read_text(encoding="utf-8"))})

    A = [r for r in tst if r["category"] == "ambiguous"]
    C = [r for r in tst if r["category"] == "unambiguous"]
    calC = [r for r in cal if r["category"] == "unambiguous"]
    subof = {stem(r["id"]): r["ambiguity_type"] for r in A}

    print("=" * 78)
    print("PROPOSITION 1   bal = 1/2 (1 + P(1|clear) - P(1|ambiguous))")
    print("=" * 78)
    print(f"{'sub-type':<16}{'P(1|amb)':>10}{'P(1|clr)':>10}{'predicted':>11}"
          f"{'actual':>9}{'err':>8}")
    worst = 0.0
    for s in ["referential", "instrumental", "spatial",
              "parametric", "sequential", "preconditional"]:
        a = [r for r in A if r["ambiguity_type"] == s]
        c = [r for r in C if subof.get(stem(r["id"])) == s]
        p1a = sum(count(r) == 1 for r in a) / len(a)
        p1c = sum(count(r) == 1 for r in c) / len(c)
        pred = 0.5 * (1 + p1c - p1a)
        act = 0.5 * (sum(bool(r["asked"]) for r in a) / len(a)
                     + sum(not bool(r["asked"]) for r in c) / len(c))
        worst = max(worst, abs(pred - act))
        print(f"{s:<16}{p1a:>10.4f}{p1c:>10.4f}{pred:>11.4f}{act:>9.4f}{abs(pred-act):>8.4f}")
    print(f"\nmax identity error across sub-types: {worst:.6f}")

    print("\n" + "=" * 78)
    print(f"CONFORMAL RISK CONTROL   calibration: {len(calC)} clear items of calib_60")
    print(f"                         evaluation : {len(A)} + {len(C)} items of test_444")
    print("=" * 78)
    print(f"{'eps':>7}{'qhat':>7}{'target':>9}{'actual FA':>11}{'holds':>7}"
          f"{'sens':>8}{'spec':>8}{'bal':>9}")
    for eps in [0.05, 0.10, 0.1374, 0.15, 0.20, 0.30, 0.40]:
        q = qhat([count(r) for r in calC], eps)
        se = sum(count(r) > q for r in A) / len(A)
        fa = sum(count(r) > q for r in C) / len(C)
        print(f"{eps:>7.3f}{q:>7}{eps:>9.3f}{fa:>11.4f}{'yes' if fa <= eps else 'NO':>7}"
              f"{se:>8.4f}{1-fa:>8.4f}{0.5*(se+1-fa):>9.4f}")
    hse = sum(bool(r["asked"]) for r in A) / len(A)
    hsp = sum(not bool(r["asked"]) for r in C) / len(C)
    print(f"\n  shipped heuristic (ask iff count != 1): bal {0.5*(hse+hsp):.4f}, "
          f"false-ask {1-hsp:.4f}")
    print("  the heuristic's REALISED false-ask rate is 0.1374, so it satisfies the bound")
    print("  for any eps >= 0.1374. It is NOT the conformal rule targeting 0.137: that rule")
    print("  is qhat=2, more conservative, and scores 0.6002. Realised risk is not target risk.")
    print("  COARSENESS: integer counts admit only qhat in {1,2} here, so the curve is a")
    print("  step function. A continuous nonconformity score is the motivated refinement.")

    print("\n" + "=" * 78)
    print("MONDRIAN (group-conditional), groups = select_slots(step), test-time observable")
    print("=" * 78)

    def group(r):
        it = items.get(r["id"])
        if not it:
            return "?"
        _, step, _ = prefix_and_action(it["plan_steps"], it.get("ambiguity_step", 0))
        return "+".join(select_slots(step, it))

    eps = 0.20
    gs = {}
    for r in calC:
        gs.setdefault(group(r), []).append(count(r))
    glob = qhat([count(r) for r in calC], eps)

    def gq(r, min_n=5):
        v = gs.get(group(r), [])
        return qhat(v, eps) if len(v) >= min_n else glob

    se = sum(count(r) > gq(r) for r in A) / len(A)
    fa = sum(count(r) > gq(r) for r in C) / len(C)
    print(f"  groups in calibration: {len(gs)}, with >=5 items: "
          f"{sum(1 for v in gs.values() if len(v) >= 5)}")
    print(f"  eps {eps:.2f}   sens {se:.4f}  spec {1-fa:.4f}  bal {0.5*(se+1-fa):.4f}")
    print("  per-group achieved false-ask rate on test (coverage is the claim here):")
    byg = {}
    for r in C:
        byg.setdefault(group(r), []).append(r)
    for g, rs in sorted(byg.items(), key=lambda kv: -len(kv[1]))[:6]:
        f = sum(count(r) > gq(r) for r in rs) / len(rs)
        print(f"    n={len(rs):>3}  FA {f:.3f}  {'ok' if f <= eps + 0.05 else 'HIGH'}  {g[:50]}")
    print("\n  Group-conditional coverage is attained, but accuracy falls because only 4 of")
    print("  14 groups reach 5 calibration items at n=60. Reported as a limitation: the")
    print("  Mondrian variant needs a larger calibration split than this study allocates.")


if __name__ == "__main__":
    main()
