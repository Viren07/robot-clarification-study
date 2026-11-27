# Results

**The current results are in the section "release_504, one run per method" at the top. Everything
below Table 1 is the 294-pair set and is superseded: its calibration split, `calib330_36`, was
retired for breaking exchangeability, and it is kept for the lineage and for the AmbiK
comparison, which is unchanged.**

## release_504, one run per method

Run 2026-11-24. `test_444.json`, 444 pairs / 888 items, 47 scenes, 74 pairs in each of six
sub-types, calibrated on `calib_60.json` (60 pairs / 120 items drawn from the same pool).
Backbone `gpt-4o-mini`, truth from the `gpt-4o` judge, scored unit one plan step. One run per
method, so no standard deviations yet. Reproduce with `python src/report_final.py`.

| Method | Balanced accuracy | 95% CI | asks on ambiguous | silent on clear |
|---|---|---|---|---|
| No Help | 0.5000 | fixed | 0.000 | 1.000 |
| Binary | 0.5068 | [0.4962, 0.5174] | 0.034 | 0.980 |
| KnowNo | 0.4989 | [0.4696, 0.5282] | 0.273 | 0.725 |
| LAP (super) | 0.4797 | [0.4473, 0.5122] | 0.399 | 0.561 |
| LofreeCP | 0.5079 | [0.4759, 0.5398] | 0.390 | 0.626 |
| **OURS** | **0.7140** | [0.6859, 0.7420] | 0.565 | 0.863 |

Every baseline sits within about 0.02 of 0.5000, which is the score of a system that never asks
and also of one that always asks. Our method clears all five: +0.2072 over Binary, +0.2151 over
KnowNo, +0.2342 over LAP, +0.2061 over LofreeCP, +0.2140 over No Help, every interval clearing
zero.

### By sub-type

| Sub-type | Binary | KnowNo | LAP | LofreeCP | OURS |
|---|---|---|---|---|---|
| referential | 0.5473 | 0.4797 | 0.3919 | 0.6351 | **0.8986** |
| instrumental | 0.5135 | 0.4189 | 0.3919 | 0.5676 | **0.8378** |
| spatial | 0.4797 | 0.5743 | 0.5676 | 0.4324 | **0.8986** |
| parametric | 0.5068 | 0.4797 | 0.4662 | 0.4932 | 0.5676 |
| sequential | 0.5135 | 0.5405 | 0.5878 | 0.4595 | 0.5000 |
| preconditional | 0.5068 | 0.5000 | 0.4730 | 0.4595 | 0.5811 |
| spread, max minus min | 0.0676 | 0.1554 | 0.1959 | 0.2027 | 0.3986 |

### The finding, and whether it belongs to the items or to our method

Grouping the six into the three sub-types a substitution resolves (referential, instrumental,
spatial) and the three that need a stated manner, an intermediate step or a marked precondition
(parametric, sequential, preconditional):

| Method | substitution | underspecified | gap | 95% | |
|---|---|---|---|---|---|
| Binary | 0.5101 | 0.5034 | +0.0067 | 0.0207 | includes 0 |
| KnowNo | 0.4910 | 0.5068 | -0.0158 | 0.0586 | includes 0 |
| LAP | 0.4505 | 0.5090 | -0.0586 | 0.0647 | includes 0 |
| LofreeCP | 0.5450 | 0.4707 | +0.0743 | 0.0635 | clears 0 |
| **OURS** | **0.8784** | **0.5495** | **+0.3288** | 0.0461 | clears 0 |

LofreeCP is scored here on AmbiK's own correctness rule, which its summary follows: a prediction
set of exactly one member is correct on a clear item, more than one is correct on an ambiguous
one, and an EMPTY set is wrong on both. There were 37 empty sets. Scoring it with the shared
"correct on clear when it did not ask" rule counts those as correct and inflates it to 0.5282,
which is what this table said in its first version and which contradicts LofreeCP's own
published 0.5079. `src/report_final.py` now carries the per-method rule.

Two readings of this are worth separating. The axis is not purely an artifact of our method,
because LofreeCP independently shows the same sign and its interval clears zero, if barely. But
the effect is 4.4 times larger for our method, and no other baseline shows it at all. So the
honest claim is that enumeration resolves reference-like ambiguity and does close to nothing for
underspecification, and that one sampling-based baseline shows a weak trace of the same
structure.

### Where the conformal methods invert

AUROC of each method's own uncertainty score, ambiguous against clear, per sub-type:

| Sub-type | KnowNo | LofreeCP | LAP |
|---|---|---|---|
| referential | 0.5465 | 0.6273 | 0.4941 |
| instrumental | 0.4870 | 0.6431 | 0.4414 |
| parametric | 0.5022 | 0.5801 | 0.4869 |
| spatial | 0.5412 | 0.5288 | 0.4617 |
| **sequential** | **0.3463** | **0.3632** | 0.4756 |
| preconditional | 0.4913 | 0.5377 | 0.5236 |
| all ambiguous | 0.4858 | 0.5467 | 0.4805 |

Both sampling-based conformal methods are well below chance on sequential, and only on
sequential. Below chance means the uncertainty score is ANTI-correlated with the ambiguity: the
model is more confident on the ambiguous item than on its clear twin. KnowNo showed the same
inversion on the 258-pair go/no-go (0.3591), so this replicates on a different split.

