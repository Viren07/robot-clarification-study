#!/usr/bin/env bash
# ITEM 4: harmonize the plans, then re-measure. The last real confound in the dataset claim.
#
# THE PROBLEM. KnowNo is shown one step of a plan, so every item needs a plan. We wrote the
# plans for our datasets; AmbiK's authors wrote theirs. Nobody made them match, and they do not:
#     ours   mean 2.44 steps,  0.14 completed steps shown before the scored step
#     AmbiK  mean 7.41 steps,  2.14 completed steps shown
# So a KnowNo score difference between the two datasets could come from the instructions, which
# is the claim, or from the plans, which is not. regenerate_plans.py throws away both sets and
# generates fresh plans for every item with ONE model and ONE prompt, which removes the
# difference. Its docstring has said so since it was written; it has never been run end to end.
#
# WHAT ELSE THIS FIXES. The replanner also picks the scored step itself, from the same prompt on
# both sides. That removes the separate asymmetry found on 2026-11-17, where 29 of 294 pairs had
# their two halves scored at different steps.
#
# THE RISK, stated plainly. Our clear items are built as three parallel same-verb actions and
# scored at step 0; that structure is part of the template mechanism. If the replanner does not
# recover it, the template effect may shrink for reasons that are about plans rather than
# instructions. The instruction itself names three parallel actions, so it should recover them,
# but that is an assumption this run tests rather than a guarantee. Stage 1 checks it BEFORE any
# KnowNo call, so the check costs nothing if it fails.
#
# CACHES. Plans are cached per item in __replan_raw.jsonl and resume. AmbiK's test file already
# has 100 of its 200 items done from an earlier --limit 100 run, so only 100 are new. New plans
# invalidate every KnowNo per-item result, so those must be regenerated in full; that is the
# bulk of the cost and it is unavoidable.
#
# COST. Stage 1 is ~376 gpt-4o calls. Stage 2 is ~1,150 gpt-4o-mini calls plus judge calls.
# Stage 3 is optional and triples stage 2.
set -e
STAGE="${STAGE:-1}"
AT=data/ambik/ambik_sample200_instructions.json
AC=data/ambik/ambik_calib100_instructions.json
U=data/paired/unscreened/tmpl_ef_102.json
C=data/paired/final330/calib330_36.json

if [ "$STAGE" = "1" ]; then
  echo "########## 1a  replan AmbiK test, resumes: 100 of 200 already cached ##########"
  python src/regenerate_plans.py --data "$AT"
  echo "########## 1b  replan AmbiK calibration, already complete, should be a no-op ##########"
  python src/regenerate_plans.py --data "$AC"
  echo "########## 1c  replan the unscreened 102 and its calibration ##########"
  python src/regenerate_plans.py --data "$U"
  python src/regenerate_plans.py --data "$C"
  echo
  echo "########## 1d  CHECK the structure survived, no API calls ##########"
  python src/check_replan.py
  echo
  echo "Read 1d before running stage 2. If the clear items lost their three-step same-verb"
  echo "shape, stop and tell Claude, because the comparison would then be about plans."
fi

if [ "$STAGE" = "2" ]; then
  echo "########## 2  KnowNo on the replanned data, both sides ##########"
  python src/run_knowno_v3.py --name ambik200_rp --truth judge \
    --calib data/ambik/ambik_calib100_instructions__replanned.json \
    --data  data/ambik/ambik_sample200_instructions__replanned.json
  python src/run_knowno_v3.py --name unscr102_rp --truth judge \
    --calib data/paired/final330/calib330_36__replanned.json \
    --data  data/paired/unscreened/tmpl_ef_102__replanned.json
  echo
  echo "COMPARE AGAINST the original-plan figures:"
  echo "   KnowNo  AmbiK 0.5400 (sd 0.0221, 6 runs)   unscreened 102 0.4314   gap +0.1086"
fi

if [ "$STAGE" = "3" ]; then
  echo "########## 3  optional: the 294-pair set too ##########"
  python src/regenerate_plans.py --data data/paired/final330/test330_294.json
  python src/run_knowno_v3.py --name final294_rp --truth judge \
    --calib data/paired/final330/calib330_36__replanned.json \
    --data  data/paired/final330/test330_294__replanned.json
fi
