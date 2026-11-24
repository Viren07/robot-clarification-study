"""Repair blind_150 into a minimal-pair set: data/paired/minimal/blind_150_mp.json.

final_330.json is left alone. It is the record of what was run.

All 25 sequential and all 25 preconditional pairs are rebuilt from pairs_minimal_blind.SEQ_PREC,
which folds the inserted step into the scored step so the two halves match on step count and
scored index. The other 75 pairs keep their existing clear partner and are checked as they are.

Usage:  python src/build_minimal_blind.py          build, refuse on any problem
        python src/build_minimal_blind.py --todo   group what is left, by sub-type and kind
"""
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from pair_checks import check, ambiguous_refs, scene_entries, norm   # noqa: E402
from pairs_minimal_blind import SEQ_PREC, REPAIR, DROP                # noqa: E402

SRC = ROOT / "data/paired/final330/final_330.json"
OUT = ROOT / "data/paired/minimal/blind_150_mp.json"

src = [r for r in json.loads(SRC.read_text(encoding="utf-8")) if r.get("source") == "blind_150"]
byid = {r["id"]: r for r in src}

out = []
for a in src:
    if a["category"] != "ambiguous":
        continue
    c = dict(byid[a["paired_with"]])
    aa = dict(a)
    key = a["id"][4:]
    if key in DROP:
        continue
    if key in SEQ_PREC:
        instr, step, cintent = SEQ_PREC[key]
        steps = list(a["plan_steps"])            # structure comes from the ambiguous half
        steps[a["ambiguity_step"]] = step
        c["instruction"] = instr
        c["plan_steps"] = steps
        c["ambiguity_step"] = a["ambiguity_step"]
        c["user_intent"] = cintent
        c["instruction_type"] = (f"clear: {a['ambiguity_type']} resolved in place, minimal pair")
        c["why_clear"] = ("CLEAR BY MINIMAL PAIR: identical to its ambiguous twin except that "
                          f"the {a['ambiguity_type']} requirement is stated inside the scored "
                          "step, so the only difference between the two halves is the "
                          "ambiguity itself.")
        c["rebuilt_for_minimal"] = "see SEQ_PREC in pairs_minimal_blind.py"
    else:
        # The spatial scenes place one object in three locations, and the clear partner names
        # the destination while leaving the object itself open. The ambiguous half's
        # user_intent is the location, so the resolution is a substitution, not a judgment.
        ci = c["ambiguity_step"]
        step = c["plan_steps"][ci]
        refs = ambiguous_refs(step, c["scene_context"], min_len=3)
        if len(refs) == 1:
            phrase, hits = refs[0]
            wants = [w.strip().lower() for w in a["user_intent"].split("|") if w.strip()]
            picked = [h for h in hits if any(w in h.lower() for w in wants)]
            if len(picked) == 1:
                pat = re.compile(r"\bthe " + re.escape(phrase) + r"\b", re.I)
                ns, n1 = pat.subn("the " + picked[0], step)
                ni, n2 = pat.subn("the " + picked[0], c["instruction"])
                if n1 == 1 and n2 >= 1:
                    steps = list(c["plan_steps"]); steps[ci] = ns
                    c["plan_steps"] = steps
                    c["instruction"] = ni
                    c["user_intent"] = picked[0]
                    c["rebuilt_for_minimal"] = "object reference resolved from the twin's intent"
    if key in REPAIR:
        for holder, edits in ((aa, REPAIR[key]["a"]), (c, REPAIR[key]["c"])):
            steps = list(holder["plan_steps"])
            for i, text in edits.items():
                steps[i] = text
            holder["plan_steps"] = steps
            holder["repaired_for_minimal"] = "see REPAIR in pairs_minimal_blind.py"
    for x in (aa, c):
        x["source"] = "minimal_blind150"
    out += [aa, c]

# REGENERATE EVERY INSTRUCTION FROM ITS OWN PLAN STEPS.
# blind_150's ambiguous instruction is an abbreviated paraphrase of its plan while the clear
# instruction is a fuller rendering, so the two halves differ by paraphrase noise on top of the
# ambiguity. amb_S27 says "put two slices under the leftover roast chicken" while its own plan
# step 1 says "Put two slices on the dinner plate": the instruction contradicts the plan the
# method is scored on. Deriving both instructions the same way from the steps removes the noise
# and the contradiction together, and is what took seven pairs back over the minimality floor.
def render(steps):
    parts = []
    for i, s in enumerate(steps):
        s = s.strip().rstrip(".")
        if i:
            s = s[0].lower() + s[1:]
        parts.append(s)
    return ", then ".join(parts) + "."


for x in out:
    x["instruction_rendered_from_plan"] = True
    x["instruction"] = render(x["plan_steps"])

fail, worst = check(out, spans_calib=True)

if "--todo" in sys.argv:
    kinds = collections.defaultdict(set)
    for f in fail:
        iid = f.split(":")[0]
        if not iid.startswith(("amb_", "unamb_")):
            kinds[("-", "cross-set or global")].add(f.strip())
            continue
        it = {x["id"]: x for x in out}[iid]
        sub = it["ambiguity_type"] or {x["id"]: x for x in out}[it["paired_with"]]["ambiguity_type"]
        for name, pat in (("unresolved reference", "unresolved reference"),
                          ("no instrument", "names no instrument"),
                          ("no place", "names no place"),
                          ("no source", "names no source"),
                          ("appliance setting", "without naming one"),
                          ("word not in scene", "is not in scene"),
                          ("near-duplicate", "too alike"), ("near-duplicate", "vs existing"),
                          ("structure", "minimal pair must match"),
                          ("not minimal enough", "floor"), ("scored-step rule", "must score step")):
            if pat in f:
                kinds[(sub, name)].add(f.strip())
                break
        else:
            kinds[(sub, "other")].add(f.strip())
    print(f"{len(fail)} problems remain\n")
    for (sub, name), msgs in sorted(kinds.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        print(f"--- {sub} / {name}  ({len(msgs)})")
        for m in sorted(msgs)[:14]:
            print("    " + m)
        if len(msgs) > 14:
            print(f"    ... and {len(msgs) - 14} more")
        print()
    sys.exit(0)

if fail:
    print(f"REFUSING TO WRITE. {len(fail)} problems. Run with --todo for the grouping.")
    sys.exit(1)

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
               newline="\n")
print(f"wrote {OUT.relative_to(ROOT)}")
print(f"  {len(out)} items, {len(out)//2} pairs  "
      f"({len(SEQ_PREC)} rebuilt, {len(REPAIR)} repaired, {len(DROP)} dropped)")
print(f"  per sub-type: {dict(sorted(collections.Counter(x['ambiguity_type'] for x in out if x['ambiguity_type']).items()))}")
print(f"  tightest pair: J={worst[0]:.2f} ({worst[1]})")
print("  passed every check in src/pair_checks.py")
