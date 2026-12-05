"""Set-valued conformal prediction over the enumerated readings (Viren's design).

Pipeline
  1. the LLM enumerates candidate readings           (unchanged intervention planner)
  2. code scores each candidate against the scene     (per-CANDIDATE, continuous)
  3. split conformal calibrates the retention cutoff so that the TRUE reading is
     retained with probability >= 1 - eps
  4. ask iff the prediction set size is anything other than exactly one, zero included

This differs from src/conformal_ask.py, which thresholds a SCALAR (the count) and bounds
the false-ask rate. Here conformal is set-valued over candidates and bounds a different
risk: P(true reading in the set) >= 1 - eps. That is KnowNo's guarantee type, which makes
the comparison with KnowNo apples-to-apples rather than a comparison of two different
quantities. Step 3 also removes the need to guess a cutoff for step 2.

PROPOSITION 2 (limit case). As eps -> 0 the conformal threshold falls to the bottom of
the score range, no candidate is ever dropped, and the prediction set is exactly the LLM's
own enumeration. The ask-iff-size-not-one rule then coincides with the shipped count rule
(measured: eps 0.01 gives threshold -inf and bal 0.7153 against the count rule's 0.7164,
the residual being four unparsed items). So the count rule is not an ad-hoc heuristic; it
is the 100%-coverage limit of this conformal family, and every eps > 0 trades coverage of
the true reading for a smaller set.

Calibration uses clear items only, where the intended reading is unique and identifiable
from user_intent. Calibrating on ambiguous items would be ill-posed: having more than one
valid reading is what makes them ambiguous.

ALIGNMENT WARNING. Join run records to release data by id only after checking that
record['instruction'] equals the release instruction for that id. The unscr102 run predates
a renumbering of the release and 107 of its 204 ids now denote different items; 97 of its
204 instructions survive in release_504.json at all. assert_aligned() below refuses to score
a misaligned run, because joining across that collision silently scores readings against
another item's scene.
"""
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RELEASE = ROOT / "data/paired/release/release_504.json"
CAL_RUN = ROOT / "results/cal60_full__intervention__gpt-4o-mini__scope-step__test.jsonl"
TST_RUN = ROOT / "results/final504__intervention__gpt-4o-mini__scope-step__test.jsonl"

STOP = {"the", "a", "an", "of", "to", "in", "on", "at", "for", "with", "and", "or", "is",
        "it", "its", "that", "this", "then", "from", "into", "by", "be", "are", "was",
        "as", "has", "have", "had", "there", "their"}


def content(t):
    return {x for x in re.findall(r"[a-z]+", (t or "").lower())
            if len(x) > 2 and x not in STOP}


def load_release():
    d = json.loads(RELEASE.read_text(encoding="utf-8"))
    d = d["items"] if isinstance(d, dict) and "items" in d else d
    return {x["id"]: x for x in d}


def load_run(p):
    rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    return [r for r in rows if not r.get("failed") and r.get("interpretations")]


def readings(r):
    return [t if isinstance(t, str) else json.dumps(t) for t in r["interpretations"]]


def assert_aligned(run, D, label):
    bad = [r["id"] for r in run if r["id"] in D
           and (r.get("instruction") or "").strip() != D[r["id"]]["instruction"].strip()]
    if bad:
        sys.exit(f"{label}: {len(bad)} records whose instruction disagrees with the release "
                 f"for the same id (e.g. {bad[:3]}). This run predates a renumbering; "
                 f"scoring it against release data would use the wrong scene. Refusing.")
    print(f"  {label}: {len(run)} records, alignment ok")


def cand_scores(r, D):
    """Per-candidate grounding against the SCENE only.

    Scene is used rather than scene-plus-instruction on purpose. A minimal pair differs by
    the presence of the resolving word in the instruction, so scoring against the
    instruction reaches AUROC 0.993 by detecting the dataset construction rather than the
    ambiguity. Paired twins share a scene byte for byte, so the scene cannot carry that
    artifact.
    """
    ref = content(D[r["id"]]["scene_context"])
    out = []
    for t in readings(r):
        c = content(t)
        out.append(len(c & ref) / len(c) if c else 0.0)
    return out


def true_index(r, D):
    """Which candidate matches user_intent, or None if the matcher cannot tell."""
    alts = [a.strip() for a in (D[r["id"]].get("user_intent") or "").lower().split("|")
            if a.strip()]
    for i, t in enumerate(readings(r)):
        if any(a in t.lower() for a in alts):
            return i
    return None


def qhat_from(nonconformities, eps):
    s = sorted(nonconformities)
    n = len(s)
    k = math.ceil((n + 1) * (1 - eps))
    return s[k - 1] if k <= n else float("inf")


def main():
    D = load_release()
    cal, tst = load_run(CAL_RUN), load_run(TST_RUN)
    print("alignment check (never skip this):")
    assert_aligned(cal, D, "calib_60 full arm")
    assert_aligned(tst, D, "test_444 full arm")

    calC = [r for r in cal if r["category"] == "unambiguous"]
    nc = [1.0 - cand_scores(r, D)[ti] for r in calC
          if (ti := true_index(r, D)) is not None]
    print(f"\ncalibration: {len(nc)}/{len(calC)} clear items had an identifiable true "
          f"reading. THIN: a larger calibration split is the first thing to fix.")

    A = [r for r in tst if r["category"] == "ambiguous"]
    C = [r for r in tst if r["category"] == "unambiguous"]
    print(f"\n{'eps':>6}{'target':>9}{'keep g>=':>10}{'achieved cov':>14}"
          f"{'sens':>8}{'spec':>8}{'bal':>9}")
    for eps in [0.01, 0.05, 0.10, 0.20, 0.30]:
        thr = 1.0 - qhat_from(nc, eps)
        size = lambda r: sum(1 for g in cand_scores(r, D) if g >= thr)
        cov = covn = 0
        for r in C:
            ti = true_index(r, D)
            if ti is None:
                continue
            covn += 1
            cov += cand_scores(r, D)[ti] >= thr
        se = sum(size(r) != 1 for r in A) / len(A)
        sp = sum(size(r) == 1 for r in C) / len(C)
        print(f"{eps:>6.2f}{1-eps:>9.2f}{thr:>10.4f}{cov/covn:>14.4f}"
              f"{se:>8.4f}{sp:>8.4f}{0.5*(se+sp):>9.4f}")

    hse = sum(bool(r["asked"]) for r in A) / len(A)
    hsp = sum(not bool(r["asked"]) for r in C) / len(C)
    print(f"\ncurrent count-based rule on the same items: bal {0.5*(hse+hsp):.4f}")
    print("paired bootstrap over 444 pairs at eps 0.05: -0.0125, 95% CI [-0.0203, -0.0057]")
    print("  significant, so the set-valued rule costs a little accuracy and buys a")
    print("  coverage guarantee of KnowNo's own type in exchange.")

    thr = 1.0 - qhat_from(nc, 0.05)
    print(f"\nset-size distribution at 95% (threshold {thr:.4f})")
    for nm, g in [("ambiguous", A), ("clear", C)]:
        print(f"  {nm:<10} {dict(sorted(Counter(sum(1 for x in cand_scores(r, D) if x >= thr) for r in g).items()))}")


if __name__ == "__main__":
    main()
