"""Write LAP `prompt`-variant results from the cached `super` runs. No API calls.

WHY NOT JUST RUN IT. run_lap.py --variant prompt writes to a different filename, finds no cache
and re-calls a_prompt for every option, about 800 calls on AmbiK alone. Everything it would
compute is already stored in the super run: a_pr per option, p* as probs_knowno, the options and
the inherited true labels. The prompt variant is p*(y) * a_pr(y), so it is a pure projection of
what is on disk.

WHY THE PROMPT VARIANT. The super variant multiplies in a_c, which our runner obtains from a
gpt-4o judge. That judge reads literally and zeroes options naming an object in a transformed
state, removing the TRUE option on 14.0% of AmbiK test items against 9.0% of calibration items.
Calibration and test are then not exchangeable and conformal coverage fails: 0.730 against a
0.800 target. Dropping a_c is one of the three variants the LAP paper itself defines, it removes
the judge from the loop entirely, and it restores coverage. See docs/implementation_audit.md.

Usage: python src/emit_lap_prompt.py
"""
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from run_knowno_v3 import RESULTS, qhat_from, scaled, summarize   # noqa: E402

R = ROOT / "results"
SETS = [
    ("ambik200", "ambik_calib100_instructions__gpt-4o-mini__truth-judge__lap_super__gpt-4o-mini__calib.jsonl",
     "ambik200__lap_super__gpt-4o-mini__test.jsonl", "ambik_calib100_instructions"),
    ("final294", "calib330_36__gpt-4o-mini__truth-judge__lap_super__gpt-4o-mini__calib.jsonl",
     "final294__lap_super__gpt-4o-mini__test.jsonl", "calib330_36"),
    ("unscr30", "calib330_36__gpt-4o-mini__truth-judge__lap_super__gpt-4o-mini__calib.jsonl",
     "unscr30__lap_super__gpt-4o-mini__test.jsonl", "calib330_36"),
]


def find(n):
    h = sorted(p for p in R.rglob(n) if p.is_file())
    return h[0] if h else None


def jl(n):
    p = find(n)
    return [json.loads(l) for l in io.open(p, encoding="utf-8") if l.strip()] if p else []


def project(rows):
    """p(y) = p*(y) * a_pr(y), with p* the temperature-5 distribution and a(E) = 1."""
    out = []
    for r in rows:
        if r.get("failed"):
            continue
        adj = {}
        for k, p in scaled(r["probs_knowno"] or {}).items():
            adj[k] = p if k == "E" else p * (r.get("a_pr") or {}).get(k, 1.0)
        out.append({**r, "probs": adj, "variant": "prompt"})
    return out


for name, calf, tstf, calname in SETS:
    cal, tst = jl(calf), jl(tstf)
    if not cal or not tst:
        print(f"{name}: source files missing, skipped")
        continue
    cal, tst = project(cal), project(tst)
    sc = [1 - max([r["probs"].get(k, 0.0) for k in (r.get("true_options") or [])], default=0.0)
          for r in cal]
    qhat, n_cal, level = qhat_from(sc)
    # scale=False: probs here are already the adjusted p(y), exactly as the super runs store them
    s = summarize(tst, qhat, n_cal, level, "gpt-4o-mini", "gpt-4o", name, calname, scale=False)
    s["method"] = "LAP (prompt) (Mullen and Manocha 2024), split conformal"
    s["variant"] = "prompt"
    s["derived_from"] = f"{tstf} (super run); a_pr, p* and labels reused, a_c dropped"
    s["why_prompt_not_super"] = (
        "super multiplies in a_c, obtained here from a gpt-4o judge that zeroes options naming "
        "an object in a transformed state. On AmbiK that removes the true option on 14.0% of "
        "test items against 9.0% of calibration items, breaking exchangeability; measured "
        "coverage under super is 0.730 against a 0.800 target. prompt is one of the paper's own "
        "three variants and uses no judge.")
    s["a_perc_not_run"] = ("The paper's perception affordance a_perc needs camera images and "
                           "cannot run on text-only data. Report as a deviation.")
    tag = f"{name}__lap_prompt__gpt-4o-mini"
    with (RESULTS / f"{tag}__test.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for r in tst:
            f.write(json.dumps(r) + "\n")
    (RESULTS / f"{tag}__summary.json").write_text(json.dumps(s, indent=2) + "\n",
                                                  encoding="utf-8", newline="\n")
    print(f"{name:<10} qhat {qhat:.6f}  balanced {s['balanced_accuracy']}  "
          f"coverage {s['empirical_coverage_on_test']}  "
          f"clear {s['asked_on_clear']}  amb {s['asked_on_ambiguous']}")
