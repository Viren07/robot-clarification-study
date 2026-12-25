#!/usr/bin/env bash
# The 252-pair dataset, 2026-11-16.
#
# WHAT CHANGED. 150 new pairs on 21 new scenes (S11-S31), taking the test set from 102 pairs over
# 10 scenes to 252 over 31. Scene concentration drops from 10.2 pairs per scene to 8.1, against
# AmbiK's 2.1. That concentration was the most obvious reviewer objection to a result that already
# clears, so the expansion is about defensibility, not significance.
#
# NO SCREENING. Every pair written is kept, per the 2026-11-16 decision. The dataset therefore
# carries no selection on any method's decision boundary, and the blind yield is reported as a
# property of the dataset rather than tuned away. On the 102-pair set that yield was 44% on the
# ambiguous half and 55% on the clear half.
#
# WHY NOT MORE REPEATS. Run noise is down to 7.4% of the variance of the AmbiK gap; item sampling
# is the other 92.6%. Four runs is enough here. Going to 20 moves the interval by 0.002.
#
# COST. 504 test items. Stage 3 (LofreeCP, 20 samples per item) is roughly 10,000 calls on its own,
# so it is last and separable. Each stage is useful alone.
#     STAGE=1   No Help + Binary + KnowNo r1 + LAP r1
#     STAGE=2   KnowNo and LAP r2..r4
#     STAGE=3   LofreeCP r1
# Run one stage with:  STAGE=1 bash run_final252.sh      Default runs all three.
#
# CALIBRATION is still final_calib27 (27 pairs, 54 items) against AmbiK's 100. That asymmetry is
# open work: growing it needs new pairs tagged calib=True in the pairs_group*_calib modules.
set -e
D=data/paired/final252/final_252.json
C=data/paired/final102/final_calib27.json
CK=results/final_calib27__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl
STAGE="${STAGE:-all}"
T=referential,instrumental,parametric,spatial,sequential,preconditional

echo "########## 0  rebuild both halves so disk matches the pair modules ##########"
PAIR_TYPES=$T PAIR_GROUP_N=84 PAIR_OUT=final_252.json python src/build_paired.py
PAIR_SPLIT=calib PAIR_TYPES=$T PAIR_GROUP_N=9 PAIR_OUT=final_calib27.json python src/build_paired.py

if [ "$STAGE" = "all" ] || [ "$STAGE" = "1" ]; then
  echo "########## stage 1a  No Help + Binary ##########"
  python src/run_binary_nohelp.py --data "$D" --tag final252 --plan-steps
  echo "########## stage 1b  KnowNo r1 ##########"
  python src/run_knowno_v3.py --name final252 --truth judge --calib "$C" --data "$D"
  echo "########## stage 1c  LAP r1 (reuses KnowNo's generation) ##########"
  python src/run_lap.py --name final252 --variant super \
    --calib-data "$C" --test-data "$D" --calib-knowno "$CK" \
    --test-knowno results/final252__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl
fi

if [ "$STAGE" = "all" ] || [ "$STAGE" = "2" ]; then
  for i in 2 3 4; do
    echo "########## stage 2  repeat r$i  KnowNo ##########"
    python src/run_knowno_v3.py --name "final252_r$i" --truth judge --calib "$C" --data "$D"
    echo "########## stage 2  repeat r$i  LAP ##########"
    python src/run_lap.py --name "final252_r$i" --variant super \
      --calib-data "$C" --test-data "$D" --calib-knowno "$CK" \
      --test-knowno "results/final252_r${i}__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl"
  done
  echo "########## spread across repeats, and the per-sub-type breakdown ##########"
  python src/report_repeats.py --prefix final252 --data data/paired/final252/final_252.json
fi

if [ "$STAGE" = "all" ] || [ "$STAGE" = "3" ]; then
  echo "########## stage 3  LofreeCP r1 (~10,000 calls) ##########"
  python src/run_lofreecp.py --name final252 --truth judge --calib "$C" --data "$D"
fi

echo
echo "REFERENCE, the 102-pair result this expands from (8 runs ours, 5 AmbiK):"
echo "   ours KnowNo 0.4216 (sd 0.0280)   AmbiK 0.5390 (sd 0.0222)   gap +0.1174 vs CI 0.1013"
echo "   ours AUROC  0.4025              AmbiK 0.5405              gap +0.1381 vs CI 0.0999"
echo "PRE-REGISTERED on the 252: miss rate per sub-type with the chi-square heterogeneity test."
echo "   42 pairs per sub-type is enough power to settle it; 17 was not."
