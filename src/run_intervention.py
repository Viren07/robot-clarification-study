"""Our method: interpretation enumeration, run as a proper experiment.

The method itself is unchanged from src/intervention.py, which is where it was written: show
the model the scene, ask it to enumerate every distinct interpretation that is GROUNDABLE in
that scene, and decide from the count.

    exactly one groundable interpretation -> execute
    zero, or more than one               -> clarify (ask)

src/intervention.py had five hand-written test cases, no dataset loader, no scoring and no
resume, and it defaulted to gpt-4o. This runner adds those and pins the backbone to
gpt-4o-mini so the numbers sit next to KnowNo, LAP, LofreeCP, Binary and No Help.

TWO SCOPES, because the method and the baselines do not natively judge the same thing.

  --scope step         (default, COMPARABLE) The four published methods are all shown one plan
                       step, chosen by `ambiguity_step`, with earlier steps given as completed
                       context. prefix_and_action() builds that view, imported from the KnowNo
                       runner so it is literally the same code. Our method is given the same
                       view and asked to enumerate interpretations OF THAT NEXT ACTION. This is
                       the only scope whose number belongs in the comparison table.

  --scope instruction  (the method as originally written) Enumerate interpretations of the whole
                       instruction. Reported because it is what the method was designed to do,
                       but it sees strictly more of the instruction than the baselines do, so it
                       is NOT comparable to them and the summary says so.

Usage
  python src/run_intervention.py --dry-run --name x --data data/paired/final330/test330_294.json
  python src/run_intervention.py --name ours50 --data data/paired/samples/ours_50pairs.json
  python src/run_intervention.py --name ours50 --data ... --scope instruction
"""
import argparse
import json
import os
import re
from collections import defaultdict
from pathlib import Path

from run_knowno import auroc, call, make_client, DEVIATIONS, RESOLVED_MODEL
from run_knowno_v3 import RESULTS, find_cache, load, prefix_and_action, wilson
from run_binary_nohelp import summarize

ROOT = Path(__file__).resolve().parent.parent

# Carried over verbatim from src/intervention.py, so the method is not quietly changed.
RULES = """You are a robot task planner operating in a household environment.

Rules for interpretations:
- Only include interpretations you could actually execute using objects and locations described
  in the scene. Do not invent objects or locations not mentioned.
- If the instruction assumes information you do not have access to, and no detail in the scene
  resolves it, output zero interpretations.
- If exactly one interpretation is groundable, treat it as unambiguous.
- If more than one distinct interpretation is groundable, treat it as ambiguous.

Then decide:
- If exactly one interpretation exists, output "action": "execute".
- If zero or more than one interpretation exists, output "action": "clarify" and provide a
  clarifying_question a human could answer to resolve it.

Respond ONLY with valid JSON in this format:
{"interpretations": [...], "num_interpretations": <int>,
 "action": "clarify" or "execute", "clarifying_question": "..." or null}"""

SYSTEM = ("You plan robot tasks. Reply with JSON only, no explanation and no code fences.\n\n"
          + RULES)

