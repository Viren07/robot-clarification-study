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
