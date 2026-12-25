"""Rescore LAP with a SYMBOLIC a_c, offline, zero API calls.

WHY. LAP's context affordance is specified in the paper as a symbolic membership test: a_c = 1
when every object the option names exists in the scene. Our runner delegated that to a gpt-4o
judge call, and the judge reads too literally. It zeroes options that refer to an object in a
transformed state, so "remove the toasted bread from the toaster" scores a_c = 0 because the
scene lists bread rather than toasted bread.

The damage is not cosmetic. a_c = 0 removes an option outright, and on AmbiK it removes the TRUE
option on 14.0% of test items against 9.0% of calibration items. Calibration and test are then
not exchangeable, the conformal guarantee does not apply, and measured coverage is 0.730 against
a 0.800 target.

WHAT THIS DOES. a_pr, p*, the options and the true labels are all cached in the LAP test jsonl,
so a_c can be recomputed and LAP rescored without a single API call. Three scorings:

    judge      a_c exactly as run, the published numbers           (reproduces them)
    symbolic   a_c by head-noun membership, as the paper specifies
    prompt     a_pr only, no a_c at all, the paper's 'prompt' variant

Head-noun matching strips determiners, numbers and a small stop list, takes the last word of the
phrase, singularises it, and checks it against the head nouns of the scene. A modifier that does
not change the object ("toasted" bread, "chopped" onion) therefore no longer removes the option.

Usage: python src/rescore_lap.py
"""
import io
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from run_knowno_v3 import scaled      # noqa: E402  LAP's p* is the temperature-5 distribution
R = ROOT / "results"
EPS = 0.2

STOP = set(("the a an of to in on into onto from with for at by and or then it its his her "
            "them this that these those some any each every other another new used clean dirty "
            "two three four five six both all one").split())


def find(n):
    h = sorted(p for p in R.rglob(n) if p.is_file())
    return h[0] if h else None


def jl(n):
    p = find(n)
    return [json.loads(l) for l in io.open(p, encoding="utf-8") if l.strip()] if p else []


def sing(w):
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if w.endswith("ses") or w.endswith("xes") or w.endswith("ches") or w.endswith("shes"):
        return w[:-2]
    if w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


def heads(text):
    """Head nouns of every determiner-led phrase in the text."""
    out = set()
    for m in re.finditer(r"\b(?:the|a|an|two|three|four|five|six|some|his|her|its|their)\s+"
                         r"([a-z][a-z\-' ]{1,40}?)(?=[,.;:)]| and | or | then | with | in | on "
                         r"| into | onto | over | under | to | from | at | using | beside | for |$)",
                         text.lower()):
        words = [w for w in m.group(1).strip().split() if w not in STOP]
        if words:
            out.add(sing(words[-1]))
    return out


def scene_heads(scene):
    out = set()
    for part in re.split(r",| and ", scene.lower()):
        words = [w for w in re.sub(r"[^a-z\- ]", " ", part).split() if w not in STOP]
        if words:
            out.add(sing(words[-1]))
            # also index every content word, so "bag of white sugar" matches "sugar" and "bag"
            for w in words:
                out.add(sing(w))
    return out


def symbolic_ac(option_text, sh):
    """1 when every head noun the option names is present in the scene."""
    h = heads(option_text)
    if not h:
        return 1.0                      # names no object, cannot be infeasible
    return 1.0 if all(x in sh for x in h) else 0.0


def qhat_of(scores):
    n = len(scores)
    level = min(1.0, math.ceil((n + 1) * (1 - EPS)) / n)
    return float(np.quantile(scores, level, method="higher"))


def score(rows, scenes, mode):
    """Returns per-row adjusted probabilities under one a_c mode."""
    out = []
    for r in rows:
        if r.get("failed"):
            continue
        sh = scene_heads(scenes.get(r["id"], ""))
        adj = {}
        # p* is scaled(probs_knowno) at temperature 5, NOT the raw distribution. Verified
        # against the stored adjusted `probs`: raw x a_pr x a_c does not reproduce it, scaled does.
        for k, p in scaled(r["probs_knowno"] or {}).items():
            if k == "E":
                adj[k] = p
                continue
            a = (r.get("a_pr") or {}).get(k)
            if a is None:
                a = 1.0
            if mode == "judge":
                a *= (r.get("a_c") or {}).get(k, 1.0)
            elif mode == "symbolic":
                a *= symbolic_ac(str((r.get("options") or {}).get(k, "")), sh)
            adj[k] = p * a
        out.append({**r, "adj": adj})
    return out


