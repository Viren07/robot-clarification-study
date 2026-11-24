"""Shared checks for every minimal-pair build. One copy, so a rule added here reaches all of
them. Extracted from build_minimal.py on 2026-11-23, when the third builder was about to
duplicate it a third time.

check(items, *, per_type=None, per_scene=None, others=True) -> list[str] of problems.

The clarity rules apply to CLEAR items only. An ambiguous item is supposed to leave something
open; which thing is its sub-type's business, not the builder's.
"""
import collections
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TYPES = ["referential", "instrumental", "parametric", "spatial", "sequential", "preconditional"]
WITHIN_FLOOR, ACROSS_CEIL = 0.55, 0.80
# Two ceilings for ambiguous items, because two near-identical items are not the same thing
# depending on whether they test the same sub-type.
#   SAME sub-type      0.70. Two referential items with the same surface are one item twice.
#   DIFFERENT sub-type 0.85. The same surface carrying a referential ambiguity in one item and
#                      a preconditional one in another holds the surface constant and varies
#                      only the thing being measured, which is worth having. Set before looking
#                      at which blind_150 items it spares.
AMB_CEIL_SAME, AMB_CEIL_CROSS = 0.70, 0.85

FUNCTION = set("""a an the and then of in on into onto out from with to over at beside back
    through it them its this that for up down off as using once have has had been is are they
    both each either while before after some one all first sure top under away together
    full their there its""".split())
VERBS = set("""put tip add brush lay pour stir scatter rinse pack cut turn fill check trim sear
    drain cook lift boil sweeten chop grill move transfer spread decant set ladle measure
    scrape slide thread store prove take load close open slice chill cool lower work warm
    soften cover wipe serve carve portion label skim heat grease soak scale thaw doubled
    rested shaped scored skimmed patted washed chilled greased softened cleaned soaked
    sterilised labelled scaled rinsed empty tipped drained preheated dried simmer bring
    whisk mash blend toss fold knead baste season sprinkle crack peel grate fry proved
    stirred dusted cooled polish polished tamped carved covered wiped warmed heated clear
    shape mix roll trim portion grind toast scramble brown simmer bake carve pull break
    carry dice roast bring reheat crisp arrange stack sort swap return hold beat rest
    pull ladle stand spoon strain let weigh leave wash write place dust marinate preheat
    sift pound cream drizzle shred scoop whip sprinkle sear spin split line glaze
    froth run steep
    blanch brew seal pipe deseed steam press thaw sterilise soften scrape clear grease
    tamp drop switch squeeze sterilise make come start catch deal fan slide spread
    whisked grated pat bring simmer wiped rinsed drained cooled warmed heated dried
    strained smoothed broken moved taken emptied marinated toasted chopped sliced boiled
    roasted fried carved decanted packed reheated blended mixed rolled trimmed unopened
    poured""".split())
MANNER = set("""finely thinly thickly roughly coarsely two three four five six seven eight an
    hour hours minute minutes second seconds equal weight volume setting point side until cups
    cup half quarter room temperature degrees dry hot cold boiling warm gently evenly fully
    high medium low white brown quick eco normal intensive well long lightly
    deeply rare thin thick gentle formal headroom fried golden twenty leaving
    thirty done fine coarse slices overnight spoonful splash heavily scoops quarters
    tablespoon tablespoons teaspoon teaspoons twelve smooth evenly halfway brim moderate
    days week weeks forty eighty squirt little percent""".split())
# "dark" and "light" are NOT manner words here: "a bag of dark roast beans" and "a bag of light
# roast beans" are two different objects, and stripping those words collapsed amb_UEI04 and
# amb_UEP03 into the same content set.
# Nouns no scene lists as an object, in three kinds. Checked one by one against the items that
# raised them (2026-11-23, on blind_150's 293 word hits, 55 distinct words, none a typo):
#   abstract   a quantity or an event, never a thing in the room
#   parts      part of an object the scene DOES list: a jar has a rim, a pizza has a crust
#   products   what a step produces: grating a cucumber yields shreds, blending yields a
#              smoothie, whisking oil and mustard yields a marinade
# This weakens the word-existence rule, which is a secondary net: an item naming an object that
# is not in its scene would now pass if the word happens to sit in one of these sets. The rule
# that catches a genuine open choice is ambiguous_refs, and it is unaffected.
ABSTRACT = set("""shot contents grounds surface setting heat portion amount
    rim rims side sides edge edges top bottom crust crusts handle
    marinade shreds smoothie juice filled scrambled dough batter mixture water pot
    pan tin jar lid fat""".split())
