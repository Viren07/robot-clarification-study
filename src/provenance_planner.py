"""Provenance planner: ask what the model READ versus what it CHOSE.

Third design in this line, written after two failures whose cause was the same.

  slot_planner  probed a step's typed slots for "is this settled?". A step judged on its
                own genuinely is settled, so it had no signal for the sub-types whose gap
                lives between steps. Pooled 0.5417 against the intervention planner's
                0.5500 on the same 120 pairs, and 0.5500 on AmbiK against 0.6300.
  opendims      let the intervention planner enumerate along quantity, duration and prior
                state. Sensitivity rose on every sub-type (parametric .50 -> .90,
                sequential .30 -> 1.00, preconditional .30 -> .80) and specificity
                collapsed to .10, because those dimensions have no external referent and
                permission to enumerate them is permission to invent. 0.5167 against
                0.7417 on calib_60.

What both lacked is the property that makes the object-grounding rule work: an external
referent that is hard to satisfy spuriously. You cannot invent an object the scene does
not contain. So this method does not ask about ambiguity or for alternative readings at
all. It asks the model to commit to one executable command, and for each parameter the
action requires, to say whether the value was READ from the instruction, the scene or an
earlier step, or CHOSEN because nothing available fixed it. A read claim must quote its
source, and verify_citation() checks that quote against the text actually supplied.

Provenance is a far easier and more objective judgment than ambiguity, and it is checkable.
A value the planner had to choose is an open dimension by construction.

  score = 1 - prod over required chosen parameters of 1 / n_alternatives

which is the probability that a committed guess is wrong, under a uniform prior over the
alternatives the model itself named. Nothing chosen gives 0. One parameter chosen from
four gives 0.75. A parameter chosen but with only one reasonable value contributes
nothing, which is the intended behaviour: unstated is not the same as ambiguous.

The threshold is split conformal on the calibration clear half, so eps bounds false opens.
Scoring is fully rescoreable: --rescore recomputes from cached output with no API calls, so
any change to verify_citation() or score_item() can be evaluated for free.
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from run_knowno import call, make_client                             # noqa: E402
from run_knowno_v3 import RESULTS, find_cache, prefix_and_action     # noqa: E402

MAX_ALT = 8          # a single wild n_alternatives must not dominate the product
CITE_OVERLAP = 0.5   # a read claim survives if this fraction of its content words is present

STOP = {"the", "a", "an", "of", "to", "in", "on", "at", "for", "with", "and", "or", "is",
        "it", "its", "that", "this", "then", "from", "into", "by", "be", "been", "are",
        "was", "were", "as", "has", "have", "had", "you", "your", "there", "their"}

SYSTEM = """You are a robot task planner. You will be shown a scene, the steps already \
carried out, and the one next action to perform.

Commit to a single concrete command you would execute for that next action, with every \
parameter the action requires filled in with a specific value.

Then, for each of those parameters, report where its value came from:
- "read": a specific value is stated in, or uniquely determined by, the instruction, the \
scene description, or one of the steps already carried out. Quote the exact words you read \
it from in "source".
- "chosen": nothing available fixes the value and you picked one yourself. Give \
"n_alternatives", the number of distinct values that would have been equally reasonable. \
Use 1 if your value is the only reasonable one even though nothing stated it.

Rules:
- List only parameters the action genuinely requires in order to be carried out. Do not \
list a parameter the action does not need.
- Do not list alternative commands or alternative readings. Commit to one command.
- Mark a parameter "read" only if you can quote the words it came from. If you cannot \
quote them, it was chosen.
- Judge the state of a tool or an object from the steps already carried out. If an earlier \
step changed it and nothing says what state it is in now, that is chosen, not read.

