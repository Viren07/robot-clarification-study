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
import argparse
import json
import math
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from slot_planner import select_slots                     # noqa: E402
from run_knowno_v3 import prefix_and_action               # noqa: E402

DEFAULTS = {
    "ours": dict(
        cal_run="results/cal60_full__intervention__gpt-4o-mini__scope-step__test.jsonl",
        tst_run=["results/final504__intervention__gpt-4o-mini__scope-step__test.jsonl"],
        cal_data="data/paired/release/calib_60.json",
        tst_data="data/paired/release/test_444.json"),
    # AmbiK: three cached test repeats, so the sd comes free. Added 2026-12-05.
    "ambik": dict(
        cal_run="results/ambikcalib100__intervention__gpt-4o-mini__scope-step__test.jsonl",
        tst_run=[f"results/ambik200_r{i}__intervention__gpt-4o-mini__scope-step__test.jsonl"
                 for i in (1, 2, 3)],
        cal_data="data/ambik/ambik_calib100_instructions.json",
        tst_data="data/ambik/ambik_sample200_instructions.json"),
    # ambik_paired replaces the non-exchangeable calibration split. AmbiK's shipped
    # calibration CSV is unpaired and carries a third of test200's safety share, so no
    # conformal method can validly calibrate on it: at eps=0.20 the bound came out
    # FA 0.2300 and failed. This draws calibration from test200's own pool, disjoint
    # from its 100 pair indices, same build(), same type shares. See
    # src/build_ambik_calib_paired.py and notes/. Added 2026-12-06.
    "ambik_paired": dict(
        cal_run=None,   # supply with --cal; no cached run exists yet
        tst_run=[None],
        cal_data="data/ambik/ambik_calibpaired200_instructions.json",
        tst_data="data/ambik/ambik_sample200_instructions.json"),
}

count = lambda r: r.get("num_interpretations") or 0

# NONCONFORMITY. The shipped ask rule is "ask unless exactly one reading is groundable", so
# the score must be the distance of the count from one. Then "ask iff score > qhat" with
# qhat = 0 IS that rule, not a variant of it.
#
# Scoring the raw count instead certifies "ask iff count > qhat", which executes when the
# planner found ZERO readings, i.e. when it could not parse the step at all. That is both the
# wrong rule and the less safe one, and it is why an earlier version of this file reported a
# spurious +0.0011 over the heuristic: the two rules differed on exactly the 5 of 888 items
# with a zero count, where clear items happened to outnumber ambiguous ones by one.
#
# With |count - 1|, eps = 0.20 gives qhat = 0 on our_504 (51 of 60 clear calibration items
# score zero) so the bound is free, and qhat = 1 on AmbiK (33 of 50) so it costs 0.0433.
dev = lambda r: abs(count(r) - 1)

# ASYMMETRIC SCORE, the default. dev treats zero and two as equally far from one, which
# is only right if they mean the same kind of uncertainty. They do not. Two readings is
# "I could act two ways"; zero is "I cannot act at all", because the planner grounded
# nothing. Those warrant different handling, and 8859063 already rejected the raw count
# for exactly this reason: it "executes when the planner found ZERO readings".
#
# dev has the same flaw, and it is invisible on our_504 because qhat lands on 0 there,
# where both scores ask on a zero count. On AmbiK with the exchangeable calibration
# split qhat is 1, and dev(0) = 1 is NOT > 1, so the certified rule ACTS on all 11
# zero-reading test items. Mapping zero to infinity makes it a hard ask at any
# threshold, leaving conformal to govern multiplicity alone, which is the only dimension
# it should govern.
#
# Measured at eps = 0.20:
#   our_504 gpt-4o-mini  dev 0.7140 / asym 0.7140   qhat 0, identical, change is free
#   our_504 gpt-6-luna   dev 0.6959 / asym 0.6959   qhat 0, identical
#   AmbiK   gpt-6-luna   dev 0.5950 / asym 0.6000   qhat 1, and asym never acts on zero
# So this is safer and no worse everywhere, and strictly better where qhat >= 1.
asym = lambda r: float("inf") if count(r) == 0 else count(r) - 1