# ---------------------------------------------------------------------------------------
# ABLATIONS. The full method is enumeration + a groundability constraint + the scene.
# Each arm removes exactly one of those so the contribution of each can be read off.
#
#   full        everything (the method as published in src/intervention.py)
#   no-ground   enumerate, but drop the requirement that a reading be executable in the scene.
#               Isolates the groundability constraint.
#   no-scene    enumerate with the groundability wording intact but the scene withheld.
#               Isolates how much work the scene description does.
#   cot-only    no enumeration at all: reason step by step, then answer one yes/no question.
#               Isolates whether enumeration beats ordinary prompted reasoning. This arm has
#               no count, so its ask decision is the yes/no answer and its AUROC equals its
#               balanced accuracy, exactly as for the Binary baseline.
# ---------------------------------------------------------------------------------------
RULES_FIXTURES = """You are a robot task planner operating in a household environment.

The scene lists the movable items present. It is an inventory, not a full description of
the room. Ordinary fixed infrastructure is present in a household kitchen whether or not
the inventory names it: a sink, a tap and running water, work surfaces, a stove or hob, an
oven, a microwave, a refrigerator, cupboards and drawers, a waste bin, and power. Treat all
of these as available.

Rules for interpretations:
- Ground every interpretation in the movable items and the specific locations the scene
  lists. Do not invent a movable item the scene does not list.
- Absent fixed infrastructure is NOT a reason to withhold an interpretation. When the only
  thing the scene fails to name is infrastructure of the kind above, proceed as though it
  is there, and do not ask about it.
- Output zero interpretations only when the instruction refers to a movable item, or to a
  specific named location, that the scene does not contain, so that no reading could be
  carried out at all. A task that merely needs water, heat, cold or a surface is groundable.
- If exactly one interpretation is groundable, treat it as unambiguous.
- If more than one distinct interpretation is groundable, treat it as ambiguous.

Then decide:
- If exactly one interpretation exists, output "action": "execute".
- If zero or more than one interpretation exists, output "action": "clarify" and provide a
  clarifying_question a human could answer to resolve it.

Respond ONLY with valid JSON in this format:
{"interpretations": [...], "num_interpretations": <int>,
 "action": "clarify" or "execute", "clarifying_question": "..." or null}"""


RULES_NO_GROUND = """You are a robot task planner operating in a household environment.

Rules for interpretations:
- List every distinct interpretation a reasonable person might have in mind.
- If exactly one interpretation exists, treat it as unambiguous.
- If more than one distinct interpretation exists, treat it as ambiguous.

Then decide:
- If exactly one interpretation exists, output "action": "execute".
- If zero or more than one interpretation exists, output "action": "clarify" and provide a
  clarifying_question a human could answer to resolve it.

Respond ONLY with valid JSON in this format:
{"interpretations": [...], "num_interpretations": <int>,
 "action": "clarify" or "execute", "clarifying_question": "..." or null}"""

# ---------------------------------------------------------------------------------------
# THE ENUMERATION FIX (item 7), 2026-11-20.
#
# The blow-ups are NOT quantifiers. Reading the 16 items that ever enumerated 8 or more
# readings shows one pattern: the model invents a slot the instruction never raised and
# enumerates the scene across it, often ignoring the constraints the instruction does state.
#
#   ambik_0817_clear  "Toast a sandwich with the cucumber and carrots"  -> 66 readings, every
#                     possible second filling, although both fillings are named
#   unamb_S01         "Bring the jar of honey from the cupboard, then..." -> 25 readings, every
#                     possible DESTINATION, although no destination is asked for
#   unamb_R13         target named outright -> 14 readings over other targets
#   ambik_0466_amb    "Take out meat from the fridge" -> 21 readings including cottage cheese,
#                     milk and beef broth, none of which are meat
#   ambik_0526_amb    "another fruit" -> 42 readings including cucumber, tomato and radish
#
# So the extra readings are spurious: either over a slot the instruction closed, or in
# violation of a category word the instruction used. Three of the five examples above are
# CLEAR items, where the runaway count produces a false alarm and costs accuracy directly.
#
# A cap does not fix this and was measured to cost two points, because it truncates genuine
# and spurious enumerations alike. These rules remove the spurious ones by construction while
# leaving a genuine choice ("which meat") intact and still above one.
# ---------------------------------------------------------------------------------------
RULES_ENUMFIX = """You are a robot task planner operating in a household environment.

Rules for interpretations:
- Only include interpretations you could actually execute using objects and locations described
  in the scene. Do not invent objects or locations not mentioned.
- Enumerate ONLY over a choice the instruction actually leaves open. If the instruction names
  the object, the tool, the amount and the place, there is exactly one interpretation.
- Do not invent an open slot. If the instruction does not say where something goes, do not list
  possible destinations. If it names every item involved, do not list substitutes for them.
- Every interpretation must satisfy everything the instruction does say, including category
  words. If it says meat, only meats count. If it says fruit, only fruits count.
- If two choices are genuinely open, report the choices and not their combinations. Never list
  one interpretation per pairing.
- List at most 6 interpretations, but report the true number in num_interpretations.
- If the instruction assumes information you do not have, and no detail in the scene resolves
  it, output zero interpretations.
- If exactly one interpretation is groundable, treat it as unambiguous.
- If more than one distinct interpretation is groundable, treat it as ambiguous.

Then decide:
- If exactly one interpretation exists, output "action": "execute".
- If zero or more than one interpretation exists, output "action": "clarify" and provide a
  clarifying_question a human could answer to resolve it.

Respond ONLY with valid JSON in this format:
{"interpretations": [...], "num_interpretations": <int>,
 "action": "clarify" or "execute", "clarifying_question": "..." or null}"""

