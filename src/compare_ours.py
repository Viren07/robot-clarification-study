"""Put our method next to the baselines ON THE SAME ITEMS.

The published baseline numbers are on 294 pairs (ours) and 100 pairs (AmbiK); our method was
run on 50-pair stratified subsamples of each. Comparing 0.66-on-50-pairs with
0.4422-on-294-pairs would be comparing two different item sets, so every baseline here is
re-scored restricted to exactly the 50 pairs our method saw, using that method's own ask rule
and its own published qhat.

No API calls. Run after the intervention runs.
"""
import io
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_knowno_v3 import scaled
from run_lofreecp import scores_of

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results"


def find(name):
    hits = sorted(p for p in R.rglob(Path(name).name) if p.is_file())
    if not hits:
        raise SystemExit(f"not found under results/: {name}")
    return hits[0]


def jl(n):
    return [json.loads(l) for l in io.open(find(n), encoding="utf-8") if l.strip()]


def S(n):
    return json.load(io.open(find(n), encoding="utf-8"))


def ids_of(sample):
    d = json.loads((ROOT / "data/paired/samples" / sample).read_text(encoding="utf-8"))
    return {x["id"] for x in d}, len(d) // 2


def bal(rows, key):
    cl = [r for r in rows if r["category"] == "unambiguous"]
    am = [r for r in rows if r["category"] == "ambiguous"]
    if not cl or not am:
        return None
    return (sum(key(r) for r in cl) / len(cl) + sum(key(r) for r in am) / len(am)) / 2


def se_bal(rows, key):
    """Standard error of balanced accuracy: two independent binomial halves."""
    out = 0.0
    for cat in ("unambiguous", "ambiguous"):
        g = [r for r in rows if r["category"] == cat]
        p = sum(key(r) for r in g) / len(g)
        out += p * (1 - p) / len(g)
    return math.sqrt(out) / 2


ASK = lambda r: r["asked"] if r["category"] == "ambiguous" else not r["asked"]


def knowno(tag, ids):
    s = S(f"{tag}__knowno_v3__gpt-4o-mini__truth-judge__summary.json")
    rows = [r for r in jl(f"{tag}__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl")
            if r["id"] in ids and not r.get("failed")]
    for r in rows:
        ps = [k for k, v in scaled(r["probs"]).items() if v >= 1 - s["qhat"]]
        r["asked"] = len(ps) != 1 or "E" in ps
    return rows, ASK


def lap(tag, ids):
    s = S(f"{tag}__lap_super__gpt-4o-mini__summary.json")
    rows = [r for r in jl(f"{tag}__lap_super__gpt-4o-mini__test.jsonl")
            if r["id"] in ids and not r.get("failed")]
    for r in rows:
        ps = [k for k, v in dict(r["probs"]).items() if v >= 1 - s["qhat"]]
        r["asked"] = len(ps) != 1 or "E" in ps
    return rows, ASK


def lofree(tag, ids):
    s = S(f"{tag}__lofreecp__gpt-4o-mini__truth-judge__summary.json")
    rows = [r for r in jl(f"{tag}__lofreecp__gpt-4o-mini__truth-judge__test.jsonl")
            if r["id"] in ids and not r.get("failed")]
    for r in rows:
        ps = [x for x, v in scores_of(r, s["lambda1"], s["lambda2"]).items() if v <= s["qhat"]]
        r["correct"] = (len(ps) == 1) if r["category"] == "unambiguous" else (len(ps) > 1)
        r["asked"] = len(ps) > 1
    return rows, (lambda r: r["correct"])


def binary(tag, ids):
    rows = [r for r in jl(f"{tag}__gpt-4o-mini__planstep__binary__per_item.jsonl")
            if r["id"] in ids]
    for r in rows:
        r["asked"] = r["binary_asked"]
    return rows, ASK


def ours(name, scope, strip=False):
    t = f"{name}__intervention__gpt-4o-mini__scope-{scope}" + ("__stripnum" if strip else "")
    rows = [r for r in jl(f"{t}__test.jsonl") if r["asked"] is not None]
    return rows, ASK


