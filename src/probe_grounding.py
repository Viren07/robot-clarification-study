"""Would a CODE-side groundability check beat the prompt's self-report? No API calls.

The method asks the model to list only readings it could execute in the scene, then trusts the
count it reports. Nothing verifies that. This re-scores the cached final504 run under three
decision rules on exactly the same model output, so the comparison is free and exact:

  as-published   the model's own action label, falling back to count != 1
  count-only     count != 1, ignoring the action label
  grounded       discard any interpretation naming a word the scene does not contain, then
                 decide on the surviving count

The grounding test is the same one src/pair_checks.py already applies to the dataset: take the
content words of a reading, drop the ones that appear in the scored step itself, and ask whether
what remains is in the scene's vocabulary, stems included.

Usage: python src/probe_grounding.py
"""
import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from pair_checks import content, stems, words                        # noqa: E402

TYPES = ["referential", "instrumental", "spatial",
         "parametric", "sequential", "preconditional"]
RUN = ROOT / "results/final504__intervention__gpt-4o-mini__scope-step__test.jsonl"
DATA = ROOT / "data/paired/release/test_444.json"

rows = [json.loads(l) for l in RUN.read_text(encoding="utf-8").splitlines() if l.strip()]
items = {x["id"]: x for x in json.loads(DATA.read_text(encoding="utf-8"))}


def scene_vocab(it):
    v = set(words(it["scene_context"]))
    for w in list(v):
        v |= stems(w)
    return v


def groundable(reading, it):
    """True when every content word of the reading is in the scene or in the scored step."""
    step = it["plan_steps"][it["ambiguity_step"]]
    allowed = scene_vocab(it) | set(words(step)) | set(words(it["instruction"]))
    for w in content(reading):
        if not (stems(w) & allowed) and w not in allowed:
            return False
    return True


def decide(r, it, rule):
    n = r.get("num_interpretations")
    if rule == "as-published":
        if r.get("action"):
            return r["action"] == "clarify"
        return n != 1
    if rule == "count-only":
        return n != 1
    kept = [x for x in (r.get("interpretations") or []) if groundable(x, it)]
    return len(kept) != 1


def score(rule):
    amb, clr = {}, {}
    for r in rows:
        if r.get("failed") or r["id"] not in items:
            continue
        it = items[r["id"]]
        (amb if r["category"] == "ambiguous" else clr)[r["id"].split("_", 1)[1]] = \
            (decide(r, it, rule), it.get("ambiguity_type"))
    out = {}
    for t in TYPES + ["POOLED"]:
        ak = [v for v in amb.values() if t == "POOLED" or v[1] == t]
        ck = [k for k, v in clr.items()
              if t == "POOLED" or amb.get(k, (None, None))[1] == t]
        if not ak or not ck:
            continue
        se = sum(a for a, _ in ak) / len(ak)
        sp = sum(not clr[k][0] for k in ck) / len(ck)
        b = (se + sp) / 2
        e = 0.5 * math.sqrt(se * (1 - se) / len(ak) + sp * (1 - sp) / len(ck))
        out[t] = (se, sp, b, e)
    return out


res = {r: score(r) for r in ("as-published", "count-only", "grounded")}
print(f"{'sub-type':<16} " + "".join(f"{r:>26}" for r in res))
print(f"{'':<16} " + "".join(f"{'asks  silent  balanced':>26}" for _ in res))
for t in TYPES + ["POOLED"]:
    line = f"{t:<16} "
    for r in res:
        se, sp, b, _ = res[r][t]
        line += f"{se:>8.3f}{sp:>8.3f}{b:>10.4f}"
    print(line)

p = res["as-published"]["POOLED"]
g = res["grounded"]["POOLED"]
d = g[2] - p[2]
e = 1.96 * math.sqrt(p[3] ** 2 + g[3] ** 2)
print(f"\ngrounded minus as-published, pooled: {d:+.4f} +/- {e:.4f}  "
      f"{'clears zero' if abs(d) > e else 'includes zero'}")
print("  (the two rules share the same model output, so this interval is conservative: "
      "it treats the halves as independent when they are the same items)")

drop = Counter()
kept_n = Counter()
for r in rows:
    if r.get("failed") or r["id"] not in items:
        continue
    it = items[r["id"]]
    ints = r.get("interpretations") or []
    kept = [x for x in ints if groundable(x, it)]
    if len(kept) != len(ints):
        drop[it.get("ambiguity_type") or "clear"] += 1
    kept_n[(r["category"], len(kept))] += 1
print(f"\nitems where the filter dropped at least one reading: {sum(drop.values())}")
for k, v in drop.most_common():
    print(f"  {k:<16} {v}")
print("\nsurviving count distribution:")
for cat in ("ambiguous", "unambiguous"):
    d2 = {k[1]: v for k, v in kept_n.items() if k[0] == cat}
    print(f"  {cat:<12} {dict(sorted(d2.items()))}")
