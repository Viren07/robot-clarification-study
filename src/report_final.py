"""Report on the final 504-pair release: every method, per sub-type and pooled.

Reads only cached run files, so it costs nothing and can be run before, during or after the
passes in run_final504.sh. A method with no run on disk is listed under NOT YET RUN rather than
skipped silently, so a partial table cannot be mistaken for a complete one.

Each method is scored with ITS OWN ask rule and ITS OWN published qhat, read from that run's
summary.json, the same way src/compare_ours.py does it. Scoring every conformal method against
KnowNo's threshold would be wrong: LofreeCP's nonconformity score is not KnowNo's, and LAP
calibrates separately. No Help never asks, so its balanced accuracy is 0.5 by construction and
is printed as a fixed reference rather than read from a file.

Reproduces two published figures from older cached runs BEFORE reading anything new, for the
same reason src/report_release.py does: src/validate_conformal.py once produced plausible wrong
numbers from an inverted half, and a report whose scoring has drifted is worse than no report.

The headline is not the pooled score. It is the per-sub-type profile. Our method should resolve
the three sub-types whose ambiguity is a substitution and do close to nothing for the three
whose resolution is a worded manner, an intermediate step or a marked precondition, while the
conformal baselines stay flat across all six.

Usage: python src/report_final.py
"""
import io
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from run_knowno_v3 import scaled                                     # noqa: E402
from run_lofreecp import scores_of                                   # noqa: E402

R = ROOT / "results"
TAG = "final504"
DATA = ROOT / "data/paired/release/test_444.json"
TYPES = ["referential", "instrumental", "parametric", "spatial", "sequential", "preconditional"]
GROUPS = {"substitution": ["referential", "instrumental", "spatial"],
          "underspecified": ["parametric", "sequential", "preconditional"]}


def find(name):
    hits = sorted(p for p in R.rglob(Path(name).name) if p.is_file())
    if not hits:
        raise FileNotFoundError(name)
    return hits[0]


def jl(n):
    return [json.loads(l) for l in io.open(find(n), encoding="utf-8") if l.strip()]


def S(n):
    return json.load(io.open(find(n), encoding="utf-8"))


# ---- one loader per method. Each returns rows carrying r["asked"].
def knowno(tag):
    s = S(f"{tag}__knowno_v3__gpt-4o-mini__truth-judge__summary.json")
    rows = [r for r in jl(f"{tag}__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl")
            if not r.get("failed")]
    for r in rows:
        ps = [k for k, v in scaled(r["probs"]).items() if v >= 1 - s["qhat"]]
        r["asked"] = len(ps) != 1 or "E" in ps
    return rows


def lap(tag):
    s = S(f"{tag}__lap_super__gpt-4o-mini__summary.json")
    rows = [r for r in jl(f"{tag}__lap_super__gpt-4o-mini__test.jsonl") if not r.get("failed")]
    for r in rows:
        ps = [k for k, v in dict(r["probs"]).items() if v >= 1 - s["qhat"]]
        r["asked"] = len(ps) != 1 or "E" in ps
    return rows


def lofree(tag):
    """LofreeCP needs its own correctness rule, not the shared one.

    AmbiK's metrics.py, which LofreeCP's summary follows, scores an item correct when the
    prediction set has exactly one member on a clear item and more than one on an ambiguous one.
    An EMPTY set is therefore wrong on both halves. The shared rule, "correct on clear when it
    did not ask", counts an empty set as correct, because an empty set does not ask. On this run
    that is 18 clear items, and it reported LofreeCP at 0.5282 against the 0.5079 in its own
    summary. A results table that disagrees with the method's published number is worse than no
    table, so rows from here carry an explicit "correct" field and table() uses it."""
    s = S(f"{tag}__lofreecp__gpt-4o-mini__truth-judge__summary.json")
    rows = [r for r in jl(f"{tag}__lofreecp__gpt-4o-mini__truth-judge__test.jsonl")
            if not r.get("failed")]
    for r in rows:
        ps = [x for x, v in scores_of(r, s["lambda1"], s["lambda2"]).items() if v <= s["qhat"]]
        r["asked"] = len(ps) > 1
        r["correct"] = (len(ps) > 1) if r["category"] == "ambiguous" else (len(ps) == 1)
    return rows


