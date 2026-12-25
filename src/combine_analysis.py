"""Zero-call analysis: can the intervention planner and the slot planner be combined?

Joins the two methods' cached per-item outputs on id and reports
  - the per-item agreement matrix (how complementary the two actually are)
  - the per-item oracle ceiling (upper bound on ANY combination rule)
  - the per-sub-type oracle (upper bound on sub-type routing specifically)
  - OR / AND rules, and routing by which slot fired
Balanced accuracy over the 120 matched pairs the slot planner has run on.
No API calls: every number comes from cached per-item files.
"""
import json, re, itertools
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent.parent
INTERV = ROOT / "results/final504__intervention__gpt-4o-mini__scope-step__test.jsonl"
SLOT = [ROOT / "results/pilot_amb__slotplanner__gpt-4o-mini__test.jsonl",
        ROOT / "results/pilot_clear2__slotplanner__gpt-4o-mini__test.jsonl"]

stem = lambda i: re.sub(r"^(un)?amb_", "", i)

def load(p):
    return {json.loads(l)["id"]: json.loads(l) for l in open(p) if l.strip()}

interv = load(INTERV)
slot = {}
for p in SLOT:
    slot.update(load(p))

# sub-type for BOTH halves of a pair, taken from the ambiguous side of the
# intervention run (the clear side carries ambiguity_type=None everywhere)
subtype = {stem(i): r["ambiguity_type"] for i, r in interv.items()
           if r.get("ambiguity_type")}

ids = sorted(set(interv) & set(slot))
AMB = [i for i in ids if slot[i]["category"] == "ambiguous"]
CLR = [i for i in ids if slot[i]["category"] == "unambiguous"]
print(f"joined on {len(ids)} items: {len(AMB)} ambiguous, {len(CLR)} clear, "
      f"{len({stem(i) for i in ids})} pairs")
SUBS = sorted({subtype[stem(i)] for i in ids})
print(f"sub-types present: {', '.join(SUBS)}")

interv_ask = lambda i: bool(interv[i]["asked"])
slot_ask = lambda i, thr: float(slot[i]["score"]) > thr
THR = 0.5

def balanced(pred, subset=None):
    amb = [i for i in AMB if subset is None or subtype[stem(i)] in subset]
    clr = [i for i in CLR if subset is None or subtype[stem(i)] in subset]
    if not amb or not clr:
        return None
    sens = sum(pred(i) for i in amb) / len(amb)
    spec = sum(not pred(i) for i in clr) / len(clr)
    return (0.5 * (sens + spec), sens, spec, len(amb), len(clr))

def show(name, pred, subset=None):
    r = balanced(pred, subset)
    if r is None:
        print(f"  {name:<36} (no items)"); return None
    b, sens, spec, na, nc = r
    print(f"  {name:<36} bal {b:.4f}   sens {sens:.3f}  spec {spec:.3f}   (n={na}+{nc})")
    return b

print("\n" + "=" * 80)
print("1. EACH METHOD ALONE, on the same 120 pairs")
print("=" * 80)
b_int = show("intervention planner", interv_ask)
b_slot = show(f"slot planner (default thr {THR})", lambda i: slot_ask(i, THR))
grid = sorted({round(float(slot[i]["score"]), 4) for i in ids} | {0.0, 1.0})
best_thr, best_b = max(((t, balanced(lambda i, t=t: slot_ask(i, t))[0]) for t in grid),
                       key=lambda kv: kv[1])
print(f"  slot planner, best fitted thr {best_thr:<10} bal {best_b:.4f}   (label-fitted)")

print("\n" + "=" * 80)
print("2. AGREEMENT MATRIX   (slot planner at thr %.2f)" % THR)
print("    correct = asked on an ambiguous item, stayed silent on a clear one")
print("=" * 80)
cells = defaultdict(list)
for i in ids:
    want = i in AMB
    cells[(interv_ask(i) == want, slot_ask(i, THR) == want)].append(i)
tot = len(ids)
lab = {(1, 1): "both correct", (1, 0): "intervention planner only",
       (0, 1): "slot planner only", (0, 0): "both wrong"}
for k in [(1, 1), (1, 0), (0, 1), (0, 0)]:
    n = len(cells[(bool(k[0]), bool(k[1]))])
    print(f"  {lab[k]:<28} {n:>4}   ({n/tot:6.1%})")
d1, d2 = len(cells[(True, False)]), len(cells[(False, True)])
oracle = (len(cells[(True, True)]) + d1 + d2) / tot
print(f"\n  they disagree on {d1+d2}/{tot} items ({(d1+d2)/tot:.1%})")
print(f"  PER-ITEM ORACLE CEILING: {oracle:.4f}")
print("  ^ the best any combination could do with a perfect choose-which-one signal")

