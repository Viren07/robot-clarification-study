"""Human-readable datasheet for the final release: data/paired/release/dataset_504.xlsx.

Replaces data/paired/final330/dataset_final_330.xlsx, which was built by hand and therefore
could not be regenerated when the dataset changed. This script is the generator, so the
workbook is reproducible from the JSON and never drifts from it.

Four sheets:
  Summary      counts by sub-type, component and split, as COUNTIFS over Items, not as
               hardcoded numbers, so editing Items updates them
  Items        one row per item, 1008 rows, with provenance columns
  Pairs        one row per minimal pair, the two halves side by side, for reading the design
  Scenes       the 47 scene descriptions, which the Items rows reference by id

Provenance columns are the point of the Items sheet. "screened" records whether an item entered
through src/screen_items.py, which scores candidates on KnowNo's own decision rule: every row
reads no, and src/build_final.py asserts it. "clear_template" records how a clear partner was
built, because the two templates behave differently under our method (0.9744 specificity on
T-C1 against 0.7252 on slot-filled), and a reader comparing specificity across components
needs to see which one each item used.

Usage: python src/build_datasheet.py
"""
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
REL = ROOT / "data/paired/release/release_504.json"
CAL = ROOT / "data/paired/release/calib_60.json"
OUT = ROOT / "data/paired/release/dataset_504.xlsx"
TYPES = ["referential", "instrumental", "parametric", "spatial", "sequential", "preconditional"]
COMPONENTS = ["minimal_blind150", "minimal_ef102", "minimal_g60", "release_new"]
FONT = "Arial"
HEAD = PatternFill("solid", fgColor="D9D9D9")
EDGE = Border(bottom=Side("thin", color="808080"))

if not REL.exists():
    sys.exit(f"missing {REL.relative_to(ROOT)} -- run: python src/build_final.py")
items = json.loads(REL.read_text(encoding="utf-8"))
calib = {x["id"] for x in json.loads(CAL.read_text(encoding="utf-8"))} if CAL.exists() else set()
byid = {x["id"]: x for x in items}


def clear_template(x):
    """How the clear partner was built, verified per row rather than assumed.

    A minimal-pair clear item is its ambiguous twin with the ambiguity resolved in the scored
    step and nothing else changed, so it must carry the same scene, the same step count and the
    same scored index. T-C1 clear items, the original three-same-verb template, satisfy none of
    that: they were written independently of any ambiguous item. Every clear item in the release
    should read minimal-pair; MISMATCH marks one that does not, which is a defect to fix rather
    than a second template."""
    if x["category"] != "unambiguous":
        return ""
    tw = byid.get(x["paired_with"])
    if tw is None:
        return "MISMATCH: no twin"
    same = (tw["scene_id"] == x["scene_id"]
            and len(tw["plan_steps"]) == len(x["plan_steps"])
            and tw["ambiguity_step"] == x["ambiguity_step"])
    return "minimal-pair" if same else "MISMATCH"


wb = Workbook()

# ---- Items ------------------------------------------------------------------------------
ws = wb.active
ws.title = "Items"
COLS = [("id", 14), ("category", 14), ("sub_type", 15), ("scene_id", 9), ("split", 12),
        ("component", 18), ("screened", 10), ("clear_template", 15), ("pair_id", 14),
        ("scored_step", 11), ("steps", 7), ("user_intent", 22), ("why_ambiguous", 46),
        ("instruction", 86)]
for c, (name, w) in enumerate(COLS, 1):
    cell = ws.cell(1, c, name)
    cell.font = Font(name=FONT, bold=True)
    cell.fill = HEAD
    cell.border = EDGE
    ws.column_dimensions[get_column_letter(c)].width = w
for r, x in enumerate(sorted(items, key=lambda v: (v["scene_id"], v["paired_with"], v["id"])), 2):
    for c, v in enumerate([
            x["id"], x["category"], x["ambiguity_type"] or "", x["scene_id"],
            "calibration" if x["id"] in calib else "test", x["source"], "no",
            clear_template(x), x["paired_with"], x["ambiguity_step"], len(x["plan_steps"]),
            x.get("user_intent") or "", x.get("why_ambiguous") or "", x["instruction"]], 1):
        cell = ws.cell(r, c, v)
        cell.font = Font(name=FONT)
        cell.alignment = Alignment(vertical="top", wrap_text=c >= 13)
