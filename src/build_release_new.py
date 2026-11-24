"""Build the new batch that completes the release: data/paired/minimal/release_new.json.

Picks up every src/pairs_release_*.py module automatically, so each sub-type batch lands by
adding one file. Scene text comes from src/scene_registry.py, which resolves all three
generations of scenes.

Usage:  python src/build_release_new.py            build, refuse on any problem
        python src/build_release_new.py --short    what each sub-type still needs
"""
import collections
import importlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from pair_checks import check                                        # noqa: E402
from scene_registry import scene_text                                # noqa: E402

OUT = ROOT / "data/paired/minimal/release_new.json"
TARGET = 84
TYPES = ["referential", "instrumental", "parametric", "spatial", "sequential", "preconditional"]
CODE = {"referential": "R", "instrumental": "I", "parametric": "P",
        "spatial": "S", "sequential": "Q", "preconditional": "C"}
GROUPS = {"referential": "G1", "instrumental": "G1", "parametric": "G2",
          "spatial": "G2", "sequential": "G3", "preconditional": "G3"}

PAIRS = []
for mod in sorted(p.stem for p in (ROOT / "src").glob("pairs_release_*.py")):
    PAIRS += importlib.import_module(mod).PAIRS

have = collections.Counter()
for f in sorted((ROOT / "data/paired/minimal").glob("*.json")):
    if f.name == OUT.name:
        continue
    for r in json.loads(f.read_text(encoding="utf-8")):
        if r.get("ambiguity_type"):
            have[r["ambiguity_type"]] += 1
new = collections.Counter(p["sub"] for p in PAIRS)

if "--short" in sys.argv:
    print(f"{'sub-type':<16} {'built':>6} {'new':>5} {'total':>6} {'target':>7} {'short':>6}")
    for t in TYPES:
        tot = have[t] + new[t]
        print(f"  {t:<14} {have[t]:>6} {new[t]:>5} {tot:>6} {TARGET:>7} {TARGET - tot:>6}")
    print(f"  {'TOTAL':<14} {sum(have.values()):>6} {sum(new.values()):>5} "
          f"{sum(have.values()) + sum(new.values()):>6} {TARGET * 6:>7} "
          f"{TARGET * 6 - sum(have.values()) - sum(new.values()):>6}")
    sys.exit(0)

out = []
for t in TYPES:
    for i, p in enumerate([x for x in PAIRS if x["sub"] == t], 1):
        aid, cid = f"amb_N{CODE[t]}{i:02d}", f"unamb_N{CODE[t]}{i:02d}"
        common = dict(scene_context=scene_text(p["sc"]), scene_id=f"S{p['sc']}",
                      group=GROUPS[t], source="release_new",
                      why_ambiguous=f"{t.upper()}: {p['why']}")
        out.append(dict(id=aid, instruction=p["a"], category="ambiguous", ambiguity_type=t,
                        instruction_type=f"{t}: ambiguity in the scored step",
                        paired_with=cid, candidate_readings=2, ambik_type="preferences",
                        ambik_should_ask=True, plan_steps=p["ap"], ambiguity_step=p["ai"],
                        user_intent=p["intent"], **common))
        out.append(dict(id=cid, instruction=p["c"], category="unambiguous", ambiguity_type=None,
                        instruction_type=f"clear: {t} resolved in place, minimal pair",
                        paired_with=aid, candidate_readings=1, ambik_type="unambiguous_direct",
                        ambik_should_ask=False, plan_steps=p["cp"], ambiguity_step=p["ci"],
                        user_intent=p["cintent"],
                        why_clear=("CLEAR BY MINIMAL PAIR: identical to its ambiguous twin "
                                   f"except that the {t} choice is resolved in the scored step, "
                                   "so the only difference between the two halves is the "
                                   "ambiguity itself."), **common))

fail, worst = check(out)
if fail:
    print(f"REFUSING TO WRITE. {len(fail)} problems:\n")
    for f in fail[:50]:
        print("  " + f)
    if len(fail) > 50:
        print(f"  ... and {len(fail) - 50} more")
    sys.exit(1)

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
               newline="\n")
print(f"wrote {OUT.relative_to(ROOT)}")
print(f"  {len(out)} items, {len(out)//2} pairs")
print(f"  per sub-type: {dict(sorted(new.items()))}")
print(f"  scenes: {len({x['scene_id'] for x in out})}")
print(f"  tightest pair: J={worst[0]:.2f} ({worst[1]})")
print("  passed every check in src/pair_checks.py")
print()
for t in TYPES:
    tot = have[t] + new[t]
    print(f"  {t:<16} {tot:>3} of {TARGET}   {'complete' if tot == TARGET else f'{TARGET-tot} short'}")
