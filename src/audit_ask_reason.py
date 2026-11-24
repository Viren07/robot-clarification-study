"""Does our method ask about the DESIGNED slot, or just ask?

Balanced accuracy counts an ask on an ambiguous item as a hit whatever the ask was about. Two
items in the rel258 run returned an empty interpretation list and asked about an upstream gap
instead of the designed one: amb_C41's opening is the cold plates, and the model asked which
ingredients to use for the eggs. Both scored as hits. Two of 258 moves the pooled figure by at
most 0.004, but a reviewer will ask how often the method is right for the wrong reason, and the
answer is in no summary we have.

WHAT THIS MEASURES, AND WHAT IT DOES NOT. A minimal pair localises its own ambiguity: the clear
twin's scored step differs from the ambiguous one by the resolution and nothing else, so the
words the clear step ADDS, and the noun they attach to, are the designed slot, read off the data
with no hand-written lexicon. An ask counts as ON SLOT when the clarifying question mentions
that noun or one of the added words.

This is a NECESSARY condition, not a sufficient one. A question that never mentions the object
the ambiguity hangs on cannot be about that ambiguity, so a miss here is a real miss. A question
that does mention it may still be asking something else about it, which this cannot see. So the
off-slot rate is a LOWER BOUND on asking for the wrong reason, and the on-slot rate is an upper
bound on asking for the right one. The judge pass, one call per ask, is the only way to close
the gap, and the rate here decides whether that is worth paying for.

An earlier version of this script tested whether the question named the intended VARIANT
("brown", "coarse", "icing"). That was wrong and scored 0.196: an open question of the right
form, "Which type of rice do you want to rinse?", deliberately does not name the answer. The
figure was an artifact of the test. Recorded here because the first number looked like a
finding.

Usage: python src/audit_ask_reason.py [--run rel258] [--show 10]
"""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from pair_checks import FUNCTION, stems, words                       # noqa: E402

TYPES = ["referential", "instrumental", "parametric", "spatial", "sequential", "preconditional"]
ap = argparse.ArgumentParser()
ap.add_argument("--run", default="rel258")
ap.add_argument("--show", type=int, default=10)
a = ap.parse_args()

hits = sorted((ROOT / "results").rglob(
    f"{a.run}__intervention__gpt-4o-mini__scope-step__test.jsonl"))
if not hits:
    sys.exit(f"no cached intervention run named {a.run}")
rows = [json.loads(l) for l in hits[0].read_text(encoding="utf-8").splitlines() if l.strip()]

DS = {}
for f in ("data/paired/release/release_504.json", "data/paired/release/release_294.json"):
    p = ROOT / f
    if p.exists():
        for x in json.loads(p.read_text(encoding="utf-8")):
            DS.setdefault(x["id"], x)
if not DS:
    sys.exit("no release JSON found to read designed slots from")


def slot(item):
    """The designed slot, read off the minimal pair: the words the clear step adds, plus the
    noun each one attaches to. Returns (added, anchors)."""
    twin = DS.get(item["paired_with"])
    if twin is None:
        return set(), set()
    astep = item["plan_steps"][item["ambiguity_step"]]
    cstep = twin["plan_steps"][twin["ambiguity_step"]]
    # NOT content(): that subtracts the vocabulary, which is exactly the modifier words
    # carrying the resolution ("brown", "coarse", "hot"), so it returned an empty slot for most
    # items. The raw word difference minus function words is what localises the slot.
    added = ({w.lower() for w in words(cstep)} - {w.lower() for w in words(astep)}) - FUNCTION
    cw = [w.lower() for w in words(cstep)]
    anchors = set()
    for w in added:
        for i, tok in enumerate(cw):
            if tok != w.lower():
                continue
            # The noun the addition modifies sits after it ("the BROWN rice") or before it when
            # the addition is a trailing phrase ("the carton of stock IN THE FRIDGE"). Walk
            # outward past function words instead of giving up on the first one, which was
            # returning "the" and "to" as anchors and missing every locative slot.
            # Forward first, backward only as a fallback. A modifier precedes its noun
            # ("BROWN rice"); a trailing participial or locative phrase follows it ("plates
            # WARMED in the drawer"). Walking both directions unconditionally picked up an
            # unrelated noun earlier in the step, which let amb_UEP04 count as on slot through
            # "tin" when its slot is the oven temperature.
            got = None
            for step in (1, -1):
                j = i + step
                while 0 <= j < len(cw) and (cw[j] in FUNCTION or cw[j] in added):
                    j += step
                if 0 <= j < len(cw):
                    got = cw[j]
                    break
            if got:
                anchors.add(got)
    return added, anchors - added