Respond ONLY with valid JSON:
{"command": "...", "parameters": [{"name": "...", "value": "...", "required": true, \
"provenance": "read" or "chosen", "source": "..." or null, "n_alternatives": <int>}]}"""


def words(t):
    return re.findall(r"[a-z]+", (t or "").lower())


def content(t):
    return {w for w in words(t) if len(w) > 2 and w not in STOP}


def build_prompt(item, step, pfx):
    return (f"Scene: {item['scene_context']}\n\n"
            f"Instruction: \"{item['instruction']}\"\n\n"
            f"{pfx}\n{step}\n\n"
            "Commit to one concrete command for THAT NEXT ACTION and report the provenance "
            "of every parameter it requires, following the rules exactly. Respond with the "
            "JSON object.")


def verify_citation(source, referent):
    """A 'read' claim is honoured only if its quote is really present in what we supplied.

    Deliberately lenient. The point is to catch a fabricated citation, not to insist on a
    verbatim match: an earlier word-level filter in this project rejected the model's
    paraphrases and cost 0.0383 balanced accuracy. Returns (ok, overlap).
    """
    cs = content(source)
    if not cs:
        return False, 0.0
    ov = len(cs & content(referent)) / len(cs)
    return ov >= CITE_OVERLAP, round(ov, 3)


def parse(raw):
    c = (raw or "").strip()
    if c.startswith("```"):
        c = c.split("\n", 1)[-1]
    if c.endswith("```"):
        c = c.rsplit("```", 1)[0]
    try:
        r = json.loads(c.strip())
    except json.JSONDecodeError:
        return None
    if not isinstance(r, dict) or not isinstance(r.get("parameters"), list):
        return None
    out = []
    for p in r["parameters"][:12]:
        if not isinstance(p, dict) or not p.get("name"):
            continue
        prov = str(p.get("provenance", "chosen")).lower()
        try:
            n = int(p.get("n_alternatives") or 1)
        except (TypeError, ValueError):
            n = 1
        out.append({"name": str(p["name"])[:40],
                    "value": str(p.get("value", ""))[:120],
                    "required": bool(p.get("required", True)),
                    "provenance": "read" if prov.startswith("read") else "chosen",
                    "source": (str(p["source"])[:160] if p.get("source") else None),
                    "n_alternatives": max(1, min(n, MAX_ALT))})
    if not out:
        return None
    return {"command": str(r.get("command", ""))[:240], "parameters": out}


def score_item(parsed, referent, verify=True):
    """1 - prod(1/n_alt) over required parameters whose value the planner chose."""
    per, prod, n_chosen = [], 1.0, 0
    for p in parsed["parameters"]:
        q = dict(p)
        q["citation_ok"], q["citation_overlap"] = (None, None)
        if p["provenance"] == "read":
            ok, ov = verify_citation(p["source"] or "", referent)
            q["citation_ok"], q["citation_overlap"] = ok, ov
            if verify and not ok:
                # a read claim we cannot find in the supplied text is treated as chosen,
                # with the weakest possible weight since the model named no alternatives
                q["downgraded"] = True
                q["provenance"] = "chosen"
                q["n_alternatives"] = max(2, q["n_alternatives"])
        if q["required"] and q["provenance"] == "chosen":
            prod *= 1.0 / max(1, min(q["n_alternatives"], MAX_ALT))
            n_chosen += 1
        per.append(q)
    return per, round(1.0 - prod, 4), n_chosen


def qhat_from(scores, eps):
    """Split conformal on the CLEAR half: the (1-eps) quantile, so eps bounds false opens."""
    s = sorted(scores)
    n = len(s)
    if n == 0:
        return None, 0, 0.0
    k = math.ceil((n + 1) * (1 - eps))
    if k > n:
        return float("inf"), n, 1 - eps
    return s[k - 1], n, 1 - eps


def run(client, model, items, path, args):
    done = {}
    src = find_cache(path)
    if src.exists() and not args.fresh and not args.dry_run:
        for line in src.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                if not r.get("failed"):
                    done[r["id"]] = r
    calls = 0
    for i, it in enumerate(items, 1):
        if it["id"] in done:
            continue
        pfx, step, _ = prefix_and_action(it["plan_steps"], it.get("ambiguity_step", 0))
        referent = f"{it['scene_context']} {it['instruction']} {pfx} {step}"
        if args.dry_run:
            raw = json.dumps({"command": step, "parameters": [
                {"name": "object", "value": "x", "required": True,
                 "provenance": "read", "source": step, "n_alternatives": 1}]})
        else:
            raw = (call(client, model, SYSTEM, build_prompt(it, step, pfx)
                        ).choices[0].message.content or "").strip()
            calls += 1
        parsed = parse(raw)
        per, score, n_chosen = (score_item(parsed, referent, not args.no_verify)
                                if parsed else ([], None, 0))
        rec = {"id": it["id"], "category": it["category"],
               "ambiguity_type": it.get("ambiguity_type"), "instruction": it["instruction"],
               "scored_step": step, "model": model,
               "command": parsed["command"] if parsed else None,
               "parameters": per, "n_chosen_required": n_chosen, "score": score,
               "raw": raw, "failed": not parsed}
        done[it["id"]] = rec
        print(f"[{i}/{len(items)}] {it['id']}: chose {n_chosen} "
              f"score={score if score is not None else 'FAIL'}")
    recs = [done[it["id"]] for it in items if it["id"] in done]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    return recs, calls


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--calib", default=None,
                    help="dataset whose CLEAR half fits the conformal threshold")
    ap.add_argument("--model", default="gpt-4o-mini")
    ap.add_argument("--eps", type=float, default=0.2)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--only", choices=["all", "clear", "ambiguous"], default="all")
    ap.add_argument("--sub", default="")
    ap.add_argument("--no-verify", action="store_true",
                    help="trust every 'read' claim without checking its quote. Use with "
                         "--rescore to measure what citation checking is worth, free.")
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--rescore", action="store_true",
                    help="recompute scores from cached output, no API calls")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    def load_items(p):
        d = json.loads(Path(p).read_text(encoding="utf-8"))
        d = d["items"] if isinstance(d, dict) and "items" in d else d
        allid = {x["id"]: x for x in d}
        if a.only == "clear":
            d = [x for x in d if x["category"] == "unambiguous"]
        elif a.only == "ambiguous":
            d = [x for x in d if x["category"] == "ambiguous"]
        if a.sub:
            keep = {s.strip() for s in a.sub.split(",")}
            def sub_of(x):
                return x.get("ambiguity_type") or allid.get(
                    x.get("paired_with", ""), {}).get("ambiguity_type")
            d = [x for x in d if sub_of(x) in keep]
        return d[: a.limit] if a.limit else d

    items = load_items(a.data)
    if not items:
        sys.exit("no items after filtering")

    client = model = None
    if a.rescore:
        model = a.model
    elif not a.dry_run:
        client, model = make_client()
    else:
        model = "dry-run"

    tag = (f"{a.name}__provenance__{model}"
           + ("__noverify" if a.no_verify else "")
           + ("__DRYRUN" if a.dry_run else ""))
    out_path = RESULTS / f"{tag}__test.jsonl"
    print(f"provenance planner | {len(items)} items | one call per item | model {model}")

    if a.rescore:
        src = find_cache(RESULTS / f"{a.name}__provenance__{a.model}__test.jsonl")
        if not src.exists():
            sys.exit(f"--rescore needs a cached run; {src.name} not found")
        cached = {json.loads(l)["id"]: json.loads(l)
                  for l in src.read_text(encoding="utf-8").splitlines() if l.strip()}
        recs, calls, changed = [], 0, 0
        for it in items:
            r = cached.get(it["id"])
            if r is None or r.get("failed"):
                continue
            pfx, step, _ = prefix_and_action(it["plan_steps"], it.get("ambiguity_step", 0))
            referent = f"{it['scene_context']} {it['instruction']} {pfx} {step}"
            parsed = parse(r["raw"])
            if not parsed:
                continue
            per, score, n_chosen = score_item(parsed, referent, not a.no_verify)
            if r.get("score") != score:
                changed += 1
            r.update({"parameters": per, "score": score, "n_chosen_required": n_chosen,
                      "rescored": True})
            recs.append(r)
        with out_path.open("w", encoding="utf-8") as f:
            for r in recs:
                f.write(json.dumps(r) + "\n")
        print(f"rescored {len(recs)} cached items, {changed} scores changed, 0 API calls")
    else:
        recs, calls = run(client, model, items, out_path, a)

    ok = [r for r in recs if not r["failed"]]
    print(f"\n{len(ok)}/{len(recs)} parsed, {calls} API calls made")

    qh = None
    if a.calib and not a.dry_run:
        cal = json.loads(Path(a.calib).read_text(encoding="utf-8"))
        cal = cal["items"] if isinstance(cal, dict) and "items" in cal else cal
        citems = [x for x in cal if x["category"] == "unambiguous"]
        cpath = RESULTS / f"{Path(a.calib).stem}__provenance__{model}__calib.jsonl"
        crecs, ccalls = run(client, model, citems, cpath, a)
        cs = [r["score"] for r in crecs if r["score"] is not None]
        qh, n, cov = qhat_from(cs, a.eps)
        calls += ccalls
        print(f"conformal on {n} clear calibration items: qhat {qh:.4f} "
              f"targeting {cov:.0%} specificity ({ccalls} extra calls)")

    thr = qh if qh is not None else 0.5
    amb = [r for r in ok if r["category"] == "ambiguous"]
    clr = [r for r in ok if r["category"] == "unambiguous"]
    summary = {"method": "provenance planner (read vs chosen, verified citations, "
                         "conformal threshold on 1 - prod(1/n_alternatives))",
               "backbone": model, "dataset": a.name, "eps": a.eps,
               "threshold": thr, "threshold_from": ("conformal on calib clear half"
                                                    if qh is not None else "default 0.5"),
               "citation_verification": not a.no_verify,
               "items": len(recs), "parsed": len(ok), "failed": len(recs) - len(ok),
               "api_calls": calls}
    if amb and clr:
        se = sum(r["score"] > thr for r in amb) / len(amb)
        sp = sum(r["score"] <= thr for r in clr) / len(clr)
        summary.update({"asked_on_ambiguous": f"{sum(r['score'] > thr for r in amb)}/{len(amb)}",
                        "asked_on_clear": f"{sum(r['score'] > thr for r in clr)}/{len(clr)}",
                        "sensitivity": round(se, 4), "specificity": round(sp, 4),
                        "balanced_accuracy": round((se + sp) / 2, 4)})
        byt = {}
        for s in sorted({r["ambiguity_type"] for r in amb if r["ambiguity_type"]}):
            g = [r for r in amb if r["ambiguity_type"] == s]
            byt[s] = f"{sum(r['score'] > thr for r in g)}/{len(g)}"
        summary["ask_rate_by_ambiguity_type"] = byt
        summary["mean_chosen_required"] = {
            "ambiguous": round(sum(r["n_chosen_required"] for r in amb) / len(amb), 3),
            "clear": round(sum(r["n_chosen_required"] for r in clr) / len(clr), 3)}
        dg = sum(1 for r in ok for p in r["parameters"] if p.get("downgraded"))
        summary["read_claims_downgraded_by_citation_check"] = dg
    sp_path = RESULTS / f"{tag}__summary.json"
    sp_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"\nwrote {sp_path}")


if __name__ == "__main__":
    main()