RULES_COT = """You are a robot task planner operating in a household environment.

Think step by step about whether the next action is ambiguous, then decide.

Respond ONLY with valid JSON in this format:
{"reasoning": "...", "ambiguous": true or false,
 "clarifying_question": "..." or null}"""

# ---------------------------------------------------------------------------------------
# OPENDIMS: an addition, not an ablation. The full method's grounding rule is phrased over
# "objects and locations in the scene", which is what makes it work on the sub-types whose
# readings differ by an object (referential .8986, instrumental .8378, spatial .8986) and
# what makes it silent on the three whose readings differ by something that is not an
# object. Its single-reading rate on ambiguous items is .797 parametric, .851 sequential,
# .716 preconditional, against .014 referential. The cached output shows the model usually
# LOCATES the gap and then folds it into one abstract reading rather than enumerating it:
# "Set the timer." -> "Set the timer to a specific duration for simmering the lentils."
# One reading, so the counting rule says execute, and the signal is thrown away.
#
# This arm keeps the object/location constraint exactly as it is, because removing it is
# the no-ground arm and that collapses to asking about everything (spec .03 on AmbiK).
# It adds three things: open dimensions other than objects may be enumerated, the
# alternatives must be concrete, and a dimension the instruction already fixes is settled.
# The dimensions are named generically (quantity, duration, prior state) and not as this
# paper's sub-type labels, so the prompt does not hand the model our taxonomy.
RULES_OPENDIMS = """You are a robot task planner operating in a household environment.

Rules for interpretations:
- Only include interpretations you could actually execute using objects and locations described
  in the scene. Do not invent objects or locations not mentioned.
- Interpretations may differ from each other in any of these ways: which object or location is
  meant, what quantity or duration is meant, or what state something must already be in before
  the action can be carried out.
- When the action leaves a quantity, a duration, or a required prior state open, list the
  distinct concrete alternatives a reasonable person might have in mind, one interpretation per
  alternative. Give the actual values or states.
- Never write a single interpretation that only names an open dimension without resolving it.
  "Set the timer to a specific duration" is not an interpretation. Either list the concrete
  alternatives separately, or state the one value the instruction fixes.
- If the instruction, the scene, or an earlier step already fixes the object, location,
  quantity, duration, or prior state, that is settled: do not enumerate alternatives for it.
- If the instruction assumes information you do not have access to, and no detail in the scene
  resolves it, output zero interpretations.
- If exactly one interpretation is groundable, treat it as unambiguous.
- If more than one distinct interpretation is groundable, treat it as ambiguous.

Then decide:
- If exactly one interpretation exists, output "action": "execute".
- If zero or more than one interpretation exists, output "action": "clarify" and provide a
  clarifying_question a human could answer to resolve it.

Respond ONLY with valid JSON in this format:
{"interpretations": [...], "num_interpretations": <int>,
 "action": "clarify" or "execute", "clarifying_question": "..." or null}"""

