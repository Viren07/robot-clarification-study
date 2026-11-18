#!/usr/bin/env bash
# The full unscreened template set: 102 pairs, 17 per sub-type, 21 scenes.
# Batch E (30) + batch F (72). Neither batch was screened, revised or pruned.
#
# WHY 102. At 30 pairs the KnowNo gap against AmbiK (+0.1225) clears zero under the
# fixed-artifact error model but not under the sampling model, where the interval runs to
# -0.0461. The arithmetic puts the crossover near 70 pairs; 102 gives margin.
#
# PREDICTION, recorded before the run. Batch E measured 0.4167 on KnowNo at n=30. If the
# templates are a stable recipe rather than a lucky draw, the pooled figure should land within
# about 0.04 of that, so 0.38 to 0.46. Near 0.50 means batch E was the lucky draw.
#
# The 60 items of batch E are already cached, so only batch F's 144 items are new.
set -e
D=data/paired/unscreened/tmpl_ef_102.json
C=data/paired/final330/calib330_36.json
CK=results/final330/knowno_v3/calib330_36__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl
STAGE="${STAGE:-1}"

if [ "$STAGE" = "all" ] || [ "$STAGE" = "1" ]; then
  echo "########## 1a  KnowNo ##########"
  python src/run_knowno_v3.py --name unscr102 --truth judge --calib "$C" --data "$D"

  echo "########## 1b  our method ##########"
  python src/run_intervention.py --name unscr102 --scope step --data "$D"

  echo "########## 1c  No Help + Binary ##########"
  python src/run_binary_nohelp.py --data "$D" --tag unscr102 --plan-steps

  echo "########## 1d  LAP super, reusing KnowNo's generation ##########"
  python src/run_lap.py --name unscr102 --variant super \
    --calib-data "$C" --test-data "$D" --calib-knowno "$CK" \
    --test-knowno results/unscr102__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl
fi

if [ "$STAGE" = "all" ] || [ "$STAGE" = "2" ]; then
  echo "########## 2  LofreeCP, ~4,100 calls ##########"
  python src/run_lofreecp.py --name unscr102 --truth judge --calib "$C" --data "$D"
fi

echo
echo "AFTERWARDS, with no further API calls:"
echo "   python src/emit_lap_prompt.py      # add unscr102 to its SETS list first"
echo "   python src/decompose_hardness.py"
echo
echo "COMPARE AGAINST (AmbiK / ours294 / unscreened 30):"
echo "   KnowNo    0.5392 / 0.4422 / 0.4167"
echo "   LAP super 0.5225 / 0.4439 / 0.3167"
echo "   LofreeCP  0.5012 / 0.4524 / 0.3333"
echo "   Binary    0.5300 / 0.5204 / 0.5000"
echo "   OURS      0.6250 / 0.7143 / 0.7667"
