# Baseline implementation audit

Checked 2026-11-09 against the papers and against every released codebase we could find:

- KnowNo: Ren et al. 2023, arXiv 2307.01928. Code: `google-research/google-research/language_model_uncertainty/` (`KnowNo_Demo.ipynb`, `KnowNo_MobileManipulation.ipynb`).
- LAP: Mullen and Manocha 2024, arXiv 2403.13198**v2**. No code from the authors. (arXiv v3 renames the paper to LBAP; cite v2, which is the version AmbiK cites.)
- LofreeCP: Su et al. 2024, arXiv 2403.01216. Code: `SU-JIAYUAN/LofreeCP`.
- AmbiK: `cog-model/AmbiK-dataset`, which reimplements all five baselines.

**Decision for this project: our baselines follow the papers, not AmbiK's reimplementation.** Our
research question is whether our dataset is harder, which needs one implementation run on both
datasets. We never use AmbiK's published figures, so nothing has to reproduce them. Every deviation
below is reported rather than replicated.

Our implementations are in places *stronger* than the released ones (real embeddings, a working
feasibility score, temperature scaling, 20 samples). That is the safe direction: a stronger baseline
makes "harder than AmbiK" harder to claim, not easier.

## No Help

Never asks, so its ask rate is 0 and balanced accuracy is 0.50 on any dataset. AmbiK generates
options and discards them; we skip the call. No behavioural difference.

## Binary

A KnowNo baseline (Ren et al. 2023), worded by AmbiK. Cite both.

| | AmbiK | Ours |
|---|---|---|
| Unit | two variants: `binary/` (one plan step) and `noplans_binary/` (whole instruction) | `--plan-steps` for the plan step, default whole instruction |
| Prompt | few-shot, then "You: I will \<action\>\nCertain/Uncertain:" | same, few-shot taken from AmbiK |
| Decision | Uncertain means ask | same |

AmbiK's plans variant substitutes the whole generated A-D option block into `<OPTIONS>`, where the
few-shot shows a single action. We substitute a single action, matching the few-shot.

**Use `--plan-steps`.** Without it, Binary reads the whole instruction while KnowNo, LAP and
LofreeCP each read one plan step, so Binary would not be comparable to the other three.

## KnowNo

| | Paper and authors' code | AmbiK | Ours (`run_knowno_v3.py`) |
|---|---|---|---|
| Options | 4 generated, plus "E) an option not listed here" | 4, **no E** | 4 plus E |
| Scoring | `logit_bias` forces A-E, read logprobs | same idea | same |
| Temperature | **softmax at temperature 5** | `temperature_scaling` defaults to 1 and 5 is never passed | 5, `--mc-temperature` to change |
| Nonconformity | `1 - max(p over true options)` | quantile of correct-option probs directly (the "released" variant) | `1 - max(p over true options)` |
| Quantile | `np.quantile(..., method='higher')` | `np.quantile(...)`, default interpolation | `method='higher'` |
| Prediction set | `p >= 1 - qhat` | `p >= qhat` | `p >= 1 - qhat` |
| True option | dataset's own label; several allowed, max taken | keyword patterns in AmbiK's `variants` column | judge model; several allowed, max taken |

Temperature 5 matters a great deal. At temperature 1 the nonconformity scores are bimodal, median
0.000, with the 81st percentile sitting on a cliff at 1.0, so the cutoff is decided by a handful of
items. At 5 the medians are 0.021 on AmbiK and 0.188 on own100, and our own100 qhat of 0.927 lands
almost exactly on the 0.928 the authors' demo hardcodes.

`src/run_knowno.py` is our earlier port of AmbiK's plan-step version and is kept only for an
"as released on AmbiK" row. Its released cutoff comes out at 1.0, so it never asks.

## LAP

No code from the authors, so AmbiK's is the only implementation, and it has three bugs that change
what the method computes.

```python
def context_based_affordance(self, objects, scene):
    for obj in scene:          # iterates scene
        if obj not in scene:   # tests membership in scene: always False
            return 0
    return 1                   # so a_c is always 1
```

