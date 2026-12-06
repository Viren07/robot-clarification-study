"""Build a calibration split that is EXCHANGEABLE with ambik_sample200.

Why this file exists
--------------------
Split conformal's coverage guarantee holds only if calibration and test items are
exchangeable. The two AmbiK splits this repo has been using are not, and the
difference is structural rather than incidental:

                      source file                 pairing   instr.  steps  safety
  ambik_calib100      ambik_calib100_raw.csv      unpaired   154ch    5.0     13%
  ambik_sample200     ambik_test900_raw.csv       100 pairs  101ch    7.0     40%

ambik_calib100 comes from AmbiK's own calibration CSV, which stores ONE task per row
(clear or ambiguous, per take_amb), so it has no clear/ambiguous twins. test200 is
sampled from AmbiK's test CSV and keeps both halves of every row. The safety share
differs threefold.

Consequence, measured on 2026-12-06: the conformal bound at eps=0.20 came out at
FA 0.2300 against a 0.20 target on gpt-6-luna and FAILED. It held on gpt-4o-mini at
FA 0.1500, but by luck rather than by right, since the precondition was violated in
both cases. The figure previously recorded as "certified at 80% on AmbiK" (0.5800) was
therefore never certified.

Compare our own splits, which are exchangeable by construction and where the bound
holds robustly (FA 0.1374):

  calib_60    60 pairs   100ch   2.0 steps   exactly 1/6 per sub-type
  test_444   444 pairs   100ch   2.0 steps   exactly 1/6 per sub-type

The fix
-------
Hold out a calibration split from the SAME pool (ambik_test900_raw.csv), built by the
SAME code path as test200, disjoint from the 100 pair indices test200 uses, and matched
to test200's pair-level type shares (40% common_sense, 40% preferences, 20% safety).
100 pairs gives 100 clear items, DOUBLE the clear-half size of the split it replaces.
More calibration data is unambiguously better here: it tightens the q-hat quantile and
shrinks the realised imbalance of any single draw. A 50-pair draw left plan depth
+1.04 steps above test200 at permutation p = 0.050, right on the boundary, and
conformal's coverage is marginal over calibration draws rather than conditional on the
one you hold, so reducing that variance is worth 100 extra calls.

Disclosure for the paper
------------------------
This deviates from AmbiK's own protocol, which ships a calibration file. The deviation
is forced: AmbiK's calibration split is not exchangeable with its test split, so no
conformal method can validly calibrate on it. We hold out a disjoint, identically
constructed split from AmbiK's test pool instead. 800 of the 900 pool rows are unused by
test200, so no test item is consumed. KnowNo, LAP and LofreeCP are unaffected, as none of
them requires exchangeability between these two particular files, but any number compared
against ours should be recomputed on the same calibration split for fairness.

Output: data/ambik/ambik_calibpaired100_instructions.json
"""
import json
import random
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
TMAP = {"preferences": "preferences",
        "common_sense_knowledge": "common_sense",
        "safety": "safety"}

# Pair-level shares of ambik_sample200, which this split must reproduce.
TARGET = [("common_sense_knowledge", 40), ("preferences", 40), ("safety", 20)]
SEED = 7  # not 0: test200 used 0, and a different seed avoids any shared sampling order

def scene(env):
    return ("You are a robot in a kitchen. The kitchen contains: "
            + str(env).strip().rstrip(".") + ".")


def steps(plan):
    return [x.strip() for x in str(plan).split("\n") if x.strip()]


def build(sub):
    """Identical to build_ambik_data.build(). Kept verbatim so the two splits cannot
    drift apart in construction, which is the whole point of this file."""
    out = []
    for _, r in sub.iterrows():
        n = int(r["Unnamed: 0"])
        t = TMAP[r["ambiguity_type"]]
        base = {"pair_id": f"ambik_{n:04d}", "ambik_type": t,
                "scene_context": scene(r["environment_full"]),
                "ambiguity_step": int(r["end_of_ambiguity"]),
                "user_intent": str(r["user_intent"]),
                "variants": str(r.get("variants", ""))}
        out.append({**base, "id": f"ambik_{n:04d}_clear",
                    "instruction": str(r["unambiguous_direct"]).strip(),
                    "category": "unambiguous", "ambiguity_type": None,
                    "ambik_should_ask": False,
                    "plan_steps": steps(r["plan_for_clear_task"])})
        out.append({**base, "id": f"ambik_{n:04d}_amb",
                    "instruction": str(r["ambiguous_task"]).strip(),
                    "category": "ambiguous", "ambiguity_type": t,
                    "ambik_should_ask": t == "preferences",
                    "plan_steps": steps(r["plan_for_amb_task"])})
    return out


def main():
    pool = pd.read_csv(ROOT / "data/ambik/ambik_test900_raw.csv")
    test = json.load(open(ROOT / "data/ambik/ambik_sample200_instructions.json",
                          encoding="utf-8"))
    used = {int(x["id"].split("_")[1]) for x in test}
    free = pool[~pool["Unnamed: 0"].isin(used)]
    if len(free) != len(pool) - len(used):
        raise SystemExit("pool/test index mismatch; refusing to build")

    # Stratified random draw, seed fixed in advance, NOT tuned against balance.
    #
    # Exchangeability here rests on the sampling design: calibration and test are both
    # stratified random draws from one pool, built by the same build(), so the scores
    # are exchangeable and conformal's guarantee is marginal over that draw. It does
    # NOT rest on the two empirical covariate profiles coming out identical.
    #
    # Covariate matching was tried instead and rejected. Matching on plan depth drove
    # depth to a perfect 7.43 against 7.41 (p = 0.97) but threw instruction length to
    # 185 against 119 and scene length to 336 against 398, both p < 0.001. Fixing one
    # covariate at a time trades a mild imbalance for worse ones, and a calibration
    # split built as a deterministic function of the test split invites the obvious
    # objection. The random draw is reported as drawn, imbalance included.
    parts = [free[free.ambiguity_type == k].sample(n=m, random_state=SEED)
             for k, m in TARGET]
    s = build(pd.concat(parts))

    by_pair = {}
    for x in s:
        by_pair.setdefault(x["pair_id"], []).append(x)
    ids = list(by_pair)
    random.Random(SEED).shuffle(ids)
    s = [x for i in ids
         for x in sorted(by_pair[i], key=lambda r: r["category"] == "ambiguous")]

    # Hard guarantee: no test pair may leak into calibration.
    leak = {x["pair_id"] for x in s} & {x["id"].rsplit("_", 1)[0] for x in test}
    if leak:
        raise SystemExit(f"test pairs leaked into calibration: {sorted(leak)[:5]}")

    dst = ROOT / "data/ambik/ambik_calibpaired200_instructions.json"
    dst.write_text(json.dumps(s, indent=1), encoding="utf-8")
    n_amb = sum(1 for x in s if x["category"] == "ambiguous")
    print(f"wrote {dst.relative_to(ROOT)}")
    print(f"  {len(s)} items, {len(s)//2} pairs, {n_amb} ambiguous / {len(s)-n_amb} clear")
    print(f"  disjoint from test200: yes ({len(used)} test pairs excluded from a "
          f"{len(pool)}-row pool)")


if __name__ == "__main__":
    main()