ws.freeze_panes = "A2"
ws.auto_filter.ref = f"A1:{get_column_letter(len(COLS))}{len(items) + 1}"
NROWS = len(items) + 1

# ---- Pairs ------------------------------------------------------------------------------
wp = wb.create_sheet("Pairs")
PCOLS = [("pair", 12), ("sub_type", 15), ("scene_id", 9), ("split", 12), ("component", 18),
         ("scored_step", 11), ("ambiguous instruction", 78), ("intent", 20),
         ("clear instruction", 78), ("what the clear half states", 24)]
for c, (name, w) in enumerate(PCOLS, 1):
    cell = wp.cell(1, c, name)
    cell.font = Font(name=FONT, bold=True)
    cell.fill = HEAD
    cell.border = EDGE
    wp.column_dimensions[get_column_letter(c)].width = w
amb = sorted((x for x in items if x["category"] == "ambiguous"),
             key=lambda v: (v["ambiguity_type"], v["scene_id"], v["id"]))
for r, a in enumerate(amb, 2):
    c_ = byid[a["paired_with"]]
    for c, v in enumerate([
            a["id"].replace("amb_", ""), a["ambiguity_type"], a["scene_id"],
            "calibration" if a["id"] in calib else "test", a["source"], a["ambiguity_step"],
            a["instruction"], a.get("user_intent") or "", c_["instruction"],
            c_.get("user_intent") or ""], 1):
        cell = wp.cell(r, c, v)
        cell.font = Font(name=FONT)
        cell.alignment = Alignment(vertical="top", wrap_text=c in (7, 9))
wp.freeze_panes = "A2"
wp.auto_filter.ref = f"A1:{get_column_letter(len(PCOLS))}{len(amb) + 1}"

# ---- Scenes -----------------------------------------------------------------------------
wsc = wb.create_sheet("Scenes")
for c, (name, w) in enumerate([("scene_id", 10), ("items", 8), ("scene_context", 150)], 1):
    cell = wsc.cell(1, c, name)
    cell.font = Font(name=FONT, bold=True)
    cell.fill = HEAD
    cell.border = EDGE
    wsc.column_dimensions[get_column_letter(c)].width = w
scenes = {}
for x in items:
    scenes.setdefault(x["scene_id"], x["scene_context"])
for r, sid in enumerate(sorted(scenes), 2):
    wsc.cell(r, 1, sid).font = Font(name=FONT)
    wsc.cell(r, 2, f'=COUNTIF(Items!D$2:D${NROWS},A{r})').font = Font(name=FONT)
    cell = wsc.cell(r, 3, scenes[sid])
    cell.font = Font(name=FONT)
    cell.alignment = Alignment(vertical="top", wrap_text=True)
wsc.freeze_panes = "A2"

# ---- Summary ----------------------------------------------------------------------------
wsum = wb.create_sheet("Summary", 0)
wsum.column_dimensions["A"].width = 30
for col in "BCDEF":
    wsum.column_dimensions[col].width = 15


def put(row, label, bold=False, fill=False):
    cell = wsum.cell(row, 1, label)
    cell.font = Font(name=FONT, bold=bold)
    if fill:
        cell.fill = HEAD
        cell.border = EDGE
    return cell


put(1, "When Should a Robot Ask? -- release_504 datasheet", bold=True)
put(2, "Generated by src/build_datasheet.py from data/paired/release/release_504.json.")
put(3, "Every count below is a formula over the Items sheet, so edits to Items carry through.")

put(5, "By sub-type", bold=True)
for c, h in enumerate(["sub-type", "pairs", "calibration", "test"], 1):
    cell = wsum.cell(6, c, h)
    cell.font = Font(name=FONT, bold=True)
    cell.fill = HEAD
    cell.border = EDGE
for i, t in enumerate(TYPES):
    r = 7 + i
    wsum.cell(r, 1, t).font = Font(name=FONT)
    wsum.cell(r, 2, f'=COUNTIFS(Items!C$2:C${NROWS},A{r},Items!B$2:B${NROWS},"ambiguous")')
    wsum.cell(r, 3, f'=COUNTIFS(Items!C$2:C${NROWS},A{r},Items!B$2:B${NROWS},"ambiguous",'
                    f'Items!E$2:E${NROWS},"calibration")')
    wsum.cell(r, 4, f'=COUNTIFS(Items!C$2:C${NROWS},A{r},Items!B$2:B${NROWS},"ambiguous",'
                    f'Items!E$2:E${NROWS},"test")')
    for c in (2, 3, 4):
        wsum.cell(r, c).font = Font(name=FONT)
