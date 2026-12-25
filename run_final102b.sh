#!/usr/bin/env bash
# RE-RUN on the corrected 102-pair dataset, 2026-11-16.
#
# WHY. The four KnowNo runs and four LAP runs in results/final102*, and the single LofreeCP run,
# all scored the dataset BEFORE three pairs were changed on 2026-11-16:
#     amb_R09 / unamb_R09   rewritten, moved S2 -> S10   ("a drink" -> "the granola bar")
#     amb_I13 / unamb_I13   rewritten, moved S1 -> S3    ("the utensil" -> "the baking sheet")
#     amb_R08 / unamb_R08   rewritten then REVERTED, so unchanged from the committed version
# Two of 102 pairs therefore differ. The old numbers (KnowNo 0.4535, LAP 0.5073, LofreeCP 0.4706)
# do not describe the dataset on disk and must not be quoted until this finishes.
#
# NAMES. Everything uses the final102b prefix so nothing overwrites the old results, which stay
# on disk as the pre-correction record. The CALIBRATION cache is keyed on the calib DATA file
# (final_calib27, byte-identical to HEAD), not on the run name, so it is reused and qhat stays
# pinned at 0.84855. Only the test pass regenerates. That is what makes old and new comparable.
#
# STAGES, ordered by value per credit, because a previous attempt hit the credit wall mid-run.
# Each stage is useful alone, so stopping between stages loses nothing.
#     STAGE=1   No Help + Binary + KnowNo r1 + LAP r1      the headline, one draw
#     STAGE=2   KnowNo and LAP r2..r4                      the noise-corrected mean
#     STAGE=3   LofreeCP r1                                ~5,000 calls, the expensive one
# Run one stage with:  STAGE=1 bash run_final102b.sh      Default runs all three.
set -e
D=data/paired/final102/final_102.json
C=data/paired/final102/final_calib27.json
CK=results/final_calib27__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl
STAGE="${STAGE:-all}"
T=referential,instrumental,parametric,spatial,sequential,preconditional

echo "########## 0  rebuild both halves so disk matches the pair modules ##########"
PAIR_TYPES=$T PAIR_GROUP_N=34 PAIR_OUT=final_102.json python src/build_paired.py
PAIR_SPLIT=calib PAIR_TYPES=$T PAIR_GROUP_N=9 PAIR_OUT=final_calib27.json python src/build_paired.py

if [ "$STAGE" = "all" ] || [ "$STAGE" = "1" ]; then
  echo "########## stage 1a  No Help + Binary ##########"
  python src/run_binary_nohelp.py --data "$D" --tag final102b --plan-steps

  echo "########## stage 1b  KnowNo r1 ##########"
  python src/run_knowno_v3.py --name final102b --truth judge --calib "$C" --data "$D"

  echo "########## stage 1c  LAP r1 (reuses KnowNo's generation) ##########"
  python src/run_lap.py --name final102b --variant super \
    --calib-data "$C" --test-data "$D" \
    --calib-knowno "$CK" \
    --test-knowno results/final102b__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl
fi

if [ "$STAGE" = "all" ] || [ "$STAGE" = "2" ]; then
  for i in 2 3 4; do
    echo "########## stage 2  repeat r$i  KnowNo ##########"
    python src/run_knowno_v3.py --name "final102b_r$i" --truth judge --calib "$C" --data "$D"
    echo "########## stage 2  repeat r$i  LAP ##########"
    python src/run_lap.py --name "final102b_r$i" --variant super \
      --calib-data "$C" --test-data "$D" \
      --calib-knowno "$CK" \
      --test-knowno "results/final102b_r${i}__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl"
  done
  echo "########## spread across repeats ##########"
  python src/report_repeats.py --prefix final102b --data data/paired/final102/final_102.json
fi

if [ "$STAGE" = "all" ] || [ "$STAGE" = "3" ]; then
  echo "########## stage 3  LofreeCP r1 ##########"
  python src/run_lofreecp.py --name final102b --truth judge --calib "$C" --data "$D"
fi

echo
echo "PRE-CORRECTION numbers, for comparison once this finishes:"
echo "   KnowNo 0.4535 (sd 0.0242, 4 runs)   LAP 0.5073 (sd 0.0130)   LofreeCP 0.4706 (1 run)"
echo "   No Help 0.5000   Binary 0.5049"
echo "Two of 102 pairs changed, so expect a small shift. A large one means something else moved."