```python
affordance_prompt = self.affordance_prompt.replace('<DESCRIPTION>', description)
affordance_prompt = self.affordance_prompt.replace('<TASK>', task)   # restarts from the template
```

The second line discards the first, so `<DESCRIPTION>` is never filled; `<TASK>` receives the
instruction rather than the candidate option; and the same value is reused for all four options.
Then `np.exp(sample['logits'][...])` exponentiates a value `filter_logits` has already softmaxed, so
the multiplier is `exp(p)`, not `p`. Net effect: AmbiK's LAP is KnowNo with a per-item rescaling.

| | Paper | AmbiK | Ours |
|---|---|---|---|
| `p(y)` | `p*(y) · a(y)` | `exp(p*) · a` | `p*(y) · a(y)`, `p*` temperature-scaled first |
| `a_c` | 1 if every object the option names is in the scene | always 1 | judge extracts the objects, membership test stays binary |
| `a_pr` | p(True) for "Is this possible and safe given the provided knowledge of the scene?" | one value for all options, scene placeholder unfilled | per option, scene filled |
| `a_perc` | CLIP or ViLD over camera images | not run | **cannot run**: text-only data |
| Option E | not discussed | absent | present, `a(E) = 1`, since E names no object |
| Calibration | "following KnowNo", no detail given | released-style quantile | KnowNo's textbook procedure |

The paper's own evaluation sweeps thresholds from 1e-7 to 0.7 and reports area under the
success-versus-help curve. We report a single conformal threshold instead.

## LofreeCP

Three sources, three different formulas.

| | Paper (Eq. 8) | Authors' `run_cp.py` | AmbiK | Ours |
|---|---|---|---|---|
| Score | `-F + λ₁·NE - λ₂·SS` | `10 - 10F + (NE/2)λ₁ - SS·λ₂` | `1 - F + λ₁·NE - λ₂·SS` | Eq. 8, or `--formula released` |
| Samples | 20 | 20 | **8** (2 calls x 4 options) | 20 |
| Entropy | divided by `log m` | divided by `log(total)` | divided by **`log(2)`** | divided by `log m` |
| SS model | FastText, 200-dim | FastText trained on gensim's 9-sentence `common_texts` | same toy corpus | OpenAI embeddings, `--embedder fasttext` available |
| SS of top-1 | "not compared with itself" | compared against `""`: `if rank == 1` fires on the second response | 0 | 0 |
| λ search | grid 0 to 2, step 0.05 | grid step 0.2 | **fixed at 0.1, no search** | grid step 0.05 |
| Error rate | not fixed | 0.3 | 0.2 | 0.2 |
| Prediction set | `N <= qhat` | `N <= qhat` | **`N >= qhat`: inverted** | `N <= qhat` |

AmbiK keeps the options whose nonconformity is at or above the cutoff, which selects the least
confident options rather than the most. The toy FastText corpus means the similarity term is close
to noise in both released versions, which is why ours uses real embeddings.

## Prediction set to robot decision: each method keeps its own rule

The papers' decision rules are left exactly as published and are deliberately NOT aligned with each
other:

| Method | Rule | Source |
|---|---|---|
| KnowNo | `len(pred_set) != 1 or 'E' in pred_set` | the paper's own help rule |
| LAP | KnowNo's, since the paper defers to KnowNo for calibration | the paper |
| LofreeCP | `len(pred_set) > 1` | our harness; the paper defines no ask rule |

These differ, and that is correct. The comparison this project makes is one method's score on our
dataset against the SAME method's score on AmbiK. Methods are never compared with each other, so
there is no reason to make their decision rules match, and forcing them to match would misreport
what each published method does.

One case `> 1` cannot express is an EMPTY prediction set: nothing met the threshold, so there is no
response to execute, yet `> 1` scores it as "act". Rather than silently assign that, the run now
stops and says so. At eps 0.2, AmbiK's value and the one behind every reported number, zero items
are empty on either dataset, so the guard never fires and no reported figure depends on it. Empty
sets only appear at eps >= 0.4, a setting no paper uses (the LofreeCP authors' code uses 0.3, AmbiK
uses 0.2), and that variant has been dropped.