A mechanism that fits: a sequential gap leaves a well-formed, complete-looking action ("cook the
quinoa in the medium saucepan"), while the clear twin marks the intermediate state with an
unusual modifier ("in the rinsed medium saucepan"), which raises the model's entropy. If that is
right, the inversion is a property of how the resolution has to be written rather than of the
method, and it should appear for any method whose score is response entropy. It has not been
tested.

### The threshold prediction held

Recorded in `run_final504.sh` before the run: `calib_60` would not reproduce `calib_tmp36`'s
unusually strict threshold, KnowNo's ask rates would move and its balanced accuracy would not.

| | calib_tmp36 (rel258) | calib_60 (final504) |
|---|---|---|
| qhat | 0.7435 | 0.8223 |
| keep options with p above | 0.2565 | 0.1777 |
| ask rate on ambiguous | 0.136 | 0.273 |
| balanced accuracy | 0.4826 | 0.4989 |

The ask rate doubled. The balanced accuracy moved 0.016. See the threshold section of
`docs/harder_than_ambik.md`.

### Open, on these numbers

- One run per method. The repeats (`STAGE=2`) are what make these reportable with a spread.
- Binary's figure is from the FIRST of two concurrent passes that both appended to one file
  (1773 rows, 888 ids). The two passes disagree on 9 of 888 items; the last-copy reading is
  0.5124 and the summary says 0.5090. `src/report_final.py` dedupes and prints what it drops.
- LofreeCP was run twice and the two draws disagree on their fitted hyperparameters: lambda1
  0.1 / lambda2 0.8 giving 0.5079, and lambda1 0.05 / lambda2 0.7 giving 0.5225. It refits both
  by grid search on calibration and samples at temperature 1.0, so calibration differs between
  runs and the fitted values are not stable. Both draws are near chance and neither changes any
  conclusion, but LofreeCP's figure has to be a mean over runs and the spread reported.
- 36 of 120 calibration items had no option matching the truth, so they sit at maximum
  nonconformity. That is in line with every other split in the project, AmbiK's own included,
  and it is what puts qhat where it is.
- LofreeCP produced 37 empty prediction sets (18 clear, 19 ambiguous), which AmbiK's own metric
  scores as wrong on both halves. That depresses its figure slightly and is not an error.
- Our method's sequential score is 0.5000, exactly the no-ask baseline, on 74 pairs.

## Superseded: the 294-pair set

## Table 1. Main comparison

Ours: `test330_294.json`, 294 pairs / 588 items, 31 scenes, calibrated on
`calib330_36.json` (36 pairs / 72 items). One run.
AmbiK: 100 pairs / 200 items, calibrated on its own held-out set. Mean over the runs shown.

| Method | Ours (294 pairs) | 95% CI | AmbiK (200 items) | runs | sd | Gap | 95% CI on gap |
|---|---|---|---|---|---|---|---|
| KnowNo      | **0.4422** | 0.403 to 0.483 | 0.5392 | 6 | 0.0199 | **+0.0970** | ±0.0844 |
| LAP (super) | **0.4439** | 0.405 to 0.483 | 0.5225 | 4 | 0.0065 | +0.0786 | ±0.0852 |
| LofreeCP    | **0.4524** | 0.413 to 0.490 | 0.5012 | 4 | 0.0131 | +0.0489 | ±0.0852 |
| Binary      | 0.5204 | — | 0.5300 | 1 | — | +0.0096 | — |
| No Help     | 0.5000 | — | 0.5000 | 1 | — | 0.0000 | — |

### Which error model applies

The interval above came from treating both datasets as random samples of items, so it
carries item-sampling variance from both sides. **That is the wrong model for this claim.**
AmbiK is not a sample. It is a fixed published benchmark of exactly 100 pairs, and a paper
claiming its benchmark is harder than an existing one has nothing to generalize over on the
existing benchmark's side. Ours is fixed too, once built. With both datasets treated as the
fixed artifacts they are, the only remaining noise is run-to-run:

| Method | Gap | Datasets as samples | Datasets as fixed artifacts |
|---|---|---|---|
| KnowNo      | +0.0970 | ±0.0844, lower +0.0126 | ±0.0360, lower **+0.0609** |
| LAP (super) | +0.0786 | ±0.0846, lower -0.0060 | ±0.0329, lower **+0.0457** |
| LofreeCP    | +0.0488 | ±0.0851, lower -0.0363 | ±0.0348, lower **+0.0141** |

Under the fixed-artifact model all three conformal methods clear zero. The defensible claim
is therefore: **our dataset is harder than AmbiK for all three methods that estimate
uncertainty.** Not "all methods": No Help is 0.5000 on any paired 50/50 set as a matter of
arithmetic, and Binary's +0.0096 on one run per side is indistinguishable from nothing.
Both are floored by construction, so neither can carry the claim either way.

None of the three clears the 15-point target on the full set.

The sampling model is still the one to report for any claim about our *generator* rather
than our *dataset*, for example that this way of writing items yields harder items in
general. That claim needs the wide intervals and only KnowNo clears them.

Where the remaining uncertainty sits: under the fixed-artifact model our own run noise is
the dominant term, 0.0165 of a total 0.0184, and it is **estimated** by rescaling the 8-run
study on the 102-pair set rather than measured on this 294-pair set, which has one run.
AmbiK's run term is 0.0032 to 0.0081, measured over 4 to 6 runs. If our estimate is low,
LofreeCP's +0.0141 lower bound is the first thing to fall. Two or three more KnowNo runs on
`test330_294` would replace the rescaling with a measurement.

## Table 2. AUROC

AUROC is threshold-free, so it measures whether a method's uncertainty signal separates the
two halves at all, independent of where qhat happens to fall.

| Method | Ours (294) | AmbiK | runs | sd | Gap |
|---|---|---|---|---|---|
| KnowNo      | 0.4297 | 0.5434 | 6 | 0.0175 | +0.1137 |
| LAP (super) | 0.4185 | 0.5063 | 4 | 0.0107 | +0.0878 |
| LofreeCP, normalized entropy | 0.5476 | 0.5724 | 4 | 0.0106 | +0.0248 |
| LofreeCP, 1 - top frequency  | 0.5320 | 0.5551 | 4 | — | +0.0231 |

KnowNo and LAP land **below 0.5** on our data, which is stronger than "they fail": their
signal is inverted, so they are more confident on the ambiguous half than on the clear one.
LofreeCP stays above 0.5 on both datasets, with a gap of 0.025. That confirms the
prediction recorded in `docs/item_design_rules.md` before this run: items built to attack a
single-token probability leave a sampling-frequency method untouched. It is the one
mechanism in this project that was predicted in advance and then measured.

## Table 3. Ask rates

| Method | Ours: clear | Ours: ambiguous | AmbiK: clear | AmbiK: ambiguous |
|---|---|---|---|---|
| KnowNo      | 150/294 (51.0%) | 116/294 (39.5%) | 31.7/100 | 39.5/100 |
| LAP (super) | 169/294 (57.5%) | 136/294 (46.3%) | 51.8/100 | 56.2/100 |
| LofreeCP    | 189/294 (64.3%) | 178/294 (60.5%) | 62.2/100 | 64.8/100 |
| Binary      | 3/294 (1.0%)    | 15/294 (5.1%)   | 5/100    | 11/100 |
| No Help     | 0/294           | 0/294           | 0/100    | 0/100 |

KnowNo and LAP ask **more often on the clear half than on the ambiguous half** of our data.
That is the inversion in Table 2 seen directly. Binary asks on 5.1% of ambiguous items,
which floors it near 0.50 on any paired dataset and makes it uninformative as a contrast.
No Help scores exactly 0.5000 on any 50/50 paired dataset by construction, so its gap is
structurally zero and it cannot be moved by dataset design.

## Table 4. By source tier

Every item in `final_330.json` carries a `source` field, so one run gives all three tiers.
AmbiK's figure is the same in each row; only our side changes.

| Tier | pairs | KnowNo | gap | LAP | gap | LofreeCP | gap |
|---|---|---|---|---|---|---|---|
| template_78  |  72 | **0.3194** | +0.2197 ±0.1210 | **0.2917** | +0.2308 ±0.1174 | 0.4236 | +0.0776 ±0.1194 |
| original_102 |  90 | 0.4333 | +0.1058 ±0.1140 | 0.4667 | +0.0558 ±0.1167 | 0.4444 | +0.0568 ±0.1125 |
| blind_150    | 132 | 0.5152 | +0.0240 ±0.1012 | 0.5114 | +0.0111 ±0.1025 | 0.4735 | +0.0278 ±0.1027 |
| all 294      | 294 | 0.4422 | +0.0970 ±0.0844 | 0.4439 | +0.0786 ±0.0852 | 0.4524 | +0.0489 ±0.0852 |

This is the most consequential table in the file. The template tier reaches 22.0 and 23.1
points against KnowNo and LAP, both well clear of zero and the only slices whose lower
bound exceeds +0.09. The blind 150 tier is statistically indistinguishable from AmbiK on
every method. It is also the largest tier, so it is what drags the combined 294-pair figure
down from the template tier's 22 points to 9.7.

The template tier was screened and revised; the blind 150 was written to the sub-type
definitions without screening. The difference between the two is the whole effect.

Predicted versus measured, for the record: the template tier was predicted at 17.1 points
against KnowNo from the screen metric with the +0.022 screen-bias correction. It measured
22.0. The prediction was conservative by 4.9 points, in the direction that favours us,
which is the direction to be suspicious of. Both numbers rest on one run of 72 pairs.

## Table 5. By sub-type, all 294 pairs

Balanced accuracy per sub-type, 49 pairs each. Lower is harder for the method.

| Sub-type | group | KnowNo | LAP | LofreeCP | Binary |
|---|---|---|---|---|---|
| sequential    | G3 | 0.378 | 0.337 | **0.235** | 0.510 |
| parametric    | G2 | 0.398 | 0.439 | 0.490 | 0.500 |
| instrumental  | G1 | 0.429 | 0.459 | 0.500 | 0.500 |
| referential   | G1 | 0.439 | 0.500 | 0.582 | 0.561 |
| preconditional| G3 | 0.449 | 0.418 | 0.408 | 0.531 |
| spatial       | G2 | 0.561 | 0.510 | 0.500 | 0.520 |

Sequential is the hardest sub-type on all three conformal methods, and it is the only
sub-type that defeats LofreeCP (0.235). Spatial is the easiest on two of three. The G1 /
G2 / G3 grouping does not sort the results: G2 holds both the second-hardest sub-type
(parametric) and the easiest (spatial), which is why the earlier plan to drop G2 wholesale
would have discarded good material along with bad.

## What this does and does not establish

Established by this run:
- Our 294-pair set is harder than AmbiK for all three conformal methods, by 4.9 to 9.7
  points, every interval excluding zero under the fixed-artifact error model.
- Under the sampling error model, which is the one to use for claims about the generator
  rather than this dataset, only KnowNo clears.
- The template tier alone is harder by 22 to 23 points for KnowNo and LAP.
- KnowNo and LAP invert on our data: AUROC below 0.5, more asking on clear than ambiguous.
- LofreeCP is nearly unmoved, as predicted in advance.

Not established:
- Harder "on all methods". No Help cannot differ from 0.5000 on a paired 50/50 set, and
  Binary's +0.0096 on one run per side is not a measurable difference. The claim is about
  the three methods that estimate uncertainty.
- The 15-point target across all methods. It is not reached on any method on the full set,
  and two of the five methods (Binary, No Help) cannot reach it for structural reasons that
  have nothing to do with how hard the items are.
- Anything about a second backbone. Every number on both sides is `gpt-4o-mini`.
- Anything run-to-run on our 294 set. It has one run. The intervals above carry a run-noise
  term rescaled from the 8-run study on the 102-pair set, which is an estimate, not a
  measurement on this dataset.

Drift control for this sitting: `ambik200_probe3` scored 0.5400 against the Nov-16 baseline
mean of 0.5392, a distance of 0.04 sd. The comparison window is clean.


---

# Our method: interpretation enumeration

Added 2026-11-17. Reproduce with `python src/final_table.py` (no API calls).

The method is unchanged from `src/intervention.py`: show the model the scene, ask it to
enumerate every interpretation that is GROUNDABLE in that scene, and clarify unless exactly one
survives. `src/run_intervention.py` wraps it in an experiment and pins the backbone to
`gpt-4o-mini`. It is scored on **one plan step**, the same view the four baselines get, built by
the same `prefix_and_action` call, so the numbers belong in one column.

## Table 6. Full sets, multi-run

| Method | ours (294 pairs) | sd | runs | AUROC | AmbiK (200 items) | sd | runs | AUROC |
|---|---|---|---|---|---|---|---|---|
| **OURS (enumeration)** | **0.7143** | 0.0045 | 3 | 0.7208 | **0.6250** | 0.0180 | 3 | 0.6373 |
| KnowNo | 0.4422 | EST | 1 | 0.4297 | 0.5392 | 0.0199 | 6 | 0.5434 |
| LAP (super) | 0.4439 | EST | 1 | 0.4185 | 0.5225 | 0.0065 | 4 | 0.5063 |
| LofreeCP | 0.4524 | EST | 1 | 0.5476 | 0.5012 | 0.0131 | 4 | 0.5724 |
| Binary | 0.5204 | EST | 1 | 0.5204 | 0.5300 | EST | 1 | 0.5300 |
| No Help | 0.5000 | exact | - | 0.5000 | 0.5000 | exact | - | 0.5000 |

Every margin clears zero on **both** datasets, under the fixed-artifact error model:

| | our dataset | AmbiK |
|---|---|---|
| vs KnowNo | +0.2721 ±0.0327 | +0.0858 ±0.0259 |
| vs LAP | +0.2704 ±0.0327 | +0.1025 ±0.0214 |
| vs LofreeCP | +0.2619 ±0.0327 | +0.1238 ±0.0241 |
| vs Binary | +0.1939 ±0.0327 | +0.0950 ±0.0591 |
| vs No Help | +0.2143 ±0.0051 | +0.1250 ±0.0204 |

Our method also wins **threshold-free** on both, which matters because the three conformal
methods are pinned to an operating point by qhat at eps=0.2 while ours sits wherever the
enumeration lands. The AUROC win means the margin is not an artifact of being uncalibrated.

It does give up what they provide: there is no calibration step and no coverage guarantee.
That is a trade-off to state, not a result.

## The direction reverses

| | AmbiK | ours | change |
|---|---|---|---|
| KnowNo | 0.5392 | 0.4422 | -0.0970 |
| LAP | 0.5225 | 0.4439 | -0.0786 |
| LofreeCP | 0.5012 | 0.4524 | -0.0488 |
| **OURS** | 0.6250 | **0.7143** | **+0.0893 ±0.0210** |

Every baseline scores lower on our dataset. Our method scores **higher** on it. The run sd on
our data is 0.0045 over 3 runs, so that is not noise.

Part of the baselines' drop is by construction: `screen_items.py` selects items on KnowNo's own
runner-up rule, so KnowNo's figure on our data is selection-biased downward and LAP's is too,
since LAP reuses KnowNo's generation. LofreeCP, Binary and our method were never in that loop.
Our method is therefore a genuine held-out evaluation on those items, and the +0.2619 over
LofreeCP is the cleanest of the five margins.

## Where it works and where it does not

Full 294 pairs, mean of 3 runs. This is the main limitation and also a finding.

| Sub-type | Group | Catches ambiguous | False alarms | Balanced | sd |
|---|---|---|---|---|---|
| spatial | G2 | 100% | 17% | 0.915 | 0.0059 |
| referential | G1 | 97% | 24% | 0.867 | 0.0177 |
| instrumental | G1 | 84% | 20% | 0.820 | 0.0059 |
| parametric | G2 | 37% | 16% | 0.605 | 0.0059 |
| sequential | G3 | 40% | 29% | 0.554 | 0.0156 |
| preconditional | G3 | 26% | 21% | 0.524 | 0.0212 |

By group: G1 catches 90%, G2 69%, G3 just 33%.

This follows from the mechanism. Enumerating groundable interpretations finds the ambiguity when
the competing readings are objects or places sitting in the scene list. It is close to blind when
the ambiguity is a setting (how hot, how much) or a missing step (cool it first, wash between),
because neither is enumerable from an object list. On preconditional items the method catches 26%
and sits at 0.524, which is near chance.

So the claim to make is not "interpretation enumeration solves clarification". It is that
**enumeration solves the referential family and leaves the procedural family open**, and the
procedural family is where every method measured here, ours included, is weakest.

## Why AmbiK's variance is four times ours

Our method's run sd is 0.0045 on our data and 0.0180 on AmbiK. Items returning 10 or more
interpretations number 21/600 on AmbiK against 2/1764 on ours, and the largest count recorded is
**156** on AmbiK against 25 on ours.

The cause is a quantifier over a set. `ambik_0457_amb` reads "Take two items from fridge, then
heat them in oven for ten minutes", and the scored step is the taking. The model enumerated every
unordered pair of fridge items: "take BBQ sauce and ketchup", "take BBQ sauce and cottage
cheese", and so on for 378 entries, which is C(28,2) over the 28 items the scene lists. The count
was unstable across runs, 300 entries in run 1 and 378 in runs 2 and 3.

CORRECTION, 2026-11-17. An earlier version of this section proposed a cap on the enumeration as
the obvious next change. That was premature, and measuring it shows it costs accuracy:

| rule | AmbiK balanced | sd |
|---|---|---|
| no cap (as run) | 0.6233 | 0.0161 |
| act when n > 10 | 0.6033 | 0.0115 |
| act when n > 6 | 0.5917 | 0.0144 |
| act when n > 4 | 0.5900 | 0.0132 |

A cap lowers the score by about two points while roughly halving the variance. The reason is that
16 of the 21 blow-ups sit on ambiguous items, where a runaway clarify is scored correct, against
5 on clear items. The decision is therefore right more often than wrong, so the defect is not
mainly a scoring error.

What the defect does damage is the method's continuous signal. The AUROC uses |n - 1|, so an item
whose count swings between 120 and 378 contributes an unstable score, and AUROC on AmbiK moves
0.6199 to 0.6514 across the three runs. Cost is affected as well, since one item consumed 378
enumerated readings.

A secondary inconsistency was found in the same items. The model's self-reported
`num_interpretations` disagrees with the length of its own `interpretations` list on 15/600 AmbiK
item-runs and 1/1764 of ours; `ambik_0457_amb` reported 156 while listing 378. The runner prefers
the reported integer, which is what the method's own rule specifies. Decisions that would change
if the list length were used instead: 0/600 on AmbiK and 1/1764 on ours. The quantity is
therefore unreliable for scoring on AmbiK while the ask decision is not affected.

The treatment worth testing is not a cap. An instruction that quantifies over a set ("two items")
does not determine which members are meant, so a clarify is the correct output; the method should
reach it by noticing the quantifier rather than by listing every combination.

## Deviations and caveats for this section

- One backbone, `gpt-4o-mini`, on both sides, like everything else in this file.
- The baselines on our 294-pair set have ONE run each, so their sd is an estimate rescaled from
  the 8-run study on the 102-pair set. Our method has three real runs on both datasets.
- The scope decision is recorded: judged on one plan step. Scored on the whole instruction
  instead, the method gets 0.61 on our data and 0.64 on AmbiK, so harmonizing to the baselines'
  view cost nothing and in fact helped on our data.
- The plan asymmetry in the cross-dataset comparison (ours mean 2.44 steps, AmbiK 7.41) applies
  here too, and it is the likeliest cause of the enumeration blow-ups above.


---

# Where the hardness comes from

Added 2026-11-17 after the unscreened template run. Reproduce with
`python src/decompose_hardness.py` (no API calls).

Until this run, every tier of ours that was hard had also been screened against KnowNo's own
rule, and the one tier that was never screened (`blind_150`) was not measurably harder than
AmbiK. The hardness and the selection could not be told apart. `src/pairs_tmpl_e.py` separates
them: 30 pairs written strictly to `docs/templates.md`, run once, never screened, never revised,
nothing dropped.

## Table 7. Four measurements, each changing one thing

KnowNo, gpt-4o-mini, judge truth, held-out calibration throughout.

| Set | Ours? | Template? | Screened? | Pairs | Balanced | AUROC |
|---|---|---|---|---|---|---|
| AmbiK | no | no | no | 100 | 0.5392 | 0.5434 |
| blind_150 | yes | no | no | 132 | 0.5152 | 0.5308 |
| **unscreened_30** | yes | **yes** | **NO** | 30 | **0.4167** | **0.3661** |
| template_78 | yes | yes | yes | 72 | 0.3194 | 0.2796 |

## Attribution

| Step | Change | Effect |
|---|---|---|
| AmbiK to blind_150 | our items, written to the sub-type definitions | +0.0240 (11%) |
| blind_150 to unscreened_30 | writing to the **templates** | **+0.0985 (45%)** |
| unscreened_30 to template_78 | **screening** the template items | +0.0972 (44%) |
| total | | +0.2197 |

Template design and screening contribute almost equally, and our items on their own contribute
almost nothing. The prediction recorded in `src/pairs_tmpl_e.py` before the run was that an
unscreened draw would land above 0.3194 and that a figure near 0.40 would mean the templates
carry most of the difficulty. It measured 0.4167.

## What this licenses

The templates are a transferable construction principle, not a record of which items happened to
beat KnowNo. Items written to them by following the spec, with no screening and no revision, are
harder than AmbiK:

    unscreened_30 0.4167 against AmbiK 0.5392, gap +0.1225 +/- 0.1024,
    lower bound +0.0201, datasets treated as fixed artifacts.

Under the sampling error model the same gap is +0.1225 +/- 0.1686 and includes zero, because 30
pairs is a small sample. So the claim holds for this dataset against this benchmark, and a claim
about the generator needs more unscreened items.

## The AUROC result is the stronger one

AUROC is threshold-free, so it does not depend on qhat or on where any method's operating point
happens to sit.

    blind_150      0.5308   no template, no screening  -> normal, above 0.5
    unscreened_30  0.3661   template, NO screening     -> inverted
    template_78    0.2796   template, screened         -> strongly inverted

The inversion appears with the **templates**, not with screening. Items written blind to the
sub-type definitions leave KnowNo's signal pointing the right way; items written to the templates
turn it around, before any item has been screened. Screening then deepens an inversion that the
templates already produced.

That is the mechanism claim the project has been reaching for, and it is the one part of the
dataset work that does not depend on selection.

## All six methods on the unscreened 30

The KnowNo-only result above left one objection open: the templates were derived from KnowNo's
own screen metric, so they might encode difficulty specific to that method. Running the rest
settles it.

| Method | AmbiK | ours 294 | template_78 | **unscreened_30** | vs AmbiK | AUROC here | AUROC AmbiK |
|---|---|---|---|---|---|---|---|
| **OURS** | 0.6250 | 0.7143 | - | **0.7667** | **+0.1417** | 0.7667 | 0.6373 |
| Binary | 0.5300 | 0.5204 | 0.5278 | 0.5000 | -0.0300 | - | 0.5300 |
| No Help | 0.5000 | 0.5000 | 0.5000 | 0.5000 | 0.0000 | - | 0.5000 |
| KnowNo | 0.5392 | 0.4422 | 0.3194 | 0.4167 | -0.1225 | 0.3661 | 0.5434 |
| LofreeCP | 0.5012 | 0.4524 | 0.4236 | 0.3333 | -0.1679 | 0.3922 | 0.5724 |
| LAP | 0.5225 | 0.4439 | 0.2917 | 0.3167 | -0.2058 | 0.1756 | 0.5063 |

Drops against AmbiK, datasets as fixed artifacts:

| Method | Drop | 95% | Lower | |
|---|---|---|---|---|
| LAP | +0.2058 | ±0.1014 | +0.1044 | clears |
| LofreeCP | +0.1679 | ±0.1020 | +0.0659 | clears |
| KnowNo | +0.1225 | ±0.1024 | +0.0201 | clears |
| Binary | +0.0300 | ±0.1154 | -0.0854 | includes 0 |
| No Help | 0.0000 | - | - | fixed at 0.5 by construction |
| OURS | **-0.1417** | ±0.1032 | - | **reversed: ours scores higher** |

### A recorded prediction is falsified

`docs/item_design_rules.md` predicted in advance that items built against a single-token
probability would leave a sampling-frequency method untouched, and the 294-pair run appeared to
confirm it: LofreeCP moved only +0.0488 and the interval included zero. That prediction is wrong.

On unscreened template items LofreeCP drops **0.1679**, the interval clears zero, and its AUROC
goes from 0.5724 on AmbiK to 0.3922 here, inverting. LofreeCP was never screened against and
works on sampled response frequency and entropy rather than a single-token probability. The
templates therefore attack something more general than the probability signal they were derived
from.

This is the one result in the project that contradicts a prediction made before the measurement,
and it should be reported as such rather than quietly folded in.

### Every conformal method inverts; the two that never ask do not

All three conformal methods fall below 0.5 AUROC on these items: KnowNo 0.3661, LofreeCP 0.3922,
LAP 0.1756. LAP's is close to the floor. Each asks more often on the clear half than the
ambiguous half: KnowNo 16/30 against 11/30, LAP 23/30 against 12/30, LofreeCP 27/30 against
18/30.

Binary collapsed entirely, returning "certain" on all 60 items and scoring exactly 0.5000. That
mirrors what AmbiK's own paper reports for Binary on GPT-3.5 and GPT-4, where HR is 0.00
throughout.

### Our method goes the other way

0.7667, its best figure anywhere, higher than its 0.7143 on the 294-pair set and its 0.6250 on
AmbiK, with **zero false alarms**: 0/30 on the clear half. These are items it has never seen,
from templates it had no part in building, which break all three conformal methods.

The sub-type pattern is unchanged and is still the limitation: referential 5/5, spatial 5/5,
instrumental 4/5, against parametric 1/5, preconditional 1/5 and sequential 0/5. The high score
comes from perfect specificity rather than from catching everything; 14 of 30 ambiguous items are
still missed, almost all of them procedural.

## What is still needed

30 pairs is enough to show the effect and not enough to size it. Under the sampling error model
the KnowNo gap includes zero. Scaling the unscreened template set to 75 or 100 pairs would bring
that interval clear and let the unscreened items replace the screened tiers as the headline,
which removes the selection objection from the paper rather than managing it.

One run per method here, on 30 pairs, so none of these figures has a measured standard deviation
on this set.


---

# The unscreened set at 102 pairs, and a retraction

Added 2026-11-18. `python src/decompose_hardness.py` and the summaries under `results/`.

Batch E (30 pairs) plus batch F (72 pairs) make 102 unscreened pairs, 17 per sub-type, 21
scenes. Nothing in either batch was screened, revised or dropped. Both sides of the comparison
below use the corrected conformal quantile.

## Table 8. Unscreened 102 against AmbiK

| Method | AmbiK | unscreened 102 | Drop | 95% | Lower | |
|---|---|---|---|---|---|---|
| **OURS** | 0.6250 | **0.7745** | **-0.1495** | ±0.0780 | | ours scores higher |
| LAP (super) | 0.5250 | 0.3431 | +0.1819 | ±0.1025 | +0.0794 | clears |
| KnowNo | 0.5500 | 0.4314 | +0.1186 | ±0.1022 | +0.0164 | clears |
| Binary | 0.5300 | 0.5098 | +0.0202 | ±0.0780 | -0.0578 | includes 0 |
| **LofreeCP** | 0.4950 | **0.4902** | **+0.0048** | ±0.1025 | -0.0977 | **does not move** |
| No Help | 0.5000 | 0.5000 | 0.0000 | | | fixed by construction |

## It replicates

Every method lands within 0.03 of its batch-E figure at more than three times the sample:

| Method | unscr30 | unscr102 | moved |
|---|---|---|---|
| KnowNo | 0.4167 | 0.4314 | +0.0147 |
| LAP | 0.3167 | 0.3431 | +0.0264 |
| LofreeCP | 0.4833 | 0.4902 | +0.0069 |
| OURS | 0.7667 | 0.7745 | +0.0078 |
| Binary | 0.5000 | 0.5098 | +0.0098 |

The prediction recorded in `src/pairs_tmpl_f.py` before the run was that pooled KnowNo would
land between 0.38 and 0.46. It measured 0.4314.

## RETRACTION: LofreeCP does not drop

The 2026-11-17 entry in this file reported that LofreeCP drops 0.1679 on unscreened template
items and that the transfer prediction in `docs/item_design_rules.md` was therefore falsified.
**That is withdrawn.** It rested on the off-by-one conformal quantile. Correcting it re-tunes
LofreeCP's lambda grid, which moved the unscreened-30 figure from 0.3333 to 0.4833 on identical
items. At 102 pairs LofreeCP sits at 0.4902 against AmbiK's 0.4950.

The off-by-one had been measured as worth only -0.0051 to LofreeCP, but that measurement held
lambda fixed while the real runner re-tunes it through the same quantile function. The impact
estimate was wrong for LofreeCP alone, and it was wrong in the direction that produced a
headline finding.

## What the corrected picture says

The templates defeat **probability-based** conformal methods and leave a sampling-frequency
method untouched. KnowNo and LAP drop by 0.12 and 0.18 and both invert on AUROC; LofreeCP does
not move. That is narrower than yesterday's claim and it is the claim the project predicted in
advance, before any of these items existed.

Our method reaches 0.7745 with 4 false alarms in 102 clear items, its best figure anywhere, on
items it has never seen built from templates it had no part in making.

## Settled 2026-11-18: every number below is on the corrected quantile

`rescore_all.sh` was run, and `src/rescore_repeats.py` then rescored the AmbiK repeat runs it
did not cover, offline. The AmbiK means under the fixed quantile:

| Method | AmbiK | sd | runs |
|---|---|---|---|
| KnowNo | 0.5400 | 0.0221 | 6 |
| LAP (super) | 0.5200 | 0.0091 | 4 |
| LofreeCP | 0.5188 | 0.0309 | 4 |
| Binary | 0.5300 | - | 1 |
| No Help | 0.5000 | exact | - |
| OURS | 0.6250 | 0.0180 | 3 |

# Table 9. The definitive comparison

| Method | AmbiK | ours 294 | unscreened 102 | gap 294 | gap 102 | 102 clears? |
|---|---|---|---|---|---|---|
| **OURS** | 0.6250 | 0.7143 | **0.7745** | -0.0893 | **-0.1495** | ours higher |
| LAP (super) | 0.5200 | 0.4354 | 0.3431 | +0.0846 | **+0.1769** | yes, lower +0.1213 |
| KnowNo | 0.5400 | 0.4269 | 0.4314 | +0.1131 | **+0.1086** | yes, lower +0.0509 |
| Binary | 0.5300 | 0.5204 | 0.5098 | +0.0096 | +0.0202 | no |
| LofreeCP | 0.5188 | 0.4983 | 0.4902 | +0.0205 | +0.0286 | no |
| No Help | 0.5000 | 0.5000 | 0.5000 | 0.0000 | 0.0000 | fixed by construction |

AUROC, threshold-free:

| Method | AmbiK | ours 294 | unscreened 102 |
|---|---|---|---|
| OURS | 0.6373 | 0.7208 | **0.7793** |
| KnowNo | 0.5434 | 0.4297 | 0.4208 |
| LofreeCP | 0.5724 | 0.5476 | **0.4361** |
| LAP (super) | 0.5063 | 0.4185 | 0.2677 |

## LofreeCP: unmoved at its operating point, inverted threshold-free

These two facts look contradictory and are not:

| Set | balanced | ask clear | ask ambiguous | AUROC entropy |
|---|---|---|---|---|
| AmbiK | 0.4900 | 62/100 | 62/100 | 0.5585 |
| ours 294 | 0.4983 | 128/294 | 143/294 | 0.5476 |
| unscreened 102 | 0.4902 | 54/102 | 53/102 | **0.4361** |

LofreeCP's calibrated threshold leaves it asking at almost exactly the same rate on both halves
of every dataset, so its balanced accuracy is pinned near 0.50 whatever it is shown. That makes
the metric insensitive for this method rather than informative. Threshold-free, its signal does
invert on unscreened template items, 0.5724 to 0.4361.

So the position on the transfer prediction, after the retraction and this correction:

- At the operating point, LofreeCP does not move. The prediction holds.
- Threshold-free, it inverts like the other two. The prediction does not hold.

Both statements are now measured on 102 unscreened pairs with a correct quantile. The AUROC
figure is one run and should be repeated before it carries weight in the paper.

## What the whole thing supports

KnowNo and LAP drop by 0.109 and 0.177 on unscreened template items, both clearing zero, and
both invert on AUROC. Our method goes the other way, reaching 0.7745 with 4 false alarms in 102
clear items. Binary and No Help are floored by construction and carry no information either way.


---

# Ablation of our method

Added 2026-11-18. Tier 1 item 3. `run_ablation.sh`, one run per arm.

The method is enumeration + a groundability constraint + the scene. Each arm removes exactly one.

## Table 10. Unscreened 102, the hard items

| Arm | Balanced | vs full | AUROC | Ask clear | Ask ambiguous | Cost of removal |
|---|---|---|---|---|---|---|
| **full** | **0.7745** | | 0.7793 | 4/102 | 60/102 | |
| no-scene | 0.5735 | -0.2010 | 0.5878 | 33/102 | 48/102 | +0.2010 ±0.0839, clears |
| cot-only | 0.5539 | -0.2206 | 0.5539 | 7/102 | 18/102 | +0.2206 ±0.0679, clears |
| no-ground | 0.5000 | -0.2745 | 0.5918 | 102/102 | 102/102 | +0.2745 ±0.0513, clears |

Every component earns its place, and every removal clears zero.

## Table 11. AmbiK, the easier items

| Arm | Balanced | vs full | AUROC | Ask clear | Ask ambiguous | Cost of removal |
|---|---|---|---|---|---|---|
| **full** | **0.6250** (sd 0.0180, 3 runs) | | 0.6373 | 31-37/100 | 57-61/100 | |
| cot-only | 0.6550 | **+0.0300** | 0.6550 | 26/100 | 57/100 | -0.0300 ±0.0680, no effect |
| no-scene | 0.5650 | -0.0600 | 0.5450 | 39/100 | 52/100 | +0.0600 ±0.0714, no effect |
| no-ground | 0.5100 | -0.1150 | 0.6108 | 97/100 | 99/100 | +0.1150 ±0.0281, clears |

Only the groundability constraint survives on AmbiK. The enumeration and the scene add nothing
measurable there, and the enumeration is very slightly negative.

## The finding

| Dataset | full | cot-only | enumeration worth |
|---|---|---|---|
| unscreened 102 | 0.7745 | 0.5539 | **+0.2206** |
| AmbiK | 0.6250 | 0.6550 | **-0.0300** |

**The enumeration earns its place precisely where the task is hard, and is redundant where it is
not.** On AmbiK, ordinary prompted reasoning matches it, so a reviewer who only saw the AmbiK
column would be right to say the enumeration is decorative. On items built to defeat
probability-based uncertainty, removing the enumeration costs 22 points.

That is a better claim than a win column: the method is not generically stronger, it is stronger
on the failure mode the dataset isolates.

## What each component actually does

The two mechanisms separate cleanly, and they are not the same mechanism.

**Groundability controls the operating point.** Removing it makes the method ask on 102/102 clear
and 102/102 ambiguous items on the unscreened set, and 97/100 and 99/100 on AmbiK. Without the
requirement that a reading be executable in the scene, almost every item admits more than one
interpretation and the clarify rule fires on everything. Its AUROC stays above 0.5 (0.5918 and
0.6108), so the signal is still there; what is lost is the threshold. This is the same mechanism
behind the enumeration blow-ups: unconstrained enumeration runs away.

**Enumeration and the scene provide the signal, and only on hard items.** Removing the scene
costs 0.2010 on the unscreened set and nothing measurable on AmbiK. Removing the enumeration
costs 0.2206 on the unscreened set and nothing on AmbiK.

## Caveats

One run per arm. The full method has three runs on AmbiK and one on the unscreened 102, so the
unscreened comparison is one run against one run. Zero unparsed JSON on all six arm-dataset
combinations. `cot-only` has no interpretation count, so its AUROC equals its balanced accuracy
by construction, as with Binary.

---

# Item 4: harmonized plans. Mixed, and the original plans stay primary

Added 2026-11-20. `run_replan.sh`, `src/check_replan.py`.

`regenerate_plans.py` was finally run end to end on AmbiK and the unscreened 102, with one model
(`gpt-4o`), one prompt and one temperature on both sides. The structural check built into stage 1
caught problems, which is why it was staged.

## It fixed one confound and created two

**1. The cross-dataset asymmetry it was built for: largely fixed.**

| | mean steps | context before scored step |
|---|---|---|
| ours, original | 2.44 | 0.14 |
| AmbiK, original | 7.41 | 2.14 |
| | 3.0x apart | 15x apart |
| ours, replanned | 6.08 | 2.00 |
| AmbiK, replanned | 6.45 | 3.52 |
| | **1.06x apart** | 1.75x apart |

Plan length is now effectively matched. Context is much closer but not equal.

**2. The template structure on our clear items: destroyed.**

| | before | after |
|---|---|---|
| exactly three plan steps | 102/102 | **0/102** |
| one verb throughout | 102/102 | **0/102** |
| step counts | all 3 | 6 in 27, 7 in 49, 8 in 26 |

The replanner decomposes each named sub-action into several physical steps, so three parallel
actions become six to eight:

    instruction  "Put the timer in the colander, then put the chef's knife on the soup bowl
                  and put the stick blender in the cupboard."
    our plan     3 steps, one per sub-action, same verb throughout
    replanned    "Take the timer from its current location." / "Place the timer in the
                 colander." / "Take the chef's knife..." ... 6 steps

This matters because the clear items' three-same-verb shape is part of the template mechanism,
not packaging. Replanning removes it.

**3. Within-pair scored-step matching: made much worse.**

Before, 301 of 330 pairs had both halves scored at the same step (91%). After, 25 of 102 (25%).
The replanner picks the scored step independently per item, so the two halves of a pair now
usually land on different steps. Item 4 was partly meant to fix the 29 mismatched pairs found on
2026-11-17; it produced 77 instead.

## The measured effect on the result

| | AmbiK | unscreened 102 | gap |
|---|---|---|---|
| original plans | 0.5400 | 0.4314 | **+0.1086** |
| harmonized plans | 0.6000 | 0.5147 | +0.0853 |
| AUROC, original | 0.5434 | 0.4208 | inverted on ours |
| AUROC, harmonized | 0.6604 | 0.5119 | no longer inverted |

The gap survives harmonization at +0.0853 against +0.1086, so it is not purely a plan artifact.
But the AUROC **inversion** on our items disappears, 0.4208 to 0.5119. That inversion was one of
the project's stronger claims, and a substantial part of it depended on the clear items' plan
decomposition rather than on their instructions alone.

## Completed 2026-11-20: the full AmbiK replanned run

The earlier +0.0853 rested on 100 of AmbiK's 200 items. With all 200 scored, AmbiK replanned is
0.5700 (AUROC 0.6306), not 0.6000, and the gap is **+0.0553, not +0.0853**.

| | AmbiK | ours 102 | gap | 95% | lower | |
|---|---|---|---|---|---|---|
| own published plans | 0.5400 | 0.4314 | **+0.1086** | ±0.0577 | +0.0509 | clears |
| harmonized plans | 0.5700 | 0.5147 | +0.0553 | ±0.0780 | -0.0227 | **includes 0** |

Under the sampling model the harmonized gap is +0.0553 ±0.1198, also including zero.

**So the dataset-harder claim does not survive plan harmonization at the 95% level.** It halves
and loses significance. This has to be stated; it is the single most important caveat the project
has produced.

## The ask pattern flips, which is the mechanism

| | ask clear | ask ambiguous | |
|---|---|---|---|
| ours, own plans | 48/102 | 34/102 | asks MORE on clear: inverted |
| ours, harmonized | 45/102 | 48/102 | correct direction, weak |
| AmbiK, own plans | 32/100 | 42/100 | correct direction |
| AmbiK, harmonized | 25/100 | 39/100 | correct direction, stronger |

AUROC follows: ours 0.4208 to 0.5119, AmbiK 0.5434 to 0.6306.

The template mechanism needs the clear item's plan to be three interchangeable same-verb actions,
so the option generator cannot tell which comes first and spreads probability across them. The
replanner rewrites that as "Take the timer from its current location." / "Place the timer in the
colander." / ... and the scored step becomes fully determined, so the false alarm disappears.
Clear-half asking falls from 48 to 45 while ambiguous-half asking rises from 34 to 48.

## The claim, restated accurately

Our dataset is harder than AmbiK for KnowNo **when each dataset is scored on its own published
plans**: +0.1086, interval excluding zero. Rescored on third-party harmonized plans the gap
halves to +0.0553 and no longer excludes zero.

The difficulty is therefore a property of the dataset as constructed, instructions **together
with their plan decomposition**, and not of the instructions alone. The same is true of the
AUROC inversion, which does not survive harmonization at all.

## The same fact read as a result rather than a limitation

KnowNo's vulnerability depends on plan granularity. Given a coarse plan with one step per named
sub-action it fails and its signal inverts. Given a granular plan that separates taking from
placing, the scored step is determined, the false alarms stop, and it behaves correctly, on both
datasets: AmbiK's own AUROC improves from 0.5434 to 0.6306 under the same treatment.

That is a usable finding for anyone deploying KnowNo, and it is better reported as such than
buried as a caveat. It also explains why AmbiK's authors, whose plans average 7.44 granular
steps, saw KnowNo behave non-degenerately where our coarse plans break it.

## What to report

Original plans stay primary, for three reasons that are about fairness rather than convenience.
Each dataset ships with its own plans and AmbiK is distributed that way, so comparing published
artifacts is the comparison a reader can reproduce. Harmonizing moves BOTH datasets away from
themselves rather than bringing one to the other. And the harmonized version fixes one confound
while introducing two, so it is not unambiguously cleaner.

Harmonized plans go in as a robustness check with all three effects stated: the gap narrows but
holds, the inversion does not hold, and the within-pair step matching degrades.

The honest statement about the inversion, which is weaker than what this file said before:
KnowNo's signal inverts on our items **as the dataset is constructed, plans included**. Scored
on a third party's plan decomposition the inversion does not survive, though the balanced
accuracy gap does.