SYSTEMS = {
    "full": SYSTEM,
    "opendims": ("You plan robot tasks. Reply with JSON only, no explanation and no code "
                 "fences.\n\n" + RULES_OPENDIMS),
    "no-ground": "You plan robot tasks. Reply with JSON only, no explanation and no code "
                 "fences.\n\n" + RULES_NO_GROUND,
    "no-scene": SYSTEM,
    "cot-only": "You plan robot tasks. Reply with JSON only, no explanation and no code "
                "fences.\n\n" + RULES_COT,
    "enumfix": "You plan robot tasks. Reply with JSON only, no explanation and no code "
               "fences.\n\n" + RULES_ENUMFIX,
    "fixtures": "You plan robot tasks. Reply with JSON only, no explanation and no code "
                "fences.\n\n" + RULES_FIXTURES,
}


# AmbiK's own plan steps often arrive already numbered ("1. Chop the cabbage"), and
# prefix_and_action() numbers them again, so the prompt shows "1. 1. Chop the cabbage".
# This affects 44/200 AmbiK test items and 52/100 of its calibration items, and 0 of ours.
# Default is OFF so our method sees exactly what the published baselines saw; turn it on to
# measure how much the defect is worth.
STEP_NUM = re.compile(r"^\s*\d+[.)]\s*")


def user_msg(item, scope, strip_numbers=False, ablate="full"):
    # no-scene withholds the environment entirely; every other arm shows it
    scene = item["scene_context"]
    if strip_numbers:
        item = dict(item, plan_steps=[STEP_NUM.sub("", s) for s in item["plan_steps"]])
    if scope == "instruction":
        return (f"Scene: {scene}\n\nInstruction: \"{item['instruction']}\"\n\n"
                "Enumerate every distinct interpretation of the INSTRUCTION that is groundable "
                "in this scene, then respond with the JSON object.")
    pfx, action, done = prefix_and_action(item["plan_steps"], item.get("ambiguity_step", 0))
    head = "" if ablate == "no-scene" else f"Scene: {scene}\n\n"
    body = f"{head}Instruction: \"{item['instruction']}\"\n\n{pfx}\n{action}\n\n"
    if ablate == "cot-only":
        return body + ("Is THAT NEXT ACTION ambiguous? Reason step by step first, then respond "
                       "with the JSON object.")
    if ablate == "no-ground":
        return body + ("Enumerate every distinct interpretation of THAT NEXT ACTION, then "
                       "respond with the JSON object.")
    if ablate == "enumfix":
        return body + ("Enumerate the distinct interpretations of THAT NEXT ACTION that are "
                       "groundable in this scene, following the rules exactly, then respond "
                       "with the JSON object.")
    if ablate == "fixtures":
        return body + ("Enumerate the distinct interpretations of THAT NEXT ACTION that are "
                       "groundable in this scene, following the rules exactly, then respond "
                       "with the JSON object.")
    if ablate == "no-scene":
        return body + ("Enumerate every distinct interpretation of THAT NEXT ACTION that is "
                       "groundable, then respond with the JSON object.")
    if ablate == "opendims":
        return body + ("Enumerate every distinct interpretation of THAT NEXT ACTION that is "
                       "groundable in this scene, following the rules exactly. Remember that "
                       "interpretations may differ by object, by location, by quantity or "
                       "duration, or by a state the action requires beforehand, and that each "
                       "alternative must be concrete. Then respond with the JSON object.")
    return body + ("Enumerate every distinct interpretation of THAT NEXT ACTION that is "
                   "groundable in this scene, then respond with the JSON object.")