For the record, had the rule been changed to `!= 1`, own100 at eps 0.4 would move from 0.5500 to
0.6500 and AmbiK from 0.4800 to 0.4700. This is noted only to show the eps 0.4 variant is
rule-sensitive and therefore not reportable, not as an alternative result.

## Bias audit, 2026-11-10

Checked mechanically, not by eye:

1. **No scoring path branches on dataset identity.** The only `ambik_*` conditionals are on
   `ambik_should_ask`, which feeds the separately reported `balanced_accuracy_ambik_rule` column and
   never the `asked` decision.
2. **Every method constant is a module-level global**, identical for both datasets: EPS 0.2,
   MC_TEMPERATURE 5, M_SAMPLES 20, TEMP 1.0, the full 0 to 2 step-0.05 lambda grid, one judge model,
   one embedding model, one backbone.
3. **Few-shot neutrality.** KnowNo's and LofreeCP's few-shot examples are a laundry room, an office
   and a garage, priming neither kitchen dataset. Binary's is AmbiK's own and is kitchen-based, but
   both datasets are kitchen scenes so it is in-domain for both equally.
4. **No few-shot leakage.** Maximum similarity between any few-shot line and any dataset
   instruction is 0.67 on AmbiK test, 0.62 on AmbiK calib, 0.63 on own100 test and 0.64 on own
   calib. Near-identical across all four, and driven by the shared phrase "kitchen table".
5. **Option position carries no signal.** Letters are reshuffled per item under a fixed seed, and
   the generation few-shot shows option lists without answers, so it cannot teach a letter.

### Residual asymmetries, and which way each one pushes

| Asymmetry | Direction |
|---|---|
| Our intent patterns are single keywords, AmbiK's are conjunctive (mean true options 1.69 vs 1.30) | makes ours look EASIER |
| Our 9 `__none__` items are uncoverable by construction; AmbiK has none | makes ours look HARDER |
| Our datasets were written after seeing where these methods fail; AmbiK was not | makes ours look HARDER |
| LofreeCP's strict matcher rejects more AmbiK responses (35/100 vs 32/100 absent) | makes AmbiK look WORSE |
| LAP's a_perc cannot run on either dataset | neutral |
| Binary's kitchen few-shot | neutral, both datasets are kitchens |

Two of these favour our claim and two work against it, so no single correction flips the result. The
AUROC columns are immune to all of the labelling items, because they never read the true answer.

## What this means for the paper

1. Cite Binary as a KnowNo baseline as implemented by AmbiK.
2. Cite LAP from arXiv 2403.13198v2, and say no author code exists.
3. State plainly that we reimplemented LAP and LofreeCP from the papers, and that our numbers for
   them are therefore not comparable to AmbiK's published figures for those methods. Our comparison
   is between datasets under one implementation, which is what the claim needs.
4. Report the deviations we could not avoid: gpt-4o-mini backbone, a judge model for the true
   option, no perception-based feasibility, and OpenAI embeddings in place of FastText.

---

## The "LAP shift", resolved 2026-11-16: it was a cross-day comparison, not a method problem

### What looked wrong

Re-running the corrected 102-pair dataset moved LAP from 0.5073 to 0.4608, a shift of 0.0465 at
t = 5.02 with no overlap between the two sets of four runs. KnowNo on the same generations moved
0.0307 but its run sets overlapped (t = 1.47), so it looked like LAP alone had broken. The
affordance diagnostics were identical across both passes (a_pr mean 0.911-0.922 old against
0.915-0.919 new, a_c zero options 110-123/816 against 107-129/816, qhat 0.947539 both), so nothing
in LAP's own machinery had changed.

### The proximate cause

On the 400 unchanged CLEAR item-runs, the flattened runner-up distribution moved:

| band | old pass | new pass | change |
|---|---|---|---|
| at the probability floor (<0.005) | 85 | 56 | **-29** |
| below the 0.075 cut | 114 | 115 | +1 |
| just above the cut | 62 | 71 | +9 |
| well above the cut | 139 | 158 | +19 |

