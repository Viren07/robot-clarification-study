"""Report the batch G pilot against the unscreened 102, per sub-type and pooled.

Free: reads cached runs only. Each method is re-scored by ITS OWN rule and its own published
qhat, the same way src/tier_slice.py does it, so no number here depends on a summary file.

The per-sub-type rows are printed because the balance is the point of the batch, but at n=10
the interval on each is about +/-0.31. Read the POOLED row. The per-type ordering becomes
readable at 84 per sub-type, which is what the 504-pair target is for.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from run_knowno_v3 import scaled, nonconformity, qhat_from       # noqa: E402

R = ROOT / "results"
TYPES = ["referential", "instrumental", "parametric", "spatial", "sequential", "preconditional"]


def rows(p):
    p = Path(p)
    if not p.is_absolute():
        hits = sorted(x for x in R.rglob(p.name) if x.is_file())
        if not hits:
            return None
        p = hits[0]
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


CAL = rows("calib330_36__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl")
QHAT, NCAL, LVL = qhat_from([nonconformity(r) for r in CAL if not r.get("failed")])


def knowno_asks(r):
    p = scaled(r["probs"])
    ps = [k for k, v in p.items() if v >= 1.0 - QHAT]
    return (len(ps) != 1) or ("E" in ps)


def ours_asks(r):
    n = r.get("num_interpretations")
    if isinstance(n, bool) or not isinstance(n, int):
        return bool(r.get("ask"))
    return n != 1


def score(recs, asks):
    amb, clr = {}, {}
    for r in recs:
        if r.get("failed"):
            continue
        key = r["id"].split("_", 1)[1]
        (amb if r["category"] == "ambiguous" else clr)[key] = r
    sub = {k: v.get("ambiguity_type") for k, v in amb.items()}
    out = []
    for t in TYPES:
        ak = [k for k in amb if sub.get(k) == t]
        ck = [k for k in clr if sub.get(k) == t]
        if not ak or not ck:
            continue
        se = sum(asks(amb[k]) for k in ak) / len(ak)
        sp = sum(not asks(clr[k]) for k in ck) / len(ck)
        out.append((t, len(ak), se, sp, (se + sp) / 2))
    se = sum(asks(v) for v in amb.values()) / len(amb)
    sp = sum(not asks(v) for v in clr.values()) / len(clr)
    out.append(("POOLED", len(amb), se, sp, (se + sp) / 2))
    return out


RUNS = [
    ("KnowNo", knowno_asks,
     "pilotg60__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl",
     "unscr102__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl", (0.38, 0.48)),
    ("OURS", ours_asks,
     "pilotg60__intervention__gpt-4o-mini__scope-step__test.jsonl",
     "unscr102__intervention__gpt-4o-mini__scope-step__test.jsonl", (0.72, 0.83)),
]

print(f"qhat {QHAT:.4f} from calib330_36 (n={NCAL}, level={LVL:.4f})\n")
verdicts = []
for name, asks, new_f, old_f, band in RUNS:
    new, old = rows(new_f), rows(old_f)
    if new is None:
        print(f"=== {name}: {new_f} not found, run bash run_pilot.sh first ===\n")
        continue
    nb = {r[0]: r for r in score(new, asks)}
    ob = {r[0]: r for r in score(old, asks)} if old else {}
    print(f"=== {name} ===")
    print(f"  {'sub-type':<16} {'n':>3}  {'asks amb':>9} {'silent clr':>11} "
          f"{'batch G':>9} {'unscr102':>9} {'delta':>8}")
    for t in TYPES + ["POOLED"]:
        if t not in nb:
            continue
        _, n, se, sp, bal = nb[t]
        ref = ob.get(t)
        rb = f"{ref[4]:.4f}" if ref else "    -   "
        dl = f"{bal - ref[4]:+.4f}" if ref else "    -   "
        mark = "  <-- read this" if t == "POOLED" else ""
        print(f"  {t:<16} {n:>3}  {se:>9.3f} {sp:>11.3f} {bal:>9.4f} {rb:>9} {dl:>8}{mark}")
    pooled = nb["POOLED"][4]
    ok = band[0] <= pooled <= band[1]
    verdicts.append((name, pooled, band, ok))
    print(f"  prediction band {band[0]:.2f} to {band[1]:.2f}: "
          f"{'PASS' if ok else 'OUTSIDE BAND'}\n")

if verdicts:
    print("VERDICT")
    for name, pooled, band, ok in verdicts:
        print(f"  {name:<8} {pooled:.4f}  band {band[0]:.2f}-{band[1]:.2f}  "
              f"{'pass' if ok else 'outside'}")
    if all(v[3] for v in verdicts):
        print("\n  Both inside band. The templates transfer to scenes they were not fitted on.")
        print("  The remaining 192 pairs toward 504 are worth writing.")
    else:
        print("\n  At least one outside band. Do NOT write the remaining 192 yet:")
        print("  a pooled figure near 0.50 on KnowNo means the earlier batches were carrying")
        print("  scene-specific structure, and the templates need work before scaling.")
