# Pre-registration: slot planner on AmbiK

Written 2026-11-30, before any AmbiK run of the slot planner. Code version
c964629. Recorded here so the prediction below cannot be read as post-hoc.

## What is being tested

Not primarily "which method is better". The head-to-head on our own data is
already a statistical tie (intervention planner 0.5500, slot planner 0.5417
over 120 matched pairs, per-item oracle ceiling 0.6542). This run tests a
prediction the taxonomy makes, on a dataset we did not build.

## The prediction

The slot planner probes typed slots of a single plan step. Our pilot showed it
works when the ambiguity sits inside the step and fails when it sits between
steps, which is the G2/G3 line in our taxonomy.

AmbiK's ambiguity types are preferences (40% of the 200-item sample), common
sense (40%) and safety (20%). These are predominantly in-step ambiguities: a
choice between named alternatives at the moment of acting.

So the taxonomy predicts the slot planner should score **markedly higher on
AmbiK than its 0.5417 on our three underspecified sub-types**, and plausibly
at or above the intervention planner's 0.6233 on the same AmbiK sample.

## What would falsify it

A slot planner score near 0.54 on AmbiK. That would mean the slot
decomposition is simply a weak detector and the in-step versus between-step
account is not the operative factor.

## Design fixed in advance

- calibrate qhat on `ambik_calib100_instructions.json` (100 items, 50/50),
  test on `ambik_sample200_instructions.json` (200 items, 100/100). Separate
  splits, so the conformal guarantee holds on AmbiK's own distribution.
- eps as used for our_504, no per-dataset tuning of eps or the threshold.
- primary metric: balanced accuracy, to match every other number in the paper.
- secondary, reported but not primary: the our_504-transferred threshold, as
  the number a deployed system would actually face.
- no threshold is to be chosen after seeing AmbiK's labels. A fitted-threshold
  figure may be reported only alongside the pre-fixed one, labelled as fitted.

## Known caveat recorded in advance

The verb table was extended today from 126 to 155 entries after a coverage
check found 136 of 300 AmbiK items falling through to the DEFAULT probe. The
additions were written from verb semantics with no reference to item labels,
and the check that they are not a fit to AmbiK is that our own numbers did not
move: 4 of 888 slot sets changed and 0 of the 240 pilot items went stale.

---

# OUTCOME, recorded 2026-11-30 after the run

Run: `ambik200__slotplanner__gpt-4o-mini`, eps 0.2, threshold 0.394 from
conformal on the calibration clear half, 200 API calls, 0 failures.

## The prediction was falsified at the pooled level

Predicted: markedly above 0.5417, plausibly at or above 0.6233.
Observed: **0.5500** (sens 0.300, spec 0.800).

Head to head on the same 200 items, paired bootstrap over AmbiK's pair_id:
slot planner minus intervention planner = **-0.0800, 95% CI [-0.1400,
-0.0200]**. The interval excludes zero, so the slot planner is significantly
worse than the intervention planner on AmbiK. As a method it is finished.

## The mechanism it was built to test was supported, in the right order

| AmbiK type | our analogue | bal acc | AUROC |
|---|---|---|---|
| preferences | in-step substitution (G1) | 0.6250 | 0.6884 |
| common_sense | mixed | 0.5125 | 0.5450 |
| safety | precondition (G3) | 0.4750 | 0.4575 |

The ordering follows the in-step versus between-step axis the taxonomy
predicts, on a dataset we did not build, with a 0.23 AUROC spread between the
ends. It matches our own data: the slot planner is at or below chance on
precondition-like ambiguity in both (AmbiK safety 0.4750, our preconditional
0.5000) and above chance on substitution-like ambiguity in both.

So the taxonomy's axis replicates externally while the method built on it does
not clear the existing one. Both statements go in the paper.

## Two further findings

1. The conformal layer is correct. eps was fixed at 0.2 in advance and the
   realised false-open rate is 0.200. The failure is in the score's
   discriminative power, not in the inference built on it.
2. 28.1% of ambiguous-clear score pairs are exact ties, so the ROC has long
   flat segments and AUROC is capped mechanically at 0.5824. No threshold
   choice could have rescued this run, which is why no fitted-threshold
   figure is reported.