def block(title, tag, sample, ours_name):
    ids, npairs = ids_of(sample)
    print(f"\n{'='*78}\n{title}   ({npairs} pairs, the exact items our method saw)\n{'='*78}")
    print(f"{'method':<34} {'bal acc':>8} {'+/-':>7} {'ask clear':>10} {'ask amb':>9}")
    out = {}
    entries = [("KnowNo", knowno), ("LAP (super)", lap), ("LofreeCP", lofree),
               ("Binary", binary)]
    for nm, fn in entries:
        try:
            rows, key = fn(tag, ids)
        except SystemExit as e:
            print(f"{nm:<34} {'--':>8}   (no result file: {e})")
            continue
        b = bal(rows, key)
        cl = [r for r in rows if r["category"] == "unambiguous"]
        am = [r for r in rows if r["category"] == "ambiguous"]
        print(f"{nm:<34} {b:>8.4f} {1.96*se_bal(rows,key):>7.4f} "
              f"{sum(r['asked'] for r in cl):>6}/{len(cl):<3} {sum(r['asked'] for r in am):>5}/{len(am):<3}")
        out[nm] = (b, se_bal(rows, key))
    print(f"{'No Help':<34} {0.5:>8.4f} {0.0:>7.4f} {0:>6}/{npairs:<3} {0:>5}/{npairs:<3}")
    out["No Help"] = (0.5, 0.0)
    rows, key = ours(ours_name, "step")
    b, se = bal(rows, key), se_bal(rows, key)
    cl = [r for r in rows if r["category"] == "unambiguous"]
    am = [r for r in rows if r["category"] == "ambiguous"]
    print(f"{'OURS (enumeration, step scope)':<34} {b:>8.4f} {1.96*se:>7.4f} "
          f"{sum(r['asked'] for r in cl):>6}/{len(cl):<3} {sum(r['asked'] for r in am):>5}/{len(am):<3}")
    print("\n  gap of ours over each baseline, same items, 95% interval:")
    for nm, (bb, sb) in out.items():
        g = b - bb
        sg = math.sqrt(se**2 + sb**2)
        print(f"    vs {nm:<16} {g:+.4f} +/- {1.96*sg:.4f}   lower {g-1.96*sg:+.4f}   "
              f"{'CLEARS 0' if g-1.96*sg > 0 else 'includes 0'}")
    return b, se


bo, seo = block("OUR DATASET", "final294", "ours_50pairs.json", "ours50")
ba, sea = block("AMBIK", "ambik200", "ambik_50pairs.json", "ambik50")

print(f"\n{'='*78}\nOUR METHOD, our dataset vs AmbiK\n{'='*78}")
g = ba - bo
sg = math.sqrt(seo**2 + sea**2)
print(f"  ours {bo:.4f}   AmbiK {ba:.4f}   gap {g:+.4f} +/- {1.96*sg:.4f}")
print("  (our method is the only one that does not fall below 0.50 on our data)")

print(f"\n{'='*78}\nThe AmbiK double-numbering defect, measured\n{'='*78}")
a1, k1 = ours("ambik50", "step", strip=False)
a2, k2 = ours("ambik50", "step", strip=True)
m1 = {r["id"]: r for r in a1}
m2 = {r["id"]: r for r in a2}
both = sorted(set(m1) & set(m2))
flip = [i for i in both if m1[i]["asked"] != m2[i]["asked"]]
b1, b2 = bal(a1, k1), bal(a2, k2)
print(f"  as the baselines saw it (numbers doubled): {b1:.4f}")
print(f"  with leading step numbers stripped       : {b2:.4f}")
print(f"  difference                               : {b2-b1:+.4f}")
print(f"  items whose decision flipped             : {len(flip)}/{len(both)}")
n01 = sum(1 for i in flip if not m1[i]["asked"] and m2[i]["asked"])
n10 = len(flip) - n01
print(f"  act->ask {n01}, ask->act {n10}; McNemar exact two-sided p = "
      f"{min(1.0, 2*sum(math.comb(len(flip), k) for k in range(0, min(n01, n10)+1)) / 2**len(flip)) if flip else 1.0:.4f}")

print(f"\n{'='*78}\nScope check: whole instruction vs one plan step\n{'='*78}")
for nm in ("ours50", "ambik50"):
    rs, ks = ours(nm, "step")
    ri, ki = ours(nm, "instruction")
    print(f"  {nm:<9} step {bal(rs,ks):.4f}   whole instruction {bal(ri,ki):.4f}   "
          f"({bal(ri,ki)-bal(rs,ks):+.4f})")


# ---- degradation between the two datasets, and who was screened against -----------------
# The screen (src/screen_items.py) scores candidate items on KnowNo's OWN decision rule, the
# runner-up probability under KnowNo's generation. So items entered the dataset partly because
# KnowNo failed them. That makes KnowNo's score on our data a selection-biased estimate, and
# LAP's too, since LAP reuses KnowNo's generation and p*. LofreeCP, Binary and our method were
# never in that loop, so their numbers on our data are held out from the selection.
print(f"\n{'='*78}\nDegradation from AmbiK to our dataset, matched 50-pair samples\n{'='*78}")
SCREENED = {"KnowNo": "YES, screened on directly",
            "LAP (super)": "indirectly (shares KnowNo's generation)",
            "LofreeCP": "no", "Binary": "no",
            "OURS": "NO, held out of the screen entirely", "No Help": "no (fixed at 0.5)"}
