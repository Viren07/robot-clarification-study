"""The release as a five-sheet workbook: data/paired/release/our_504.xlsx.

  Pairs        504 rows, one per minimal pair, the two halves side by side
  Scenes       the 47 scenes and the objects each one puts within reach
  Ambiguities  the six sub-types, what each leaves unstated, how the clear half resolves it,
               and the id prefixes that appear in the Pairs sheet
  Steps        per item: the plan steps, which one is scored, the candidate readings and the
               user intent
  AmbiK types  how our items are labelled in AmbiK's own taxonomy, and what that does and does
               not mean

This is the reading copy. dataset_504.xlsx (src/build_datasheet.py) is the full one, with
provenance, splits and per-item scored indices; this has none of that on purpose.

The sub-type definitions are not written here. They are lifted from the docstrings of the six
src/pairs_release_*.py modules, which are the definitions the items were generated from, so the
sheet cannot drift from the generator. Spatial's is the one exception and is marked in source.

Counts are COUNTIF formulas over the Pairs sheet rather than numbers, so editing Pairs updates
them.

Usage: python src/export_workbook.py
"""
import ast
import json
import re
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from pair_checks import ambiguous_refs                                # noqa: E402

REL = ROOT / "data/paired/release/release_504.json"
OUT = ROOT / "data/paired/release/our_504.xlsx"
FONT = "Arial"
HEAD = PatternFill("solid", fgColor="D9D9D9")
EDGE = Border(bottom=Side("thin", color="808080"))
ORDER = ["referential", "instrumental", "spatial",
         "parametric", "sequential", "preconditional"]
GROUP = {"referential": "G1", "instrumental": "G1", "spatial": "G2",
         "parametric": "G2", "sequential": "G3", "preconditional": "G3"}
UNSTATED = {
    "referential": "Which member of a named category the instruction means.",
    "instrumental": "Which of two implements the instruction means.",
    "spatial": "Which copy of one object, where the scene puts the same object in three named "
               "places.",
    "parametric": "The manner, the amount or the duration. The step names its objects and one "
                  "obvious action; how to carry it out is left open.",
    "sequential": "An action that has to happen between the two steps: the pot is reused "
                  "without rinsing, the soup is blended before it has cooled.",
    "preconditional": "Something that has to hold before the first step: the rice goes in "
                      "unrinsed, the chicken into an unheated pan.",
}
SCORED = {"referential": "0", "instrumental": "0", "spatial": "0", "parametric": "0",
          "sequential": "1, the gap falls between the two steps",
          "preconditional": "0, the gap falls before the first step"}
# The letter in every item id. An id reads <component><sub-type><nn>: amb_UES07 is the seventh
# spatial item from the tmpl_ef_102 component, amb_NS07 the seventh from release_new.
LETTER = {"referential": "R", "instrumental": "I", "spatial": "S",
          "parametric": "P", "sequential": "Q", "preconditional": "C"}
COMPONENT = {"": "minimal_blind150", "N": "release_new",
             "UE": "minimal_ef102", "UG": "minimal_g60"}


def scene_candidates(a):
    """How many scene objects the scored step's ambiguous phrase matches.

    The release records candidate_readings=2 on every ambiguous item, which is a placeholder
    written by the builders rather than a count: a spatial item whose object stands in three
    named places has three readings, not two. This derives the real figure from the scene where
    the scene can give one, which is the three sub-types whose ambiguity is an object. For
    parametric, sequential and preconditional the readings are a manner, a missing step or a
    precondition, so there is no object to count and the cell is left empty.
    """
    step = a["plan_steps"][a["ambiguity_step"]]
    refs = ambiguous_refs(step, a["scene_context"], min_len=3)
    n = max((len(hits) for _, hits in refs), default=0)
    return n or None


