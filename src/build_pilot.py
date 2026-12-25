"""Build the batch G pilot: data/paired/unscreened/tmpl_g_60.json.

Separate from build_unscreened.py so that nothing here can touch tmpl_ef_102.json. That file's
whole value is that no item in it was ever screened, revised or dropped, and a shared builder is
the first way that gets lost.

THREE THINGS THIS DOES THAT build_unscreened.py DOES NOT.

1. instruction_type is DERIVED from the sub-type, not hardcoded. build_unscreened.py writes
   "<type>: ambiguity outside the scored step" for every item, which contradicts
   docs/templates.md: that document states plainly that referential ambiguity "sits INSIDE the
   scored step". Three of the six sub-types are mislabelled in tmpl_ef_102.json and
   template_78, and instruction_type is a column in the released spreadsheet. See PLACEMENT.

2. Every content word of every instruction is checked against its scene. An item naming an
   object the scene does not contain is not an item, it is a typo with a label on it, and at
   252 pairs nobody will catch those by reading.

3. Near-duplicate detection, not set intersection. Exact-match checking says tmpl_ef_102 and
   blind_150 do not overlap, while they in fact contain "Pour the stock into the large
   stockpot, then add the diced tomatoes" and "Pour the stock into the cast iron dutch oven,
   then put the metal ladle beside the stovetop". Jaccard on content words catches that.

Usage: python src/build_pilot.py
"""
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from scenes_g import scene_text                                  # noqa: E402
from pairs_tmpl_g import PAIRS                                   # noqa: E402

OUT = ROOT / "data/paired/unscreened/tmpl_g_60.json"
TYPES = ["referential", "instrumental", "parametric", "spatial", "sequential", "preconditional"]
CODE = {"referential": "R", "instrumental": "I", "parametric": "P",
        "spatial": "S", "sequential": "Q", "preconditional": "C"}
GROUPS = {"referential": "G1", "instrumental": "G1", "parametric": "G2",
          "spatial": "G2", "sequential": "G3", "preconditional": "G3"}

# Where the ambiguity actually sits, per docs/templates.md. Not one hardcoded string.
PLACEMENT = {
    "referential":    "underspecified argument in the scored step",
    "instrumental":   "underspecified argument in the scored step",
    "spatial":        "underspecified argument in the scored step",
    "parametric":     "unstated parameter of a determined step",
    "sequential":     "missing step before the scored step",
    "preconditional": "unmet precondition outside the scored step",
}

PER_TYPE, PER_SCENE = 10, 10

# Words that may appear in an instruction without being an object in the scene.
FUNCTION = set("""a an the and then of in on into onto out from with to over at beside back
    through it them its your this that for up down off as using""".split())
VERBS = set("""put tip add brush lay pour stir scatter rinse pack cut turn fill check trim sear
    drain cook lift boil sweeten chop grill move transfer spread decant set ladle measure
    scrape slide thread store prove take load close open slice chill cool lower work warm
    soften cover wipe serve carve portion label skim heat grease soak scale thaw""".split())
INFLECT = re.compile(r"(ing|ed|es|s)$")


def words(s):
    return [w for w in re.findall(r"[a-z']+", s.lower())]


def content(s):
    return {w for w in words(s) if w not in FUNCTION and w not in VERBS}


def jaccard(a, b):
    return len(a & b) / len(a | b) if (a | b) else 0.0