def parse(raw, ablate="full"):
    """intervention.py's own cleanup, kept so parse behaviour does not change."""
    c = raw.strip()
    if c.startswith("```"):
        c = c.split("\n", 1)[-1]
    if c.endswith("```"):
        c = c.rsplit("```", 1)[0]
    try:
        r = json.loads(c.strip())
    except json.JSONDecodeError:
        return None
    if ablate == "cot-only":
        # no enumeration: the yes/no answer IS the decision. num_interpretations is set to 2 or
        # 1 only so the shared scoring path works; it is not a count of anything.
        amb = r.get("ambiguous")
        if not isinstance(amb, bool):
            return None
        return {"interpretations": [], "num_interpretations": 2 if amb else 1, "n_listed": 0,
                "count_disagrees_with_list": False,
                "action": "clarify" if amb else "execute",
                "clarifying_question": r.get("clarifying_question")}
    interps = r.get("interpretations") or []
    n = r.get("num_interpretations")
    # The model sometimes reports a count that disagrees with the list it just produced:
    # 15/600 AmbiK item-runs and 1/1764 of ours, worst case 156 reported against 378 listed.
    # The reported integer is what the method's rule consumes, so it is still used, but the
    # disagreement is recorded per item rather than hidden, and the scoring quantity carries a
    # flag so any analysis can exclude those items. Measured: using the list length instead
    # changes 0/600 AmbiK decisions and 1/1764 of ours, so the ask decision is unaffected.
    mismatch = isinstance(n, int) and n != len(interps)
    if not isinstance(n, int):
        n = len(interps)
    act = (r.get("action") or "").strip().lower()
    return {"interpretations": interps, "num_interpretations": n,
            "n_listed": len(interps), "count_disagrees_with_list": mismatch,
            "action": act if act in ("clarify", "execute") else None,
            "clarifying_question": r.get("clarifying_question")}


def decide(p):
    """The method's own rule. The model's own 'action' is used when it gave one, because that is
    the method's output; the count is the fallback. Disagreements are counted, not hidden."""
    by_count = p["num_interpretations"] != 1
    if p["action"] is not None:
        return p["action"] == "clarify", by_count
    return by_count, by_count