def resolution(sub):
    """The resolution rule, read from the generator module's own docstring."""
    f = ROOT / "src" / f"pairs_release_{sub}.py"
    if not f.exists():
        return ""
    doc = ast.get_docstring(ast.parse(f.read_text(encoding="utf-8"))) or ""
    for para in doc.split("\n\n"):
        if para.strip().startswith("Resolution rule:"):
            t = " ".join(para.split())[len("Resolution rule: "):]
            return t.split(". This is one")[0].split(". Preconditional runs")[0] \
                    .split(". Sequential is")[0].strip().rstrip(".") + "."
    return ""


if not REL.exists():
    sys.exit(f"missing {REL.relative_to(ROOT)} -- run: python src/build_final.py")
items = json.loads(REL.read_text(encoding="utf-8"))
byid = {x["id"]: x for x in items}
amb = [x for x in items if x["category"] == "ambiguous"]
amb.sort(key=lambda x: (ORDER.index(x["ambiguity_type"]), int(str(x["scene_id"]).lstrip("S")),
                        x["id"]))


def header(ws, cols):
    for c, (name, w) in enumerate(cols, 1):
        cell = ws.cell(1, c, name)
        cell.font = Font(name=FONT, bold=True)
        cell.fill = HEAD
        cell.border = EDGE
        cell.alignment = Alignment(vertical="top", wrap_text=True)
        ws.column_dimensions[get_column_letter(c)].width = w
    ws.freeze_panes = "A2"


wb = Workbook()

# ---- Pairs -------------------------------------------------------------------------------
ws = wb.active
ws.title = "Pairs"
header(ws, [("pair", 11), ("sub_type", 15), ("scene", 8),
            ("ambiguous_instruction", 86), ("clear_instruction", 86)])
for r, a in enumerate(amb, 2):
    c = byid[a["paired_with"]]
    for col, v in enumerate([a["id"].replace("amb_", ""), a["ambiguity_type"],
                             str(a["scene_id"]), a["instruction"], c["instruction"]], 1):
        cell = ws.cell(r, col, v)
        cell.font = Font(name=FONT)
        cell.alignment = Alignment(vertical="top", wrap_text=col >= 4)
NROWS = len(amb) + 1
ws.auto_filter.ref = f"A1:E{NROWS}"

# ---- Scenes ------------------------------------------------------------------------------
wsc = wb.create_sheet("Scenes")
header(wsc, [("scene", 9), ("pairs", 8), ("objects within the robot's reach", 150)])
scenes = {}
for x in items:
    scenes.setdefault(str(x["scene_id"]), x["scene_context"])
for r, sid in enumerate(sorted(scenes, key=lambda s: int(s.lstrip("S"))), 2):
    text = scenes[sid]
    objects = text.split("contains: ", 1)[1].strip() if "contains: " in text else text
    wsc.cell(r, 1, sid).font = Font(name=FONT)
    wsc.cell(r, 2, f'=COUNTIF(Pairs!C$2:C${NROWS},A{r})').font = Font(name=FONT)
    cell = wsc.cell(r, 3, objects.rstrip("."))
    cell.font = Font(name=FONT)
    cell.alignment = Alignment(vertical="top", wrap_text=True)
NSC = len(scenes) + 1

# ---- Ambiguities -------------------------------------------------------------------------
wsa = wb.create_sheet("Ambiguities")
header(wsa, [("sub_type", 15), ("letter", 8), ("group", 8), ("pairs", 8),
             ("id prefixes in the Pairs sheet", 46),
             ("what the instruction leaves unstated", 56),
             ("how the clear partner resolves it", 56), ("scored step", 28),
             ("example, ambiguous", 66), ("example, clear", 66)])
prefixes = {}
for sub in ORDER:
    seen = {}
    for a in amb:
        if a["ambiguity_type"] != sub:
            continue
        core = a["id"].replace("amb_", "")
        comp = core[:len(core) - len(core.lstrip("ABDEFGHJKLMNOTUVWXYZ"))] \
            if core[0] in "NU" else ""
        comp = "UE" if core.startswith("UE") else "UG" if core.startswith("UG") \
            else "N" if core.startswith("N") else ""
        seen[comp] = seen.get(comp, 0) + 1
    prefixes[sub] = ", ".join(
        f"{c}{LETTER[sub]} = {COMPONENT[c]} ({n})" if c else
        f"{LETTER[sub]} = {COMPONENT[c]} ({n})"
        for c, n in sorted(seen.items(), key=lambda kv: -kv[1]))
