"""Assemble the final release and draw the real calibration split.

  data/paired/release/release_504.json     504 pairs, 84 per sub-type, the dataset
  data/paired/release/calib_60.json         60 pairs, 10 per sub-type, calibration
  data/paired/release/test_444.json        444 pairs, 74 per sub-type, held out

This replaces build_release.py, which built the 294-pair go/no-go set and a throwaway 36-pair
calibration split. That split was throwaway for a reason: calib330_36 before it had been drawn
from a pool built on different templates, which broke exchangeability with the test items, so
the second one was written to be discarded as soon as the full 504 existed. It does now.

The split drawn here is the one the paper reports against. Three properties make it usable:

  EXCHANGEABLE   calibration and test pairs come from one pool, built to one set of checks in
                 src/pair_checks.py, which every item in both halves passes.
  BALANCED       exactly 10 pairs per sub-type, so the conformal threshold is not fitted to
                 whichever ambiguity type happens to be most common.
  SPREAD         ids are sorted and strided within each sub-type, so the four components
                 (blind_150, tmpl_ef_102, tmpl_g_60, release_new) enter the calibration set in
                 proportion to their size instead of one batch dominating it.

Selection is deterministic rather than seeded, so the split is reproducible from the files
alone. Both halves of a minimal pair always land on the same side: calibration never holds the
ambiguous item whose clear twin is in the test set.

Usage: python src/build_final.py
"""
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from pair_checks import check                                        # noqa: E402

PARTS = ["blind_150_mp.json", "tmpl_ef_102_mp.json", "tmpl_g_60_mp.json", "release_new.json"]
OUT = ROOT / "data/paired/release"
CALIB_PER_TYPE = 10
PER_TYPE = 84
TYPES = ["referential", "instrumental", "parametric", "spatial", "sequential", "preconditional"]

items = []
for name in PARTS:
    p = ROOT / "data/paired/minimal" / name
    if not p.exists():
        sys.exit(f"missing {p}")
    items += json.loads(p.read_text(encoding="utf-8"))

byid = {x["id"]: x for x in items}
if len(byid) != len(items):
    dup = [k for k, v in collections.Counter(x["id"] for x in items).items() if v > 1]
    sys.exit(f"duplicate ids across components: {dup[:10]}")

for x in items:
    tw = byid.get(x["paired_with"])
    if tw is None:
        sys.exit(f"{x['id']}: twin {x['paired_with']} is not in the release")
    if tw["paired_with"] != x["id"]:
        sys.exit(f"{x['id']}: twin {tw['id']} points at {tw['paired_with']}")

counts = collections.Counter(x["ambiguity_type"] for x in items if x["category"] == "ambiguous")
off = {t: counts.get(t, 0) for t in TYPES if counts.get(t, 0) != PER_TYPE}
if off:
    sys.exit(f"sub-types not balanced at {PER_TYPE} pairs: {off}")

# No item here may ever have been screened. src/screen_items.py scores candidates on KnowNo's
# OWN decision rule, so an item that entered a dataset through the screen entered it partly
# because KnowNo failed it, and KnowNo's score on that dataset is selection-biased. The 180
# screened items were retired for that reason; this asserts that none of them came back in
# through a component merge, and that no future component introduces one.
screened = set()
for f in sorted((ROOT / "results").rglob("*__screen__*.jsonl")):
    for line in f.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                screened.add(json.loads(line)["id"])
            except (ValueError, KeyError):
                pass
leak = sorted({x["id"] for x in items} & screened)
if leak:
    sys.exit(f"{len(leak)} screened items in the release: {leak[:10]} -- the screen scores on "
             f"KnowNo's own rule, so these bias every conformal baseline. Drop them.")

fail, worst = check(items)
if fail:
    print(f"REFUSING TO WRITE. {len(fail)} problems in the merged release:\n")
    for f in fail[:40]:
        print("  " + f)
    sys.exit(1)

calib_ids = set()
for t in TYPES:
    ids = sorted(x["id"] for x in items
                 if x["category"] == "ambiguous" and x["ambiguity_type"] == t)
    stride = len(ids) / CALIB_PER_TYPE
    for k in range(CALIB_PER_TYPE):
        aid = ids[int(k * stride)]
        calib_ids |= {aid, byid[aid]["paired_with"]}

calib = [x for x in items if x["id"] in calib_ids]
test = [x for x in items if x["id"] not in calib_ids]
if len(calib) != CALIB_PER_TYPE * len(TYPES) * 2:
    sys.exit(f"calibration split came out at {len(calib)} items, expected "
             f"{CALIB_PER_TYPE * len(TYPES) * 2}")

OUT.mkdir(parents=True, exist_ok=True)
for name, rows in (("release_504.json", items), ("calib_60.json", calib),
                   ("test_444.json", test)):
    (OUT / name).write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n",
                            encoding="utf-8", newline="\n")


def tally(rows):
    return dict(sorted(collections.Counter(
        r["ambiguity_type"] for r in rows if r["ambiguity_type"]).items()))


def comps(rows):
    return dict(sorted(collections.Counter(r["source"] for r in rows).items()))


print(f"wrote {OUT.relative_to(ROOT)}/")
print(f"  release_504.json   {len(items):>4} items, {len(items)//2:>3} pairs  {tally(items)}")
print(f"  calib_60.json      {len(calib):>4} items, {len(calib)//2:>3} pairs  {tally(calib)}")
print(f"  test_444.json      {len(test):>4} items, {len(test)//2:>3} pairs  {tally(test)}")
print(f"  scenes: {len({x['scene_id'] for x in items})}")
print(f"  components: {comps(items)}")
print(f"  calibration drawn from: {comps(calib)}")
print(f"  tightest pair: J={worst[0]:.2f} ({worst[1]})")
print(f"  screened items: 0 of {len(items)} (checked against {len(screened)} screened ids)")
print("  merged release passes every check in src/pair_checks.py")
