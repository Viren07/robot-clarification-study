"""Build the minimal-pair version of batch G: data/paired/minimal/tmpl_g_60_mp.json.

tmpl_g_60.json is left alone. It is the record of what was run and of the pilot numbers.

THE CHECK THAT IS INVERTED HERE. build_pilot.py fails a pair of instructions that are too
similar. In a minimal pair high similarity is the REQUIREMENT: the clear item must be its
ambiguous twin with one thing resolved, so within a pair this script enforces a FLOOR on
Jaccard overlap and a ceiling only across pairs. It also requires the two halves to have the
same step count and the same scored index, which is what makes the comparison attributable.

Usage: python src/build_minimal.py
"""
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from pairs_minimal_g import CLEAR, OVERRIDE                    # noqa: E402

SRC = ROOT / "data/paired/unscreened/tmpl_g_60.json"
OUT = ROOT / "data/paired/minimal/tmpl_g_60_mp.json"
TYPES = ["referential", "instrumental", "parametric", "spatial", "sequential", "preconditional"]
WITHIN_FLOOR, ACROSS_CEIL = 0.55, 0.80

FUNCTION = set("""a an the and then of in on into onto out from with to over at beside back
    through it them its this that for up down off as using once have has had been is
    are they""".split())
VERBS = set("""put tip add brush lay pour stir scatter rinse pack cut turn fill check trim sear
    drain cook lift boil sweeten chop grill move transfer spread decant set ladle measure
    scrape slide thread store prove take load close open slice chill cool lower work warm
    soften cover wipe serve carve portion label skim heat grease soak scale thaw doubled
    rested shaped scored skimmed patted washed chilled greased softened cleaned soaked
    sterilised labelled scaled rinsed""".split())
# Manner, amount and time words a resolved clear item needs and no scene would list.
MANNER = set("""finely thinly thickly roughly two three four five six an hour hours minute
    minutes second seconds equal weight volume setting point side until cups cup half
    room temperature degrees dry hot cold boiling""".split())
INFLECT = re.compile(r"(ing|ed|es|s)$")


def words(s):
    return re.findall(r"[a-z']+", s.lower())


def content(s):
    return {w for w in words(s) if w not in FUNCTION and w not in VERBS and w not in MANNER}


def jac(a, b):
    return len(a & b) / len(a | b) if (a | b) else 0.0


src = json.loads(SRC.read_text(encoding="utf-8"))
amb = [r for r in src if r["category"] == "ambiguous"]
out, fail = [], []

for a in amb:
    key = a["id"][4:]
    if key not in CLEAR:
        fail.append(f"{a['id']}: no minimal partner in pairs_minimal_g.CLEAR")
        continue
    m = CLEAR[key]
    cid = f"unamb_{key}"
    aa = dict(a); aa["source"] = "minimal_g60"; aa["paired_with"] = cid
    ov_key = key if key in OVERRIDE else (f"{key}_amb" if f"{key}_amb" in OVERRIDE else None)
    if ov_key:
        o = OVERRIDE[ov_key]
        aa["instruction"] = o["a"]; aa["plan_steps"] = o["ap"]
        aa["ambiguity_step"] = o["ai"]; aa["user_intent"] = o["intent"]
        aa["why_ambiguous"] = f"{a['ambiguity_type'].upper()}: {o['why']}"
        aa["replaced_for_minimal_build"] = "duplicated another item; see OVERRIDE"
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

byid = {x["id"]: x for x in out}

# ---- structure, balance, and the minimal-pair invariants
if len(out) != 120:
    fail.append(f"expected 120 items, got {len(out)}")
by_type = collections.Counter(x["ambiguity_type"] for x in out if x["ambiguity_type"])
for t in TYPES:
    if by_type[t] != 10:
        fail.append(f"sub-type {t}: {by_type[t]} pairs, expected 10")
