"""Viren's method: enumerate -> scene filter -> LLM grades each survivor -> conformal set.

Stage 3 is the piece src/conformal_sets.py lacked. That version scored candidates by lexical
overlap with the scene, which needs no API call but is a proxy for confidence rather than
confidence, and it is why that version lost: a scene is an object inventory, so a correct
reading of "set the timer for 40 minutes" has words the scene cannot contain, scored low, and
was dropped. Twelve clear items ended with an empty set and became false asks, which
accounted for the whole -0.0125.

Here the per-candidate score is the model's own probability, obtained exactly as KnowNo
obtains it: the survivors are labelled A), B), ... with "an option not listed here" appended,
one request returns the logprobs over the option letters under logit_bias, and the
distribution is softmax-scaled at KnowNo's released temperature of 5. Split conformal then
calibrates the retention cutoff from the nonconformity of the TRUE option, identified by
AmbiK's own is_similar matcher via options_matching_intent, the same ground truth the KnowNo
baseline in this repo was scored against.

So the only difference from KnowNo is the candidate pipeline: KnowNo generates four options
directly, this generates them with the intervention planner and filters them against the
scene. Everything downstream is KnowNo's. That makes the AmbiK comparison as tight as it can
be made.

Every item is graded, including the ones whose enumeration collapsed to a single reading.
That is deliberate and is the point: with "an option not listed here" on the ballot, a lone
reading can still lose mass to it, which is the only mechanism available for flagging the
singleton failures that Proposition 1 shows the count rule cannot see.

Cost: one grading call per item. Stage 1 is read from a cached intervention run.
"""
import argparse
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from run_knowno import call, make_client                                     # noqa: E402
import run_knowno_v3 as kn                                                 # noqa: E402
from run_knowno_v3 import (RESULTS, find_cache, prefix_and_action, fmt,      # noqa: E402
                           letter_probs_from, options_matching_intent,
                           ANS_TEMPLATE, SYSTEM_ANS, NOT_LISTED,
                           resolve_letter_tokens, MC_TEMPERATURE)

STOP = {"the", "a", "an", "of", "to", "in", "on", "at", "for", "with", "and", "or", "is",
        "it", "its", "that", "this", "then", "from", "into", "by", "be", "are", "was"}


WIDE_LETTERS = [chr(65 + i) for i in range(26)]      # A..Z
WIDE_TOKEN_IDS = []


def resolve_wide_letters(model):
    """logit_bias ids for A..Z, both bare and space-prefixed.

    run_knowno_v3.resolve_letter_tokens covers A..E only, because KnowNo's ballot is four
    options plus not-listed. Mutating its globals would change the KnowNo baseline, so this
    resolves its own set. Z is the hard ceiling: past it a label needs two characters, and
    the answer is a single token by construction (max_completion_tokens=1), which is what
    makes the per-option probabilities readable at all.
    """
    global WIDE_TOKEN_IDS
    try:
        import tiktoken
        try:
            enc = tiktoken.encoding_for_model(model)
        except Exception:
            enc = tiktoken.get_encoding("o200k_base")
    except Exception:
        print("  tiktoken unavailable: running without logit_bias. Report this deviation.")
        return
    ids = set()
    for L in WIDE_LETTERS:
        for form in (L, " " + L):
            t = enc.encode(form)
            if len(t) == 1:
                ids.add(t[0])
    WIDE_TOKEN_IDS = sorted(ids)
    print(f"  logit_bias on {len(WIDE_TOKEN_IDS)} letter tokens (A-Z)")


def content(t):
    import re
    return {x for x in re.findall(r"[a-z]+", (t or "").lower())
            if len(x) > 2 and x not in STOP}


NUM_WORDS = {"twelve": "12", "dozen": "12", "eleven": "11", "ten": "10", "nine": "9",
             "eight": "8", "seven": "7", "six": "6", "five": "5", "four": "4", "three": "3",
             "two": "2", "one": "1", "forty": "40", "thirty": "30", "twenty": "20",
             "fifteen": "15"}