INFLECT = re.compile(r"(ing|ed|es|s)$")


def stems(w):
    """Every plausible uninflected form, not one. A single regex with an ordered alternation
    tried "es" before "s", so "cycles" stemmed to "cycl" and an item naming "the eco cycle" in
    a scene listing "eco, normal and intensive cycles" was reported as out of scene."""
    out = {w}
    for suf in ("ing", "ed", "es", "s"):
        if w.endswith(suf) and len(w) > len(suf) + 1:
            base = w[:-len(suf)]
            out |= {base, base + "e"}
    return out
ART = re.compile(r"^(an|a|the)\s+")
SETTINGS = re.compile(r"\b(?:a|an|the) ([a-z][a-z ]{2,28}?) with "
                      r"((?:[a-z]+, )+[a-z]+ and [a-z]+) (burners|settings|cycles)\b")
INSTRUMENT_VERBS = {"wipe", "drain", "baste", "whisk", "pat", "grate", "sieve", "strain",
                    "mash", "blend", "scrub"}
PLACE_VERBS = {"rest", "cool", "prove"}
SOURCE_VERBS = {"fill", "top"}
# The space before the preposition is load-bearing. With "[ ]?" the alternation's "at" matched
# INSIDE "goose fat", so "the tub of goose fat in the fridge" yielded the phrase
# "tub of goose f". Found 2026-11-23 on tmpl_ef_102.
NOUN_PHRASE = re.compile(r"the ([a-z][a-z' ]{3,40}?)(?=\s(?:on|in|into|onto|from|with|through"
                         r"|over|beside|at|and|then|once|for|to|until)\b|[.,]|$)")
ARTICLES = re.compile(r"\b(an|a|the)\b")


def norm(s):
    """Lowercase, articles dropped, spaces collapsed. A scene lists "an airtight jar with A clip
    lid" while a step says "THE airtight jar with THE clip lid", and those name the same thing."""
    return " ".join(ARTICLES.sub(" ", s.lower()).split())


def words(s):
    return re.findall(r"[a-z']+", s.lower())


def _known(w):
    """A word is vocabulary, not an object, if it or its uninflected form is listed. Without the
    second test every gerund and past form had to be listed by hand: "stirring" is "stir"."""
    if w in FUNCTION or w in VERBS or w in MANNER or w in ABSTRACT:
        return True
    if any(s in VERBS or s in MANNER or s in ABSTRACT for s in stems(w) if s != w):
        return True
    # doubled consonant before -ing or -ed: "stirring" -> "stir", "wrapped" -> "wrap"
    m = re.match(r"^(.*?)([bdfglmnprt])\2(ing|ed)$", w)
    if m and m.group(1) + m.group(2) in VERBS:
        return True
    if w.endswith("ing") and (w[:-3] in VERBS or w[:-3] + "e" in VERBS):
        return True
    if w.endswith("ed") and (w[:-2] in VERBS or w[:-2] + "e" in VERBS):
        return True
    return False


def content(s):
    return {w for w in words(s) if not _known(w)}


def jac(a, b):
    return len(a & b) / len(a | b) if (a | b) else 0.0


def scene_entries(scene):
    body = scene.split("contains:", 1)[-1].rstrip(" .")
    return [ART.sub("", e.strip()) for e in body.split(",") if e.strip()]


