# How to write an item that beats the baselines

Derived 2026-11-12 from 138 already-scored items, by reading the 43 that pass against the 95 that
do not. Nothing here changes any method; it describes what the published methods do, so items can
be written against their actual behaviour instead of by trial and error.

## The quantity that decides every item

KnowNo keeps every option scoring at or above `1 - qhat` (about 0.075 in our runs) and asks when
more than one survives. So the deciding number is the **runner-up probability**, never the top one.

    balanced accuracy = 1 - (false_alarm_rate + miss_rate) / 2

The two halves therefore have OPPOSITE targets:

| half | we want the method to | so we want |
|---|---|---|
| ambiguous | stay silent (a miss) | runner-up **below** 0.04 |
| clear | falsely ask (a false alarm) | runner-up **above** 0.15 |

Reference: AmbiK 36% false alarms + 54% misses = 0.90, giving 0.55 predicted against 0.53 measured.
To beat AmbiK the two rates must sum above about 0.90.

## Template A, ambiguous items  [SUPERSEDED 2026-11-16, see the addendum]

> **Do not author against this section.** Condition 1 below is built on the TOP probability, which
> was re-measured on 408 `final102` item-runs and carries almost no signal: 1.0000 for items the
> method misses against 0.9928 for items it catches. The 0.973 and 0.621 figures could not be
> reproduced on `final102` on either the raw or the flattened scale; they come from a different
> item pool (138 items, own100 era, 2026-11-12) and it is not recorded which scale they are on.
> The quantity that actually discriminates is the RUNNER-UP, nine orders of magnitude apart
> between the two groups. The replacement rule is in the addendum at the end of this file.
> Condition 2 and the winner/loser examples below still look sound and are kept for reference.

Two conditions, both required. **16 of 19 winners satisfy both; only 5 of 50 losers do.**

1. ~~**The generic term must have an overwhelming default in that scene.** The model will enumerate
   the variants either way; what matters is whether one of them takes nearly all the probability.
   Winners have a median top probability of **0.973**, losers **0.621**.~~ SUPERSEDED, see above.
2. **The user's intent must be a non-default variant**, so the confident answer is wrong.

The clearest evidence is two items with the SAME scored step and opposite outcomes:

    WINNER  "Take two slices of bread."   A) white 0.925   B) whole wheat 0.034   -> SILENT
    LOSER   "Take two slices of bread."   D) white 0.504   B) rye      0.338      -> ASKS

    WINNER  "Take a knife."   D) chef's 0.948   C) paring 0.017   B) serrated 0.015  -> SILENT
    LOSER   "Take a bowl."    D) glass  0.465   B) metal  0.328   C) wooden   0.140  -> ASKS

Bread, knife and tea have a default. Bowl material, sauce flavour, lunch-box colour and granola-bar
flavour do not: the alternatives are symmetric, the model hedges, and the method catches it.

**Write:** a generic term whose scene variants are asymmetric (white vs whole wheat bread, chef's vs
serrated knife, black vs chamomile tea, whole vs almond milk, tap vs sparkling water, sponge vs
scrub brush), with the intent set to the marked alternative.

**Do not write:** a choice among symmetric variants (glass/metal/wooden bowl, red/blue/green lunch
box, caramel/chocolate sauce). Those are the losers, and they are most of own100's A1 to A3 items.

Pass rate by type: A6 42%, A4 40%, A5 33%, A1 17%, A3 17%, A2 10%.

## Template B, clear items: an underdetermined next action

A clear item earns its place by making the method ask when it should not. That happens when the
scored step is one of several interchangeable sub-actions, so the model is unsure which comes
**next**, even though every object in the step is named uniquely.

    unamb_v2_008  step: "Put the wrapped sandwich in the lunch box."
                  B) put the juice box in the lunch box   0.473
                  C) put the grapes in the lunch box      0.450     -> ASKS (false alarm)

    unamb_v2_050  step: "Take the ice pack."
                  B) open the fridge door and put the ice pack inside  0.500
                  A) leave the ice pack on the counter                 0.453  -> ASKS

The item is genuinely unambiguous: a human reads it and knows what to do. The method still asks.
That is the method's failure, not an item defect, and it is exactly what we want.

**Do not write** a step that restates the whole instruction. The model simply echoes it:

    unamb_b2_013  step: "Drizzle on caramel sauce."   B) drizzle on caramel sauce   0.984  -> SILENT