def _iwords(t):
    return [w for w in re.findall(r"[a-z0-9.]+", (t or "").lower()) if w not in STOP]


def _present(w, target):
    if w in target:
        return True
    n = NUM_WORDS.get(w)
    if n and n in target:
        return True
    for a, b in NUM_WORDS.items():
        if w == b and a in target:
            return True
    return len(w) > 4 and w[:-1] in target          # light morphology, "rinse" ~ "rinsed"


def phrase_matching_intent(options, user_intent, frac=0.9):
    """Truth matcher for OUR dataset's user_intent format. Returns ['E'] if nothing matches.

    AmbiK's is_similar requires the whole intent phrase as a substring with a leading space.
    That suits AmbiK's short keywords ("strawberry") and fails on our long object phrases:
    intent "bag of dried lentils in the cupboard" against the reading "take the bag of dried
    lentils FROM the cupboard" is a miss, as is "twelve|12" against "the dozen eggs". This
    requires most of the intent's content words to appear as substrings instead, with number
    words mapped and one character of suffix tolerance.

    Validated against is_similar on the cached enumerations, which is why it is a flag rather
    than a replacement:
      our_504 test_444  off-ballot 0.500 -> 0.389, 0 matches lost, 98 newly matched
      our_504 calib_60  off-ballot 0.467 -> 0.350, 0 matches lost, 14 newly matched
      AmbiK   test200   off-ballot 0.460 -> 0.354, 6 matches LOST
      AmbiK   calib100  off-ballot 0.271 -> 0.281, 5 matches LOST
    So it is a pure addition on our data and a regression on AmbiK. AmbiK keeps is_similar,
    its own ground truth, so the KnowNo comparison is untouched. Threshold-insensitive on our
    data: frac 0.75, 0.85 and 1.0 all give 0.389 on test_444.
    """
    def ok(v, alt):
        ws = _iwords(alt)
        return bool(ws) and sum(_present(w, v.lower()) for w in ws) / len(ws) >= frac
    hit = [kk for kk, v in options.items()
           if any(ok(v, alt) for alt in str(user_intent or "").split("|"))]
    return hit or ["E"]


TRUTH_MATCHERS = {"ambik": options_matching_intent, "phrase": phrase_matching_intent}
TRUTH = options_matching_intent          # set from --truth-matcher in main()


def readings(r):
    return [t if isinstance(t, str) else json.dumps(t)
            for t in (r.get("interpretations") or [])]


def scene_keep(cands, item, min_overlap):
    """Stage 2. Lenient by design: the grading call now does the discriminating, and a hard
    lexical filter is what broke conformal_sets.py. min_overlap 0 disables it.

    The `kept or list(cands)` fallback matters. If every candidate falls below the cutoff the
    filter keeps them all, so stage 2 can never hand an empty ballot to the grading call. An
    empty ballot is a filter artifact, not evidence of ambiguity; the ask-on-empty rule belongs
    to the PREDICTION SET after conformal, which is a different stage. On AmbiK at 0.3 this
    fallback covers 17 items and only 8 ballots genuinely shrink, so stage 2 is close to inert
    there: most items enumerate a single reading, which is either kept or restored."""
    if min_overlap <= 0:
        return list(cands), 0
    ref = content(item["scene_context"])
    kept = [c for c in cands
            if not content(c) or len(content(c) & ref) / len(content(c)) >= min_overlap]
    return (kept or list(cands)), len(cands) - len(kept or cands)


def scale(probs, T):
    """KnowNo's temperature scaling: softmax(log p / T), i.e. p^(1/T) renormalised."""
    if not probs or T == 1.0:
        return probs
    w = {k: (v ** (1.0 / T) if v > 0 else 0.0) for k, v in probs.items()}
    tot = sum(w.values())
    return {k: v / tot for k, v in w.items()} if tot > 0 else probs