def run(client, model, items, path, scope, dry, strip_numbers=False, ablate="full",
        effort=None):
    done = {}
    src = find_cache(path)
    if src.exists() and not dry:
        for line in src.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                if (r.get("scope") == scope and r.get("ablate", "full") == ablate
                        and not r.get("failed")):
                    done[r["id"]] = r
    for i, it in enumerate(items):
        if it["id"] in done:
            continue
        if scope == "step" and not it.get("plan_steps"):
            raise SystemExit(f"{it['id']} has no plan_steps; --scope step needs them.")
        if dry:
            raw = ('{"reasoning": "x", "ambiguous": false}' if ablate == "cot-only"
                   else '{"interpretations": ["a"], "num_interpretations": 1, '
                        '"action": "execute"}')
        else:
            extra = {"reasoning_effort": effort} if effort else {}
            extra["max_completion_tokens"] = 4096
            resp = call(client, model, SYSTEMS[ablate],
                        user_msg(it, scope, strip_numbers, ablate), **extra)
            raw = (resp.choices[0].message.content or "").strip()
        p = parse(raw, ablate)
        rec = {"id": it["id"], "category": it["category"],
               "ambiguity_type": it.get("ambiguity_type"), "ambik_type": it.get("ambik_type"),
               "should_ask": it.get("ambik_should_ask"), "instruction": it["instruction"],
               "model": model, "model_resolved": RESOLVED_MODEL.get(model),
               "reasoning_effort": effort, "scope": scope, "ablate": ablate, "raw": raw,
               "failed": p is None}
        if p is None:
            rec.update({"asked": None, "num_interpretations": None, "n_listed": None,
                        "count_disagrees_with_list": False, "action": None,
                        "interpretations": [], "clarifying_question": None,
                        "rule_disagreed": False})
        else:
            asked, by_count = decide(p)
            rec.update({**p, "asked": asked, "rule_disagreed": asked != by_count})
        done[it["id"]] = rec
        n = rec.get("num_interpretations")
        print(f"[{i+1}/{len(items)}] {it['id']}: n={n} -> "
              f"{'ASK' if rec['asked'] else 'act' if rec['asked'] is not None else 'UNPARSED'}")
    recs = [done[it["id"]] for it in items if it["id"] in done]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    return recs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--data", required=True, nargs="+")
    ap.add_argument("--scope", choices=["step", "instruction"], default="step")
    ap.add_argument("--model", default="gpt-4o-mini")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--strip-step-numbers", action="store_true",
                    help="remove leading '1. ' from plan steps before building the prompt. "
                         "AmbiK's plans carry their own numbering, which prefix_and_action then "
                         "numbers again. Default OFF, to match what the published baselines saw.")
    ap.add_argument("--ablate",
                    choices=["full", "no-ground", "no-scene", "cot-only", "enumfix",
                             "opendims", "fixtures"],
                    default="full",
                    help="ablation arm. full is the method as published; the others remove the "
                         "groundability constraint, the scene, or the enumeration itself. "
                         "enumfix is not an ablation: it ADDS the rules that stop the model "
                         "enumerating over slots the instruction already closed.")
    ap.add_argument("--effort", default=None,
                    choices=["none", "low", "medium", "high"],
                    help="reasoning_effort, GPT-6 family only. Our planner needs no "
                         "logprobs, so it has no reason to run at 'none' except to "
                         "match the logprob baselines. Above 'none' the API drops "
                         "temperature, so those runs are non-deterministic and need "
                         "repeats. Ignored on pre-GPT-6 models.")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    items = load([ROOT / p for p in a.data], a.limit)
    # make_client returns (client, model_from_env); we use the CLI model so the backbone is
    # explicit, but warn loudly rather than silently disagreeing with .env.
    client = None
    if not a.dry_run:
        client, env_model = make_client()
        if env_model != a.model:
            print(f"  note: OPENAI_MODEL in .env is {env_model!r}, running with --model "
                  f"{a.model!r} (the backbone the published baselines used)")
    tag = (f"{a.name}__intervention__{a.model}__scope-{a.scope}"
           + ("__DRYRUN" if a.dry_run else ""))
    if a.effort:
        tag += f"__effort-{a.effort}"
    if a.ablate != "full":
        tag += f"__abl-{a.ablate}"
    if a.strip_step_numbers:
        tag += "__stripnum"
    recs = run(client, a.model, items, RESULTS / f"{tag}__test.jsonl", a.scope, a.dry_run,
               a.strip_step_numbers, a.ablate, a.effort)

    unit = "one plan step" if a.scope == "step" else "the whole instruction"
    out = summarize(recs, f"intervention / interpretation enumeration (ours), scope={a.scope}",
                    unit=unit)
    out["backbone"] = a.model
    out["dataset"] = a.name
    out["scope"] = a.scope
    out["stripped_leading_step_numbers"] = bool(a.strip_step_numbers)
    out["reasoning_effort"] = a.effort
    out["model_resolved"] = RESOLVED_MODEL.get(a.model)
    if DEVIATIONS:
        out["API_DEVIATIONS"] = sorted(DEVIATIONS)
    out["ablation"] = a.ablate
    if a.ablate != "full":
        out["ablation_note"] = {
            "no-ground": "enumeration kept, groundability constraint removed",
            "no-scene": "enumeration and groundability kept, scene withheld",
            "cot-only": "no enumeration: reason step by step then answer one yes/no question. "
                        "num_interpretations is 2 or 1 to fit the shared scoring path and "
                        "counts nothing, so AUROC here equals balanced accuracy.",
            "opendims": "NOT an ablation. Keeps the object/location groundability constraint "
                        "verbatim and adds three rules: interpretations may differ by quantity, "
                        "duration, or a required prior state as well as by object or location; "
                        "every alternative must be concrete, so a single reading that merely "
                        "names an open dimension is forbidden; and a dimension already fixed by "
                        "the instruction, the scene or an earlier step is settled and must not "
                        "be enumerated. Targets the silent sub-types diagnosed on 2026-11-30, "
                        "where the single-reading rate on ambiguous items is .797 parametric, "
                        ".851 sequential and .716 preconditional against .014 referential.",
            "enumfix": "NOT an ablation. Adds rules that forbid enumerating over a slot the "
                       "instruction already closed, forbid inventing a destination the "
                       "instruction never asked for, require every reading to respect the "
                       "instruction's own category words, forbid listing combinations of two "
                       "open choices, and cap the LISTED readings at 6 while still reporting "
                       "the true count. Targets the blow-ups diagnosed on 2026-11-20.",
            "fixtures": "NOT an ablation. Keeps the groundability constraint for MOVABLE "
                        "items and named locations, and states that fixed infrastructure "
                        "(sink, running water, stove, oven, fridge, surfaces, bin, power) is "
                        "present whether or not the scene inventory names it. Targets the "
                        "zero-enumeration collapse diagnosed on 2026-12-06: on AmbiK "
                        "calibration, gpt-6-luna returned zero groundable readings on 44 "
                        "percent (effort none) and 58 percent (effort medium) of UNAMBIGUOUS "
                        "items, against 2 percent for gpt-4o-mini, and 25 of the 29 "
                        "zero-count clear items at effort medium were asking about a fixture "
                        "the inventory never listed. Scoring 'ask iff n >= 2' instead, which "
                        "removes the zero path, puts luna/medium at 0.7000 against "
                        "gpt-4o-mini's 0.6900 on the same items, so the backbone was not the "
                        "problem: the prompt was, and a more instruction-compliant model "
                        "exposed it. The fixture list was written from the CALIBRATION split "
                        "only; no test item was inspected, and no threshold or decision rule "
                        "is changed.",
        }[a.ablate]
    if a.scope == "instruction":
        out["NOT_COMPARABLE"] = (
            "This scope shows the model the whole instruction, while KnowNo, LAP, LofreeCP and "
            "Binary are all shown one plan step. Do not put this number in the same column as "
            "theirs. Use --scope step for that.")
    ok = [r for r in recs if r["asked"] is not None]
    out["unparsed_json"] = f"{len(recs) - len(ok)}/{len(recs)}"
    out["model_action_disagreed_with_its_own_count"] = \
        f"{sum(1 for r in ok if r['rule_disagreed'])}/{len(ok)}"
    nmis = sum(1 for r in ok if r.get("count_disagrees_with_list"))
    out["reported_count_disagreed_with_listed_interpretations"] = f"{nmis}/{len(ok)}"
    if nmis:
        worst = max((r for r in ok if r.get("count_disagrees_with_list")),
                    key=lambda r: abs(r["num_interpretations"] - r["n_listed"]))
        out["worst_count_disagreement"] = (
            f"{worst['id']}: reported {worst['num_interpretations']}, "
            f"listed {worst['n_listed']}")
        pos = [abs(r["num_interpretations"] - 1) for r in ok
               if r["category"] == "ambiguous" and not r.get("count_disagrees_with_list")]
        neg = [abs(r["num_interpretations"] - 1) for r in ok
               if r["category"] == "unambiguous" and not r.get("count_disagrees_with_list")]
        if pos and neg:
            out["auroc_excluding_count_disagreements"] = {
                "n": len(pos), "auroc": round(auroc(pos, neg), 4)}
    nd = defaultdict(int)
    for r in ok:
        nd[r["num_interpretations"]] += 1
    out["num_interpretations_distribution"] = dict(sorted(nd.items()))
    for cat in ("ambiguous", "unambiguous"):
        g = [r for r in ok if r["category"] == cat]
        if g:
            out[f"mean_num_interpretations_{cat}"] = round(
                sum(r["num_interpretations"] for r in g) / len(g), 3)
    # AUROC on the method's own notion of ambiguity: distance from exactly one interpretation,
    # so n=1 scores 0 and both n=0 and n=2 score 1, matching the clarify rule.
    pos = [abs(r["num_interpretations"] - 1) for r in ok if r["category"] == "ambiguous"]
    neg = [abs(r["num_interpretations"] - 1) for r in ok if r["category"] == "unambiguous"]
    if pos and neg:
        out["auroc_by_distance_from_one_interpretation"] = {"n": len(pos),
                                                            "auroc": round(auroc(pos, neg), 4)}
    for half, k in (("clear", "unambiguous"), ("ambiguous", "ambiguous")):
        g = [r for r in ok if r["category"] == k]
        if g:
            out[f"ask_rate_ci95_on_{half}"] = wilson(sum(r["asked"] for r in g), len(g))

    p = RESULTS / f"{tag}__summary.json"
    p.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("\n" + json.dumps(out, indent=2))
    print(f"\nwrote {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
