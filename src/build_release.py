"""Merge the minimal-pair components into the release, and carve a calibration split.

  data/paired/release/release_294.json          every pair, the dataset
  data/paired/release/calib_tmp36.json          36 pairs, 6 per sub-type, THROWAWAY
  data/paired/release/test_tmp258.json          the remaining 258 pairs

WHY THE SPLIT IS THROWAWAY. calib330_36 was retired because it was drawn from a pool built on
different templates, which broke exchangeability with the test items. The real split has to be
drawn from the finished 504 so that it is representative of every component, including the 210
pairs not yet written. This one exists only so KnowNo can compute a qhat for the go/no-go run
on the 294, and its numbers are a go/no-go signal rather than a result for the paper: the final
qhat will come from a different split and the test pool will be larger.

Selection is deterministic (sorted ids, stride through each sub-type) so the split is
reproducible without storing a seed, and it is drawn evenly across the three components so no
one batch dominates the calibration set.

Usage: python src/build_release.py
"""
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from pair_checks import check                                        # noqa: E402

PARTS = ["blind_150_mp.json", "tmpl_ef_102_mp.json", "tmpl_g_60_mp.json"]
OUT = ROOT / "data/paired/release"
CALIB_PER_TYPE = 6
TYPES = ["referential", "instrumental", "parametric", "spatial", "sequential", "preconditional"]

items = []
for name in PARTS:
    p = ROOT / "data/paired/minimal" / name
    if not p.exists():
        sys.exit(f"missing {p}")
    items += json.loads(p.read_text(encoding="utf-8"))

byid = {x["id"]: x for x in items}
if len(byid) != len(items):
    sys.exit("duplicate ids across components")

fail, worst = check(items)
if fail:
    print(f"REFUSING TO WRITE. {len(fail)} problems in the merged release:\n")
    for f in fail[:40]:
        print("  " + f)
    sys.exit(1)

# deterministic, even across components: stride through each sub-type's sorted ambiguous ids
calib_ids = set()
for t in TYPES:
    ids = sorted(x["id"] for x in items
                 if x["category"] == "ambiguous" and x["ambiguity_type"] == t)
    if len(ids) < CALIB_PER_TYPE:
        sys.exit(f"{t}: only {len(ids)} pairs, need {CALIB_PER_TYPE} for calibration")
    stride = len(ids) / CALIB_PER_TYPE
    for k in range(CALIB_PER_TYPE):
        aid = ids[int(k * stride)]
        calib_ids |= {aid, byid[aid]["paired_with"]}

calib = [x for x in items if x["id"] in calib_ids]
test = [x for x in items if x["id"] not in calib_ids]

OUT.mkdir(parents=True, exist_ok=True)
for name, rows in (("release_294.json", items), ("calib_tmp36.json", calib),
                   ("test_tmp258.json", test)):
    (OUT / name).write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n",
                            encoding="utf-8", newline="\n")


def tally(rows):
    return dict(sorted(collections.Counter(
        r["ambiguity_type"] for r in rows if r["ambiguity_type"]).items()))


print(f"wrote {OUT.relative_to(ROOT)}/")
print(f"  release_294.json   {len(items):>4} items, {len(items)//2:>3} pairs  {tally(items)}")
print(f"  calib_tmp36.json   {len(calib):>4} items, {len(calib)//2:>3} pairs  {tally(calib)}")
print(f"  test_tmp258.json   {len(test):>4} items, {len(test)//2:>3} pairs  {tally(test)}")
print(f"  scenes: {len({x['scene_id'] for x in items})}")
print(f"  components: {dict(sorted(collections.Counter(x['source'] for x in items).items()))}")
print(f"  tightest pair: J={worst[0]:.2f} ({worst[1]})")
print("  merged release passes every check in src/pair_checks.py")