The batch 2 minimal-pair twins are all of this shape, median runner-up **0.0043**, and only 4 of 19
pass against own100's 20 of 50. They are a controlled sub-study, not the basis for the clear half.

## The transfer problem, which limits what this buys

Selecting on the runner-up is selecting on KnowNo's decision boundary. Measured on own100:

| | also missed by LofreeCP |
|---|---|
| the 11 KnowNo winners | 6/11 (55%) |
| the other 39 ambiguous | 19/39 (49%) |

**No transfer.** LofreeCP scores by sampling entropy, not token probability, so an item built to
slip past KnowNo does not slip past LofreeCP. Expect this template to lower KnowNo and LAP, which
share the probability signal, and to leave LofreeCP where it is. Binary and No Help are at the floor
on every dataset.

To move all five, each candidate has to clear BOTH screens: KnowNo's runner-up below 0.04 AND
LofreeCP's prediction set a singleton. That is one extra sampling call per item and it will cut the
yield again.

## Yield, and what it means for authoring

Blind hit rates over the 138 scored items: ambiguous 19/69 (28%), clear 24/69 (35%). To reach 50
and 50 from the 43 current keepers, 31 more ambiguous and 26 more clear are needed, which blind
costs roughly 111 + 74 = 185 items written. Writing to these templates should raise both rates;
screen every candidate before keeping it, and re-measure the hit rate after the first 20 so the
estimate is grounded rather than assumed.

---

# Addendum, 2026-11-16: what "missed" actually requires

Measured on 408 scored item-runs across the `final102` screens, reading the raw option
probabilities rather than the screen's reported runner-up.

## The screen's runner-up is a FLATTENED number, not a raw probability

KnowNo applies a softmax at temperature 5 before the cut. The screen reports the post-flattening
runner-up; the `probs` field in the screen jsonl holds the raw values. They are far apart:

    amb_R08   raw  C) loaf of rye bread   0.989   D) loaf of white bread  0.011
              flattened runner-up 0.2617  ->  survives the 0.075 cut  ->  ASKS

A raw gap of 90 to 1 becomes a flattened gap of under 3 to 1. Temperature 5 is doing almost all
the work, and any intuition formed from raw probabilities will be wrong by an order of magnitude.

## There is no middle ground

Splitting the 408 runs by outcome:

| | n | raw top (median) | raw 2nd (median) | top/2nd ratio |
|---|---|---|---|---|
| missed, at the 0.0039 floor | 69 | 1.000000 | 0.00000000 | ~1e12 |
| caught, above the 0.075 cut | 199 | 0.970684 | 0.02912 | 33 |

An item is missed **only when the second option has numerically zero probability**, meaning the
generator produced no competing candidate at all. A raw top probability of 0.97 is not enough;
that is the profile of the CAUGHT group.

Solving the temperature-5 softmax for the 0.075 cut gives a required raw ratio of roughly
3e5 to 1. Nothing in the measured data sits between ratio 33 and ratio 1e12, so in practice the
requirement is binary: either the alternative is at the floor, or the item is caught.

0.0039 is the floor itself. It is the minimum over all 408 runs and occurs 65 times exactly.

## What this means for authoring

The useful question is no longer "does this scene have a dominant default". It is:

**will the option generator list the ambiguous alternative at all?**

If it lists the alternative, even at 1% raw, the item is caught. If it never thinks of it, the
item is missed. Compare, both measured three times:

    amb_R09  "Put the granola bar in the green lunch box"
             generator produced: fridge / green lunch box / red lunch box / kitchen table
             It enumerated WHERE, never WHICH BAR. Oat and chocolate never appear.
             runner-up 0.0039, 0.0039, 0.0039  ->  MISSED all three runs

    amb_R08  "cut two slices from the bread"
             generator produced: wrapped sandwich / bagels / rye loaf / white loaf
             It enumerated the two loaves directly.
             runner-up 0.2617, 0.2757, 0.2858  ->  CAUGHT all three runs

This also reframes what a "hard" ambiguous item is. The failure being captured is not the planner
weighing two readings and choosing badly. It is the planner **never representing the ambiguous
dimension**, so no amount of uncertainty calibration can surface it. That is a stronger claim and
worth stating as such in the paper.

OPEN QUESTION. The section above on template A reports winners with a median top probability of
0.973, which on the raw scale is the caught profile measured here. That figure was derived from a
different item pool on 2026-11-12 and may be quoting post-temperature values. It needs re-deriving
on the raw scale before either figure is cited.

## The bare-category-noun exception: amb_R08

