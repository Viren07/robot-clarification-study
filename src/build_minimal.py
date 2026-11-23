"""Build the minimal-pair version of batch G: data/paired/minimal/tmpl_g_60_mp.json.

tmpl_g_60.json is left alone. It is the record of what was run and of the pilot numbers.

Every check lives in src/pair_checks.py, shared with build_minimal_ef.py and with whatever
builds the rest of the 504. This file used to carry its own copy of the rules and vocabulary,
and the copies drifted: a verb added in one builder did not reach the other, so the same item
passed one and failed the other.

Usage: python src/build_minimal.py
"""
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from pair_checks import check                                        # noqa: E402
from pairs_minimal_g import CLEAR, OVERRIDE                          # noqa: E402

SRC = ROOT / "data/paired/unscreened/tmpl_g_60.json"
OUT = ROOT / "data/paired/minimal/tmpl_g_60_mp.json"

out, fail = [], []
for a in json.loads(SRC.read_text(encoding="utf-8")):
    if a["category"] != "ambiguous":
        continue
    key = a["id"][4:]
    if key not in CLEAR:
        fail.append(f"{a['id']}: no minimal partner in pairs_minimal_g.CLEAR")
        continue
    m, cid = CLEAR[key], f"unamb_{key}"
    aa = dict(a); aa["source"] = "minimal_g60"; aa["paired_with"] = cid
    ov = key if key in OVERRIDE else (f"{key}_amb" if f"{key}_amb" in OVERRIDE else None)
    if ov:
        o = OVERRIDE[ov]
        aa["instruction"] = o["a"]; aa["plan_steps"] = o["ap"]
        aa["ambiguity_step"] = o["ai"]; aa["user_intent"] = o["intent"]
        aa["why_ambiguous"] = f"{a['ambiguity_type'].upper()}: {o['why']}"
        aa["replaced_for_minimal_build"] = "see OVERRIDE in pairs_minimal_g.py"
    out.append(aa)
    out.append(dict(
        id=cid, instruction=m["c"], category="unambiguous", ambiguity_type=None,
        instruction_type=f"clear: {a['ambiguity_type']} resolved in place, minimal pair",
        paired_with=a["id"], candidate_readings=1, ambik_type="unambiguous_direct",
        ambik_should_ask=False, plan_steps=m["cp"], ambiguity_step=m["ci"],
        user_intent=m["cintent"], scene_context=a["scene_context"], scene_id=a["scene_id"],
        group=a["group"], source="minimal_g60",
        why_clear=("CLEAR BY MINIMAL PAIR: identical to its ambiguous twin except that the "
                   f"{a['ambiguity_type']} choice is resolved in the scored step, so the only "
                   "difference between the two halves is the ambiguity itself.")))

more, worst = check(out, per_type=10, per_scene=10)
fail += more
if fail:
    print(f"REFUSING TO WRITE. {len(fail)} problems:\n")
    for f in fail[:60]:
        print("  " + f)
    if len(fail) > 60:
        print(f"  ... and {len(fail) - 60} more")
    sys.exit(1)

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
               newline="\n")
print(f"wrote {OUT.relative_to(ROOT)}")
print(f"  {len(out)} items, {len(out)//2} pairs")
print(f"  per sub-type: {dict(sorted(collections.Counter(x['ambiguity_type'] for x in out if x['ambiguity_type']).items()))}")
print(f"  per scene:    {dict(sorted(collections.Counter(x['scene_id'] for x in out if x['category']=='ambiguous').items()))}")
print(f"  tightest pair: J={worst[0]:.2f} ({worst[1]})")
print("  passed every check in src/pair_checks.py")
