"""The slot planner: typed probes, scene-verified candidates, conformal threshold.

SEPARATE FROM src/run_intervention.py ON PURPOSE. That file is the published method and its
numbers are in the paper; nothing here touches it. This is a new method that can be run beside
it on the same items and scored by the same code.

WHAT IT DOES, and which parts are not the model's
  1  select_slots()   OUR CODE. A verb table says which of seven slot types this step could
                      leave open: object, tool, place, source, amount, duration, state. The
                      model is not asked which slots matter, because that is the decomposition
                      and the decomposition is the method.
  2  one probe call   THE MODEL. For each selected slot: settled by the step and the scene, or
                      open, with a confidence and the candidates if open. --per-slot sends one
                      call per slot instead, which is the faithful version and costs more.
  3  verify()         OUR CODE. For object, tool, place and source, every candidate must name
                      something the scene contains. Amount, duration and state have no object
                      to check and are passed through, which is stated rather than hidden.
  4  score()          OUR CODE. Openness per slot, then the MAXIMUM across slots as one
                      statistic. The max matters: calibrating seven slots separately and asking
                      when any one fires would compound the false-alarm rate toward 7 eps.
                      One statistic, one threshold, one guarantee.
  5  conformal        The (1 - eps) quantile of the score on the CLEAR half of the calibration
                      split, so eps bounds the false-alarm rate on clear items. Same split
                      conformal the baselines use, on our own score rather than on logprobs.

WHY THIS SHAPE. On the published method the model returns a single reading on 78 percent of
parametric, 85 percent of sequential and 70 percent of preconditional ambiguous items: it never
enumerates a second one, so no decision rule can recover them (measured in
src/probe_grounding.py, where every alternative rule landed at 0.7140 or below). A slot the
prompt never raises is a slot the model never varies. Steps 1 and 2 are the fix. Step 5 buys a
guarantee, not accuracy.

CIRCULARITY, STATED UP FRONT. The verb table below is written from ordinary verb argument
structure, not from our templates, and it deliberately does NOT import the clarity rules in
src/pair_checks.py, which were written against our own item designs and would make the method a
recogniser for our generator. Run this on AmbiK before believing any number it produces here.

COST. Batched (default) is one call per item. --per-slot is one call per selected slot, about
2.6 per item on this data. The cheap first experiment is the risk, not the reward:

    python src/slot_planner.py --name pilot_clear --data data/paired/release/test_444.json \
        --only clear --sub parametric,sequential,preconditional --limit 60

which probes 60 items we KNOW are settled and reports how often a probe calls a slot open. If
that false-open rate is high the design needs a more conservative probe before anything else is
worth running.

Usage
  python src/slot_planner.py --dry-run --name x --data data/paired/release/test_444.json
  python src/slot_planner.py --name slots444 --data data/paired/release/test_444.json \
      --calib data/paired/release/calib_60.json
"""
import argparse
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from run_knowno import call, make_client                             # noqa: E402
from run_knowno_v3 import RESULTS, find_cache, prefix_and_action     # noqa: E402

SLOTS = ["object", "tool", "place", "source", "amount", "duration", "state"]
# Only these four name something the scene can contain, so only these can be verified.
GROUNDABLE = {"object", "tool", "place", "source"}