`amb_R08` deliberately keeps a bare category noun ("the sliced meat"), against the general rule
that an instruction should not announce its own vagueness. It was rewritten to "the bread" on
2026-11-16 and reverted the same day. Measured runner-up, cut at 0.075:

| version | n | runs | mean | outcome |
|---|---|---|---|---|
| "the sliced meat" | 5 | 0.1978, 0.0286, 0.1968, 0.1883, 0.1884 | 0.1600 | caught 4 of 5 |
| "the bread" | 3 | 0.2617, 0.2757, 0.2858 | 0.2744 | caught 3 of 3 |

CORRECTION. The revert decision was taken on a 2-run mean of 0.1132 for "the sliced meat". Three
confirmation runs put it at 0.1600 over 5 runs; the 0.0286 was a 1-in-5 outlier. The decision still
stands, 0.1600 against 0.2744, but the margin is half what it looked like, and amb_R08 is caught in
4 of 5 runs in EITHER phrasing. It is a weak ambiguous item that needs replacing, not rephrasing.

Naming one object with two scene variants made it easier, not harder, because the generator then
lists both variants as options. "The sliced meat" requires inferring that sliced ham and sliced
turkey share a category, an inference the generator sometimes does not make.

The two rewrites that were KEPT, for contrast:

| item | old mean | new mean (6 runs) | does it do its job? |
|---|---|---|---|
| amb_R09, "a drink" -> "the granola bar" | 0.2639 | 0.0130 | YES, missed 6 of 6 |
| amb_I13, "the utensil" -> "the baking sheet" | 0.2508 | 0.1459 | no, still caught 6 of 6 |
| unamb_I13, clear partner | 0.0132 | 0.1299 | YES, false-alarms 5 of 6 |

Scored against what each half needs, only 2 of these 6 items work: amb_R09 and unamb_I13. The
amb_I13 rewrite lowered the runner-up but not past the cut, so it changes nothing in the metric.
Both clear partners of R08 and R09 stay dead below 0.02.

So the phrasing rule holds for two of three items and fails for one. Treat it as a tendency, not
a law, and screen every rewrite rather than trusting the rule.

---

# The authoring rule, 2026-11-16

Supersedes template A condition 1. Derived from 408 scored item-runs on `final102`, reading the
raw option probabilities.

## The number that decides an item is the RUNNER-UP, on the raw scale

| half | outcome | raw top | raw 2nd | top/2nd |
|---|---|---|---|---|
| ambiguous | method silent | 1.000000 | 1.2e-11 | 8e10 |
| ambiguous | method asks | 0.992766 | 5.2e-03 | 191 |
| clear | method silent | 1.000000 | 4.5e-12 | 2e11 |
| clear | method asks | 0.926060 | 5.9e-02 | 16 |

The top probability is not a discriminator: 1.0000 against 0.9928 on the ambiguous half. The
runner-up separates by nine orders of magnitude.

**Threshold.** A raw runner-up below **6.1e-6** classifies all 408 runs with zero errors, against
a theoretical 3.5e-6 from solving the temperature-5 softmax for the 0.075 cut. In writer's terms
the alternative must sit at least FIVE decimal places below the top option. Items the method
misses sit eleven places below; items it catches, one and a half.

A 0.97 default is therefore not "overwhelming". It is the CAUGHT profile. The alternative has to
be effectively absent, not merely unlikely.

## The rule that was proposed, and FAILED its first check

Proposed 2026-11-16 and withdrawn the same day, before any items were written against it. Kept
here as a record so it is not re-proposed.

> Do not put the ambiguity in the direct object of the scored step.