print("\n" + "=" * 80)
print("3. PER-SUB-TYPE ORACLE   (the ceiling on sub-type routing specifically)")
print("=" * 80)
per_sub = {}
for s in SUBS:
    ri, rs = balanced(interv_ask, {s}), balanced(lambda i: slot_ask(i, THR), {s})
    if ri and rs:
        per_sub[s] = (ri[0], rs[0])
        print(f"  {s:<16} interv {ri[0]:.4f}   slot {rs[0]:.4f}   -> "
              f"{'slot' if rs[0] > ri[0] else 'intervention'}")
if per_sub:
    n = len(per_sub)
    print(f"\n  mean intervention only       {sum(v[0] for v in per_sub.values())/n:.4f}")
    print(f"  mean slot only               {sum(v[1] for v in per_sub.values())/n:.4f}")
    print(f"  mean ORACLE sub-type routing {sum(max(v) for v in per_sub.values())/n:.4f}")
    print("  ^ uses the gold sub-type, so it is a ceiling and not a shippable method")

print("\n" + "=" * 80)
print("4. COMBINATION RULES THAT ARE LEGAL AT TEST TIME")
print("=" * 80)
show("OR   (ask if either asks)", lambda i: interv_ask(i) or slot_ask(i, THR))
show("AND  (ask only if both ask)", lambda i: interv_ask(i) and slot_ask(i, THR))

print()
slots_seen = sorted({slot[i].get("worst_slot") or "-" for i in ids})
print(f"  slots that ever fire: {', '.join(slots_seen)}")
best_route = None
for k in range(1, len(slots_seen) + 1):
    for trust in itertools.combinations(slots_seen, k):
        ts = set(trust)
        r = balanced(lambda i, ts=ts: slot_ask(i, THR)
                     if (slot[i].get("worst_slot") or "-") in ts else interv_ask(i))
        if r and (best_route is None or r[0] > best_route[0]):
            best_route = (r[0], trust, r[1], r[2])
if best_route:
    b, trust, sens, spec = best_route
    print(f"  best slot-routing rule               bal {b:.4f}   sens {sens:.3f}  spec {spec:.3f}")
    print(f"    trust the slot planner when the firing slot is: {', '.join(trust)}")
    print(f"    searched {2**len(slots_seen)-1} subsets against these labels, so optimistic")

print("\n" + "=" * 80)
print("5. SUMMARY")
print("=" * 80)
print(f"  intervention planner alone      {b_int:.4f}")
print(f"  slot planner alone (thr 0.5)    {b_slot:.4f}")
print(f"  slot planner, fitted thr        {best_b:.4f}   (label-fitted)")
if best_route:
    print(f"  best combination found          {best_route[0]:.4f}   (label-fitted)")
print(f"  per-item oracle ceiling         {oracle:.4f}")

# ------------------------------------------------------------------ 6. is it real?
print("\n" + "=" * 80)
print("6. PAIRED BOOTSTRAP over the 120 pairs: OR rule vs intervention planner")
print("=" * 80)
import random
random.seed(20261130)
pairs = sorted({stem(i) for i in ids})
by_stem = defaultdict(dict)
for i in ids:
    by_stem[stem(i)]["amb" if i in AMB else "clr"] = i

def bal_on(sample, pred):
    sens = spec = na = nc = 0
    for s in sample:
        if (a := by_stem[s].get("amb")):
            na += 1; sens += pred(a)
        if (c := by_stem[s].get("clr")):
            nc += 1; spec += (not pred(c))
    return 0.5 * (sens / na + spec / nc)

OR = lambda i: interv_ask(i) or slot_ask(i, THR)
SLOTF = lambda i: slot_ask(i, best_thr)
for name, pred in [("OR rule", OR), ("slot planner @ fitted thr", SLOTF)]:
    point = bal_on(pairs, pred) - bal_on(pairs, interv_ask)
    draws = []
    for _ in range(10000):
        bs = [random.choice(pairs) for _ in pairs]
        draws.append(bal_on(bs, pred) - bal_on(bs, interv_ask))
    draws.sort()
    lo, hi = draws[250], draws[9750]
    sig = "SIGNIFICANT" if (lo > 0 or hi < 0) else "not significant (interval covers 0)"
    print(f"  {name:<26} margin {point:+.4f}   95% CI [{lo:+.4f}, {hi:+.4f}]   {sig}")

print("\n  asymmetry of the disagreements (the thing a router would need):")
print(f"    intervention right / slot wrong : {d1}")
print(f"    slot right / intervention wrong : {d2}")
from math import comb
n, k = d1 + d2, min(d1, d2)
p = 2 * sum(comb(n, j) for j in range(k + 1)) / 2 ** n
print(f"    exact two-sided sign test on the {n} disagreements: p = {p:.3f}")
print("    a p near 1 means neither method is reliably right where they differ,")
print("    which is what two independent noisy detectors look like.")
