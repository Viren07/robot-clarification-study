"""Go / no-go report on the repaired release, per sub-type and pooled.

Reproduces the reference figures from cached runs BEFORE reading anything new, so the scoring
rule is checked against published values first. That check exists because
src/validate_conformal.py once produced plausible wrong numbers from an inverted half.
"""
import collections
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from run_knowno_v3 import scaled, nonconformity, qhat_from           # noqa: E402

R = ROOT / "results"
TYPES = ["referential", "instrumental", "parametric", "spatial", "sequential", "preconditional"]
DS = {}
for f in ("data/paired/release/release_294.json", "data/paired/unscreened/tmpl_ef_102.json",
          "data/paired/final330/final_330.json"):
    p = ROOT / f
    if p.exists():
        for r in json.loads(p.read_text(encoding="utf-8")):
            DS.setdefault(r["id"], r)


def rows(name):
    hits = sorted(p for p in R.rglob(Path(name).name) if p.is_file())
    if not hits:
        return None
    return [json.loads(l) for l in hits[0].read_text(encoding="utf-8").splitlines() if l.strip()]


def kn_asks(r, qhat):
    p = scaled(r["probs"])
    ps = [k for k, v in p.items() if v >= 1 - qhat]
    return len(ps) != 1 or "E" in ps


def ours_asks(r, _=None):
    n = r.get("num_interpretations")
    return (n != 1) if isinstance(n, int) and not isinstance(n, bool) else bool(r.get("ask"))


def score(recs, asks, qhat=None, src=None):
    amb, clr = {}, {}
    for r in recs:
        if r.get("failed"):
            continue
        it = DS.get(r["id"], {})
        if src and it.get("source") != src:
            continue
        key = r["id"].split("_", 1)[1]
        (amb if r["category"] == "ambiguous" else clr)[key] = r
    if not amb or not clr:
        return None
    sub = {k: v.get("ambiguity_type") for k, v in amb.items()}
    out = []
    for t in TYPES + ["POOLED"]:
        ak = [k for k in amb if t == "POOLED" or sub.get(k) == t]
        ck = [k for k in clr if t == "POOLED" or sub.get(k) == t]
        if not ak or not ck:
            continue
        se = sum(asks(amb[k], qhat) for k in ak) / len(ak)
        sp = sum(not asks(clr[k], qhat) for k in ck) / len(ck)
        b = (se + sp) / 2
        e = 0.5 * math.sqrt(se * (1 - se) / len(ak) + sp * (1 - sp) / len(ck))
        out.append((t, len(ak), se, sp, b, b - 1.96 * e, b + 1.96 * e))
    return out


# ---- mandatory reproduction check before anything new is read
print("REPRODUCTION CHECK, cached runs, before reading the new ones")
old_cal = rows("calib330_36__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl")
ok = True
if old_cal:
    q, _, _ = qhat_from([nonconformity(r) for r in old_cal if not r.get("failed")])
    for label, f, asks, qq, want in (
            ("KnowNo unscr102", "unscr102__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl",
             kn_asks, q, 0.4314),
            ("OURS  unscr102", "unscr102__intervention__gpt-4o-mini__scope-step__test.jsonl",
             ours_asks, None, 0.7745)):
        rr = rows(f)
        if not rr:
            continue
        got = [x for x in score(rr, asks, qq) if x[0] == "POOLED"][0][4]
        good = abs(got - want) < 0.0005
        ok &= good
        print(f"  {label:<16} {got:.4f}  expected {want:.4f}  {'ok' if good else 'MISMATCH'}")
if not ok:
    sys.exit("\nreproduction failed; the scoring rule changed. Stop and fix that first.")

CAL = rows("rel258__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl") or \
    rows("calib_tmp36__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl")
QHAT = None
if CAL:
    QHAT, n, lvl = qhat_from([nonconformity(r) for r in CAL if not r.get("failed")])
    print(f"\nthrowaway calibration split: qhat {QHAT:.4f} (n={n}, level={lvl:.4f})")

JOBS = [("KnowNo", kn_asks, QHAT, "rel258__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl",
         (0.42, 0.54), "above 0.55 means the repair removed the difficulty"),
        ("OURS", ours_asks, None, "rel258__intervention__gpt-4o-mini__scope-step__test.jsonl",
         (0.63, 0.80), "below 0.60 means the repair broke our method's signal")]

verdict = []
for name, asks, qq, f, band, note in JOBS:
    rr = rows(f)
    print(f"\n=== {name} ===")
    if rr is None:
        print(f"  {Path(f).name} not found; run bash run_release294.sh first")
        continue
    tab = score(rr, asks, qq)
    print(f"  {'sub-type':<16} {'n':>4} {'asks amb':>9} {'silent clr':>11} {'balanced':>9}  95% CI")
    for t, n, se, sp, b, lo, hi in tab:
        mark = "  <-- read this" if t == "POOLED" else ""
        print(f"  {t:<16} {n:>4} {se:>9.3f} {sp:>11.3f} {b:>9.4f}  [{lo:.4f}, {hi:.4f}]{mark}")
    pooled = [x for x in tab if x[0] == "POOLED"][0][4]
    inside = band[0] <= pooled <= band[1]
    verdict.append((name, pooled, band, inside, note))
    print(f"  per component:")
    for src, label in (("minimal_blind150", "blind_150 repaired"),
                       ("minimal_ef102", "tmpl_ef_102 converted"),
                       ("minimal_g60", "batch G")):
        t2 = score(rr, asks, qq, src=src)
        if t2:
            p2 = [x for x in t2 if x[0] == "POOLED"][0]
            print(f"    {label:<24} n={p2[1]:>3}  balanced {p2[4]:.4f}")

if verdict:
    print("\nVERDICT")
    for name, pooled, band, inside, note in verdict:
        print(f"  {name:<8} {pooled:.4f}  band {band[0]:.2f}-{band[1]:.2f}  "
              f"{'inside' if inside else 'OUTSIDE'}")
        if not inside:
            print(f"           {note}")
    if all(v[3] for v in verdict):
        print("\n  Both inside band. The repair held. Write the remaining 210.")
    else:
        print("\n  Something moved. Do not write the 210 until it is understood: the component")
        print("  breakdown above says which batch is responsible.")