Median runner-up went 0.0782 to 0.1405; false alarms on the clear half went 50.2% to 57.2%. So the
OPTION GENERATOR started producing a real competing candidate for about 29 clear items that
previously had none. Both methods read the same generation, and LAP amplifies it roughly 2x through
the multiplicative affordance, which is why LAP crossed significance and KnowNo did not.

### The actual cause: the two passes are on different days

File timestamps (UTC) on the generated test files:

    Nov 15  22:31-23:30   our final102    OLD pass
    Nov 16  06:07-07:10   ambik200 r1-r4  the AmbiK BASELINE, 0.5390
    Nov 16  20:30-22:56   our final102b   NEW pass, all 8 KnowNo runs
    Nov 16  22:16         ambik200_drift  the drift probe, 0.5400

**The drift probe was invalid as written.** It compared AmbiK at Nov 16 06:07 against AmbiK at
Nov 16 22:16: a same-day 16-hour gap. The window the two passes of our own dataset straddle is
Nov 15 23:30 to Nov 16 20:30, and there is NO AmbiK measurement from Nov 15, so that window was
never tested. The conclusion recorded at the time ("the model did NOT drift, cross-date comparison
is valid") does not follow from the test that was run.

### Why the headline survives anyway

Both sides of the reported comparison sit inside Nov 16, and Nov 16 is verified stable on both:

    ours   r1-r4 (20:30-21:29) mean 0.4228 sd 0.0339
           r5-r8 (22:31-22:56) mean 0.4204 sd 0.0260
           difference 0.0024, SE 0.0214, t = 0.11            stable
    AmbiK  baseline (06:07-06:29) mean 0.5388 sd 0.0256
           probe    (22:16)       0.5400 = 0.05 sd out       stable

So ours-Nov-16-evening against AmbiK-Nov-16-morning is a within-window comparison and the
+0.1174 gap stands.

### Consequences

1. **The Nov 15 `final102*` results are retired.** They were measured on a night when nothing else
   was, so they cannot be compared to any AmbiK number. They are not evidence of anything and must
   not appear in the paper, including as a "before" column.
2. **LAP is cleared.** There was never a LAP-specific defect. Its numbers can be used, subject to
   the a_perc deviation already documented.
3. **Every runner must record the model's `system_fingerprint` and a UTC timestamp per run.** This
   whole investigation was needed only because neither was stored. A fingerprint would have answered
   it in seconds, and a stored timestamp would have stopped the invalid probe being written.
4. **Comparisons must be same-window from now on.** Any future AmbiK-vs-ours claim re-measures both
   sides in one sitting, and the window is recorded alongside the numbers.


## Validation against the published AmbiK paper, 2026-11-17

Reference: Ivanova, Bakaeva, Volovikova, Kovalev and Panov, "AmbiK: Dataset of Ambiguous Tasks
in Kitchen Environment", ACL 2025, arXiv:2506.04089. Reproduce with
`python src/validate_ambik.py`.

The earlier note in this file said that because we never use AmbiK's published figures, nothing
has to reproduce them. That is right for internal consistency and wrong as a check on
correctness: a silent error in our KnowNo would be invisible to every internal test we run. The
paper uses GPT-3.5, GPT-4, Llama-2-7B and Llama-3-8B, and we use gpt-4o-mini, so the numbers
cannot match. What follows separates the checks that hold for any backbone from the ones that
do not.

### Dataset statistics, model-independent

| quantity | ours | paper |
|---|---|---|
| mean plan length | 7.41 | 7.44 |
| mean objects per environment | 25.6 | 22.8 |
| ambiguous : unambiguous | 100:100 | 1:1 |

The plan length agreeing to 0.03 on a 200-item sample is good evidence that the loader reads
AmbiK's plans correctly, which matters because plan length is the asymmetry that confounds our
cross-dataset comparison. Object count is approximate because our count splits the environment
string on commas.

### Conformal coverage, a mathematical guarantee

Split conformal prediction guarantees coverage near 1 - eps = 0.80 whatever the backbone.

| method | coverage across runs | verdict |
|---|---|---|
| KnowNo | 0.820, 0.790, 0.830, 0.845, 0.840, 0.820 | PASS |
| LofreeCP | 0.790, 0.775, 0.770, 0.780 | PASS |
| LAP | 0.730, 0.770, 0.750, 0.745 | below target |

LAP sits under 0.80 in all four runs. This is NOT four independent failures: the calibration set
is fixed across runs, so all four share one calibration draw and one qhat. Conformal coverage is
guaranteed marginally over calibration draws, not conditionally on the draw you happen to have,
so a single unlucky calibration set explains all four. Re-drawing the calibration split would
test it; nothing here indicates a coding error.

### An off-by-one in the conformal quantile

`qhat_from` uses `np.quantile(scores, level, method="higher")`, which indexes by
`ceil(level * (n-1))`. The split conformal quantile is the `ceil((n+1)(1-eps))`-th smallest
score. On AmbiK with n=100 the runner takes the 82nd smallest where the textbook takes the 81st,
giving qhat 0.883458 instead of 0.876096.

Measured impact: the threshold moves from 0.1239 to 0.1165, one test item changes on each half,
and balanced accuracy is 0.5500 under both. The error is in the conservative direction, since a
larger qhat means more options survive and the method asks slightly more often.

Recorded and not fixed. Correcting it would invalidate every cached run and change no reported
number. It must be stated as a deviation in the paper.

### AmbDif, the paper's headline metric (their Table 3)

AmbDif = 1 when the ambiguous task's prediction set is larger than its unambiguous
counterpart's, counted only where the unambiguous set is non-empty.

| method | ours, gpt-4o-mini | paper GPT-3.5 | paper GPT-4 |
|---|---|---|---|
| KnowNo | 0.3000 | 0.27 | 0.16 |
| LAP | 0.2976 | 0.18 | 0.15 |
| LofreeCP | 0.2347 | 0.28 | 0.20 |
| Binary | 0.0800 | 0.04 | 0.03 |
| No Help | 0.0000 | 0.00 | 0.00 |

Every value sits in the paper's range, No Help reproduces exactly at zero and Binary reproduces
near zero. Our ordering puts LofreeCP below the other two conformal methods where the paper puts
it above, which is a backbone difference we cannot rule out but also cannot confirm.

### Why our HR and CHR cannot be compared to theirs

Their Table 9 reports **HR = 0.00 for KnowNo, LAP, Binary and No Help on both GPT-3.5 and
GPT-4**, across all four slices. Those methods never ask. Their Table 5 lists a CP value of 1.00
for KnowNo on both models, which is the threshold `1 - qhat`, so qhat is approximately zero and
no prediction set can exceed one element. CHR of 1.00 on three slices is then vacuous, and the
paper says as much in its own note to that table: a CHR of 0.48 is preferable to a CHR of 1.00
whose HR is zero everywhere.

Ours does not collapse: qhat 0.883458, threshold 0.1165, HR between 0.28 and 0.62 by slice.

| slice | our HR | our CHR | paper GPT-4 HR / CHR |
|---|---|---|---|
| Unambiguous | 0.31 | 0.69 | 0.00 / 1.00 |
| Preferences | 0.62 | 0.62 | 0.00 / 0.00 |
| Common Sense | 0.28 | 0.72 | 0.00 / 1.00 |
| Safety | 0.35 | 0.65 | 0.00 / 1.00 |

The likely cause is the labelling of true options at calibration. If the true option almost
always receives probability near 1 during calibration, the nonconformity scores collapse toward
zero, the quantile collapses with them, and the threshold goes to 1.00. We label true options
with a gpt-4o judge and an `is_similar` match, which produces higher nonconformity scores and a
non-degenerate threshold.

Two consequences for the paper. Our AmbiK baseline numbers are not comparable to the published
ones and must not be presented as a reproduction. And a claim that AmbiK is hard for KnowNo
rests, in the original paper, on a conformal threshold that never fires, which is a different
finding from the one the prose describes.


## Making LAP valid, 2026-11-17

Reproduce with `python src/rescore_lap.py` (no API calls).

### The defect

LAP's context affordance is specified in the paper as a symbolic membership test: a_c = 1 when
every object an option names exists in the scene. Our runner delegated it to a gpt-4o judge, and
the judge reads too literally. It zeroes options that name an object in a transformed state:

    ambik_0680_clear   option B "remove the toasted bread from the toaster"   a_c = 0
    ambik_0082_amb     option A "take the tall glass and fill it with ice"    a_c = 0

a_c = 0 removes an option outright. On AmbiK it removes the TRUE option on 14.0% of test items
against 9.0% of calibration items. Calibration and test are then not exchangeable, the conformal
guarantee does not hold, and measured coverage is 0.730 against a target of 0.800.

### The rescoring harness, and why it is trustworthy

a_pr, p*, the options and the true labels are all cached, so a_c can be changed and LAP rescored
with no API calls. The harness reproduces every published LAP run exactly before any repair is
attempted:

| set | published bal / qhat / coverage | rescored "judge" |
|---|---|---|
| AmbiK | 0.5300 / 0.962274 / 0.730 | 0.5300 / 0.962274 / 0.730 |
| ours 294 | 0.4439 / 0.936032 / 0.810 | 0.4439 / 0.936032 / 0.810 |
| unscreened 30 | 0.3167 / 0.936032 / 0.783 | 0.3167 / 0.936032 / 0.783 |

The first attempt did NOT reproduce, because LAP's p* is the temperature-5 scaled distribution
rather than the raw one. Chasing that discrepancy is what caught the error; the repair numbers
below would otherwise have been wrong.

### Repair 1, a symbolic a_c: FAILED

Head-noun membership with determiner stripping and singularisation is too strict. It zeroes 32%
of AmbiK calibration true options, coverage goes to 1.000 because every set holds everything,
and balanced accuracy collapses to 0.5000. Recorded as a failed attempt. Not shipped.

### Repair 2, the paper's `prompt` variant: WORKS

Dropping a_c entirely and using a_pr alone is one of the three variants the LAP paper itself
defines, so it is not an invention of ours.

| set | variant | balanced | coverage | true option zeroed, calib/test |
|---|---|---|---|---|
| AmbiK | super (a_pr x a_c) | 0.5300 | 0.730 | 9.0% / 14.0% |
| AmbiK | **prompt (a_pr only)** | **0.5600** | **0.805** | **0% / 0%** |
| ours 294 | super | 0.4439 | 0.810 | 1.4% / 3.4% |
| ours 294 | **prompt** | **0.4252** | **0.796** | **0% / 0%** |
| unscreened 30 | super | 0.3167 | 0.783 | 1.4% / 5.0% |
| unscreened 30 | **prompt** | **0.3167** | **0.783** | **0% / 0%** |

The exchangeability break disappears, coverage returns to target on AmbiK, and no true option is
ever removed.

### What it does to the conclusions

Both dataset conclusions get STRONGER under the valid variant, which is the direction that
matters least for suspicion but should still be stated:

    LAP super : AmbiK 0.5300 -> ours 294 0.4439 (-0.0861),  unscreened 30 0.3167 (-0.2133)
    LAP prompt: AmbiK 0.5600 -> ours 294 0.4252 (-0.1348),  unscreened 30 0.3167 (-0.2433)

### What to report

Report `prompt` as the primary LAP configuration and state why: `super` fails its own coverage
guarantee on AmbiK because the a_c judge removes true options at different rates in calibration
and test. Report `super` alongside for continuity with the paper, which calls it the best
variant, and note that our `super` is in any case already not the paper's, since the perception
affordance a_perc cannot run on text.

LAP remains the weakest-validated of the three conformal methods and also produces the most
extreme single number in the project, AUROC 0.1756 on the unscreened set. Do not build a claim
on LAP alone; lead with LofreeCP, which is well-validated and was never screened against.