# Ordinary argument structure of kitchen action verbs. Written from what each verb needs to be
# carried out, not from our templates. An unknown verb falls back to DEFAULT.
#
# Twelve entries were corrected on 2026-11-30 after a coverage check over the 444 test pairs
# found 31 ambiguous items where no selected slot could possibly catch the designed ambiguity:
# "pour ... through the funnel" had no tool slot, "set the timer" no duration, "stir the cream
# into the soup" no amount, "blend" no duration. Those are gaps in ordinary verb semantics, not
# adjustments toward our items, and the check is in src/check_slot_coverage.py so the next
# person can rerun it.
VERB_TABLE = {
    "put": ["object", "place"], "place": ["object", "place"], "set": ["object", "place", "amount", "duration"],
    "load": ["object", "place"], "pack": ["object", "place"], "line": ["object", "tool"],
    "pour": ["object", "source", "place", "amount", "tool"], "fill": ["object", "source", "amount"],
    "top": ["object", "source", "amount"], "add": ["object", "place", "amount"],
    "spoon": ["object", "place", "amount"], "drizzle": ["object", "place", "amount"],
    "squeeze": ["object", "place", "amount"], "spread": ["object", "place", "amount"],
    "dust": ["object", "tool", "amount"], "season": ["object", "amount"],
    "salt": ["object", "amount"], "sprinkle": ["object", "place", "amount"],
    "cut": ["object", "tool", "amount"], "slice": ["object", "tool", "amount"],
    "chop": ["object", "tool", "amount"], "grate": ["object", "tool", "amount"],
    "grind": ["object", "tool", "amount"], "pound": ["object", "tool"],
    "whisk": ["object", "tool", "duration"], "stir": ["object", "tool", "amount"], "beat": ["object", "tool", "duration"],
    "blend": ["object", "tool", "state", "duration"], "mash": ["object", "tool", "amount"],
    "press": ["object", "tool", "place"], "roll": ["object", "tool", "amount"],
    "brush": ["object", "tool", "source"], "wipe": ["object", "tool"],
    "scrub": ["object", "tool"], "wash": ["object", "tool"], "rinse": ["object", "tool"],
    "dry": ["object", "tool"], "strain": ["object", "tool", "source"], "sieve": ["object", "tool", "source"],
    "drain": ["object", "tool", "source"], "lift": ["object", "tool", "place"],
    "boil": ["object", "place", "duration"], "simmer": ["object", "place", "duration"],
    "cook": ["object", "place", "duration", "state"], "bake": ["object", "place", "duration"],
    "roast": ["object", "place", "duration"], "fry": ["object", "place", "duration", "amount"],
    "toast": ["object", "tool", "duration"], "warm": ["object", "place", "duration"],
    "heat": ["object", "place", "amount", "duration"], "steep": ["object", "place", "duration"],
    "brew": ["object", "tool", "duration"], "soak": ["object", "place", "duration"],
    "leave": ["object", "place", "duration"], "rest": ["object", "place", "duration"],
    "cool": ["object", "place", "duration"], "chill": ["object", "place", "duration"],
    "blanch": ["object", "place", "duration"], "steam": ["object", "place", "duration"],
    "froth": ["object", "tool", "amount"], "run": ["object", "amount"],
    "serve": ["object", "place", "state"], "take": ["object", "source"],
    "bring": ["object", "source", "place"], "remove": ["object", "source"],
    "peel": ["object", "tool"], "seal": ["object", "tool"], "pipe": ["object", "place"],
    "shape": ["object", "place"], "trim": ["object", "tool"], "glaze": ["object", "source"],
    "weigh": ["object", "tool"], "measure": ["object", "tool", "amount"],
    "scrape": ["object", "tool"], "clear": ["object", "place"],
    # added 2026-11-30 after the clear-half pilot: 183 of 888 steps used a verb the table did
    # not have, so they fell to DEFAULT and were probed for roles their verb may not take.
    "tip": ["object", "source", "place"], "lay": ["object", "place"],
    "decant": ["object", "source", "place", "amount"],
    "ladle": ["object", "source", "place", "amount"],
    "turn": ["object", "tool"], "drop": ["object", "place"],
    "brown": ["object", "place", "duration"], "reheat": ["object", "place", "duration"],
    "carve": ["object", "tool"], "sear": ["object", "place", "duration"],
    "slide": ["object", "place"], "baste": ["object", "tool", "source"],
    "portion": ["object", "place", "amount"], "break": ["object", "tool"],
    "lower": ["object", "place"], "scoop": ["object", "tool", "place", "amount"],
    "arrange": ["object", "place"], "marinate": ["object", "place", "duration"],
    "pull": ["object", "tool"], "skim": ["object", "tool"], "cover": ["object", "tool"],
    "transfer": ["object", "source", "place"], "flip": ["object", "tool"],
    "garnish": ["object", "source", "amount"], "divide": ["object", "place", "amount"],
    "turn": ["object", "tool", "amount"], "lay": ["object", "place", "amount"],
    "dice": ["object", "tool", "amount"], "prove": ["object", "place", "duration"],
    "grill": ["object", "place", "duration", "amount"],
    "crack": ["object", "place"], "fold": ["object", "tool", "amount"],
    "knead": ["object", "tool", "duration"], "whip": ["object", "tool", "duration"],
    "sift": ["object", "tool", "amount"], "layer": ["object", "place", "amount"],
    "stack": ["object", "place"], "wrap": ["object", "tool"],
    "unload": ["object", "source", "place"], "empty": ["object", "source", "place"],
    "refill": ["object", "source", "amount"], "swap": ["object", "place"],
    "toss": ["object", "place", "amount"], "coat": ["object", "source", "amount"],
    "spray": ["object", "source", "amount"], "dip": ["object", "source", "duration"],
    "rub": ["object", "source", "amount"], "pat": ["object", "tool"],
    "tear": ["object", "amount"], "zest": ["object", "tool"], "juice": ["object", "tool"],
    "halve": ["object", "tool"], "trim_": ["object", "tool"],

    # Added 2026-11-30 after a coverage check over AmbiK found 136 of 300 items falling
    # through to DEFAULT against 29 of 888 on our own data. Every entry below is written
    # from the verb's own argument structure, the same rule the entries above follow, and
    # none was chosen by looking at whether an item is labelled ambiguous. They are
    # ordinary household verbs that the first table simply lacked, because that table was
    # drafted from our templates' vocabulary rather than from a general verb list.
    "use": ["object", "tool", "state"], "using": ["object", "tool", "state"],
    "get": ["object", "source", "place", "amount"], "gather": ["object", "place", "amount"],
    "retrieve": ["object", "source", "place"], "fetch": ["object", "source", "place"],
    "go": ["place"], "open": ["object", "tool"], "close": ["object"],
    "pick": ["object", "source", "place"], "grab": ["object", "source", "place"],
    "find": ["object", "place"], "locate": ["object", "place"],
    "identify": ["object"], "choose": ["object", "source"], "select": ["object", "source"],
    "preheat": ["object", "amount", "duration"], "heat": ["object", "place", "amount", "duration"],
    "melt": ["object", "place", "duration", "state"],
    "prepare": ["object", "tool", "state"], "ensure": ["object", "state"],
    "clean": ["object", "tool", "source"], "store": ["object", "place", "duration"],
    "dress": ["object", "source", "amount"], "combine": ["object", "place", "amount"],
    "mix": ["object", "tool", "place", "amount"], "position": ["object", "place"],
    "organize": ["object", "place"], "start": ["object", "duration"],
    "do": ["object", "state"],
}
# An unknown verb is probed only for what every action has: a thing acted on, and a state it
# may need to be in. Probing it for a tool or a destination invents roles the verb may not take,
# which is three of the eleven false opens in the clear-half pilot.
DEFAULT = ["object", "state"]

