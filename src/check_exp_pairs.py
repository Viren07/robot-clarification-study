"""Verify expansion pair modules against their scenes. No API calls.

Checks, for every pair in the named pairs_*_exp modules:
  1. every object reference resolves to a head noun present in that pair's scene
  2. the clear partner's cintent string appears in the scene
  3. intent and cintent are lowercase (is_similar lowercases option text, not the pattern)
  4. ai / ci index a real plan step
  5. no instruction is duplicated anywhere across the whole dataset plus the new modules

Usage:  python src/check_exp_pairs.py pairs_referential_exp pairs_instrumental_exp ...
"""
import collections, importlib, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import items_new as N
from items_a import S1, S2, S3, S4
from items_b import S5, S6, S7
from items_c import S8, S9, S10
SC = {1: S1, 2: S2, 3: S3, 4: S4, 5: S5, 6: S6, 7: S7, 8: S8, 9: S9, 10: S10}
SC.update({i: getattr(N, f"S{i}") for i in range(11, 32)})

STOP = set(("it them they me each place first together under over into onto with and then top side "
            "bottom rims sides crust shreds marinade juice label two one four six cups grounds "
            "pizza dough back dry simmer out overnight heavily fine coarse thin halfway "
            "away slices slice spoonful teaspoon tablespoon some cool rest fat rim rims finely thinly "
            "come smoothie shot labels down").split())
VERBS = set(("pour add measure rinse put take warm roll lift whisk squeeze grind tamp ladle tip set "
             "heat spoon stir toss lay pat blend write boil turn move brush baste slide portion fill "
             "reheat wipe decant drop trim toast pack beat skim scrape break weigh grate").split())


def head(phrase):
    words = [w for w in phrase.split() if w not in STOP and w not in VERBS]
    if not words:
        return None
    h = words[-1]
    return h[:-1] if h.endswith("s") and not h.endswith("ss") else h


def check(mods):
    bad = []
    # Duplicate counting, done in two separate pools.
    #
    # The earlier version pooled the dataset and the modules into one counter. That is wrong
    # once a module has been merged: a module exists in order to end up in the dataset, so
    # every merged instruction is then counted twice and reported as a duplicate. The first
    # version of this bug was patched by picking only the largest dataset file, which did not
    # fix it, because the largest file is exactly the one that contains the merged modules.
    #
    # The rule that is actually right: a duplicate is two copies inside the SAME pool. A
    # module instruction that matches the dataset means that module is already merged, which
    # is information, not a fault.
    # rglob, because data/paired is now split into lineage subfolders (final330, final102, ...)
    root = Path(__file__).resolve().parent.parent
    files = sorted(root.glob("data/paired/**/final_3*.json"))
    files = files or sorted(root.glob("data/paired/**/final_2*.json"))
    files = files or sorted(root.glob("data/paired/**/final_1*.json"))
    biggest = max(files, key=lambda f: len(json.loads(f.read_text(encoding="utf-8"))))
    ds_seen = collections.Counter()
    for x in json.loads(biggest.read_text(encoding="utf-8")):
        ds_seen[x["instruction"]] += 1
    seen = collections.Counter()
    for mod in mods:
        P = importlib.import_module(mod).PAIRS
        for p in P:
            scene = SC[p["sc"]]["objects"].lower()
            tag = f"{mod}:S{p['sc']}:{p['sub']}"
            if p["intent"] != p["intent"].lower() or p["cintent"] != p["cintent"].lower():
                bad.append((tag, "intent not lowercase", p["intent"]))
            # only object-based sub-types name a scene object; parametric, sequential and
            # preconditional intents are settings or actions and are not in the object list.
            if p["sub"] in ("referential", "instrumental", "spatial") and p["cintent"] not in scene:
                bad.append((tag, "cintent absent from scene", p["cintent"]))
            if not 0 <= p["ai"] < len(p["ap"]):
                bad.append((tag, "ai out of range", p["ai"]))
            if not 0 <= p["ci"] < len(p["cp"]):
                bad.append((tag, "ci out of range", p["ci"]))
            for s in (p["a"], p["c"]):
                seen[s] += 1
            text = " ".join([p["a"], p["c"]] + p["ap"] + p["cp"]).lower()
            for m in re.finditer(r"\b(?:the|a|an|two|four|six) ([a-z][a-z\- ]{2,40}?)"
                                 r"(?=[,.]| and | then | with | in | on | into | onto | over | to | from | at | using | beside |$)", text):
                h = head(m.group(1).strip())
                if h and h not in scene:
                    bad.append((tag, "object not in scene", m.group(1).strip()))
    # within the dataset, and within the modules: real duplicates either way
    dupes = [k for k, v in ds_seen.items() if v > 1] + [k for k, v in seen.items() if v > 1]
    # a module instruction that collides with a dataset item is only a problem if that module
    # has NOT been merged; if every one of its instructions is present, it is merged
    merged = [k for k in seen if k in ds_seen]
    return bad, dupes, (len(merged), len(seen), biggest.name)


if __name__ == "__main__":
    mods = sys.argv[1:] or ["pairs_referential_exp", "pairs_instrumental_exp"]
    bad, dupes, (n_merged, n_mod, ds_name) = check(mods)
    bad = sorted(set(bad))
    print(f"modules checked: {', '.join(mods)}")
    print(f"compared against: {ds_name}")
    print(f"module instructions already merged into it: {n_merged}/{n_mod}"
          + ("  (fully merged)" if n_merged == n_mod else
             "  (PARTIAL: check these are the same revision)" if n_merged else "  (not merged)"))
    print(f"problems: {len(bad)}")
    for t, k, v in bad:
        print(f"   {t:44s} {k:26s} {v!r}")
    print(f"duplicate instructions across dataset + modules: {dupes or 'none'}")
    sys.exit(1 if bad or dupes else 0)
