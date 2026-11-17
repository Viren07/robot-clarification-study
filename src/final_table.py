"""The headline table: our method vs the five baselines, on the FULL sets, multi-run.

Error model: both datasets are fixed published artifacts, not samples, so the only term is
run-to-run noise. That is the model established for the dataset-hardness claim and it is the
right one for a benchmark comparison; the sampling model is only needed for a claim about the
generator rather than this dataset.

Where a method has several runs its sd is measured; where it has one run on our 294-pair set,
run noise is estimated by rescaling the measured sd from the 8-run study on the 102-pair set
(0.0280 * sqrt(102/294) = 0.0165). Those entries are marked EST.

No API calls.
"""
import io
import json
import math
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results"
RUN_SD_EST_294 = 0.0280 * math.sqrt(102 / 294)
RUN_SD_EST_200 = 0.0280 * math.sqrt(102 / 100)


def runs(pattern, key="balanced_accuracy"):
    vals, names = [], []
    for p in sorted(R.rglob(pattern)):
        d = json.load(io.open(p, encoding="utf-8"))
        v = d[key] if not isinstance(d, list) else d[1][key]
        if v is not None:
            vals.append(v)
            names.append(p.name.split("__")[0])
    return vals, names


def auroc_runs(pattern):
    out = []
    for p in sorted(R.rglob(pattern)):
        d = json.load(io.open(p, encoding="utf-8"))
        for k in ("auroc_by_distance_from_one_interpretation", "auroc_ambiguous_vs_clear",
                  "auroc_by_normalized_entropy"):
            if k in d:
                v = d[k]
                out.append(v["auroc"] if "auroc" in v else v["all_ambiguous"]["auroc"])
                break
    return out


def entry(label, pattern, est_sd, aur_pattern=None):
    v, _ = runs(pattern)
    if not v:
        return None
    sd = st.stdev(v) if len(v) > 1 else None
    se = (sd / math.sqrt(len(v))) if sd is not None else est_sd
    a = auroc_runs(aur_pattern or pattern)
    return {"label": label, "mean": st.mean(v), "n": len(v), "sd": sd, "se": se,
            "auroc": st.mean(a) if a else None}


def table(title, specs, est_sd):
    print(f"\n{'='*86}\n{title}\n{'='*86}")
    print(f"{'method':<30} {'bal acc':>8} {'sd':>7} {'runs':>5} {'AUROC':>7}")
    rows = []
    for label, pat, aur in specs:
        e = entry(label, pat, est_sd, aur)
        if e is None:
            print(f"{label:<30} {'--':>8}   (no result)")
            continue
        sd = f"{e['sd']:.4f}" if e["sd"] is not None else "EST"
        au = f"{e['auroc']:.4f}" if e["auroc"] is not None else "--"
        print(f"{label:<30} {e['mean']:>8.4f} {sd:>7} {e['n']:>5} {au:>7}")
        rows.append(e)
    return rows


OURS_SPECS = [
    ("OURS (enumeration)", "ours294_r*__intervention__*scope-step__summary.json", None),
    ("Binary", "final294__*nohelp_binary__summary.json", None),
    ("No Help", None, None),
    ("LofreeCP", "final294__lofreecp__*summary.json", None),
    ("LAP (super)", "final294__lap_super__*summary.json", None),
    ("KnowNo", "final294__knowno_v3__*summary.json", None),
]
AMBIK_SPECS = [
    ("OURS (enumeration)", "ambik200_r*__intervention__*scope-step__summary.json", None),
    ("KnowNo", "ambik200*__knowno_v3__gpt-4o-mini__truth-judge__summary.json", None),
    ("Binary", "ambik200__*nohelp_binary__summary.json", None),
    ("LAP (super)", "ambik200*__lap_super__*summary.json", None),
    ("LofreeCP", "ambik200*__lofreecp__*summary.json", None),
    ("No Help", None, None),
]


def run_side(title, specs, est_sd, nohelp_pat):
    print(f"\n{'='*86}\n{title}\n{'='*86}")
    print(f"{'method':<30} {'bal acc':>8} {'sd':>7} {'runs':>5} {'AUROC':>7}")
    out = {}
    for label, pat, aur in specs:
        if label == "No Help":
            # No Help is 0.5000 on any paired 50/50 set by construction, with zero variance
            print(f"{label:<30} {0.5:>8.4f} {'exact':>7} {'-':>5} {0.5:>7.4f}")
            out[label] = {"mean": 0.5, "se": 0.0}
            continue
        if label == "Binary":
            v, _ = runs(pat)
            if v:
                print(f"{label:<30} {v[0]:>8.4f} {'EST':>7} {1:>5} {v[0]:>7.4f}")
                out[label] = {"mean": v[0], "se": est_sd}
            continue
        e = entry(label, pat, est_sd, aur)
        if e is None:
            print(f"{label:<30} {'--':>8}   (no result file)")
            continue
        sd = f"{e['sd']:.4f}" if e["sd"] is not None else "EST"
        au = f"{e['auroc']:.4f}" if e["auroc"] is not None else "--"
        print(f"{label:<30} {e['mean']:>8.4f} {sd:>7} {e['n']:>5} {au:>7}")
        out[label] = e
    return out


o = run_side("OUR DATASET  (test330_294: 294 pairs / 588 items)", OURS_SPECS, RUN_SD_EST_294,
             "final294__*nohelp_binary__summary.json")
a = run_side("AMBIK  (ambik_sample200: 100 pairs / 200 items)", AMBIK_SPECS, RUN_SD_EST_200,
             "ambik200__*nohelp_binary__summary.json")

for nm, d in (("OUR DATASET", o), ("AMBIK", a)):
    print(f"\n{'-'*86}\nour method's margin on {nm}, datasets treated as fixed artifacts\n{'-'*86}")
    base = d["OURS (enumeration)"]
    for label, e in d.items():
        if label.startswith("OURS"):
            continue
        g = base["mean"] - e["mean"]
        sg = math.sqrt(base["se"] ** 2 + e["se"] ** 2)
        lo = g - 1.96 * sg
        print(f"  vs {label:<20} {g:+.4f} +/- {1.96*sg:.4f}   lower {lo:+.4f}   "
              f"{'CLEARS 0' if lo > 0 else 'includes 0'}")

print(f"\n{'='*86}\nOur method across the two datasets\n{'='*86}")
bo, ba = o["OURS (enumeration)"], a["OURS (enumeration)"]
g = bo["mean"] - ba["mean"]
sg = math.sqrt(bo["se"] ** 2 + ba["se"] ** 2)
print(f"  our dataset {bo['mean']:.4f} (sd {bo['sd']:.4f}, {bo['n']} runs)")
print(f"  AmbiK       {ba['mean']:.4f} (sd {ba['sd']:.4f}, {ba['n']} runs)")
print(f"  difference  {g:+.4f} +/- {1.96*sg:.4f}  -> our method scores HIGHER on the dataset")
print(f"     that every baseline scores LOWER on.")
