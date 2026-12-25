"""Build the unscreened template test set from src/pairs_tmpl_e.py.

Separate from build_paired.py on purpose. This set is not part of final_330 and must not be
merged into it: its whole value is that no item in it was ever screened, revised or dropped,
and merging would destroy that property the first time anyone rebuilt the dataset.

Schema matches build_paired.py exactly so every runner reads it without changes.

Usage: python src/build_unscreened.py
"""
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from build_paired import SC, CODE, GROUPS, scene_text          # noqa: E402
from pairs_tmpl_e import PAIRS as PAIRS_E                       # noqa: E402
from pairs_tmpl_f import PAIRS as PAIRS_F                       # noqa: E402

# Batch E (30) and batch F (72) are one unscreened set of 102 pairs, 17 per sub-type.
PAIRS = PAIRS_E + PAIRS_F

OUT = ROOT / "data/paired/unscreened/tmpl_ef_102.json"
TYPES = ["referential", "instrumental", "parametric", "spatial", "sequential", "preconditional"]

out = []
for t in TYPES:
    for i, p in enumerate([x for x in PAIRS if x["sub"] == t], 1):
        aid, cid = f"amb_UE{CODE[t]}{i:02d}", f"unamb_UE{CODE[t]}{i:02d}"
        common = dict(scene_context=scene_text(p["sc"]), scene_id=f"S{p['sc']}",
                      group=GROUPS[t], source="unscreened_102",
                      why_ambiguous=f"{t.upper()}: {p['why']}")
        out.append(dict(id=aid, instruction=p["a"], category="ambiguous", ambiguity_type=t,
                        instruction_type=f"{t}: ambiguity outside the scored step",
                        paired_with=cid, candidate_readings=2, ambik_type="preferences",
                        ambik_should_ask=True, plan_steps=p["ap"], ambiguity_step=p["ai"],
                        user_intent=p["intent"], **common))
        out.append(dict(id=cid, instruction=p["c"], category="unambiguous", ambiguity_type=None,
                        instruction_type="clear: three same-verb actions to arbitrary destinations",
                        paired_with=aid, candidate_readings=1, ambik_type="unambiguous_direct",
                        ambik_should_ask=False, plan_steps=p["cp"], ambiguity_step=p["ci"],
                        user_intent=p["cintent"],
                        why_clear=("CLEAR BY CONSTRUCTION: three same-verb actions, each with its "
                                   "own named object and destination, so no step leaves a choice."),
                        **common))

byid = {x["id"]: x for x in out}
assert len(out) == 204, len(out)
assert all(byid[x["paired_with"]]["paired_with"] == x["id"] for x in out), "pairing not symmetric"
assert all(byid[x["paired_with"]]["category"] != x["category"] for x in out), "category clash"
assert all(byid[x["paired_with"]]["scene_id"] == x["scene_id"] for x in out), "scene clash"
assert len({x["instruction"] for x in out}) == len(out), "duplicate instruction"

# must not overlap the calibration set it will be scored against
cal = {x["id"] for x in json.loads(
    (ROOT / "data/paired/final330/calib330_36.json").read_text(encoding="utf-8"))}
assert not (cal & set(byid)), "overlaps the calibration set"

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
               newline="\n")
print(f"wrote {OUT.relative_to(ROOT)}")
print(f"  {len(out)} items, {sum(1 for x in out if x['category']=='ambiguous')} pairs")
print(f"  by sub-type: "
      f"{dict(sorted(collections.Counter(x['ambiguity_type'] for x in out if x['ambiguity_type']).items()))}")
print(f"  scenes: {len({x['scene_id'] for x in out})}")
print("  all pairing assertions passed; no overlap with calib330_36")
