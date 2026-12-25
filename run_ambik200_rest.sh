#!/usr/bin/env bash
# AmbiK 200: the three methods that are still single-run on half the items. 2026-11-16.
#
# WHERE THINGS STAND. KnowNo (5 runs) and LAP (4 runs) are properly measured on all 200 items
# with the 100-item calibration pool. These three are not:
#
#   method     runs  items  problem
#   LofreeCP      1    100  half the items, one run
#   Binary        1    100  half the items, one run
#   No Help       1    100  half the items (structurally 0.50, so this is cosmetic)
#
# This script fixes all three. It does not touch the headline, which rests on KnowNo. It matters
# for the methods table being honest about what was matched and what was not.
#
# CALIBRATION NOTE. LofreeCP deliberately splits the calibration pool in half, 50 to set qhat and
# 50 to tune lambda, following the paper. So "calibration_items_used: 50" against KnowNo's 100 is
# correct, not a bug. Our own dataset halves the same way (27 and 27 out of 54).
#
# STAGES, cheapest first. Each is useful alone.
#   STAGE=1   Binary + No Help on all 200      ~200 calls. No Help makes none at all.
#   STAGE=2   LofreeCP r1 on all 200           ~4,000 calls (20 samples per item)
#   STAGE=3   LofreeCP r2..r4                  ~12,000 calls
#
# Stage 3 is optional. Run noise is 7.4% of the variance of the AmbiK gap for KnowNo and item
# sampling is the other 92.6%, so if LofreeCP behaves the same way then r1 alone is close to the
# 4-run answer. Run stage 3 only if you need a published sd for LofreeCP.
#
# Outputs land in results/ and are gitignored (results/*ambik*) pending the AmbiK licence check.
set -e
D=data/ambik/ambik_sample200_instructions.json
C=data/ambik/ambik_calib100_instructions.json
STAGE="${STAGE:-1}"

if [ "$STAGE" = "all" ] || [ "$STAGE" = "1" ]; then
  echo "########## stage 1  Binary + No Help, all 200 items ##########"
  python src/run_binary_nohelp.py --data "$D" --tag ambik200 --plan-steps
fi

if [ "$STAGE" = "all" ] || [ "$STAGE" = "2" ]; then
  echo "########## stage 2  LofreeCP r1, all 200 items ##########"
  python src/run_lofreecp.py --name ambik200 --truth judge --calib "$C" --data "$D"
fi

if [ "$STAGE" = "all" ] || [ "$STAGE" = "3" ]; then
  for i in 2 3 4; do
    echo "########## stage 3  LofreeCP r$i ##########"
    python src/run_lofreecp.py --name "ambik200_r$i" --truth judge --calib "$C" --data "$D"
  done
fi

echo
echo "CURRENT AmbiK numbers for comparison, judge-labelled, gpt-4o-mini:"
echo "   KnowNo    0.5390 (sd 0.0222, 5 runs, 200 items)   AUROC 0.5405"
echo "   LAP       0.5225 (sd 0.0065, 4 runs, 200 items)   AUROC 0.5063"
echo "   LofreeCP  0.4800 (1 run, 100 items)               AUROC 0.5798 by entropy"
echo "   Binary    0.5300 (1 run, 100 items)"
echo "   No Help   0.5000 (structural)"
echo
echo "Watch the 100-item LofreeCP figure: the same items scored 0.5400 with dataset-intent"
echo "ground truth and 0.4800 with the judge. Use the judge everywhere, as the pre-registration says."
