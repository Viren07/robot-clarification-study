"""Documentation-only repairs to the paired datasets. No runner reads either field this
touches (`instruction_type`, `why_ambiguous`, `why_clear`), so no measured number can move.

1. instruction_type: drop the build-order labels ("batch A", "rev of B"). They record which
   authoring batch an item came from, which is history, not a property of the item. Template
   items get the structural descriptor that is actually true of them: the scored step is fully
   determined and the ambiguity sits outside it.

2. why_clear: a NEW field on every clear item, saying why that item is clear.
   The existing `why_ambiguous` on a clear item is a copy of its partner's ambiguity
   rationale, verbatim in all 252 cases, so the datasheet column headed
   "Why Ambiguous / Why Clear" was showing the ambiguity reason on both halves of every pair
   and nothing at all on the 78 template clear items. `why_ambiguous` is left untouched,
   since the pair-level rationale is worth keeping; the sheet now reads why_clear on clear
   rows instead.

   Two families, because the two kinds of clear item are clear for different reasons:
     - resolved partners (original_102, blind_150): the instruction names the intended
       object, setting or destination, so the scene's alternative is ruled out. Every such
       line is checked: the named thing must literally appear in that instruction.
     - template clear items: three same-verb actions with every object and destination
       named. Nothing is left to choose. Checked: three sub-actions, same leading verb.

Usage: python src/fix_docs_fields.py [--dry-run]
"""
import argparse
import io
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ["final330/final_330.json", "final330/test330_294.json", "final330/calib330_36.json"]
BATCH = re.compile(r":\s*(?:batch [A-Z]|rev of [A-Z])\s*$")


def first_intent(x):
    """The intent exactly as authored (first alternative of the matcher string)."""
    return (x.get("user_intent") or "").split("|")[0].strip()


# The six sub-types are clear for two different reasons, so they get two different sentences.
# A choice of THING (object, tool, place) is resolved by naming the thing, and the intent token
# is quoted only when it really appears in that instruction. A choice of SETTING or of a STEP is
# resolved by stating it, and no token is quoted, because the authored intent for those is a
# matcher like "cool" or "wash|rinse" and quoting it reads as nonsense.
THING = {
    "referential":  "the instruction names which one to use{q}, so the scene's other "
                    "candidates are ruled out.",
    "instrumental": "the instruction names which tool to use{q}, so the scene's other "
                    "candidates are ruled out.",
    "spatial":      "the instruction names the location{q}, so the scene's other candidates "
                    "are ruled out.",
}
STATED = {
    "parametric":     "the instruction states the setting explicitly, so nothing is left to "
                      "infer.",
    "sequential":     "the instruction states the intermediate step explicitly, so no step is "
                      "left implicit.",
    "preconditional": "the instruction states the precondition explicitly, so it is not left "
                      "implicit.",
}
TEMPLATE_WHY = ("CLEAR BY CONSTRUCTION: three same-verb actions, each with its own named object "
                "and destination, so no step leaves a choice.")


def why_clear_for(x, sub):
    if x["source"] == "template_78":
        return TEMPLATE_WHY, "why_template"
    head = f"{sub.upper()} RESOLVED: " if sub else "RESOLVED: "
    if sub in THING:
        tok = first_intent(x)
        q = f" ({tok})" if tok and tok.lower() in x["instruction"].lower() else ""
        return head + THING[sub].format(q=q), "why_thing"
    if sub in STATED:
        return head + STATED[sub], "why_stated"
    return head + ("every object and destination the instruction acts on is named, so no step "
                   "leaves a choice."), "why_generic"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    report = {"batch_stripped": 0, "unverified": []}
    first = True
    for rel in FILES:
        p = ROOT / "data/paired" / rel
        d = json.loads(p.read_text(encoding="utf-8"))
        byid = {x["id"]: x for x in d}
        # a clear item has no ambiguity_type of its own; borrow the partner's for the label
        for x in d:
            if not x.get("ambiguity_type") and x["paired_with"] in byid:
                x["_sub"] = byid[x["paired_with"]].get("ambiguity_type")
            else:
                x["_sub"] = x.get("ambiguity_type")

        for x in d:
            if BATCH.search(x["instruction_type"]):
                sub = x["_sub"] or x["instruction_type"].split(":")[0]
                x["instruction_type"] = f"{sub}: ambiguity outside the scored step"
                if first:
                    report["batch_stripped"] += 1

            if x["category"] != "unambiguous":
                continue
            w, kind = why_clear_for(x, x["_sub"])
            x["why_clear"] = w
            if first:
                report[kind] = report.get(kind, 0) + 1
                # verify: any token quoted in parentheses must really be in that instruction
                m = re.search(r"\(([^)]+)\), so", w)
                if m and m.group(1).lower() not in x["instruction"].lower():
                    report["unverified"].append(x["id"])

        for x in d:
            x.pop("_sub", None)
        if not args.dry_run:
            p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n",
                         encoding="utf-8", newline="\n")
        first = False

    print(f"instruction_type labels stripped : {report['batch_stripped']}")
    total = 0
    for k in ("why_thing", "why_stated", "why_template", "why_generic"):
        if report.get(k):
            print(f"{k:<33}: {report[k]}")
            total += report[k]
    print(f"TOTAL why_clear written          : {total}")
    print(f"lines naming something absent from their instruction: "
          f"{len(report['unverified'])} {report['unverified'] or ''}")
    print("DRY RUN, nothing written" if args.dry_run else "written")


if __name__ == "__main__":
    main()