for r, sub in enumerate(ORDER, 2):
    ex = next(a for a in amb if a["ambiguity_type"] == sub)
    for col, v in enumerate([sub, LETTER[sub], GROUP[sub],
                             f'=COUNTIF(Pairs!B$2:B${NROWS},A{r})', prefixes[sub],
                             UNSTATED[sub], resolution(sub), SCORED[sub],
                             ex["instruction"], byid[ex["paired_with"]]["instruction"]], 1):
        cell = wsa.cell(r, col, v)
        cell.font = Font(name=FONT)
        cell.alignment = Alignment(vertical="top", wrap_text=col >= 4)
    wsa.row_dimensions[r].height = 108
r = len(ORDER) + 2
wsa.cell(r, 1, "total").font = Font(name=FONT, bold=True)
wsa.cell(r, 4, f"=SUM(D2:D{r-1})").font = Font(name=FONT, bold=True)
for i, line in enumerate([
        "Groups: G1 is resolved by naming the right thing, G2 by stating a manner, amount or "
        "place, G3 by marking a state the object has to be in first.",
        "Every pair is minimal: the two halves share the scene, the objects, the trailing "
        "action, the number of plan steps and the scored index, and differ only in the "
        "resolution above.",
        "Definitions are read from the docstrings of src/pairs_release_<sub_type>.py, which are "
        "what the items were generated from.",
        "An id reads <component><letter><nn>. The letter is the sub-type; the component says "
        "which batch the item was written in, and nothing else."]):
    cell = wsa.cell(r + 2 + i, 1, line)
    cell.font = Font(name=FONT)
    cell.alignment = Alignment(vertical="top", wrap_text=True)
    wsa.merge_cells(start_row=r + 2 + i, start_column=1, end_row=r + 2 + i, end_column=10)
    wsa.row_dimensions[r + 2 + i].height = 32

# ---- Steps -------------------------------------------------------------------------------
wst = wb.create_sheet("Steps")
header(wst, [("pair", 11), ("sub_type", 15), ("scene", 8), ("steps", 7),
             ("scored step", 11), ("the scored step, ambiguous", 72),
             ("the scored step, clear", 72), ("other steps", 56),
             ("candidate readings, recorded", 14), ("scene candidates, derived", 14),
             ("user intent, ambiguous", 30), ("user intent, clear", 30)])
for r, a in enumerate(amb, 2):
    c = byid[a["paired_with"]]
    i = a["ambiguity_step"]
    others = " | ".join(s for j, s in enumerate(a["plan_steps"]) if j != i)
    for col, v in enumerate([a["id"].replace("amb_", ""), a["ambiguity_type"],
                             str(a["scene_id"]), len(a["plan_steps"]), i,
                             a["plan_steps"][i], c["plan_steps"][c["ambiguity_step"]], others,
                             a.get("candidate_readings"), scene_candidates(a),
                             a.get("user_intent") or "", c.get("user_intent") or ""], 1):
        cell = wst.cell(r, col, v)
        cell.font = Font(name=FONT)
        cell.alignment = Alignment(vertical="top", wrap_text=col in (6, 7, 8, 11, 12))