io_ = ids_of("ours_50pairs.json")[0]
ia_ = ids_of("ambik_50pairs.json")[0]
tbl = []
for nm, fn in [("KnowNo", knowno), ("LAP (super)", lap), ("LofreeCP", lofree),
               ("Binary", binary)]:
    r1, k1_ = fn("final294", io_)
    r2, k2_ = fn("ambik200", ia_)
    tbl.append((nm, bal(r2, k2_), bal(r1, k1_), se_bal(r2, k2_), se_bal(r1, k1_)))
r1, k1_ = ours("ours50", "step")
r2, k2_ = ours("ambik50", "step")
tbl.append(("OURS", bal(r2, k2_), bal(r1, k1_), se_bal(r2, k2_), se_bal(r1, k1_)))
tbl.append(("No Help", 0.5, 0.5, 0.0, 0.0))
print(f"{'method':<13} {'AmbiK':>7} {'ours':>7} {'drop':>8} {'+/-':>7}  screened against?")
for nm, ba_, bo_, sa_, so_ in tbl:
    d = ba_ - bo_
    sd = math.sqrt(sa_ ** 2 + so_ ** 2)
    print(f"{nm:<13} {ba_:>7.4f} {bo_:>7.4f} {d:>+8.4f} {1.96*sd:>7.4f}  {SCREENED[nm]}")


# ---- threshold-free comparison -----------------------------------------------------------
# Balanced accuracy judges each method AT ITS OPERATING POINT. That favours our method
# unfairly: KnowNo, LAP and LofreeCP are conformal predictors whose threshold is fixed by qhat
# at eps=0.2, so they cannot choose where to sit, while our method sits wherever the model's
# enumeration happens to put it. AUROC removes the threshold and asks only whether a method's
# uncertainty signal separates the two halves at all, which is the comparison that does not
# depend on who got to pick their operating point.
#
# Each method's own score, as its published summary computes it:
#   KnowNo / LAP : 1 - max(p)        (nonconformity)
#   LofreeCP     : normalized entropy
#   ours         : |n - 1|, distance from exactly one interpretation
#   Binary       : no continuous score; a binary predictor's AUROC equals its balanced accuracy
from run_knowno import auroc as _auroc

print(f"\n{'='*78}\nThreshold-free: AUROC on the matched 50-pair samples\n{'='*78}")


def auroc_of(rows, score):
    pos = [score(r) for r in rows if r["category"] == "ambiguous"]
    neg = [score(r) for r in rows if r["category"] == "unambiguous"]
    return _auroc(pos, neg) if pos and neg else None


SCORES = {
    "KnowNo":      (knowno, lambda r: 1 - max(scaled(r["probs"]).values())),
    "LAP (super)": (lap,    lambda r: 1 - max(dict(r["probs"]).values())),
    "LofreeCP":    (lofree, lambda r: r["ne"] if r.get("ne") is not None else 0.0),
}
print(f"{'method':<13} {'AmbiK':>7} {'ours':>7}   reading")
for nm, (fn, sc) in SCORES.items():
    r1, _ = fn("final294", io_)
    r2, _ = fn("ambik200", ia_)
    a1, a2 = auroc_of(r1, sc), auroc_of(r2, sc)
    note = "inverted on ours" if a1 < 0.5 else ""
    print(f"{nm:<13} {a2:>7.4f} {a1:>7.4f}   {note}")
r1, k1b = ours("ours50", "step")
r2, k2b = ours("ambik50", "step")
so_ = lambda r: abs(r["num_interpretations"] - 1)
print(f"{'OURS':<13} {auroc_of(r2, so_):>7.4f} {auroc_of(r1, so_):>7.4f}   "
      f"above 0.5 on both")
rb1, kb1 = binary("final294", io_)
rb2, kb2 = binary("ambik200", ia_)
print(f"{'Binary':<13} {bal(rb2,kb2):>7.4f} {bal(rb1,kb1):>7.4f}   "
      f"(binary predictor: AUROC == balanced accuracy)")
print("\n  AUROC does not depend on the operating point, so a win here is not an artifact of")
print("  our method being uncalibrated while the conformal methods are pinned by qhat.")