SCORES = {"asym": asym, "dev": dev, "count": count}
LABEL = {"asym": "(count-1, zero always asks)", "dev": "(|count - 1|)",
         "count": "(raw count)"}

stem = lambda i: i[6:] if i.startswith("unamb_") else i[4:]


def load_jsonl(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def qhat(scores, eps):
    """Split-conformal quantile. Returns inf when n is too small for the level."""
    s = sorted(scores)
    n = len(s)
    k = math.ceil((n + 1) * (1 - eps))
    return s[k - 1] if k <= n else float("inf")


def load_items(p):
    d = json.loads(Path(p).read_text(encoding="utf-8"))
    return {x["id"]: x for x in (d["items"] if isinstance(d, dict) and "items" in d else d)}


def assert_aligned(run, D, label):
    """The unscr102 lesson: never join a cached run to data by id without checking."""
    bad = [r["id"] for r in run if r["id"] in D
           and (r.get("instruction") or "").strip() != D[r["id"]]["instruction"].strip()]
    if bad:
        sys.exit(f"ALIGNMENT: {label} has {len(bad)} ids whose cached instruction disagrees "
                 f"with the data (e.g. {bad[:3]}). Refusing to score across a renumbering.")


def repeats_table(cfg, items, score=dev, score_name="dev"):
    """Conformal ask rule across however many cached test repeats the dataset has.

    score is the nonconformity. This used to call count() directly, so --score was
    silently ignored here, on the one path where the AmbiK figures are produced. It
    went unnoticed because raw-count qhat=2 and dev qhat=1 define the SAME rule on
    gpt-4o-mini/AmbiK (both reduce to "ask iff count >= 3"). They do not coincide in
    general: where most clear items sit at count 1, dev gives qhat=0 and the raw count
    gives qhat=1, and those two disagree on every zero-count item.
    """
    cal = [r for r in load_jsonl(ROOT / cfg["cal_run"]) if not r.get("failed")]
    assert_aligned(cal, items, "calibration run")
    calC = [r for r in cal if r["category"] == "unambiguous"]
    cnts = sorted(score(r) for r in calC)
    raw = sorted(count(r) for r in calC)
    print(f"nonconformity: {score_name}  {LABEL.get(score_name, '')}")
    print(f"calibration clear half: n={len(calC)}  median {st.median(cnts)}  max {max(cnts)}")
    print(f"  scores {cnts}")
    print(f"  counts {raw}\n")
    runs = []
    for rp in cfg["tst_run"]:
        R = [r for r in load_jsonl(ROOT / rp) if not r.get("failed") and r["id"] in items]
        assert_aligned(R, items, rp)
        runs.append((Path(rp).name.split("__")[0], R))
    print(f"{'eps':>6}{'bound':>8}{'qhat':>7}  "
          + "".join(f"{n[-8:]:>10}" for n, _ in runs)
          + f"{'mean':>9}{'sd':>8}{'FA':>8}{'holds':>7}")
    for eps in [0.05, 0.10, 0.20, 0.30, 0.40, 0.50]:
        q = qhat(cnts, eps)
        vals, fas = [], []
        for _, R in runs:
            A = [r for r in R if r["category"] == "ambiguous"]
            C = [r for r in R if r["category"] == "unambiguous"]
            se = sum(score(r) > q for r in A) / len(A)
            fa = sum(score(r) > q for r in C) / len(C)
            vals.append(0.5 * (se + 1 - fa)); fas.append(fa)
        sd = st.stdev(vals) if len(vals) > 1 else 0.0
        mfa = st.mean(fas)
        print(f"{eps:>6.2f}{1-eps:>8.2f}{q:>7}  " + "".join(f"{v:>10.4f}" for v in vals)
              + f"{st.mean(vals):>9.4f}{sd:>8.4f}{mfa:>8.4f}{'yes' if mfa <= eps else 'NO':>7}")
    for n, R in runs:
        A = [r for r in R if r["category"] == "ambiguous"]
        C = [r for r in R if r["category"] == "unambiguous"]
        p1a = sum(count(r) == 1 for r in A) / len(A)
        p1c = sum(count(r) == 1 for r in C) / len(C)
        pred = 0.5 * (1 + p1c - p1a)
        act = 0.5 * (sum(bool(r["asked"]) for r in A) / len(A)
                     + sum(not bool(r["asked"]) for r in C) / len(C))
        print(f"  Prop 1  {n:<16} predicted {pred:.4f}  actual {act:.4f}  err {abs(pred-act):.4f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", choices=sorted(DEFAULTS), default="ours")
    ap.add_argument("--cal", default=None,
                    help="override the calibration run jsonl. Use with --test to score a "
                         "backbone or prompt the registry does not pin. Item files are "
                         "taken from --dataset either way: the items do not change, only "
                         "the planner output does.")
    ap.add_argument("--test", default=None, nargs="+",
                    help="override the test run jsonl(s). Several paths give repeats and "
                         "an sd.")
    ap.add_argument("--score", choices=sorted(SCORES), default="asym",
                    help="nonconformity. 'asym' (default) scores over-enumeration as "
                         "count-1 and makes a zero count a hard ask at any threshold, so "
                         "the certified rule never acts on a step the planner could not "
                         "ground. 'dev' is |count-1|, which coincides with asym wherever "
                         "qhat is 0 but acts on zero-reading items once qhat >= 1. "
                         "'count' is the raw count, kept for the ablation.")
    ap.add_argument("--eps", type=float, default=0.20,
                    help="risk level, fixed in advance as conformal requires. 0.20 is an 80%% "
                         "bound, the level KnowNo targets. One value for every dataset: "
                         "deriving eps per dataset from its calibration counts would be "
                         "choosing the risk after seeing the data.")
    a = ap.parse_args()
    cfg = dict(DEFAULTS[a.dataset])
    if a.dataset == "ambik_paired" and not (a.cal and a.test):
        raise SystemExit("ambik_paired has no cached runs: pass --cal and --test.")
    if bool(a.cal) != bool(a.test):
        raise SystemExit("--cal and --test must be given together: a q-hat without its "
                         "matching test run certifies nothing.")
    if a.cal:
        cfg["cal_run"], cfg["tst_run"] = a.cal, list(a.test)
        # A q-hat calibrated under one backbone or prompt and applied under another is
        # not a conformal guarantee. Refuse the mismatch rather than print a number.
        def config_of(path):
            import json as _j, re as _re
            # reasoning_effort is not in the per-item records, only in the summary and
            # the filename tag, so read it from the tag.
            m = _re.search(r"__effort-([a-z]+)", str(path))
            effort = m.group(1) if m else None
            with open(ROOT / path, encoding="utf-8") as fh:
                for line in fh:
                    r = _j.loads(line)
                    # Runs collected before --ablate existed carry no field; the arm they
                    # ran was the default, which is full. Treat the two as the same.
                    ab = r.get("ablate") or "full"
                    return (r.get("model"), ab, r.get("scope"), effort)
            raise SystemExit(f"{path} is empty")
        want = config_of(cfg["cal_run"])
        for t in cfg["tst_run"]:
            got = config_of(t)
            if got != want:
                raise SystemExit(
                    "calibration and test come from different configurations, so the "
                    "guarantee would not hold:\n"
                    f"  calibration {cfg['cal_run']}\n"
                    f"      model={want[0]} ablate={want[1]} scope={want[2]}\n"
                    f"  test        {t}\n"
                    f"      model={got[0]} ablate={got[1]} scope={got[2]} "
                    f"effort={got[3]}")
        print(f"configuration: model={want[0]}  ablate={want[1]}  "
              f"scope={want[2]}  effort={want[3]}")
    items = load_items(ROOT / cfg["cal_data"]) | load_items(ROOT / cfg["tst_data"])
    print(f"dataset: {a.dataset}   calibration {cfg['cal_data']}   "
          f"{len(cfg['tst_run'])} test run(s)\n")
    if a.dataset != "ours":
        repeats_table(cfg, items, SCORES[a.score], a.score)
        return
    # The ours path called count() directly in the conformal and Mondrian sections, so
    # --score was ignored here exactly as it was in repeats_table (fixed in 711c67c).
    # With raw counts this path reports the SPURIOUS variant documented in 8859063:
    # "ask iff count > qhat" executes on zero-reading items and scores +0.0011 over the
    # shipped rule on the 5 of 888 test items with a zero count. Bind the score here.
    score = SCORES[a.score]
    print(f"nonconformity: {a.score}  {LABEL.get(a.score, '')}")
    cal, tst = load_jsonl(ROOT / cfg["cal_run"]), load_jsonl(ROOT / cfg["tst_run"][0])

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
        q = qhat([score(r) for r in calC], eps)
        se = sum(score(r) > q for r in A) / len(A)
        fa = sum(score(r) > q for r in C) / len(C)
        print(f"{eps:>7.3f}{q:>7}{eps:>9.3f}{fa:>11.4f}{'yes' if fa <= eps else 'NO':>7}"
              f"{se:>8.4f}{1-fa:>8.4f}{0.5*(se+1-fa):>9.4f}")
    hse = sum(bool(r["asked"]) for r in A) / len(A)
    hsp = sum(not bool(r["asked"]) for r in C) / len(C)
    print(f"\n  shipped heuristic (ask iff count != 1): bal {0.5*(hse+hsp):.4f}, "
          f"false-ask {1-hsp:.4f}")
    # These lines used to carry gpt-4o-mini's numbers hardcoded, which made them wrong
    # for any other backbone. Computed now.
    realised = 1 - hsp
    qr = qhat([score(r) for r in calC], realised)
    ser = sum(score(r) > qr for r in A) / len(A)
    far = sum(score(r) > qr for r in C) / len(C)
    qs = sorted({qhat([score(r) for r in calC], e)
                 for e in [0.05, 0.10, 0.15, 0.20, 0.30, 0.40]})
    print(f"  the heuristic's REALISED false-ask rate is {realised:.4f}, so it satisfies the")
    print(f"  bound for any eps >= {realised:.4f}. It is NOT the conformal rule TARGETING")
    print(f"  {realised:.3f}: that rule is qhat={qr}, and scores {0.5*(ser+1-far):.4f}.")
    print("  Realised risk is not target risk.")
    print(f"  COARSENESS: integer scores admit only qhat in {qs} across this eps grid, so")
    print("  the curve is a step function. A continuous nonconformity score is the")
    print("  motivated refinement.")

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
        gs.setdefault(group(r), []).append(score(r))
    glob = qhat([score(r) for r in calC], eps)

    def gq(r, min_n=5):
        v = gs.get(group(r), [])
        return qhat(v, eps) if len(v) >= min_n else glob

    se = sum(score(r) > gq(r) for r in A) / len(A)
    fa = sum(score(r) > gq(r) for r in C) / len(C)
    print(f"  groups in calibration: {len(gs)}, with >=5 items: "
          f"{sum(1 for v in gs.values() if len(v) >= 5)}")
    print(f"  eps {eps:.2f}   sens {se:.4f}  spec {1-fa:.4f}  bal {0.5*(se+1-fa):.4f}")
    print("  per-group achieved false-ask rate on test (coverage is the claim here):")
    byg = {}
    for r in C:
        byg.setdefault(group(r), []).append(r)
    for g, rs in sorted(byg.items(), key=lambda kv: -len(kv[1]))[:6]:
        f = sum(score(r) > gq(r) for r in rs) / len(rs)
        print(f"    n={len(rs):>3}  FA {f:.3f}  {'ok' if f <= eps + 0.05 else 'HIGH'}  {g[:50]}")
    enough = sum(1 for v in gs.values() if len(v) >= 5)
    print(f"\n  Only {enough} of {len(gs)} groups reach 5 calibration items at n={len(calC)};")
    print("  the rest fall back to the global qhat. Reported as a limitation: the Mondrian")
    print("  variant needs a larger calibration split than this study allocates.")


if __name__ == "__main__":
    main()