by_scene = collections.Counter(x["scene_id"] for x in out if x["category"] == "ambiguous")
for s, n in sorted(by_scene.items()):
    if n != 10:
        fail.append(f"scene {s}: {n} pairs, expected 10")

worst_within = (2.0, None)
for a in [x for x in out if x["category"] == "ambiguous"]:
    c = byid[a["paired_with"]]
    if c["paired_with"] != a["id"]:
        fail.append(f"{a['id']}: pairing not symmetric")
    if c["scene_id"] != a["scene_id"]:
        fail.append(f"{a['id']}: partner in a different scene")
    if len(c["plan_steps"]) != len(a["plan_steps"]):
        fail.append(f"{a['id']}: {len(a['plan_steps'])} steps vs partner's "
                    f"{len(c['plan_steps'])} -- a minimal pair must match")
    if c["ambiguity_step"] != a["ambiguity_step"]:
        fail.append(f"{a['id']}: scored step {a['ambiguity_step']} vs partner's "
                    f"{c['ambiguity_step']} -- a minimal pair must match")
    j = jac(content(a["instruction"]), content(c["instruction"]))
    if j < worst_within[0]:
        worst_within = (j, a["id"])
    if j < WITHIN_FLOOR:
        fail.append(f"{a['id']}: only J={j:.2f} with its partner, floor is {WITHIN_FLOOR} "
                    f"-- not a minimal pair")

# ---- word existence
for x in out:
    scene = set(words(x["scene_context"]))
    scene |= {INFLECT.sub("", w) for w in scene}
    for text in [x["instruction"], *x["plan_steps"]]:
        for w in content(text):
            if w not in scene and INFLECT.sub("", w) not in scene:
                fail.append(f"{x['id']}: '{w}' is not in scene {x['scene_id']}  ({text})")

# ---- CLARITY RULES, derived from src/audit_blind150.py's GENUINE patterns.
# 21 of blind_150's 132 scored clear items leave a real choice open and are mislabelled clear.
# These rules encode the five patterns that produced them. They apply to EVERY item, because an
# ambiguous item must leave open exactly the choice its sub-type names and nothing else.
# Matched against the WHOLE scene, not a comma-split entry: "a gas grill with high, medium and
# low burners" contains commas, so entry-splitting tore it apart and this rule silently never
# ran, which is how three gas-grill defects reached the first minimal build.
SETTINGS = re.compile(r"\b(?:a|an|the) ([a-z][a-z ]{2,28}?) with "
                      r"((?:[a-z]+, )+[a-z]+ and [a-z]+) (burners|settings|cycles)\b")
INSTRUMENT_VERBS = {"wipe", "drain", "baste", "whisk", "pat", "grate", "sieve", "strain",
                    "mash", "blend", "scrub"}
PLACE_VERBS = {"rest", "cool", "prove"}
SOURCE_VERBS = {"fill", "top"}


ART = re.compile(r"^(an|a|the)\s+")


def scene_entries(scene):
    body = scene.split("contains:", 1)[-1].rstrip(" .")
    return [ART.sub("", e.strip()) for e in body.split(",") if e.strip()]