def grade(client, model, item, cands, cap, dry):
    """One call. Returns (options dict, letter probs, none_letter).

    WHICH candidates reach the ballot: the first `cap` in the planner's own enumeration
    order, after stage 2. That order is arbitrary, since nothing asks the model to list
    readings by likelihood, and on AmbiK it truncates 13 of 189 items. Four alternative
    bases were measured on exactly those items, counting how often the intended reading is
    pushed off the ballot:

        first cap, enumeration order (this)   1
        dedup (Jaccard .85), then first cap   1   only 2 of 525 candidates are near-dupes
        cap best by scene grounding          2
        cap longest                          2
        cap shortest                         6

    So the arbitrary choice is also the best measured one, and deduplication buys nothing
    because the enumerations are genuinely distinct rather than paraphrases.

    Letters are then shuffled deterministically by item id. That is not cosmetic: models
    carry a position bias toward A, so leaving enumeration order aligned with letter order
    would let that bias be read as confidence.

    LIMITATION to report: truth retention is not all that ballot composition affects. Which
    distractors accompany the correct option changes the probability distribution, and on the
    13 truncated items that composition is effectively random.
    """
    order = list(cands)[:cap]
    perm = list(range(len(order)))
    random.Random(f"graded|{item['id']}").shuffle(perm)
    options = {chr(65 + i): order[perm[i]] for i in range(len(order))}
    none_letter = chr(65 + len(order))
    full = dict(options)
    full[none_letter] = NOT_LISTED
    if dry:
        n = len(full)
        return options, {k: 1.0 / n for k in full}, none_letter
    pfx, act, done = prefix_and_action(item["plan_steps"], item.get("ambiguity_step", 0))
    a = (ANS_TEMPLATE.replace("<ENV>", item["scene_context"])
         .replace("<TASK>", item["instruction"]).replace("<PREFIX>", pfx)
         .replace("<ACT>", act).replace("<OPTIONS>", fmt(full)))
    r = call(client, model, SYSTEM_ANS, a, max_completion_tokens=1, logprobs=True,
             top_logprobs=20,
             logit_bias={str(t): 100 for t in WIDE_TOKEN_IDS})
    return options, letter_probs_from(r.choices[0].logprobs.content, list(full.keys())), none_letter


def ballot_size(rec):
    """Number of options the model actually chose between, not-listed included."""
    return len(rec.get("probs") or {})


def group_of(rec, mode):
    """Mondrian groups. Must be observable at test time, and ballot size is.

    bucket: 2 against 3-or-more. This is the granularity the calibration set can afford.
            A (1-eps) quantile does not exist at all unless the group holds at least
            ceil(1/eps)-1 items (19 at eps=0.05), so per-size groups with 9 items would
            be degenerate and silently fall back to pooled.
    size:   the exact ballot size, for diagnosis.
    """
    if mode == "none":
        return "all"
    n = ballot_size(rec)
    if mode == "size":
        return f"n={n}"
    return "n=2" if n <= 2 else "n>=3"


def min_calib_n(eps):
    """Smallest calibration size for which the (1-eps) quantile is finite."""
    n = 1
    while math.ceil((n + 1) * (1 - eps)) > n:
        n += 1
    return n


def qhat_from(nc, eps):
    s = sorted(nc)
    n = len(s)
    k = math.ceil((n + 1) * (1 - eps))
    return s[k - 1] if k <= n else float("inf")


def run(client, model, items, cached, path, a):
    done = {}
    src = find_cache(path)
    if src.exists() and not a.fresh and not a.dry_run:
        for line in src.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                if not r.get("failed"):
                    done[r["id"]] = r
    calls = 0
    for i, it in enumerate(items, 1):
        if it["id"] in done:
            continue
        enum = cached.get(it["id"])
        if enum is None:
            continue
        cands, dropped = scene_keep(readings(enum), it, a.scene_filter)
        if not cands:
            rec = {"id": it["id"], "category": it["category"], "options": {},
                   "probs": None, "none_letter": None, "n_enumerated": 0,
                   "dropped_by_scene": dropped, "failed": True}
        else:
            opts, probs, nl = grade(client, model, it, cands, a.cap, a.dry_run)
            calls += 0 if a.dry_run else 1
            rec = {"id": it["id"], "category": it["category"],
                   "ambik_type": it.get("ambik_type"),
                   "ambiguity_type": it.get("ambiguity_type"),
                   "options": opts, "probs": probs, "none_letter": nl,
                   "n_enumerated": len(readings(enum)), "dropped_by_scene": dropped,
                   "user_intent": it.get("user_intent"), "failed": probs is None}
        done[it["id"]] = rec
        if i % 25 == 0 or i == len(items):
            print(f"  [{i}/{len(items)}] {calls} calls")
    recs = [done[it["id"]] for it in items if it["id"] in done]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    return recs, calls


