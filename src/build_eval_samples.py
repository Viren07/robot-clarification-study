"""Two 50-pair samples (100 instructions each) for the our-method evaluation.

Stratified, not random, because a 50-pair draw is small enough that an unlucky one would
decide the answer. Our side is stratified by source tier AND sub-type, because the three
tiers differ by up to 20 points of balanced accuracy, so a sample that over-represented the
blind tier would flatter the baselines. AmbiK's side is stratified by its own ambiguity type.

Both samples keep whole PAIRS, so balanced accuracy stays meaningful on them.

AmbiK's source file is the one the baseline runs actually used,
data/ambik/ambik_sample200_instructions.json, so the sample sees exactly the plans the
published baseline numbers saw.

Usage: python src/build_eval_samples.py
"""
import io
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data/paired/samples"
SEED = 20261117
N_PAIRS = 50


def quota(cells, n):
    """Largest-remainder allocation, so the cell counts sum to exactly n."""
    tot = sum(len(v) for v in cells.values())
    raw = {k: len(cells[k]) * n / tot for k in cells}
    base = {k: int(v) for k, v in raw.items()}
    left = n - sum(base.values())
    for k in sorted(cells, key=lambda k: (-(raw[k] - base[k]), k))[:left]:
        base[k] += 1
    return base


def ours():
    d = json.loads((ROOT / "data/paired/final330/test330_294.json").read_text(encoding="utf-8"))
    byid = {x["id"]: x for x in d}
    amb = [x for x in d if x["category"] == "ambiguous"]
    cells = defaultdict(list)
    for x in amb:
        cells[(x["source"], x["ambiguity_type"])].append(x)
    q = quota(cells, N_PAIRS)
    rnd = random.Random(SEED)
    picked = []
    for k in sorted(cells):
        g = sorted(cells[k], key=lambda x: x["id"])
        rnd.shuffle(g)
        picked += g[:q[k]]
    out = []
    for x in sorted(picked, key=lambda x: x["id"]):
        out += [x, byid[x["paired_with"]]]
    return out, picked


def ambik():
    d = json.loads((ROOT / "data/ambik/ambik_sample200_instructions.json").read_text(encoding="utf-8"))
    pairs = defaultdict(list)
    for x in d:
        pairs[x["pair_id"]].append(x)
    full = {k: v for k, v in pairs.items() if len(v) == 2}
    cells = defaultdict(list)
    for k, v in full.items():
        a = next((i for i in v if i["category"] == "ambiguous"), v[0])
        cells[a.get("ambik_type") or "?"].append(k)
    q = quota(cells, N_PAIRS)
    rnd = random.Random(SEED)
    keys = []
    for c in sorted(cells):
        g = sorted(cells[c])
        rnd.shuffle(g)
        keys += g[:q[c]]
    out = []
    for k in sorted(keys):
        out += sorted(full[k], key=lambda x: x["category"] != "ambiguous")
    return out, keys


def report(name, items, path):
    amb = [x for x in items if x["category"] == "ambiguous"]
    print(f"\n{name} -> {path.relative_to(ROOT)}")
    print(f"  {len(items)} instructions, {len(amb)} pairs, "
          f"{sum(1 for x in items if x['category']=='unambiguous')} clear")
    for key in ("source", "ambiguity_type", "ambik_type"):
        c = Counter(x.get(key) for x in amb)
        if len(c) > 1 or (c and list(c) != [None]):
            print(f"  by {key}: {dict(sorted(c.items(), key=lambda kv: str(kv[0])))}")
    assert all(x.get("plan_steps") for x in items), "an item has no plan_steps"


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    o, _ = ours()
    a, _ = ambik()
    for nm, items in (("ours_50pairs.json", o), ("ambik_50pairs.json", a)):
        p = OUT / nm
        p.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n",
                     encoding="utf-8", newline="\n")
        report(nm, items, p)
    print("\nNOTE: ambik_50pairs.json is derived from AmbiK and is covered by the "
          "gitignore rule on *ambik* paths.")