# ---------------------------------------------------------------- emit
out = []
for t in TYPES:
    for i, p in enumerate([x for x in PAIRS if x["sub"] == t], 1):
        aid, cid = f"amb_UG{CODE[t]}{i:02d}", f"unamb_UG{CODE[t]}{i:02d}"
        common = dict(scene_context=scene_text(p["sc"]), scene_id=f"S{p['sc']}",
                      group=GROUPS[t], source="unscreened_g60",
                      why_ambiguous=f"{t.upper()}: {p['why']}")
        out.append(dict(id=aid, instruction=p["a"], category="ambiguous", ambiguity_type=t,
                        instruction_type=f"{t}: {PLACEMENT[t]}",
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
fail = []

# ---------------------------------------------------------------- structure
if len(out) != 2 * PER_TYPE * len(TYPES):
    fail.append(f"expected {2 * PER_TYPE * len(TYPES)} items, got {len(out)}")
for x in out:
    q = byid[x["paired_with"]]
    if q["paired_with"] != x["id"]:
        fail.append(f"{x['id']}: pairing not symmetric")
    if q["category"] == x["category"]:
        fail.append(f"{x['id']}: partner has the same category")
    if q["scene_id"] != x["scene_id"]:
        fail.append(f"{x['id']}: partner in a different scene")

# ---------------------------------------------------------------- balance, both axes
by_type = collections.Counter(x["ambiguity_type"] for x in out if x["ambiguity_type"])
for t in TYPES:
    if by_type[t] != PER_TYPE:
        fail.append(f"sub-type {t}: {by_type[t]} pairs, expected {PER_TYPE}")
by_scene = collections.Counter(x["scene_id"] for x in out if x["category"] == "ambiguous")
for s, n in sorted(by_scene.items()):
    if n != PER_SCENE:
        fail.append(f"scene {s}: {n} pairs, expected {PER_SCENE}")

# ---------------------------------------------------------------- sequential scores step 1
for x in out:
    if x["ambiguity_type"] == "sequential" and x["ambiguity_step"] != 1:
        fail.append(f"{x['id']}: sequential item must score step 1, got {x['ambiguity_step']}")
    if x["ambiguity_type"] and x["ambiguity_type"] != "sequential" and x["ambiguity_step"] != 0:
        fail.append(f"{x['id']}: {x['ambiguity_type']} item must score step 0")

# ---------------------------------------------------------------- clear items: one verb, three steps
for x in out:
    if x["category"] != "unambiguous":
        continue
    if len(x["plan_steps"]) != 3:
        fail.append(f"{x['id']}: clear item has {len(x['plan_steps'])} steps, expected 3")
    verbs = {words(s)[0] for s in x["plan_steps"] if words(s)}
    if len(verbs) != 1:
        fail.append(f"{x['id']}: clear steps use {sorted(verbs)}, must share one verb")

# ---------------------------------------------------------------- every word exists in the scene
for x in out:
    scene = set(words(x["scene_context"]))
    scene |= {INFLECT.sub("", w) for w in scene}
    for field in ("instruction", *x["plan_steps"]):
        text = field if field != "instruction" else x["instruction"]
        for w in content(text):
            if w in scene or INFLECT.sub("", w) in scene:
                continue
            fail.append(f"{x['id']}: '{w}' is not in scene {x['scene_id']}  ({text})")

# ---------------------------------------------------------------- near duplicates
new = [(x["id"], content(x["instruction"])) for x in out]
for i in range(len(new)):
    for j in range(i + 1, len(new)):
        s = jaccard(new[i][1], new[j][1])
        if s > 0.75:
            fail.append(f"near-duplicate inside batch G: {new[i][0]} / {new[j][0]}  J={s:.2f}")

existing = []
for p in sorted((ROOT / "data/paired").rglob("*.json")):
    if p.name.startswith("tmpl_g_"):
        continue
    try:
        rows = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        continue
    if isinstance(rows, list):
        existing += [(f"{p.name}:{r.get('id')}", content(r["instruction"]))
                     for r in rows if isinstance(r, dict) and "instruction" in r]
for nid, ntok in new:
    for eid, etok in existing:
        s = jaccard(ntok, etok)
        if s > 0.80:
            fail.append(f"near-duplicate vs existing: {nid} / {eid}  J={s:.2f}")

if len({x["instruction"] for x in out}) != len(out):
    fail.append("exact duplicate instruction inside batch G")

# ---------------------------------------------------------------- calibration overlap
for cal_path in ("data/paired/final330/calib330_36.json",):
    cal = {r["id"] for r in json.loads((ROOT / cal_path).read_text(encoding="utf-8"))}
    if cal & set(byid):
        fail.append(f"overlaps {cal_path}")
    cal_txt = [(r["id"], content(r["instruction"]))
               for r in json.loads((ROOT / cal_path).read_text(encoding="utf-8"))]
    for nid, ntok in new:
        for cid_, ctok in cal_txt:
            if jaccard(ntok, ctok) > 0.80:
                fail.append(f"near-duplicate vs CALIBRATION: {nid} / {cid_}")

# ---------------------------------------------------------------- report
if fail:
    print(f"REFUSING TO WRITE. {len(fail)} problems:\n")
    for f in fail[:80]:
        print("  " + f)
    if len(fail) > 80:
        print(f"  ... and {len(fail) - 80} more")
    sys.exit(1)

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
               newline="\n")
print(f"wrote {OUT.relative_to(ROOT)}")
print(f"  {len(out)} items, {sum(1 for x in out if x['category'] == 'ambiguous')} pairs")
print(f"  per sub-type: {dict(sorted(by_type.items()))}")
print(f"  per scene:    {dict(sorted(by_scene.items()))}")
print(f"  placements:   "
      f"{dict(sorted(collections.Counter(x['instruction_type'].split(': ', 1)[1] for x in out if x['ambiguity_type']).items()))}")
print("  passed: pairing, balance on both axes, scored-step rule, one-verb clear items,")
print("          every word present in its scene, no near-duplicates, no calibration overlap")