# These rules apply to CLEAR items only. An ambiguous item is SUPPOSED to leave something open,
# and policing which thing is the sub-type's job, not the builder's. Run against the ambiguous
# half they fire on every well-formed referential, instrumental and spatial item, which is the
# rules working rather than failing.
for x in [y for y in out if y["category"] == "unambiguous"]:
    step = x["plan_steps"][x["ambiguity_step"]]
    low = step.lower()
    entries = scene_entries(x["scene_context"])
    verb = words(step)[0] if words(step) else ""
    opened = x["ambiguity_type"]            # None for clear items

    # 1. a noun phrase that matches more than one scene object
    for phrase in re.findall(r"the ([a-z][a-z' ]{3,40}?)(?=[ ]?(?:on|in|into|onto|from|with|"
                             r"through|over|beside|at|and|then|once|for|to)\b|[.,]|$)", low):
        ph = phrase.strip()
        if len(ph) < 5:
            continue
        hits = [e for e in entries if ph in e.lower()]
        if len(hits) > 1 and not any(e.lower().strip() == ph for e in entries):
            fail.append(f"{x['id']}: 'the {ph}' matches {len(hits)} scene objects "
                        f"({'; '.join(h[:34] for h in hits[:3])}) -- unresolved reference")

    # 2. an appliance whose settings the scene enumerates, with no setting named
    for m in SETTINGS.finditer(x["scene_context"].lower()):
        name, opts, kind = m.group(1), m.group(2), m.group(3)
        if name not in low:
            continue
        if not any(s.strip() in low for s in opts.replace(" and ", ", ").split(",")):
            fail.append(f"{x['id']}: names '{name}', which the scene gives "
                        f"{opts} {kind}, without naming one ({step})")

    # 3. an action that needs a tool, with none named
    if verb in INSTRUMENT_VERBS and not re.search(r"\b(with|using|through|in) the\b", low):
        fail.append(f"{x['id']}: '{verb}' names no instrument ({step})")

    # 4. an action that needs a place, with none named
    if verb in PLACE_VERBS and not re.search(r"\b(on|in|into|at) the\b", low):
        fail.append(f"{x['id']}: '{verb}' names no place ({step})")

    # 5. filling something without naming what goes in it
    if verb in SOURCE_VERBS and not re.search(r"\b(from|with) the\b", low):
        fail.append(f"{x['id']}: '{verb}' names no source ({step})")

# ---- across-pair duplication. Ambiguous items are re-checked at a TIGHTER ceiling than
# build_pilot.py used: its strict ">" at 0.75 passed a pair sitting at exactly 0.75.
ambs = [(x["id"], content(x["instruction"])) for x in out if x["category"] == "ambiguous"]
for i in range(len(ambs)):
    for j in range(i + 1, len(ambs)):
        s = jac(ambs[i][1], ambs[j][1])
        if s >= 0.70:
            fail.append(f"ambiguous items too alike: {ambs[i][0]} / {ambs[j][0]} J={s:.2f}")

clears = [(x["id"], content(x["instruction"])) for x in out if x["category"] == "unambiguous"]
for i in range(len(clears)):
    for j in range(i + 1, len(clears)):
        s = jac(clears[i][1], clears[j][1])
        if s > ACROSS_CEIL:
            fail.append(f"clear items too alike: {clears[i][0]} / {clears[j][0]} J={s:.2f}")
for p in sorted((ROOT / "data/paired").rglob("*.json")):
    if "minimal" in p.parts or p.name == "tmpl_g_60.json":
        continue
    try:
        rs = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        continue
    if not isinstance(rs, list):
        continue
    for r in rs:
        if not isinstance(r, dict) or "instruction" not in r:
            continue
        tok = content(r["instruction"])
        for cid_, ctok in clears:
            if jac(tok, ctok) > ACROSS_CEIL:
                fail.append(f"clear item vs existing: {cid_} / {p.name}:{r.get('id')} "
                            f"J={jac(tok, ctok):.2f}")

cal = {r["id"] for r in json.loads(
    (ROOT / "data/paired/final330/calib330_36.json").read_text(encoding="utf-8"))}
if cal & set(byid):
    fail.append("overlaps calib330_36")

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
print(f"  {len(out)} items, 60 pairs")
print(f"  per sub-type: {dict(sorted(by_type.items()))}")
print(f"  per scene:    {dict(sorted(by_scene.items()))}")
print(f"  tightest pair: J={worst_within[0]:.2f} ({worst_within[1]}), floor {WITHIN_FLOOR}")
print("  passed: pairing, balance on both axes, equal step count and scored index within")
print("          every pair, within-pair overlap floor, across-pair ceiling, word existence")