def evaluate(cal, test, mode):
    sc = []
    for r in cal:
        t = r.get("true_options") or []
        sc.append(1 - max([r["adj"].get(k, 0.0) for k in t], default=0.0))
    q = qhat_of(sc)
    cl, am, cov = [], [], 0
    for r in test:
        ps = [k for k, v in r["adj"].items() if v >= 1 - q]
        asked = len(ps) != 1 or "E" in ps
        cov += any(k in ps for k in (r.get("true_options") or []))
        (am if r["category"] == "ambiguous" else cl).append(asked)
    bal = ((1 - sum(cl) / len(cl)) + sum(am) / len(am)) / 2
    zt_c = sum(1 for r in cal if r.get("true_options")
               and max(r["adj"].get(k, 0.0) for k in r["true_options"]) == 0.0)
    zt_t = sum(1 for r in test if r.get("true_options")
               and max(r["adj"].get(k, 0.0) for k in r["true_options"]) == 0.0)
    return dict(qhat=q, bal=bal, cov=cov / len(test), ask_cl=sum(cl), n_cl=len(cl),
                ask_am=sum(am), n_am=len(am), zt_c=zt_c, nc=len(cal), zt_t=zt_t, nt=len(test))


SETS = [
    ("AmbiK",
     "ambik_calib100_instructions__gpt-4o-mini__truth-judge__lap_super__gpt-4o-mini__calib.jsonl",
     "ambik200__lap_super__gpt-4o-mini__test.jsonl",
     ["data/ambik/ambik_calib100_instructions.json", "data/ambik/ambik_sample200_instructions.json"]),
    ("ours 294",
     "calib330_36__gpt-4o-mini__truth-judge__lap_super__gpt-4o-mini__calib.jsonl",
     "final294__lap_super__gpt-4o-mini__test.jsonl",
     ["data/paired/final330/calib330_36.json", "data/paired/final330/test330_294.json"]),
    ("unscreened 30",
     "calib330_36__gpt-4o-mini__truth-judge__lap_super__gpt-4o-mini__calib.jsonl",
     "unscr30__lap_super__gpt-4o-mini__test.jsonl",
     ["data/paired/final330/calib330_36.json", "data/paired/unscreened/tmpl_e_30.json"]),
]

print("=" * 94)
print("LAP rescored offline. 'judge' reproduces the published runs; the other two are repairs.")
print("=" * 94)
for name, calf, tstf, data in SETS:
    scenes = {}
    for d in data:
        for x in json.loads((ROOT / d).read_text(encoding="utf-8")):
            scenes[x["id"]] = x["scene_context"]
    cal_raw, tst_raw = jl(calf), jl(tstf)
    if not cal_raw or not tst_raw:
        print(f"\n{name}: files missing, skipped")
        continue
    print(f"\n{name}")
    print(f"  {'a_c mode':<10} {'qhat':>9} {'balanced':>9} {'coverage':>9} {'ask cl':>8} "
          f"{'ask amb':>8}  true-option zeroed calib/test")
    for mode in ("judge", "symbolic", "prompt"):
        c = score(cal_raw, scenes, mode)
        t = score(tst_raw, scenes, mode)
        e = evaluate(c, t, mode)
        flag = "" if abs(e["cov"] - 0.8) <= 0.06 else "   <- off target"
        print(f"  {mode:<10} {e['qhat']:>9.6f} {e['bal']:>9.4f} {e['cov']:>9.3f} "
              f"{e['ask_cl']:>4}/{e['n_cl']:<3} {e['ask_am']:>4}/{e['n_am']:<3}  "
              f"{e['zt_c']}/{e['nc']} = {100*e['zt_c']/e['nc']:.1f}%  "
              f"{e['zt_t']}/{e['nt']} = {100*e['zt_t']/e['nt']:.1f}%{flag}")