def binary(tag):
    rows = jl(f"{tag}__gpt-4o-mini__planstep__binary__per_item.jsonl")
    for r in rows:
        r["asked"] = r["binary_asked"]
    return rows


def ours(tag):
    rows = [r for r in jl(f"{tag}__intervention__gpt-4o-mini__scope-step__test.jsonl")
            if r.get("asked") is not None]
    for r in rows:
        n = r.get("num_interpretations")
        if isinstance(n, int) and not isinstance(n, bool):
            r["asked"] = n != 1
    return rows


METHODS = [("Binary", binary), ("KnowNo", knowno), ("LAP (super)", lap),
           ("LofreeCP", lofree), ("OURS", ours)]


DUPES = {}


def dedupe(name, rows):
    """Keep one row per id, deterministically the first, and record what was dropped.

    src/run_binary_nohelp.py appends and resumes by id, which is correct for a resumed run but
    not for two runs started concurrently: both read an empty file and both wrote all 888 rows.
    final504's binary file holds 1773 rows, 885 ids twice. table() keyed rows into a dict, so
    the LAST copy silently won and the figure depended on write order: 0.5068 on the first
    copies, 0.5124 on the last, against 0.509 in the summary. Taking the first is reproducible,
    and the count is printed so a mixed file is never invisible again."""
    seen, out, dup = set(), [], 0
    for r in rows:
        i = r.get("id")
        if i in seen:
            dup += 1
            continue
        seen.add(i)
        out.append(r)
    if dup:
        DUPES[name] = (dup, len(out))
    return out


def table(rows, sub):
    """Balanced accuracy per sub-type, per group and pooled, with its standard error."""
    amb = {r["id"].split("_", 1)[1]: r for r in rows if r["category"] == "ambiguous"}
    clr = {r["id"].split("_", 1)[1]: r for r in rows if r["category"] == "unambiguous"}
    if not amb or not clr:
        return None
    out = []
    for label, want in ([(t, [t]) for t in TYPES] + list(GROUPS.items()) +
                        [("POOLED", TYPES)]):
        ak = [k for k in amb if sub.get(k) in want]
        ck = [k for k in clr if sub.get(k) in want]
        if not ak or not ck:
            continue
        # A method may carry its own correctness rule; LofreeCP does. Where it does not,
        # correct means asked on an ambiguous item and silent on a clear one.
        se = sum(amb[k].get("correct", amb[k]["asked"]) for k in ak) / len(ak)
        sp = sum(clr[k]["correct"] if "correct" in clr[k] else not clr[k]["asked"]
                 for k in ck) / len(ck)
        b = (se + sp) / 2
        e = 0.5 * math.sqrt(se * (1 - se) / len(ak) + sp * (1 - sp) / len(ck))
        out.append((label, len(ak), se, sp, b, e))
    return out


# ---- mandatory reproduction check -------------------------------------------------------
print("REPRODUCTION CHECK, older cached runs, before reading the new ones")
ok, checked = True, 0
for label, fn, tag, want in (("KnowNo unscr102", knowno, "unscr102", 0.4314),
                             ("OURS  unscr102", ours, "unscr102", 0.7745)):
    try:
        rows = fn(tag)
    except (FileNotFoundError, KeyError):
        print(f"  {label:<16} cache absent, cannot check")
        continue
    sub = {}
    for f in ("data/paired/unscreened/tmpl_ef_102.json",):
        p = ROOT / f
        if p.exists():
            for x in json.loads(p.read_text(encoding="utf-8")):
                if x["category"] == "ambiguous":
                    sub[x["id"].split("_", 1)[1]] = x["ambiguity_type"]
    got = [x for x in table(rows, sub) if x[0] == "POOLED"][0][4]
    good = abs(got - want) < 0.0005
    ok &= good
    checked += 1
    print(f"  {label:<16} {got:.4f}  expected {want:.4f}  {'ok' if good else 'MISMATCH'}")
if not ok:
    sys.exit("\nreproduction failed; the scoring rule changed. Stop and fix that first.")
if not checked:
    print("  nothing was checkable. Read the numbers below with that in mind.")

# ---- the final set ----------------------------------------------------------------------
if not DATA.exists():
    sys.exit(f"\nmissing {DATA.relative_to(ROOT)} -- run: python src/build_final.py")
