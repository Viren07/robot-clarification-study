"""Lean CSV of the release, one row per minimal pair.

data/paired/release/our_504_pairs.csv

Five columns and nothing else: the pair id, its sub-type, its scene, and the two instructions
side by side. Everything else the release carries (plan steps, scored index, scene text, intent
patterns, provenance, split) is left out: this file is for reading the dataset, not for running
it. dataset_504.xlsx keeps the full picture, and src/build_datasheet.py regenerates it.

One row per pair rather than per instruction, because the pair IS the unit: the two halves
differ only in the resolution, so seeing them on one line is what shows the design.

Usage: python src/export_pairs_csv.py
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REL = ROOT / "data/paired/release/release_504.json"
OUT = ROOT / "data/paired/release/our_504_pairs.csv"
ORDER = ["referential", "instrumental", "spatial",
         "parametric", "sequential", "preconditional"]

if not REL.exists():
    sys.exit(f"missing {REL.relative_to(ROOT)} -- run: python src/build_final.py")
items = json.loads(REL.read_text(encoding="utf-8"))
byid = {x["id"]: x for x in items}
amb = [x for x in items if x["category"] == "ambiguous"]
amb.sort(key=lambda x: (ORDER.index(x["ambiguity_type"]), x["scene_id"], x["id"]))

with OUT.open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["pair", "sub_type", "scene", "ambiguous_instruction", "clear_instruction"])
    for a in amb:
        c = byid[a["paired_with"]]
        sid = str(a["scene_id"])
        w.writerow([a["id"].replace("amb_", ""), a["ambiguity_type"],
                    sid if sid.startswith("S") else f"S{sid}",
                    a["instruction"], c["instruction"]])

print(f"wrote {OUT.relative_to(ROOT)}")
print(f"  {len(amb)} rows, 5 columns")
