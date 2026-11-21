"""Compare the enumeration fix against the published method. No API calls.

Reports the three things the fix is supposed to change, separately, so a gain cannot hide a
regression: the blow-up counts, the false-alarm rate on the clear half, and the catch rate on
the ambiguous half.

Usage: python src/compare_enumfix.py
"""
import io
import json
import math
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results"


def jl(name):
    hits = sorted(p for p in R.rglob(name) if p.is_file())
    return [json.loads(l) for l in io.open(hits[0], encoding="utf-8") if l.strip()] if hits else []


def S(name):
    hits = sorted(p for p in R.rglob(name) if p.is_file())
    return json.load(io.open(hits[0], encoding="utf-8")) if hits else None


def halves(rows):
    rows = [r for r in rows if r.get("asked") is not None]
    return ([r for r in rows if r["category"] == "unambiguous"],
            [r for r in rows if r["category"] == "ambiguous"])


def se_bal(cl, am):
    out = 0.0
    for g, key in ((cl, lambda r: not r["asked"]), (am, lambda r: r["asked"])):
        p = sum(key(r) for r in g) / len(g)
        out += p * (1 - p) / len(g)
    return math.sqrt(out) / 2


SETS = [("unscreened 102", "unscr102", 0.7745),
        ("AmbiK", "ambik200", 0.6250)]

for label, tag, published in SETS:
    base = jl(f"{tag}*__intervention__gpt-4o-mini__scope-step__test.jsonl")
    if tag == "ambik200":
        base = jl("ambik200_r1__intervention__gpt-4o-mini__scope-step__test.jsonl") or base
    fix = jl(f"{tag}__intervention__gpt-4o-mini__scope-step__abl-enumfix__test.jsonl")
    if not fix:
        print(f"\n{label}: enumfix run not found, skipped")
        continue
    print("=" * 84)
    print(label)
    print("=" * 84)
    print(f"{'':<22} {'published':>11} {'enumfix':>10} {'change':>9}")
    for nm, rows_pair in (("", None),):
        pass
    bc, ba = halves(base)
    fc, fa = halves(fix)
    b_bal = ((1 - sum(r["asked"] for r in bc) / len(bc))
             + sum(r["asked"] for r in ba) / len(ba)) / 2
    f_bal = ((1 - sum(r["asked"] for r in fc) / len(fc))
             + sum(r["asked"] for r in fa) / len(fa)) / 2
    rows = [
        ("balanced accuracy", b_bal, f_bal),
        ("false alarms on clear", sum(r["asked"] for r in bc) / len(bc),
         sum(r["asked"] for r in fc) / len(fc)),
        ("catches on ambiguous", sum(r["asked"] for r in ba) / len(ba),
         sum(r["asked"] for r in fa) / len(fa)),
    ]
    for nm, b, f in rows:
        print(f"{nm:<22} {b:>11.4f} {f:>10.4f} {f-b:>+9.4f}")
    nb = [r["num_interpretations"] for r in base if r.get("num_interpretations") is not None]
    nf = [r["num_interpretations"] for r in fix if r.get("num_interpretations") is not None]
    print(f"{'items with n >= 8':<22} {sum(1 for x in nb if x >= 8):>11} "
          f"{sum(1 for x in nf if x >= 8):>10}")
    print(f"{'largest n':<22} {max(nb):>11} {max(nf):>10}")
    print(f"{'mean n, ambiguous':<22} "
          f"{st.mean(r['num_interpretations'] for r in ba):>11.3f} "
          f"{st.mean(r['num_interpretations'] for r in fa):>10.3f}")
    print(f"{'mean n, clear':<22} "
          f"{st.mean(r['num_interpretations'] for r in bc):>11.3f} "
          f"{st.mean(r['num_interpretations'] for r in fc):>10.3f}")
    sg = math.sqrt(se_bal(bc, ba) ** 2 + se_bal(fc, fa) ** 2)
    d = f_bal - b_bal
    print(f"\n  change {d:+.4f} +/- {1.96*sg:.4f}   "
          f"{'IMPROVES' if d - 1.96*sg > 0 else ('REGRESSES' if d + 1.96*sg < 0 else 'no measurable change')}")
    print(f"  (published summary reports {published:.4f} for the full method on this set)")
