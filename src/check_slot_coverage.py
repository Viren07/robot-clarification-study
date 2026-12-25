"""Can the verb table's slots catch each sub-type's designed ambiguity? No API calls.

A slot the code never selects is a question the model is never asked, so this is the ceiling on
the slot planner before a single call is made. Two readings:

  strict      the slot that matches the sub-type by design: object for referential, tool for
              instrumental, place or source for spatial, amount or duration for parametric,
              state for sequential and preconditional
  permissive  any slot that could carry it. Instrumental is the case that needs this: when the
              implement is a vessel, "which saucepan" is as much a place as a tool, and the
              probe would find it either way

Usage: python src/check_slot_coverage.py
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from slot_planner import select_slots                                # noqa: E402
from run_knowno_v3 import prefix_and_action                          # noqa: E402

STRICT = {"referential": {"object"}, "instrumental": {"tool"},
          "spatial": {"place", "source"}, "parametric": {"amount", "duration"},
          "sequential": {"state"}, "preconditional": {"state"}}
LOOSE = {"referential": {"object"}, "instrumental": {"tool", "object", "place"},
         "spatial": {"place", "source", "object"},
         "parametric": {"amount", "duration"},
         "sequential": {"state"}, "preconditional": {"state"}}
ORDER = list(STRICT)

d = json.loads((ROOT / "data/paired/release/test_444.json").read_text(encoding="utf-8"))
amb = [x for x in d if x["category"] == "ambiguous"]
hit_s, hit_l, tot = Counter(), Counter(), Counter()
miss = defaultdict(list)
nslots = Counter()
for x in amb:
    _, step, _ = prefix_and_action(x["plan_steps"], x["ambiguity_step"])
    s = set(select_slots(step, x))
    nslots[len(s)] += 1
    t = x["ambiguity_type"]
    tot[t] += 1
    if s & STRICT[t]:
        hit_s[t] += 1
    if s & LOOSE[t]:
        hit_l[t] += 1
    else:
        miss[t].append((x["id"], step[:64], sorted(s)))

print(f"{'sub-type':<16}{'strict':>9}{'loose':>9}{'of':>5}")
for t in ORDER:
    print(f"{t:<16}{hit_s[t]/tot[t]:>9.3f}{hit_l[t]/tot[t]:>9.3f}{tot[t]:>5}")
print(f"\nslots selected per item: {dict(sorted(nslots.items()))}  mean "
      f"{sum(k * v for k, v in nslots.items()) / sum(nslots.values()):.2f}")
print("Each selected slot is one question, so this is also the per-item cost in --per-slot mode.")
left = sum(len(v) for v in miss.values())
print(f"\nitems no slot could catch, even loosely: {left}")
for t, v in miss.items():
    for i, s, sl in v[:6]:
        print(f"  {t:<15} {i:<10} {s!r} -> {sl}")