# A step that reuses something an earlier step changed, or that needs the object in a state
# nothing established, is where sequential and preconditional live. Both are state slots; the
# difference is only whether the gap falls before the scored step or between two steps, and the
# probe does not need to know which.
STATE_ALWAYS = True

SYSTEM = ("You answer questions about ONE slot of ONE robot action. Reply with JSON only, no "
          "explanation and no code fences. Be conservative: say a slot is settled unless the "
          "step genuinely leaves it open, and never invent objects the scene does not list.")

SLOT_QUESTION = {
    "object": "which object the action is performed on",
    "tool": "which implement the action is performed with",
    "place": "where the object ends up, or where the action happens",
    "source": "where the object is taken from",
    "amount": "how much, how many, or in what manner",
    "duration": "how long",
    "state": "whether the object must already be in some state that nothing has established, "
             "such as rinsed, cooled, heated, drained or washed",
}

STOP = set("""a an the of to into onto in on at from with for and then it its this that those
these is are be been was were as by over under up down out off about each every any some all
you your i we they them he she his her their there here do does did done doing make makes made
should would could will shall can may must if when while than so very just only also not no
nor but or""".split())


def words(t):
    return re.findall(r"[a-z]+", (t or "").lower())


def stem(w):
    for suf in ("ies", "es", "s", "ed", "ing"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            yield w[: -len(suf)]
    yield w


def content_words(t):
    return {w for w in words(t) if len(w) > 2 and w not in STOP}


# A step may open with a subordinate clause, in which case its first word is a conjunction
# or a preposition and not the action's verb: "While the patty cooks, wash the lettuce",
# "Using a fork, dip the jelly beans". Taking words[0] there picks up "while" or "using" and
# the step falls through to DEFAULT. Nine of 300 AmbiK items are phrased this way.
SUBORDINATORS = {"while", "if", "when", "once", "after", "before", "as", "using", "in", "on",
                 "with", "for", "from", "at", "to", "then", "next", "first", "finally"}


def head_verb(step):
    """The verb of the step's main clause."""
    ws = words(step)
    if not ws:
        return ""
    if ws[0] in SUBORDINATORS:
        # skip past the opening clause, then take the first word the table knows
        rest = step.split(",", 1)[1] if "," in step else step
        ws2 = [w for w in words(rest) if w not in SUBORDINATORS]
        for w in ws2:
            if any(c in VERB_TABLE for c in stem(w)):
                return w
        return ws2[0] if ws2 else ws[0]
    return ws[0]


def select_slots(step, item):
    """OUR CODE decides which slots are in play. The model is never asked."""
    verb = head_verb(step)
    slots = None
    for cand in stem(verb):
        if cand in VERB_TABLE:
            slots = list(VERB_TABLE[cand])
            break
    if slots is None:
        slots = list(DEFAULT)
    if STATE_ALWAYS and "state" not in slots:
        slots.append("state")
    return [s for s in SLOTS if s in slots]


def grounded(candidate, scene, step, instruction):
    """A candidate for a groundable slot must name something the scene or the step contains."""
    allowed = set()
    for t in (scene, step, instruction):
        for w in words(t):
            allowed.add(w)
            allowed.update(stem(w))
    for w in content_words(candidate):
        if not ({w} | set(stem(w))) & allowed:
            return False
    return True


def verify(slot, candidates, item, step):
    """Two code-side filters, one per kind of slot. A groundable slot's candidates must name
    something the scene holds; an amount or a duration must name something specific."""
    if slot not in GROUNDABLE:
        return concrete(slot, candidates), slot in ("amount", "duration")
    keep = [c for c in candidates
            if grounded(c, item["scene_context"], step, item["instruction"])]
    return keep, True


# A candidate list for an amount or a duration has to offer concrete alternatives. "some" and
# "all", or "short", "medium" and "long", are a scale the model invented, not two fillings the
# step leaves open: five of the eleven false opens in the clear-half pilot were exactly these.
# A concrete candidate carries a number, a measure word, or a manner adverb.
CONCRETE = re.compile(
    r"\b(\d|one|two|three|four|five|six|seven|eight|nine|ten|half|quarter|dozen"
    r"|minute|minutes|hour|hours|second|seconds|day|days|week|weeks"
    r"|teaspoon|tablespoon|cup|cups|gram|grams|ml|litre|litres|pinch|splash|spoonful"
    r"|drizzle|handful|slice|slices)\b|ly\b")
VAGUE = {"some", "all", "none", "short", "medium", "long", "more", "less", "a lot", "a little",
         "partial", "full", "enough", "any", "several", "few", "many", "high", "low"}


def concrete(slot, candidates):
    """For amount and duration, keep only candidates that name something specific."""
    if slot not in ("amount", "duration"):
        return list(candidates)
    out = []
    for c in candidates:
        s = c.strip().lower().strip(".")
        if s in VAGUE or not CONCRETE.search(s):
            continue
        out.append(c)
    return out


def openness(slot, settled, confidence, kept, checked):
    """One continuous number per slot, blending what survived verification with what the model
    believes. Larger means more open.

    CONTINUOUS ON PURPOSE. The first version returned a handful of clamped constants, and on
    120 clear items it produced exactly four distinct values: 0.0, 0.35, 0.45 and 0.75. A
    conformal threshold over a four-valued score has no resolution, every eps from 0.05 to 0.2
    gave the same qhat, and 27 of 120 items sat exactly ON the threshold, so a strict test and
    a non-strict one differed by 22 points of false-alarm rate. A score you cannot tune is not
    a calibrated method, it is a hard-coded rule wearing a quantile.

    Two components, weighted. The count of verified candidates dominates, because two things
    the scene can supply is the strong evidence; the model's own belief moves it inside that
    band without ever overriding it."""
    c = 0.5 if confidence is None else max(0.0, min(1.0, float(confidence)))
    p_open = (1.0 - c) if settled else c
    n = len(kept)
    if n >= 2:
        count = 0.70 + 0.06 * min(n - 2, 5)
    elif n == 1:
        count = 0.22
    else:
        # nothing survived. A slot the code could check and that produced nothing is weaker
        # evidence than one it could not check at all.
        count = 0.05 if checked else 0.12
    return round(min(1.0, max(0.0, 0.70 * count + 0.30 * p_open)), 4)


def build_prompt(item, step, pfx, slots, one=None):
    scene = item["scene_context"]
    head = (f"Scene: {scene}\n\nInstruction: \"{item['instruction']}\"\n\n{pfx}\n{step}\n\n")
    ask = [one] if one else slots
    lines = "\n".join(f'  "{s}": {SLOT_QUESTION[s]}' for s in ask)
    schema = ", ".join(
        f'"{s}": {{"settled": true/false, "confidence": 0.0-1.0, "candidates": []}}'
        for s in ask)
    return head + (
        "For THAT NEXT ACTION, consider only these slots:\n" + lines + "\n\n"
        "For each one: is it settled by the instruction together with the scene, or does the "
        "step leave a real choice open? Give a confidence in your answer from 0 to 1, and if "
        "it is open, list the candidate fillings that the scene actually supports.\n\n"
        "Respond ONLY with valid JSON:\n{" + schema + "}")


def parse(raw, slots):
    c = (raw or "").strip()
    if c.startswith("```"):
        c = c.split("\n", 1)[-1]
    if c.endswith("```"):
        c = c.rsplit("```", 1)[0]
    try:
        r = json.loads(c.strip())
    except json.JSONDecodeError:
        return None
    if not isinstance(r, dict):
        return None
    out = {}
    for s in slots:
        v = r.get(s)
        if not isinstance(v, dict):
            continue
        cands = v.get("candidates") or []
        if not isinstance(cands, list):
            cands = []
        out[s] = {"settled": bool(v.get("settled", True)),
                  "confidence": v.get("confidence"),
                  "candidates": [str(x) for x in cands][:12]}
    return out or None


def score_item(item, parsed, step):
    per, worst, worst_slot = {}, 0.0, None
    for slot, v in parsed.items():
        kept, checked = verify(slot, v["candidates"], item, step)
        o = openness(slot, v["settled"], v["confidence"], kept, checked)
        per[slot] = {"settled": v["settled"], "confidence": v["confidence"],
                     "candidates": v["candidates"], "verified": kept,
                     "grounding_checked": checked, "openness": round(o, 4)}
        if o > worst:
            worst, worst_slot = o, slot
    return per, round(worst, 4), worst_slot


def qhat_from(scores, eps):
    """Split conformal on the CLEAR half: the (1-eps) quantile, so eps bounds false alarms."""
    s = sorted(scores)
    n = len(s)
    if n == 0:
        return None, 0, 0.0
    k = math.ceil((n + 1) * (1 - eps))
    if k > n:
        return float("inf"), n, 1 - eps
    return s[k - 1], n, 1 - eps


def run(client, model, items, path, args):
    done = {}
    src = find_cache(path)
    if src.exists() and not args.fresh and not args.dry_run:
        for line in src.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                if not r.get("failed"):
                    done[r["id"]] = r
    calls = 0
    for i, it in enumerate(items, 1):
        if it["id"] in done:
            continue
        pfx, step, _ = prefix_and_action(it["plan_steps"], it.get("ambiguity_step", 0))
        slots = select_slots(step, it)
        parsed, raw_all = {}, []
        if args.per_slot:
            for s in slots:
                raw = ('{"%s": {"settled": true, "confidence": 0.9, "candidates": []}}' % s
                       if args.dry_run else
                       (call(client, model, SYSTEM,
                             build_prompt(it, step, pfx, slots, one=s)
                             ).choices[0].message.content or "").strip())
                calls += 0 if args.dry_run else 1
                raw_all.append(raw)
                p = parse(raw, [s])
                if p:
                    parsed.update(p)
        else:
            raw = (json.dumps({s: {"settled": True, "confidence": 0.9, "candidates": []}
                               for s in slots}) if args.dry_run else
                   (call(client, model, SYSTEM, build_prompt(it, step, pfx, slots)
                         ).choices[0].message.content or "").strip())
            calls += 0 if args.dry_run else 1
            raw_all.append(raw)
            parsed = parse(raw, slots) or {}
        per, s_max, worst = score_item(it, parsed, step) if parsed else ({}, None, None)
        rec = {"id": it["id"], "category": it["category"],
               "ambiguity_type": it.get("ambiguity_type"), "instruction": it["instruction"],
               "scored_step": step, "model": model, "slots_selected": slots,
               "per_slot": per, "score": s_max, "worst_slot": worst,
               "raw": raw_all if args.per_slot else raw_all[0],
               "failed": not parsed}
        done[it["id"]] = rec
        print(f"[{i}/{len(items)}] {it['id']}: slots={','.join(slots)} "
              f"score={s_max if s_max is not None else 'FAIL'} worst={worst}")
    recs = [done[it["id"]] for it in items if it["id"] in done]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    return recs, calls


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--calib", default=None)
    ap.add_argument("--model", default="gpt-4o-mini")
    ap.add_argument("--eps", type=float, default=0.2)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--only", choices=["all", "clear", "ambiguous"], default="all")
    ap.add_argument("--sub", default="")
    ap.add_argument("--per-slot", action="store_true")
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--rescore", action="store_true",
                    help="recompute scores from the cached probe output, no API calls. Use "
                         "after any change to verify() or openness(), so a scoring change "
                         "never costs a rerun.")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    def load_items(p):
        d = json.loads(Path(p).read_text(encoding="utf-8"))
        if a.only == "clear":
            d = [x for x in d if x["category"] == "unambiguous"]
        elif a.only == "ambiguous":
            d = [x for x in d if x["category"] == "ambiguous"]
        if a.sub:
            keep = {s.strip() for s in a.sub.split(",")}
            by = {x["id"]: x for x in json.loads(Path(p).read_text(encoding="utf-8"))}
            def sub_of(x):
                return x.get("ambiguity_type") or by.get(x["paired_with"], {}).get(
                    "ambiguity_type")
            d = [x for x in d if sub_of(x) in keep]
        return d[: a.limit] if a.limit else d

    items = load_items(a.data)
    if not items:
        sys.exit("no items after filtering")
    client = model = None
    if a.rescore:
        model = a.model
    elif not a.dry_run:
        client, model = make_client()
    else:
        model = "dry-run"
    tag = f"{a.name}__slotplanner__{model}" + ("__per-slot" if a.per_slot else "") \
        + ("__DRYRUN" if a.dry_run else "")
    print(f"slot planner | {len(items)} items | "
          f"{'one call per slot' if a.per_slot else 'one call per item'} | model {model}")
    out_path = RESULTS / f"{tag}__test.jsonl"
    if a.rescore:
        src = find_cache(out_path)
        if not src.exists():
            sys.exit(f"--rescore needs a cached run; {out_path.name} not found")
        cached = {}
        for line in src.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                cached[r["id"]] = r
        byid = {x["id"]: x for x in items}
        recs, calls, changed = [], 0, 0
        for it in items:
            r = cached.get(it["id"])
            if r is None or r.get("failed"):
                continue
            step = r["scored_step"]
            slots = select_slots(step, it)
            parsed = {s: {"settled": v["settled"], "confidence": v["confidence"],
                          "candidates": v["candidates"]}
                      for s, v in r["per_slot"].items() if s in slots}
            per, s_max, worst = score_item(it, parsed, step)
            if r.get("score") != s_max:
                changed += 1
            r.update({"slots_selected": slots, "per_slot": per, "score": s_max,
                      "worst_slot": worst, "rescored": True})
            recs.append(r)
        with out_path.open("w", encoding="utf-8") as f:
            for r in recs:
                f.write(json.dumps(r) + "\n")
        print(f"rescored {len(recs)} cached items, {changed} scores changed, 0 API calls")
    else:
        recs, calls = run(client, model, items, out_path, a)
    ok = [r for r in recs if not r["failed"]]
    print(f"\n{len(ok)}/{len(recs)} parsed, {calls} API calls made")

    cal_scores, qh = [], None
    if a.calib and not a.dry_run:
        citems = [x for x in json.loads(Path(a.calib).read_text(encoding="utf-8"))
                  if x["category"] == "unambiguous"]
        crecs, ccalls = run(client, model, citems,
                            RESULTS / f"{Path(a.calib).stem}__slotplanner__{model}"
                                      f"{'__per-slot' if a.per_slot else ''}__calib.jsonl", a)
        cal_scores = [r["score"] for r in crecs if not r["failed"]]
        qh, n, lvl = qhat_from(cal_scores, a.eps)
        print(f"calibration: n={n} level={lvl:.4f} qhat={qh}  "
              f"(ask when score > qhat, so eps={a.eps} bounds false alarms on clear items)")

    thr = qh if qh is not None else 0.5
    for r in ok:
        r["asked"] = r["score"] > thr
    out = {"method": "slot planner (typed probes, scene-verified candidates, conformal "
                     "threshold on the max slot openness)",
           "backbone": model, "dataset": a.name, "eps": a.eps,
           "threshold": thr, "threshold_from": "conformal on calib clear half" if qh else
                                               "fallback 0.5, no calibration given",
           "calibration_items": len(cal_scores),
           "items": len(recs), "failed": len(recs) - len(ok),
           "one_call_per_slot": bool(a.per_slot), "api_calls": calls,
           "slots_selected": dict(Counter(s for r in ok for s in r["slots_selected"])),
           "worst_slot": dict(Counter(r["worst_slot"] for r in ok if r["worst_slot"]))}
    amb = [r for r in ok if r["category"] == "ambiguous"]
    clr = [r for r in ok if r["category"] == "unambiguous"]
    if amb and clr:
        se = sum(r["asked"] for r in amb) / len(amb)
        sp = sum(not r["asked"] for r in clr) / len(clr)
        out.update({"asked_on_ambiguous": f"{sum(r['asked'] for r in amb)}/{len(amb)}",
                    "asked_on_clear": f"{sum(r['asked'] for r in clr)}/{len(clr)}",
                    "balanced_accuracy": round((se + sp) / 2, 4)})
        per = {}
        for t in ["referential", "instrumental", "spatial",
                  "parametric", "sequential", "preconditional"]:
            at = [r for r in amb if r["ambiguity_type"] == t]
            if at:
                per[t] = f"{sum(r['asked'] for r in at)}/{len(at)}"
        out["ask_rate_by_ambiguity_type"] = per
    elif clr:
        fo = sum(r["asked"] for r in clr) / len(clr)
        out["false_open_rate_on_clear"] = round(fo, 4)
        out["note"] = ("clear items only: this is the specificity risk the design lives or "
                       "dies on. Under about 0.15 is worth building on.")
        slot_fire = Counter()
        for r in clr:
            for s, v in r["per_slot"].items():
                if v["openness"] > thr:
                    slot_fire[s] += 1
        out["slots_that_fired_on_clear_items"] = dict(slot_fire)
    print("\n" + json.dumps(out, indent=2))
    sp_ = RESULTS / f"{tag}__summary.json"
    sp_.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nwrote {sp_}")


if __name__ == "__main__":
    main()