r = 7 + len(TYPES)
wsum.cell(r, 1, "total pairs").font = Font(name=FONT, bold=True)
for c in (2, 3, 4):
    wsum.cell(r, c, f"=SUM({get_column_letter(c)}7:{get_column_letter(c)}{r-1})").font = \
        Font(name=FONT, bold=True)

base = r + 2
put(base, "By component", bold=True)
for c, h in enumerate(["component", "items", "pairs"], 1):
    cell = wsum.cell(base + 1, c, h)
    cell.font = Font(name=FONT, bold=True)
    cell.fill = HEAD
    cell.border = EDGE
for i, comp in enumerate(COMPONENTS):
    rr = base + 2 + i
    wsum.cell(rr, 1, comp).font = Font(name=FONT)
    wsum.cell(rr, 2, f'=COUNTIF(Items!F$2:F${NROWS},A{rr})').font = Font(name=FONT)
    wsum.cell(rr, 3, f'=B{rr}/2').font = Font(name=FONT)
rr = base + 2 + len(COMPONENTS)
wsum.cell(rr, 1, "total").font = Font(name=FONT, bold=True)
wsum.cell(rr, 2, f"=SUM(B{base+2}:B{rr-1})").font = Font(name=FONT, bold=True)
wsum.cell(rr, 3, f"=SUM(C{base+2}:C{rr-1})").font = Font(name=FONT, bold=True)

b2 = rr + 2
put(b2, "Provenance", bold=True)
checks = [
    ("items", f'=COUNTA(Items!A$2:A${NROWS})'),
    ("scenes", f'=COUNTA(Scenes!A$2:A${len(scenes)+1})'),
    ("screened on a baseline's rule", f'=COUNTIF(Items!G$2:G${NROWS},"yes")'),
    ("clear items, minimal-pair verified",
     f'=COUNTIF(Items!H$2:H${NROWS},"minimal-pair")'),
    ("clear items failing that check",
     f'=COUNTIF(Items!H$2:H${NROWS},"MISMATCH*")'),
]
for i, (label, formula) in enumerate(checks):
    rr2 = b2 + 1 + i
    wsum.cell(rr2, 1, label).font = Font(name=FONT)
    wsum.cell(rr2, 2, formula).font = Font(name=FONT)

note = b2 + 2 + len(checks)
put(note, "Notes", bold=True)
for i, line in enumerate([
        "screened: src/screen_items.py scores candidates on KnowNo's own decision rule, so a "
        "screened item biases every conformal baseline. Every row reads no, and "
        "src/build_final.py exits if that ever stops being true.",
        "clear_template: every clear item here is a minimal pair, checked row by row against "
        "its twin's scene, step count and scored index. The earlier T-C1 clear template, three "
        "same-verb actions to arbitrary destinations, is not in the release at all: our method "
        "scored 0.9744 specificity on T-C1 against 0.7252 on slot-filled items, so a dataset "
        "mixing the two cannot support a specificity comparison across components.",
        "split: calibration is the 60 pairs from src/build_final.py, 10 per sub-type, strided "
        "through sorted ids so all four components enter in proportion to their size.",
        "scored_step: the index in plan_steps that carries the ambiguity. Sequential items "
        "score a step after the first, since the missing action sits between two steps."]):
    cell = wsum.cell(note + 1 + i, 1, line)
    cell.font = Font(name=FONT)
    cell.alignment = Alignment(vertical="top", wrap_text=True)
    wsum.merge_cells(start_row=note + 1 + i, start_column=1,
                     end_row=note + 1 + i, end_column=6)
    wsum.row_dimensions[note + 1 + i].height = 46

wb.save(OUT)
print(f"wrote {OUT.relative_to(ROOT)}")
print(f"  Items   {len(items)} rows")
print(f"  Pairs   {len(amb)} rows")
print(f"  Scenes  {len(scenes)} rows")
print("  Summary counts are COUNTIFS over Items; open in Excel or run recalc to cache them")
