#!/usr/bin/env bash
# THE 330-PAIR COMBINED DATASET, one run per method. 2026-11-16.
#
# WHAT IT IS. 330 pairs, 660 instructions, 31 scenes, exactly 55 pairs per sub-type and 110 per
# group. Three tiers, each item tagged with a `source` field so results can be sliced by tier:
#     original_102   102 pairs   measured 0.4216 over 8 KnowNo runs   +11.7 points
#     blind_150      150 pairs   predicted 0.4767                     +6.2 points
#     template_78     78 pairs   predicted 0.3682 calibrated         +17.1 points
# Blended prediction for the whole set: 0.4340, a 10.5 point gap. The blind tier is the largest
# and the weakest, which is why the combined figure is below the template tier's.
#
# ONE RUN PER METHOD, no repeats. Run noise is 7.4% of the variance of the AmbiK gap and item
# sampling is the other 92.6%, so at 660 items a single draw is close to the multi-run mean. The
# sd will not be estimable from one run; that is the accepted trade.
#
# CALIBRATION is final_calib27 (27 pairs, 54 items), unchanged from every previous run, and its
# caches already exist, so qhat stays pinned and comparable. No extra calls for calibration.
#
# STAGES, cheapest first. Stage 1 is the headline. Stage 2 is LofreeCP and costs more than
# everything else combined, so it is separable.
#     STAGE=1   No Help + Binary + KnowNo + LAP + the AmbiK probe   ~3,900 calls
#     STAGE=2   LofreeCP                                          ~13,200 calls
# Run with:  STAGE=1 bash run_final330.sh
#
# THE AmbiK PROBE IS IN STAGE 1 ON PURPOSE. On 2026-11-16 a drift test was written that compared
# AmbiK at 06:07 against AmbiK at 22:16, a same-day gap, while the two passes of our own dataset
# straddled Nov 15 to Nov 16. That probe could not have detected a change in the window that
# mattered. Every comparison from now on measures both sides in one sitting.
set -e
D=data/paired/final330/final_330.json
C=data/paired/final102/final_calib27.json
CK=results/final_calib27__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl
AD=data/ambik/ambik_sample200_instructions.json
AC=data/ambik/ambik_calib100_instructions.json
STAGE="${STAGE:-1}"

if [ "$STAGE" = "all" ] || [ "$STAGE" = "1" ]; then
  echo "########## rebuild nothing: final_330.json is assembled from three tiers, not from pair modules"
  echo "########## 1a  No Help + Binary ##########"
  python src/run_binary_nohelp.py --data "$D" --tag final330 --plan-steps

  echo "########## 1b  KnowNo ##########"
  python src/run_knowno_v3.py --name final330 --truth judge --calib "$C" --data "$D"

  echo "########## 1c  LAP (reuses KnowNo's generation) ##########"
  python src/run_lap.py --name final330 --variant super \
    --calib-data "$C" --test-data "$D" --calib-knowno "$CK" \
    --test-knowno results/final330__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl

  echo "########## 1d  AmbiK probe, SAME SITTING ##########"
  python src/run_knowno_v3.py --name ambik200_probe3 --truth judge --calib "$AC" --data "$AD"
fi

if [ "$STAGE" = "all" ] || [ "$STAGE" = "2" ]; then
  echo "########## 2  LofreeCP (~13,200 calls, the expensive one) ##########"
  python src/run_lofreecp.py --name final330 --truth judge --calib "$C" --data "$D"
fi

echo
echo "REFERENCE, AmbiK on 200 items, judge-labelled, gpt-4o-mini:"
echo "   KnowNo   0.5390 (sd 0.0222, 5 runs)   AUROC 0.5405"
echo "   LAP      0.5225 (sd 0.0065, 4 runs)   AUROC 0.5063"
echo "   LofreeCP 0.5012 (sd 0.0131, 4 runs)   AUROC 0.5724"
echo "   Binary   0.5300      No Help 0.5000"
echo
echo "WATCH LofreeCP. The templates were built entirely against the probability signal and"
echo "docs/item_design_rules.md measured NO transfer to entropy-based scoring. If LofreeCP moves,"
echo "that is a new result. If it sits near 0.50 as on AmbiK, the honest claim is narrower."
