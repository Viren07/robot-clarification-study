#!/usr/bin/env bash
# The rest of item 4: the other methods on harmonized plans, and repeats for a standard deviation.
#
# WHY. Harmonizing the plans halved KnowNo's dataset gap (+0.1086 -> +0.0553, no longer clearing
# zero) and removed its AUROC inversion entirely. Our own method's advantage has never been
# tested the same way. If it is also plan-dependent, the method claim changes too, and that is
# better learned now than in review.
#
# STAGE 1 is the one that matters and is the cheapest: our method on both replanned datasets.
#   Reference, on the datasets' own plans:
#     ours   AmbiK 0.6250 (sd 0.0180, 3 runs)    unscreened 102 0.7745
#   If those hold on replanned data, the method claim is plan-independent and much stronger than
#   the dataset claim. If they fall the way KnowNo's did, say so in the paper.
#
# STAGE 2 adds a second KnowNo run on each side. The +0.0553 gap is one draw per side and failed
#   to clear zero; a repeat says whether it is genuinely null or just underpowered.
#
# STAGE 3 and 4 complete the table. LAP needs its own affordance calls (~5 per item) and
#   LofreeCP needs 20 samples per item, so they are separated by cost, not importance.
set -e
STAGE="${STAGE:-1}"
AD=data/ambik/ambik_sample200_instructions__replanned.json
AC=data/ambik/ambik_calib100_instructions__replanned.json
UD=data/paired/unscreened/tmpl_ef_102__replanned.json
UC=data/paired/final330/calib330_36__replanned.json

if [ "$STAGE" = "1" ]; then
  echo "########## 1  our method on harmonized plans  (~404 calls) ##########"
  python src/run_intervention.py --name unscr102_rp --scope step --data "$UD"
  python src/run_intervention.py --name ambik200_rp  --scope step --data "$AD"
  echo
  echo "COMPARE: ours on own plans -> unscreened 102 0.7745, AmbiK 0.6250 (3-run mean)"
fi

if [ "$STAGE" = "2" ]; then
  echo "########## 2  a second KnowNo run on each side, for the sd  (~810 calls) ##########"
  python src/run_knowno_v3.py --name unscr102_rp_r2 --truth judge --calib "$UC" --data "$UD"
  python src/run_knowno_v3.py --name ambik200_rp_r2 --truth judge --calib "$AC" --data "$AD"
  echo
  echo "COMPARE: run 1 gave AmbiK 0.5700 and unscreened 102 0.5147, gap +0.0553"
fi

if [ "$STAGE" = "3" ]; then
  echo "########## 3  Binary, No Help and LAP on harmonized plans ##########"
  python src/run_binary_nohelp.py --data "$UD" --tag unscr102_rp --plan-steps
  python src/run_binary_nohelp.py --data "$AD" --tag ambik200_rp --plan-steps
  python src/run_lap.py --name unscr102_rp --variant super --calib-data "$UC" --test-data "$UD" \
    --calib-knowno results/calib330_36__replanned__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl \
    --test-knowno  results/unscr102_rp__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl
  python src/run_lap.py --name ambik200_rp --variant super --calib-data "$AC" --test-data "$AD" \
    --calib-knowno results/ambik_calib100_instructions__replanned__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl \
    --test-knowno  results/ambik200_rp__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl
fi

if [ "$STAGE" = "4" ]; then
  echo "########## 4  LofreeCP on harmonized plans (~8,000 calls, the expensive one) ##########"
  python src/run_lofreecp.py --name unscr102_rp --truth judge --calib "$UC" --data "$UD"
  python src/run_lofreecp.py --name ambik200_rp  --truth judge --calib "$AC" --data "$AD"
fi