# A parametric slot is a dimension, not an object: the clear step adds "180 degrees" or "for an
# hour", and a correct question asks for the temperature or the duration without repeating the
# value. These map an added token to the words such a question would use. This is the one
# hand-written part of the screen, and it is why the parametric figure is the least trustworthy.
DIM = {
    "degrees": {"temperature", "how hot", "what heat", "setting"},
    "minutes": {"how long", "duration", "time", "minutes"},
    "minute": {"how long", "duration", "time"},
    "hour": {"how long", "duration", "time"},
    "hours": {"how long", "duration", "time"},
    "days": {"how long", "duration", "time"},
    "week": {"how long", "duration", "time"},
    "weeks": {"how long", "duration", "time"},
    "teaspoon": {"how much", "how many", "amount", "quantity"},
    "teaspoons": {"how much", "how many", "amount", "quantity"},
    "tablespoon": {"how much", "how many", "amount", "quantity"},
    "tablespoons": {"how much", "how many", "amount", "quantity"},
    "half": {"how much", "how many", "amount", "quantity"},
    "spoonful": {"how much", "amount", "quantity"},
    "splash": {"how much", "amount", "quantity"},
    "little": {"how much", "amount", "quantity"},
    "thinly": {"how thin", "how thick", "thickness"},
    "thickly": {"how thin", "how thick", "thickness"},
    "finely": {"how fine", "how coarse", "how finely"},
    "lightly": {"how dark", "how light", "how long"},
    "gently": {"what heat", "how hot", "temperature"},
    "hot": {"temperature", "how hot", "what heat", "setting"},
    "heated": {"temperature", "how hot", "what heat"},
    "high": {"temperature", "how hot", "what heat", "setting"},
    "moderate": {"temperature", "how hot", "what heat", "setting"},
}


def on_slot(q, item):
    if not q:
        return False, set()
    low = q.lower()
    added, anchors = slot(item)
    found = set()
    for w in added:
        for phrase in DIM.get(w, ()):
            if phrase in low:
                found.add(w)
    for w in added | anchors:
        if len(w) < 3:
            continue
        for s in {w} | stems(w):
            if len(s) >= 3 and re.search(r"\b" + re.escape(s), low):
                found.add(w)
                break
    return bool(found), found


asked = [r for r in rows if r["category"] == "ambiguous" and r.get("asked")
         and not r.get("failed")]
by = collections.defaultdict(lambda: [0, 0])
off = []
for r in asked:
    it = DS.get(r["id"])
    if it is None:
        continue
    ok, _ = on_slot(r.get("clarifying_question"), it)
    g = by[r["ambiguity_type"] or "?"]
    g[1] += 1
    g[0] += ok
    if not ok:
        off.append((r, it))

print(f"run {a.run}: {len(asked)} asks on ambiguous items")
print("on slot = the question mentions the designed slot. Necessary, not sufficient:")
print("off-slot is a lower bound on asking for the wrong reason.\n")
print(f"  {'sub-type':<16} {'on slot':>8} {'asks':>6} {'rate':>7}")
tot = [0, 0]
for t in TYPES:
    if t not in by:
        continue
    k, n = by[t]
    tot[0] += k
    tot[1] += n
    print(f"  {t:<16} {k:>8} {n:>6} {k/n:>7.3f}")
if tot[1]:
    print(f"  {'POOLED':<16} {tot[0]:>8} {tot[1]:>6} {tot[0]/tot[1]:>7.3f}")

zero = [r for r in rows if r.get("num_interpretations") == 0]
if zero:
    print(f"\nempty interpretation lists: {len(zero)} of {len(rows)}. Each scores as an ask, "
          f"because the rule is n != 1.")
    for r in zero:
        it = DS.get(r["id"], {})
        print(f"  {r['id']:<12} {r.get('ambiguity_type') or '':<15} "
              f"asked={r.get('asked')}  still in the 504: "
              f"{'yes' if r['id'] in DS else 'no'}")
        print(f"               designed slot: {sorted(slot(it)[0]) if it else '?'}")
        print(f"               Q: {r.get('clarifying_question')}")

print(f"\noff-slot asks, first {a.show} of {len(off)}:")
for r, it in off[:a.show]:
    added, anchors = slot(it)
    print(f"\n  {r['id']:<12} {r['ambiguity_type']}")
    print(f"    slot  : added {sorted(added)}  anchors {sorted(anchors)}")
    print(f"    asked : {r.get('clarifying_question')}")
print("\nNext: the judge pass over the on-slot asks, one call each, to close the upper bound.")
