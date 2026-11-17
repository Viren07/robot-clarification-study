"""Decompose where our dataset's hardness comes from: our items, the templates, or screening.

Four KnowNo measurements, all gpt-4o-mini, all judge-labelled, all calibrated on a held-out set:

  AmbiK            not ours,  no template, not screened
  blind_150        ours,      no template, not screened
  unscreened_30    ours,      template,    NOT screened   <- the new run
  template_78      ours,      template,    screened

Each step changes exactly one thing, so the differences attribute the hardness.

No API calls.
"""
import io
import json
import math
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_knowno_v3 import scaled
from run_knowno import auroc

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results"
RUN_SD_102 = 0.0280          # measured over 8 fixed-item runs on the 102-pair set


def find(n):
    h = sorted(p for p in R.rglob(n) if p.is_file())
    return h[0] if h else None


def jl(n):
    return [json.loads(l) for l in io.open(find(n), encoding="utf-8") if l.strip()]


def S(n):
    return json.load(io.open(find(n), encoding="utf-8"))


def score(rows, qhat):
    for r in rows:
        ps = [k for k, v in scaled(r["probs"]).items() if v >= 1 - qhat]
        r["asked"] = len(ps) != 1 or "E" in ps
        r["uns"] = 1 - max(scaled(r["probs"]).values())
    cl = [r for r in rows if r["category"] == "unambiguous"]
    am = [r for r in rows if r["category"] == "ambiguous"]
    bal = ((1 - sum(r["asked"] for r in cl) / len(cl)) + sum(r["asked"] for r in am) / len(am)) / 2
    au = auroc([r["uns"] for r in am], [r["uns"] for r in cl])
    return bal, au, len(am), sum(r["asked"] for r in cl), sum(r["asked"] for r in am)


# --- the four measurements ---------------------------------------------------------------
rows = {}

s = S("unscr30__knowno_v3__gpt-4o-mini__truth-judge__summary.json")
r = [x for x in jl("unscr30__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl") if not x.get("failed")]
rows["unscreened_30"] = score(r, s["qhat"]) + (None,)

s = S("final294__knowno_v3__gpt-4o-mini__truth-judge__summary.json")
all294 = [x for x in jl("final294__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl")
          if not x.get("failed")]
src = {x["id"]: x["source"] for x in
       json.loads((ROOT / "data/paired/final330/test330_294.json").read_text(encoding="utf-8"))}
for tier in ("blind_150", "template_78", "original_102"):
    rows[tier] = score([x for x in all294 if src.get(x["id"]) == tier], s["qhat"]) + (None,)

av, aa = [], []
for p in sorted(R.rglob("ambik200*__knowno_v3__gpt-4o-mini__truth-judge__summary.json")):
    d = json.load(io.open(p, encoding="utf-8"))
    av.append(d["balanced_accuracy"])
    aa.append(d["auroc_ambiguous_vs_clear"]["all_ambiguous"]["auroc"])
rows["AmbiK"] = (st.mean(av), st.mean(aa), 100, None, None, st.stdev(av) / math.sqrt(len(av)))

ORDER = ["AmbiK", "blind_150", "unscreened_30", "template_78"]
FLAGS = {"AmbiK": ("no", "no", "no"), "blind_150": ("yes", "no", "no"),
         "unscreened_30": ("yes", "yes", "NO"), "template_78": ("yes", "yes", "yes")}

print("=" * 90)
print("Where the hardness comes from. KnowNo, gpt-4o-mini, judge truth.")
print("=" * 90)
print(f"{'set':<15} {'ours?':<6} {'tmpl?':<6} {'screened?':<10} {'pairs':>6} {'balanced':>9} {'AUROC':>7}")
for k in ORDER:
    bal, au, n, _, _, _ = rows[k]
    o, t, s_ = FLAGS[k]
    print(f"{k:<15} {o:<6} {t:<6} {s_:<10} {n:>6} {bal:>9.4f} {au:>7.4f}")


def se_of(k):
    bal, au, n, _, _, extra = rows[k]
    return extra if extra is not None else RUN_SD_102 * math.sqrt(102 / n)


print()
print("=" * 90)
print("Each step changes exactly one thing")
print("=" * 90)
steps = [("AmbiK", "blind_150", "our items, written to the sub-type definitions"),
         ("blind_150", "unscreened_30", "writing to the TEMPLATES (no screening either side)"),
         ("unscreened_30", "template_78", "SCREENING the template items")]
for a, b, label in steps:
    d = rows[a][0] - rows[b][0]
    sg = math.sqrt(se_of(a) ** 2 + se_of(b) ** 2)
    print(f"  {label}")
    print(f"      {a} {rows[a][0]:.4f} -> {b} {rows[b][0]:.4f}   effect {d:+.4f} +/- {1.96*sg:.4f}"
          f"   lower {d-1.96*sg:+.4f}  {'CLEARS 0' if d-1.96*sg>0 else 'includes 0'}")
print()
tot = rows["AmbiK"][0] - rows["template_78"][0]
tmpl = rows["blind_150"][0] - rows["unscreened_30"][0]
scr = rows["unscreened_30"][0] - rows["template_78"][0]
print(f"  total AmbiK -> template_78: {tot:+.4f}")
print(f"     of which template design: {tmpl:+.4f}  ({100*tmpl/tot:.0f}%)")
print(f"     of which screening      : {scr:+.4f}  ({100*scr/tot:.0f}%)")
print(f"     of which our items alone: {rows['AmbiK'][0]-rows['blind_150'][0]:+.4f}  "
      f"({100*(rows['AmbiK'][0]-rows['blind_150'][0])/tot:.0f}%)")

print()
print("=" * 90)
print("The claim that survives: unscreened_30 against AmbiK")
print("=" * 90)
d = rows["AmbiK"][0] - rows["unscreened_30"][0]
sg = math.sqrt(se_of("AmbiK") ** 2 + se_of("unscreened_30") ** 2)
print(f"  AmbiK {rows['AmbiK'][0]:.4f}   unscreened_30 {rows['unscreened_30'][0]:.4f}")
print(f"  gap {d:+.4f} +/- {1.96*sg:.4f}   lower {d-1.96*sg:+.4f}   "
      f"{'CLEARS 0' if d-1.96*sg>0 else 'includes 0'}   (datasets as fixed artifacts)")
ci = S("unscr30__knowno_v3__gpt-4o-mini__truth-judge__summary.json")["balanced_accuracy_ci95"]
se_i = (ci[1] - ci[0]) / 3.92
se_o = math.sqrt(se_i ** 2 + (RUN_SD_102 * math.sqrt(102 / 30)) ** 2)
se_a = math.sqrt(0.0332 ** 2 + se_of("AmbiK") ** 2)
sg2 = math.sqrt(se_o ** 2 + se_a ** 2)
print(f"  same gap, datasets as samples: {d:+.4f} +/- {1.96*sg2:.4f}   lower {d-1.96*sg2:+.4f}"
      f"   {'clears' if d-1.96*sg2>0 else 'includes 0'}  (n=30 is small)")
