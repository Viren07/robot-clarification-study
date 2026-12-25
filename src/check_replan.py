"""Check what replanning did, before spending anything on KnowNo. No API calls.

Three questions:
  1. Did the plan-length asymmetry actually go away? That is the whole point of item 4.
  2. Did our clear items keep the three parallel same-verb actions the templates rely on?
     If they did not, a shrinking gap afterwards would be about plans, not instructions.
  3. Are both halves of each pair now scored at the same step?

Usage: python src/check_replan.py
"""
import io
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SETS = [("AmbiK test", "data/ambik/ambik_sample200_instructions__replanned.json"),
        ("AmbiK calib", "data/ambik/ambik_calib100_instructions__replanned.json"),
        ("unscreened 102", "data/paired/unscreened/tmpl_ef_102__replanned.json"),
        ("our calib", "data/paired/final330/calib330_36__replanned.json")]


def load(p):
    f = ROOT / p
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


print("=" * 84)
print("1. Plan-length asymmetry, the thing item 4 exists to remove")
print("=" * 84)
print(f"{'set':<16} {'items':>6} {'replanned':>10} {'mean steps':>11} {'ctx before scored':>18}")
for lbl, p in SETS:
    d = load(p)
    if not d:
        print(f"{lbl:<16} file not found: {p}")
        continue
    rp = sum(1 for x in d if x.get("plan_model"))
    ln = [len(x["plan_steps"]) for x in d]
    ctx = [min(int(x.get("ambiguity_step", 0)), len(x["plan_steps"]) - 1) for x in d]
    print(f"{lbl:<16} {len(d):>6} {rp:>10} {sum(ln)/len(ln):>11.2f} {sum(ctx)/len(ctx):>18.2f}")
print("\n  before replanning: ours 2.44 steps / 0.14 context, AmbiK 7.41 / 2.14")

print()
print("=" * 84)
print("2. Did our clear items keep the template shape?")
print("=" * 84)
d = load("data/paired/unscreened/tmpl_ef_102__replanned.json")
if d:
    cl = [x for x in d if x["category"] == "unambiguous"]
    three = sum(1 for x in cl if len(x["plan_steps"]) == 3)
    same = sum(1 for x in cl
               if len({s.strip().split()[0].lower() for s in x["plan_steps"] if s.strip()}) == 1)
    st0 = sum(1 for x in cl if x.get("ambiguity_step") == 0)
    print(f"  clear items                     {len(cl)}")
    print(f"  exactly three plan steps        {three}/{len(cl)}   (was {len(cl)}/{len(cl)})")
    print(f"  one verb across all steps       {same}/{len(cl)}   (was {len(cl)}/{len(cl)})")
    print(f"  scored at step 0                {st0}/{len(cl)}")
    print(f"  step-count spread               {dict(sorted(Counter(len(x['plan_steps']) for x in cl).items()))}")
    if three < 0.8 * len(cl) or same < 0.8 * len(cl):
        print("\n  WARNING: the template structure did not survive. A smaller gap after this")
        print("  would be about plans rather than instructions. Stop and reconsider.")
    else:
        print("\n  Structure largely intact, so a gap change afterwards is about the instructions.")

print()
print("=" * 84)
print("3. Are both halves of each pair scored at the same step now?")
print("=" * 84)
for lbl, p in [("unscreened 102", "data/paired/unscreened/tmpl_ef_102__replanned.json")]:
    d = load(p)
    if not d:
        continue
    byid = {x["id"]: x for x in d}
    amb = [x for x in d if x["category"] == "ambiguous"]
    same = sum(1 for x in amb
               if x["paired_with"] in byid
               and byid[x["paired_with"]].get("ambiguity_step") == x.get("ambiguity_step"))
    print(f"  {lbl}: {same}/{len(amb)} pairs matched on the scored step")
    print("  (before replanning, on the 294-pair set, 301/330 matched)")