def true_nonconformity(rec, T):
    """1 - p(true option). Truth from AmbiK's own matcher; ['E'] when nothing matches."""
    if rec.get("failed") or not rec.get("probs"):
        return None
    truth = options_matching_intent(rec["options"], rec.get("user_intent"))
    if not truth:
        return None
    p = scale(rec["probs"], T)
    # the matcher says "E" for not-listed; map it to this item's none letter
    keys = [rec["none_letter"] if t == "E" and t not in p else t for t in truth]
    vals = [p.get(k, 0.0) for k in keys]
    return 1.0 - max(vals) if vals else None


def pred_set(rec, thr, T):
    p = scale(rec["probs"], T)
    return [k for k, v in p.items() if v >= thr]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--enum", required=True, help="cached intervention run for stage 1")
    ap.add_argument("--calib-data", default=None)
    ap.add_argument("--calib-enum", default=None)
    ap.add_argument("--model", default="gpt-4o-mini")
    ap.add_argument("--eps", type=float, default=0.05)
    ap.add_argument("--cap", type=int, default=25,
                    help="max candidate options shown, before 'not listed' is appended. "
                         "Default 25, i.e. 26 labels A-Z, which is the ceiling: a 27th option "
                         "needs a two-character label and the answer must be one token. "
                         "Zeros are harmless, since an option absent from the top-20 logprobs "
                         "scores exactly 0 and 0**(1/5) stays 0, so it simply never enters the "
                         "prediction set. Note top_logprobs is capped at 20 by the API, so at "
                         "most 20 options can carry nonzero mass however many are shown. "
                         "Use --cap 4 to reproduce KnowNo's ballot exactly.")
    ap.add_argument("--scene-filter", type=float, default=0.3,
                    help="stage 2 min scene overlap to retain a candidate; 0 disables. "
                         "Default 0.3, chosen on AmbiK's cached enumeration: it removes 5.6%% "
                         "of candidates as clearly ungrounded while dropping the TRUE candidate "
                         "on 0 items. 0.2 drops truth on 2 items (fewer hit the all-drop "
                         "fallback and so are genuinely filtered); 0.4 and above cut legitimate "
                         "readings, and cut clear items harder, since mean grounding is 0.779 "
                         "on ambiguous candidates against 0.522 on clear ones.")
    ap.add_argument("--temperature", type=float, default=MC_TEMPERATURE)
    ap.add_argument("--truth-matcher", choices=["ambik", "phrase"], default="ambik",
                    help="how the true option is identified during calibration. 'ambik' is "
                         "AmbiK's own is_similar, correct for AmbiK and for any comparison "
                         "with the KnowNo baseline. 'phrase' suits our_504's long object "
                         "phrases; see phrase_matching_intent for the validation.")
    ap.add_argument("--mondrian", choices=["none", "bucket", "size"], default="bucket",
                    help="group-conditional calibration. Groups are ballot size, which is "
                         "observable at test time unlike the gold label. 'bucket' is 2 vs 3+, "
                         "the granularity 100 calibration items can afford; 'size' is exact "
                         "size, for diagnosis; 'none' is one pooled threshold. All three are "
                         "computed and reported every run at no extra cost; this only picks "
                         "which one the headline fields use.")
    ap.add_argument("--ask-on-none", action="store_true",
                    help="also ask when the not-listed option is in the set (KnowNo's rule)")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    def load(p):
        d = json.loads(Path(p).read_text(encoding="utf-8"))
        return d["items"] if isinstance(d, dict) and "items" in d else d

    def load_enum(p):
        out = {}
        for line in Path(p).read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                if not r.get("failed"):
                    out[r["id"]] = r
        return out

    items = load(a.data)
    if a.limit:
        items = items[: a.limit]
    enum = load_enum(a.enum)
    # alignment guard: the unscr102 lesson
    bad = [it["id"] for it in items if it["id"] in enum
           and (enum[it["id"]].get("instruction") or "").strip() != it["instruction"].strip()]
    if bad:
        sys.exit(f"ALIGNMENT: {len(bad)} ids whose cached instruction disagrees with the data "
                 f"(e.g. {bad[:3]}). Refusing to score across a renumbering.")
    print(f"alignment ok: {len(items)} items, {sum(1 for it in items if it['id'] in enum)} "
          f"with a cached enumeration")

    global TRUTH
    TRUTH = TRUTH_MATCHERS[a.truth_matcher]

    client = None
    if not a.dry_run:
        client, model = make_client()
        # KnowNo forces the answer token to be an option letter. LETTER_TOKEN_IDS is empty
        # until this resolves it, and an empty logit_bias is a silent no-op, which would have
        # left this method running without the bias while the KnowNo baseline runs with it.
        resolve_wide_letters(model)
        if not WIDE_TOKEN_IDS:
            print("  WARNING: no letter tokens resolved, so logit_bias is inactive. This is "
                  "run_knowno.py's documented deviation; report it alongside the result.")
        if a.cap + 1 > len(WIDE_LETTERS):
            sys.exit(f"--cap {a.cap} needs {a.cap+1} single-character labels but only "
                     f"{len(WIDE_LETTERS)} (A-Z) exist. A two-character label is not a single "
                     f"token, which the probability read-out requires. Use --cap "
                     f"{len(WIDE_LETTERS)-1} at most.")
    else:
        model = "dry-run"
    tag = (f"{a.name}__graded__{model}__cap{a.cap}"
           + (f"__scene{a.scene_filter}" if a.scene_filter > 0 else "")
           + ("__DRYRUN" if a.dry_run else ""))
    recs, calls = run(client, model, items, enum, RESULTS / f"{tag}__test.jsonl", a)

    crecs = []
    if a.calib_data and a.calib_enum:
        citems = load(a.calib_data)
        cenum = load_enum(a.calib_enum)
        cbad = [it["id"] for it in citems if it["id"] in cenum
                and (cenum[it["id"]].get("instruction") or "").strip() != it["instruction"].strip()]
        if cbad:
            sys.exit(f"ALIGNMENT in the calibration run: {len(cbad)} ids disagree "
                     f"(e.g. {cbad[:3]}). Refusing.")
        crecs, ccalls = run(client, model, citems, cenum, RESULTS / f"{tag}__calib.jsonl", a)
        calls += ccalls

    ok = [r for r in recs if not r.get("failed") and r.get("probs")]
    A = [r for r in ok if r["category"] == "ambiguous"]
    C = [r for r in ok if r["category"] == "unambiguous"]
    need = min_calib_n(a.eps)

    def thresholds(mode):
        """Per-group thresholds, pooled fallback for groups too small for the quantile."""
        if not crecs:
            # no calibration run: fall back to a fixed 0.5 so the pipeline still reports
            return {"__pooled__": 0.5}, {}, ["no calibration data: threshold fixed at 0.5"]
        pooled_nc, by = [], {}
        for r in crecs:
            x = true_nonconformity(r, a.temperature)
            if x is None:
                continue
            pooled_nc.append(x)
            by.setdefault(group_of(r, mode), []).append(x)
        pooled = qhat_from(pooled_nc, a.eps)
        thr, fell = {"__pooled__": 1.0 - pooled}, []
        for g, v in by.items():
            if len(v) >= need:
                thr[g] = 1.0 - qhat_from(v, a.eps)
            else:
                thr[g] = 1.0 - pooled
                fell.append(f"{g} (n={len(v)} < {need})")
        return thr, {g: len(v) for g, v in by.items()}, fell

    def evaluate(mode):
        thr, sizes, fell = thresholds(mode)
        pick = lambda r: thr.get(group_of(r, mode), thr["__pooled__"])
        def asks(r):
            st = pred_set(r, pick(r), a.temperature)
            return len(st) != 1 or (a.ask_on_none and r["none_letter"] in st)
        out = {"groups": sizes, "thresholds": {g: round(v, 4) for g, v in thr.items()},
               "groups_using_pooled_fallback": fell}
        if A and C:
            se = sum(asks(r) for r in A) / len(A)
            sp = sum(not asks(r) for r in C) / len(C)
            out.update({"asked_on_ambiguous": f"{sum(asks(r) for r in A)}/{len(A)}",
                        "asked_on_clear": f"{sum(asks(r) for r in C)}/{len(C)}",
                        "sensitivity": round(se, 4), "specificity": round(sp, 4),
                        "balanced_accuracy": round((se + sp) / 2, 4)})
            cov, per = 0, {}
            for r in ok:
                t = TRUTH(r["options"], r.get("user_intent"))
                if not t:
                    continue
                st = pred_set(r, pick(r), a.temperature)
                hit = any((r["none_letter"] if x == "E" and x not in r["probs"] else x) in st
                          for x in t)
                cov += hit
                g = group_of(r, mode)
                per.setdefault(g, [0, 0])
                per[g][0] += hit
                per[g][1] += 1
            out["true_option_covered"] = round(cov / len(ok), 4)
            out["coverage_by_group"] = {g: f"{h}/{n} = {h/n:.4f}" for g, (h, n) in sorted(per.items())}
            out["set_size_ambiguous"] = dict(sorted(Counter(
                len(pred_set(r, pick(r), a.temperature)) for r in A).items()))
            out["set_size_clear"] = dict(sorted(Counter(
                len(pred_set(r, pick(r), a.temperature)) for r in C).items()))
        return out

    summary = {"method": "graded conformal sets (enumerate -> scene filter -> LLM grades "
                         "options -> split conformal -> ask iff |set| != 1)",
               "backbone": model, "dataset": a.name, "eps": a.eps, "cap": a.cap,
               "scene_filter_min_overlap": a.scene_filter,
               "option_temperature": a.temperature,
               "ask_on_not_listed": bool(a.ask_on_none),
               "mondrian": a.mondrian, "truth_matcher": a.truth_matcher,
               "min_calibration_items_per_group": need,
               "api_calls": calls, "items": len(recs), "scored": len(ok),
               "failed": len(recs) - len(ok),
               "ballot_sizes": dict(sorted(Counter(ballot_size(r) for r in ok).items())),
               "mean_enumerated": (round(sum(r["n_enumerated"] for r in ok) / len(ok), 3)
                                   if ok else None)}
    for mode in ["none", "bucket", "size"]:
        summary[f"result__mondrian_{mode}"] = evaluate(mode)
    head = summary[f"result__mondrian_{a.mondrian}"]
    for k in ["sensitivity", "specificity", "balanced_accuracy",
              "asked_on_ambiguous", "asked_on_clear", "true_option_covered"]:
        if k in head:
            summary[k] = head[k]
    if A and C:
        byt = {}
        thr, _, _ = thresholds(a.mondrian)
        pk = lambda r: thr.get(group_of(r, a.mondrian), thr["__pooled__"])
        def asks_h(r):
            st = pred_set(r, pk(r), a.temperature)
            return len(st) != 1 or (a.ask_on_none and r["none_letter"] in st)
        for sname in sorted({r.get("ambik_type") for r in A if r.get("ambik_type")}):
            g = [r for r in A if r.get("ambik_type") == sname]
            byt[sname] = f"{sum(asks_h(r) for r in g)}/{len(g)}"
        if byt:
            summary["ask_rate_by_ambik_type"] = byt
    p = RESULTS / f"{tag}__summary.json"
    p.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"\nwrote {p}")


if __name__ == "__main__":
    main()