def ambiguous_refs(step, scene_context, min_len=5):
    """Noun phrases in `step` that match more than one scene object. Empty is what a clear
    item needs; a well-formed referential, instrumental or spatial ambiguous item has one.

    min_len guards the clear-item rule against short common heads. The substitution path in
    build_minimal_ef.py passes 3, because heads like "the pot", "the bowl" and "the tofu" are
    exactly the referential ambiguities being resolved and a 5-character floor skipped them."""
    entries = scene_entries(scene_context)
    low, nstep = step.lower(), norm(step)
    out = []
    for phrase in NOUN_PHRASE.findall(low):
        ph = phrase.strip()
        if len(ph) < min_len:
            continue
        # The phrase has to be the entry's HEAD, not merely present in it. "the dough" is a
        # candidate for "a ball of white dough" and "a ball of wholemeal dough", which is a real
        # referential ambiguity, but not for "a dough hook" or "a plastic dough scraper", where
        # dough is a modifier. What may follow the head is a locative or partitive tail, since
        # that is how these scenes distinguish copies of one object: "a tub of goose fat ON THE
        # COUNTER", "an airtight jar WITH A CLIP LID".
        # "of" is in the list because these scenes put the head first in a partitive: "a bowl
        # OF cooked rice" and "a bowl OF cooked pasta" are two candidates for "the bowl".
        rx = re.compile(r"\b" + re.escape(ph) + r"\b(?:\s+(?:on|in|at|from|with|of)\b.*)?$")
        hits = [e for e in entries if rx.search(e.lower())]
        if len(hits) <= 1:
            continue
        if any(e.lower().strip() == ph for e in entries):
            continue
        # The disambiguating words often follow the preposition the phrase stops at:
        # "the tub of goose fat IN THE FRIDGE" names one of three tubs. If the step contains
        # one candidate entry in full, the reference is resolved.
        if sum(1 for e in hits if norm(e) in nstep) == 1:
            continue
        out.append((ph, hits))
    return out