wst.auto_filter.ref = f"A1:L{NROWS}"
NOTE = NROWS + 2
for i, line in enumerate([
        "scored step: the index in the plan the ambiguity turns on, and the only step that "
        "differs between the two halves. Sequential items score a step after the first, "
        "because the missing action falls between two steps.",
        "candidate readings, recorded: the candidate_readings field as the release carries it. "
        "It is 2 on every ambiguous item and 1 on every clear one. That is a placeholder the "
        "builders wrote, not a count.",
        "scene candidates, derived: how many objects in the scene the scored step's ambiguous "
        "phrase actually matches, computed here by ambiguous_refs in src/pair_checks.py. Most "
        "spatial items come out at 3, not 2, which is where the recorded field is wrong. Empty "
        "for parametric, sequential and preconditional, where the readings are a manner, a "
        "missing step or a precondition and there is no object to count.",
        "user intent: for the ambiguous half this is the pattern a judge matches to decide "
        "which reading the person wanted; for the clear half it is the resolution the item "
        "states outright."]):
    cell = wst.cell(NOTE + i, 1, line)
    cell.font = Font(name=FONT)
    cell.alignment = Alignment(vertical="top", wrap_text=True)
    wst.merge_cells(start_row=NOTE + i, start_column=1, end_row=NOTE + i, end_column=12)
    wst.row_dimensions[NOTE + i].height = 46

# ---- AmbiK types -------------------------------------------------------------------------
wsk = wb.create_sheet("AmbiK types")
header(wsk, [("AmbiK ambiguity_type", 28), ("in AmbiK's 900-item test set", 18),
             ("in our 100-pair AmbiK sample", 18), ("in our_504", 14),
             ("what it covers in AmbiK", 70)])
rows = [("common_sense_knowledge", 385, 40, 0,
         "Resolving the instruction needs knowledge about how the world or the kitchen works, "
         "rather than a choice the person makes."),
        ("preferences", 373, 40, 504,
         "Which option the person wants, where more than one is available and none is wrong."),
        ("safety", 142, 20, 0,
         "Acting on the wrong reading risks harm."),
        ("unambiguous_direct", 0, 0, 504,
         "AmbiK's label for an instruction with nothing left open. Every clear half of our "
         "pairs carries it.")]
for r, (name, raw, samp, ours, what) in enumerate(rows, 2):
    for col, v in enumerate([name, raw or "", samp or "", ours, what], 1):
        cell = wsk.cell(r, col, v)
        cell.font = Font(name=FONT)
        cell.alignment = Alignment(vertical="top", wrap_text=col == 5)
    wsk.row_dimensions[r].height = 58
n = len(rows) + 3
for i, line in enumerate([
        "Every ambiguous item in our_504 is tagged preferences with ambik_should_ask TRUE, and "
        "every clear item unambiguous_direct with FALSE. That is a compatibility field: the "
        "AmbiK-style scorers read it, so our items have to carry one of AmbiK's labels.",
        "It is NOT a claim that all our ambiguities are preference ambiguities. Several are "
        "closer to common sense knowledge, a precondition such as letting soup cool before it "
        "goes in the fridge being the clearest case. Nothing in our results depends on this "
        "field.",
        "AmbiK's three types describe the SOURCE of the ambiguity. Our six sub-types describe "
        "its POSITION in the step being scored. The two taxonomies cut across each other, "
        "which is why no AmbiK result can say which kind of ambiguity a method fails.",
        "The sample column is the 100 pairs we test on, drawn by src/build_ambik_data.py with "
        "fixed quotas of 40, 40 and 20 and random_state=0. It tracks AmbiK's own proportions "
        "rather than being equal across the three types.",
        "The one-line descriptions in the last column are ours, written to be read alongside "
        "our own taxonomy. They are not quoted from AmbiK's paper."]):
    cell = wsk.cell(n + i, 1, line)
    cell.font = Font(name=FONT)
    cell.alignment = Alignment(vertical="top", wrap_text=True)
    wsk.merge_cells(start_row=n + i, start_column=1, end_row=n + i, end_column=5)
    wsk.row_dimensions[n + i].height = 46

wb.save(OUT)
print(f"wrote {OUT.relative_to(ROOT)}")
print(f"  Pairs        {len(amb)} rows")
print(f"  Scenes       {len(scenes)} rows")
print(f"  Ambiguities  {len(ORDER)} rows")
print(f"  Steps        {len(amb)} rows")
print(f"  AmbiK types  {len(rows)} rows")
