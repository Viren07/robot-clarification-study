"""The release as a three-sheet workbook: data/paired/release/our_504.xlsx.

  Pairs        504 rows, one per minimal pair, the two halves side by side
  Scenes       the 47 scenes and the objects each one puts within reach
  Ambiguities  the six sub-types, what each leaves unstated, and how the clear half resolves it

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
header(wsa, [("sub_type", 15), ("group", 8), ("pairs", 8),
             ("what the instruction leaves unstated", 62),
             ("how the clear partner resolves it", 62), ("scored step", 30),
             ("example, ambiguous", 72), ("example, clear", 72)])
for r, sub in enumerate(ORDER, 2):
    ex = next(a for a in amb if a["ambiguity_type"] == sub)
    for col, v in enumerate([sub, GROUP[sub], f'=COUNTIF(Pairs!B$2:B${NROWS},A{r})',
                             UNSTATED[sub], resolution(sub), SCORED[sub],
                             ex["instruction"], byid[ex["paired_with"]]["instruction"]], 1):
        cell = wsa.cell(r, col, v)
        cell.font = Font(name=FONT)
        cell.alignment = Alignment(vertical="top", wrap_text=col >= 4)
    wsa.row_dimensions[r].height = 92
r = len(ORDER) + 2
wsa.cell(r, 1, "total").font = Font(name=FONT, bold=True)
wsa.cell(r, 3, f"=SUM(C2:C{r-1})").font = Font(name=FONT, bold=True)
for i, line in enumerate([
        "Groups: G1 is resolved by naming the right thing, G2 by stating a manner, amount or "
        "place, G3 by marking a state the object has to be in first.",
        "Every pair is minimal: the two halves share the scene, the objects, the trailing "
        "action, the number of plan steps and the scored index, and differ only in the "
        "resolution above.",
        "Definitions are read from the docstrings of src/pairs_release_<sub_type>.py, which are "
        "what the items were generated from."]):
    cell = wsa.cell(r + 2 + i, 1, line)
    cell.font = Font(name=FONT)
    cell.alignment = Alignment(vertical="top", wrap_text=True)
    wsa.merge_cells(start_row=r + 2 + i, start_column=1, end_row=r + 2 + i, end_column=8)
    wsa.row_dimensions[r + 2 + i].height = 32

wb.save(OUT)
print(f"wrote {OUT.relative_to(ROOT)}")
print(f"  Pairs        {len(amb)} rows")
print(f"  Scenes       {len(scenes)} rows")
print(f"  Ambiguities  {len(ORDER)} rows")