ds = json.loads(DATA.read_text(encoding="utf-8"))
SUB = {x["id"].split("_", 1)[1]: x["ambiguity_type"]
       for x in ds if x["category"] == "ambiguous"}
print(f"\n{DATA.relative_to(ROOT)}: {len(ds)} items, {len(ds)//2} pairs, "
      f"{len(ds)//12} per sub-type")

tables, missing = {}, []
for name, fn in METHODS:
    try:
        rows = dedupe(name, fn(TAG))
    except (FileNotFoundError, KeyError) as e:
        missing.append((name, f"no cached run ({e})"))
        continue
    if any(str(r.get("model", "")).startswith("dry") for r in rows):
        missing.append((name, "the cached run is DRY-RUN output, not a result"))
        continue
    tab = table(rows, SUB)
    if not tab:
        missing.append((name, "run has no scorable rows"))
        continue
    tables[name] = tab
    print(f"\n=== {name} ===")
    print(f"  {'sub-type':<17} {'n':>4} {'right amb':>10} {'right clr':>10} "
          f"{'balanced':>9}  95% CI")
    for t, n, se, sp, b, e in tab:
        mark = "  <-- read this" if t == "POOLED" else ""
        rule = "  " if t in TYPES else "* "
        print(f"  {rule}{t:<15} {n:>4} {se:>9.3f} {sp:>11.3f} {b:>9.4f}  "
              f"[{b-1.96*e:.4f}, {b+1.96*e:.4f}]{mark}")

if tables:
    print("\nPOOLED, every method with a run on disk")
    print(f"  {'No Help':<12} {0.5:.4f}  [0.5000, 0.5000]  by construction, it never asks")
    for name in [m[0] for m in METHODS if m[0] in tables]:
        _, n, _, _, b, e = [x for x in tables[name] if x[0] == "POOLED"][0]
        print(f"  {name:<12} {b:.4f}  [{b-1.96*e:.4f}, {b+1.96*e:.4f}]  n={n}")

if "OURS" in tables:
    o = {x[0]: x for x in tables["OURS"]}
    if "substitution" in o and "underspecified" in o:
        a, b = o["substitution"], o["underspecified"]
        gap, err = a[4] - b[4], 1.96 * math.sqrt(a[5] ** 2 + b[5] ** 2)
        print(f"\nOUR METHOD, the finding: substitution {a[4]:.4f} vs "
              f"underspecified {b[4]:.4f}")
        print(f"  gap {gap:+.4f} +/- {err:.4f}  "
              f"{'clears zero' if abs(gap) > err else 'INCLUDES ZERO'}")
    p1 = [x for x in tables["OURS"] if x[0] == "POOLED"][0]
    print("  margin over each baseline, same items:")
    for base in [m[0] for m in METHODS if m[0] != "OURS"] + ["No Help"]:
        if base == "No Help":
            b2, e2 = 0.5, 0.0
        elif base in tables:
            _, _, _, _, b2, e2 = [x for x in tables[base] if x[0] == "POOLED"][0]
        else:
            continue
        d, e = p1[4] - b2, 1.96 * math.sqrt(p1[5] ** 2 + e2 ** 2)
        print(f"    vs {base:<12} {d:+.4f} +/- {e:.4f}  "
              f"{'clears zero' if abs(d) > e else 'INCLUDES ZERO'}")

    # Flatness is the claim about the baselines, so it is worth stating as a number.
    print("\n  sub-type spread, max minus min over the six, per method:")
    for name in [m[0] for m in METHODS if m[0] in tables]:
        vals = [x[4] for x in tables[name] if x[0] in TYPES]
        print(f"    {name:<12} {max(vals)-min(vals):.4f}")

if DUPES:
    print("\nDUPLICATE ROWS, first copy of each id used:")
    for name, (dup, kept) in DUPES.items():
        print(f"  {name:<12} dropped {dup} duplicate rows, kept {kept}. Two concurrent runs "
              f"appended to one file; see dedupe() in this script.")

if missing:
    print("\nNOT YET RUN")
    for name, why in missing:
        print(f"  {name:<12} {why}")
    print("  bash run_final504.sh      (STAGE=1 for the main result alone)")
