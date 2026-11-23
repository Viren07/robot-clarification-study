"""Minimal-pair build of tmpl_ef_102: data/paired/minimal/tmpl_ef_102_mp.json.

tmpl_ef_102.json is left alone, as the record of what was run.

Resolution is automated only where it is a pure substitution. For referential, instrumental and
spatial items the scored step contains a bare head noun matching several scene objects, and
user_intent names the distinguishing word, so the clear partner is that phrase replaced by the
full scene object. Nothing is guessed: if the substitution is not unambiguous the item is listed
for hand authoring in pairs_minimal_ef.CLEAR instead.

Parametric, sequential and preconditional resolutions are NOT substitutions. A manner has to be
worded, a missing step has to be stated, a precondition has to be marked. Those are hand
authored in pairs_minimal_ef.CLEAR.

Usage:  python src/build_minimal_ef.py            build, refuse on any problem
        python src/build_minimal_ef.py --todo     list what still needs hand authoring
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from pair_checks import check, ambiguous_refs, scene_entries                 # noqa: E402

try:
    from pairs_minimal_ef import CLEAR, OVERRIDE
except ImportError:
    CLEAR, OVERRIDE = {}, {}

SRC = ROOT / "data/paired/unscreened/tmpl_ef_102.json"
OUT = ROOT / "data/paired/minimal/tmpl_ef_102_mp.json"
AUTO_TYPES = {"referential", "instrumental", "spatial"}


def substitute(item):
    """Return (clear_instruction, clear_plan_steps, resolved_phrase) or None."""
    step_i = item["ambiguity_step"]
    step = item["plan_steps"][step_i]
    refs = ambiguous_refs(step, item["scene_context"], min_len=3)
    if len(refs) != 1:
        return None
    phrase, hits = refs[0]
    wants = [w.strip().lower() for w in item["user_intent"].split("|") if w.strip()]
    picked = [h for h in hits if any(w in h.lower() for w in wants)]
    if len(picked) != 1:
        return None
    full = picked[0]
    pat = re.compile(r"\bthe " + re.escape(phrase) + r"\b", re.I)
    new_step, n1 = pat.subn("the " + full, step)
    new_instr, n2 = pat.subn("the " + full, item["instruction"])
    if n1 != 1 or n2 < 1:
        return None
    steps = list(item["plan_steps"])
    steps[step_i] = new_step
    return new_instr, steps, full


out, todo, auto = [], [], 0
for a in json.loads(SRC.read_text(encoding="utf-8")):
    if a["category"] != "ambiguous":
        continue
    key = a["id"][4:]
    cid = f"unamb_{key}"
    aa = dict(a); aa["source"] = "minimal_ef102"; aa["paired_with"] = cid
    if key in OVERRIDE:
        o = OVERRIDE[key]
        aa["instruction"] = o["a"]; aa["plan_steps"] = o["ap"]
        aa["ambiguity_step"] = o["ai"]; aa["user_intent"] = o["intent"]
        aa["why_ambiguous"] = f"{a['ambiguity_type'].upper()}: {o['why']}"
        aa["replaced_for_minimal_build"] = "see OVERRIDE in pairs_minimal_ef.py"

    if key in CLEAR:
        m = CLEAR[key]
        c_instr, c_steps, c_int, c_idx = m["c"], m["cp"], m["cintent"], m["ci"]
    elif a["ambiguity_type"] in AUTO_TYPES and (s := substitute(a)):
        c_instr, c_steps, c_int, c_idx = s[0], s[1], s[2], a["ambiguity_step"]
        auto += 1
    else:
        todo.append(a)
        continue

    out.append(aa)
    out.append(dict(
        id=cid, instruction=c_instr, category="unambiguous", ambiguity_type=None,
        instruction_type=f"clear: {a['ambiguity_type']} resolved in place, minimal pair",
        paired_with=a["id"], candidate_readings=1, ambik_type="unambiguous_direct",
        ambik_should_ask=False, plan_steps=c_steps, ambiguity_step=c_idx, user_intent=c_int,
        scene_context=a["scene_context"], scene_id=a["scene_id"], group=a["group"],
        source="minimal_ef102",
        why_clear=("CLEAR BY MINIMAL PAIR: identical to its ambiguous twin except that the "
                   f"{a['ambiguity_type']} choice is resolved in the scored step, so the only "
                   "difference between the two halves is the ambiguity itself.")))

if "--todo" in sys.argv:
    print(f"auto-resolved {auto} pairs; hand authored {len(CLEAR)}; "
          f"{len(todo)} still to author\n")
    import collections
    print("by sub-type:",
          dict(sorted(collections.Counter(a["ambiguity_type"] for a in todo).items())), "\n")
    for a in todo:
        print(f'{a["id"][4:]}|{a["ambiguity_step"]}|{a["user_intent"]}')
        print(f'   instr: {a["instruction"]}')
        for i, s in enumerate(a["plan_steps"]):
            print(f'     {i}: {s}')
        print(f'   why:   {a["why_ambiguous"]}')
    sys.exit(0)

if todo:
    print(f"REFUSING TO WRITE. {len(todo)} items have no clear partner yet.")
    print("Run:  python src/build_minimal_ef.py --todo")
    sys.exit(1)

fail, worst = check(out, per_type=17)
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
print(f"  {len(out)} items, {len(out)//2} pairs  ({auto} auto-resolved, {len(CLEAR)} hand written)")
print(f"  tightest pair: J={worst[0]:.2f} ({worst[1]})")
print("  passed every check in src/pair_checks.py")