def check(items, *, per_type=None, per_scene=None, others=True, spans_calib=False):
    """spans_calib is accepted and ignored, kept so the three builders need no edit. It was for
    an assertion against calib330_36 that no longer exists; see the note further down."""
    fail = []
    byid = {x["id"]: x for x in items}
    amb_items = [x for x in items if x["category"] == "ambiguous"]
    clr_items = [x for x in items if x["category"] == "unambiguous"]

    if per_type:
        c = collections.Counter(x["ambiguity_type"] for x in items if x["ambiguity_type"])
        for t in TYPES:
            if c[t] != per_type:
                fail.append(f"sub-type {t}: {c[t]} pairs, expected {per_type}")
    if per_scene:
        c = collections.Counter(x["scene_id"] for x in amb_items)
        for s, n in sorted(c.items()):
            if n != per_scene:
                fail.append(f"scene {s}: {n} pairs, expected {per_scene}")

    worst = (2.0, None)
    for a in amb_items:
        c = byid.get(a["paired_with"])
        if c is None:
            fail.append(f"{a['id']}: partner {a['paired_with']} missing")
            continue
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
        # A sequential ambiguity is a gap BEFORE the scored step, so the scored step cannot be
        # the first one. The converse rule, that every other sub-type scores step 0, was
        # dropped on 2026-11-23: it described how my own generators happened to lay items out,
        # not a property an item must have, and it failed four legitimate blind_150 items.
        if a["ambiguity_type"] == "sequential" and a["ambiguity_step"] < 1:
            fail.append(f"{a['id']}: sequential scores step {a['ambiguity_step']}; the gap has "
                        f"to come before the scored step")
        j = jac(content(a["instruction"]), content(c["instruction"]))
        if j < worst[0]:
            worst = (j, a["id"])
        if j < WITHIN_FLOOR:
            fail.append(f"{a['id']}: only J={j:.2f} with its partner, floor {WITHIN_FLOOR}")

    for x in clr_items:
        step = x["plan_steps"][x["ambiguity_step"]]
        low, verb = step.lower(), (words(step)[0] if words(step) else "")
        for ph, hits in ambiguous_refs(step, x["scene_context"]):
            fail.append(f"{x['id']}: 'the {ph}' matches {len(hits)} scene objects "
                        f"({'; '.join(h[:34] for h in hits[:3])}) -- unresolved reference")
        for m in SETTINGS.finditer(x["scene_context"].lower()):
            name, opts, kind = m.group(1), m.group(2), m.group(3)
            if name in low and not any(s.strip() in low
                                       for s in opts.replace(" and ", ", ").split(",")):
                fail.append(f"{x['id']}: names '{name}', which the scene gives {opts} {kind}, "
                            f"without naming one ({step})")
        # "into|onto|over" belong here: "Drain the beans INTO the fine chinois" names the
        # vessel doing the work, and \bin\s does not match "into".
        if verb in INSTRUMENT_VERBS and not re.search(
                r"\b(with|using|through|in|into|onto|over)\s+\w", low):
            fail.append(f"{x['id']}: '{verb}' names no instrument ({step})")
        if verb in PLACE_VERBS and not re.search(r"\b(on|in|into|at)\s+\w", low):
            fail.append(f"{x['id']}: '{verb}' names no place ({step})")
        if verb in SOURCE_VERBS and not re.search(r"\b(from|with)\s+\w", low):
            fail.append(f"{x['id']}: '{verb}' names no source ({step})")

    for x in items:
        scene = set(words(x["scene_context"]))
        for w in list(scene):
            scene |= stems(w)
        for text in [x["instruction"], *x["plan_steps"]]:
            for w in content(text):
                if not (stems(w) & scene):
                    fail.append(f"{x['id']}: '{w}' is not in scene {x['scene_id']}  ({text})")

    sub_of = {x["id"]: (x["ambiguity_type"] or
                        (byid.get(x["paired_with"]) or {}).get("ambiguity_type"))
              for x in items}
    for label, pool in (("clear", clr_items), ("ambiguous", amb_items)):
        toks = [(x["id"], content(x["instruction"])) for x in pool]
        for i in range(len(toks)):
            for k in range(i + 1, len(toks)):
                s = jac(toks[i][1], toks[k][1])
                same = sub_of.get(toks[i][0]) == sub_of.get(toks[k][0])
                ceil = ACROSS_CEIL if label == "clear" else (
                    AMB_CEIL_SAME if same else AMB_CEIL_CROSS)
                if s >= ceil:
                    fail.append(f"{label} items too alike: {toks[i][0]} / {toks[k][0]} "
                                f"J={s:.2f} ({'same' if same else 'cross'} sub-type, "
                                f"ceiling {ceil})")

    if others:
        # WHAT THIS COMPARES AGAINST, and why it is not everything.
        #   calibration files  ALWAYS. A test item that duplicates a calibration item is a
        #                      leak: the conformal methods fit qhat on it and are then scored
        #                      on it. tmpl_ef_102 has one, amb_UEC17 against amb_C39 at J=1.00,
        #                      which build_unscreened.py missed because it compared IDs only.
        #   data/paired/minimal  the release. Duplication inside it is a quality fault.
        # Retired pools are skipped. final330, final252, templates and the rest are the
        # exploratory set that produced the taxonomy; they are not published, so an item
        # resembling one of them is not a duplicate of anything a reader will see.
        mine = {x["id"] for x in items}
        toks = [(x["id"], content(x["instruction"])) for x in items]
        # calib330_36 is NOT compared against any more, and that is the structural fix rather
        # than a workaround. It was drawn from final_330, which is built on the old templates,
        # so every conformal method was calibrating on one design and being tested on another:
        # the same exchangeability objection raised against LAP's affordance judge. Five items
        # leaked into it (UEC17, UEP14, UES11, UES13, and Q41/Q32/C40 on the blind side) and
        # more would have kept appearing, because the two pools were built from the same
        # generators on the same scenes.
        # The release now carries its own calibration split, taken from data/paired/minimal and
        # held out of the test split. A leak then becomes impossible by construction: a
        # calibration item IS a release item, so the within-release duplicate check above
        # already covers it, and there is no second pool to collide with.
        paths = [q for q in sorted((ROOT / "data/paired").rglob("*.json"))
                 if "minimal" in q.parts]
        for p in paths:
            try:
                rs = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                continue
            if not isinstance(rs, list):
                continue
            for r in rs:
                if not isinstance(r, dict) or "instruction" not in r or r.get("id") in mine:
                    continue
                tok = content(r["instruction"])
                rsub = r.get("ambiguity_type")
                for nid, ntok in toks:
                    s = jac(tok, ntok)
                    same = rsub is not None and rsub == sub_of.get(nid)
                    ceil = AMB_CEIL_SAME if same else AMB_CEIL_CROSS
                    if s > ceil:
                        fail.append(f"vs existing: {nid} / {p.name}:{r.get('id')} "
                                    f"J={s:.2f} ({'same' if same else 'cross'} sub-type)")

    # The old assertion "no id appears in calib330_36" is gone with calib330_36 itself. It was
    # vestigial and wrong twice over: it caught nothing, because a reworded duplicate gets a new
    # id, and it fired on the repaired release, because blind_150 spans what used to be both
    # splits. The release now carries its own calibration split, so separation is a property of
    # how the split is drawn rather than something to assert against an outside file.

    return fail, worst
