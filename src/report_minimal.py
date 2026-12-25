"""Report the minimal-pair batch G against the T-C1 pilot and against blind_150.

The question is narrow: did rewriting the clear partners as slot-filled twins remove the cue
our method was reading? Specificity is the number that answers it, not balanced accuracy.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from run_knowno_v3 import scaled, nonconformity, qhat_from       # noqa: E402

R = ROOT / "results"
TYPES = ["referential", "instrumental", "parametric", "spatial", "sequential", "preconditional"]

ds = {}
for f in ("data/paired/final330/final_330.json",
          "data/paired/unscreened/tmpl_g_60.json",
          "data/paired/minimal/tmpl_g_60_mp.json"):
    for r in json.loads((ROOT / f).read_text(encoding="utf-8")):
        ds.setdefault(r["id"] + "|" + r.get("source", ""), r)
        ds.setdefault(r["id"], r)


def rows(name):
    hits = sorted(p for p in R.rglob(Path(name).name) if p.is_file())
    if not hits:
        return None
    return [json.loads(l) for l in hits[0].read_text(encoding="utf-8").splitlines() if l.strip()]


CAL = rows("calib330_36__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl")
QHAT, _, _ = qhat_from([nonconformity(r) for r in CAL if not r.get("failed")])


def kn(r):
    p = scaled(r["probs"])
    ps = [k for k, v in p.items() if v >= 1 - QHAT]
    return len(ps) != 1 or "E" in ps


def ours(r):
    n = r.get("num_interpretations")
    return (n != 1) if isinstance(n, int) and not isinstance(n, bool) else bool(r.get("ask"))


def stats(recs, asks, src=None):
    sel = [r for r in recs if not r.get("failed")
           and (src is None or ds.get(r["id"], {}).get("source") == src)]
    amb = [r for r in sel if ds.get(r["id"], {}).get("category") == "ambiguous"]
    clr = [r for r in sel if ds.get(r["id"], {}).get("category") == "unambiguous"]
    if not amb or not clr:
        return None
    se = sum(asks(r) for r in amb) / len(amb)
    sp = sum(not asks(r) for r in clr) / len(clr)
    b = (se + sp) / 2
    e = 0.5 * math.sqrt(se * (1 - se) / len(amb) + sp * (1 - sp) / len(clr))
    return len(amb), se, sp, b, b - 1.96 * e, b + 1.96 * e


JOBS = [
    ("OURS", ours,
     "mingp60__intervention__gpt-4o-mini__scope-step__test.jsonl",
     [("batch G, T-C1 clear", "pilotg60__intervention__gpt-4o-mini__scope-step__test.jsonl", None),
      ("blind_150, slot filled", "ours294_r1__intervention__gpt-4o-mini__scope-step__test.jsonl",
       "blind_150")]),
    ("KnowNo", kn,
     "mingp60__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl",
     [("batch G, T-C1 clear", "pilotg60__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl", None),
      ("blind_150, slot filled", "final294__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl",
       "blind_150")]),
]

print(f"qhat {QHAT:.4f} from calib330_36\n")
for name, asks, new_f, refs in JOBS:
    new = rows(new_f)
    print(f"=== {name} ===")
    if new is None:
        print(f"  {Path(new_f).name} not found; run bash run_minimal.sh first\n")
        continue
    print(f"  {'set':<26} {'n':>4} {'asks amb':>9} {'SPECIFICITY':>12} {'balanced':>9}  95% CI")
    s = stats(new, asks)
    n, se, sp, b, lo, hi = s
    print(f"  {'batch G, MINIMAL pair':<26} {n:>4} {se:>9.3f} {sp:>12.4f} {b:>9.4f}  "
          f"[{lo:.4f}, {hi:.4f}]")
    for label, rf, src in refs:
        rr = rows(rf)
        if rr is None:
            continue
        t = stats(rr, asks, src)
        if t:
            n2, se2, sp2, b2, _, _ = t
            print(f"  {label:<26} {n2:>4} {se2:>9.3f} {sp2:>12.4f} {b2:>9.4f}")
    if name == "OURS":
        if sp > 0.95:
            print("\n  SPECIFICITY STILL ABOVE 0.95. The conversion did not remove the cue.")
            print("  The problem is in the ambiguous items, not the clear partners, and the")
            print("  504-pair plan needs rethinking before any of it is written.")
        elif sp < 0.60:
            print("\n  Specificity below 0.60. The conversion overshot: the clear items are now")
            print("  harder than the slot-filled reference, so check whether the resolution")
            print("  wording itself reads as a second instruction.")
        else:
            print("\n  Specificity in the slot-filled range. The conversion removed the cue.")
            print("  Apply it to tmpl_ef_102 (102 pairs), then write the remaining 192.")
    print()