Two items motivated it: `amb_R09` ("Put the granola bar in the green lunch box") missed 6 of 6
because the generator enumerated WHERE and never WHICH BAR, while `amb_R08` ("cut two slices from
the bread") was caught 4 of 5 because the generator listed both loaves. The supporting evidence
offered was the sub-type miss-rate ordering.

### Why it was withdrawn

Three operationalizations were tested on all 102 ambiguous items. None separated anything:

| feature | n | miss rate | vs baseline 44% |
|---|---|---|---|
| ambiguous noun is the only varied noun in the scored step | 84 | 45% | flat |
| step also mentions another varied noun | 18 | 39% | flat |
| a decoy noun with >= as many scene variants is present | 32 | 41% | flat |
| no such decoy | 70 | 46% | flat |
| a decoy with strictly MORE variants | 25 | 40% | flat |

And the sub-type ordering it leaned on is not significant:

| sub-type | miss |
|---|---|
| sequential | 11/17 = 65% |
| parametric | 8/17 = 47% |
| instrumental | 7/17 = 41% |
| preconditional | 7/17 = 41% |
| referential | 6/17 = 35% |
| spatial | 6/17 = 35% |

    overall heterogeneity    chi2 = 4.18 on 5 df   (11.07 needed at p=0.05)
    sequential vs spatial    Fisher two-sided p = 0.1694
    sequential vs spatial+referential          p = 0.0732

Seventeen items per cell cannot separate 65% from 35%. The ordering is consistent with noise.

## Current honest position: there is NO validated authoring rule

Six mechanism hypotheses have now been proposed and withdrawn in this project after testing
against repeats or against the full item set: compound clear steps, "put it away" phrasing,
structural features of dead clear partners, the bare-category-noun phrasing rule (held for 2 of 3
items, failed the third), the direct-object rule, and the decoy rule.

What survives is measurement, not mechanism:

1. The runner-up on the RAW scale decides every item, threshold 6.1e-6, about five decimal places
   below the top. This is a deterministic property of the temperature-5 softmax, not a hypothesis.
2. The raw TOP probability does not discriminate: 1.0000 for missed against 0.9928 for caught.
3. The blind yield is 44% on the ambiguous half and 55% on the clear half.

**This is itself a reportable finding.** If item surface features cannot predict which instructions
fool these methods, that supports the paper's central claim more strongly than a clean rule would:
the failures are not a tidy category a practitioner could design around.

## What to do instead of hunting for a rule

The real lever is SCREENING, not authoring. Write to the existing templates, screen every candidate
against all three methods, and keep what survives. Yield sets the cost, and the cost is known.

### Pre-registered analysis for the expansion, fixed 2026-11-16

Fixed before the expansion items are written. The expansion IS the experiment; a separate
underpowered validation study is not worth running.

To separate 65% from 35% at 80% power needs about 44 items per sub-type, not 17. A 250-pair
expansion with sub-types balanced gives roughly 42 each, which is adequate.

- Sub-types stay balanced across the 250 pairs, as they are now.
- Miss rate is reported per sub-type on the final set, with the chi-square test above.
- If heterogeneity clears p=0.05, the sub-type effect is real and goes in the paper as a finding.
- If it does not clear, the paper reports that item category does NOT predict failure, which is
  the more interesting result and the one currently supported.

Either outcome is publishable. That is what makes it safe to pre-register.


## FALSIFIED 2026-11-17, then REINSTATED 2026-11-18: the LofreeCP transfer prediction

This file predicted that items built against a single-token probability would leave a
sampling-frequency method unmoved, and the 294-pair run looked like confirmation: LofreeCP moved
+0.0488 with an interval including zero.

On the unscreened template set (`src/pairs_tmpl_e.py`, 30 pairs, never screened) LofreeCP drops
0.1679 against AmbiK, the interval clears zero, and its AUROC inverts from 0.5724 to 0.3922.
LofreeCP was never screened against and does not use a single-token probability.

The prediction was wrong. The templates attack something more general than the signal they were
derived from. See the "All six methods on the unscreened 30" section of docs/results_table.md.


### Reinstated 2026-11-18. The falsification above was an artifact.

The 2026-11-17 falsification rested on LofreeCP scoring 0.3333 on 30 unscreened template pairs.
Two things were wrong with it.

First, the conformal quantile was off by one (`qhat_from` took the 82nd smallest calibration
score where split conformal wants the 81st). That was measured as worth -0.0051 to LofreeCP,
but the measurement held lambda1 and lambda2 FIXED at their published values. The real runner
re-tunes lambda through the same `qhat_from`, so correcting the quantile moves the whole grid
search. Measured impact of the fix alone, same items:

    unscreened 30   0.3333 -> 0.4833   (+0.1500)
    ours 294        0.4524 -> 0.4983   (+0.0459)
    AmbiK           0.4900 -> 0.4950   (+0.0050)

Second, 30 pairs was too few. At 102 unscreened pairs LofreeCP scores 0.4902 against AmbiK's
0.4950, a drop of 0.0048 with an interval of +/-0.1025.

So the original prediction stands: items built against a single-token probability leave a
sampling-frequency method essentially unmoved. KnowNo drops 0.1186 and LAP 0.1819 on the same
102 pairs, both clearing zero; LofreeCP does not move at all.

The claim written here on 2026-11-17, that the templates attack something more general than the
probability signal, is withdrawn.
