#!/usr/bin/env bash
# LAP on AmbiK's 200-item sample, four runs, to make the LAP comparison matched.
#
# WHY. Right now only KnowNo compares like with like: 204 items over 4 runs on our side
# against 200 items over 4 runs on AmbiK's. LAP, LofreeCP and Binary compare our 4-run mean
# on 204 items against a single AmbiK run on 100 items, which is a mismatch in BOTH the
# number of runs and the number of items. A single draw is unreliable: AmbiK's KnowNo read
# 0.5300 as one run and 0.5387 once measured four times.
#
# WHY IT IS CHEAP. LAP does not generate its own options. It inherits the generation and the
# option probabilities from a KnowNo run so that both methods see identical candidates, and
# all four KnowNo runs on AmbiK's 200 items are already on disk. The calibration cache is
# already there too and is judge-labelled, copied to the filename the fixed runner expects.
# So this pays only for LAP's affordance calls on 200 test items, four times. No generation,
# no judge, no calibration.
#
# After this you have two matched methods instead of one, on both counts.
set -e
CD=data/ambik/ambik_calib100_instructions.json
TD=data/ambik/ambik_sample200_instructions.json
CK=results/ambik/knowno_v3/ambik_calib100_instructions__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl

for i in 1 2 3 4; do
  TAG=ambik200
  [ "$i" -gt 1 ] && TAG="ambik200_r$i"
  TK="results/${TAG}__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl"
  if [ ! -f "$TK" ]; then
    echo "Missing $TK -- run run_ambik200.sh first."; exit 1
  fi
  echo "########## AmbiK 200, LAP run $i of 4  ($TAG) ##########"
  python src/run_lap.py --name "$TAG" --variant super \
    --calib-data "$CD" --test-data "$TD" \
    --calib-knowno "$CK" --test-knowno "$TK"
done

echo
echo "Then the matched comparison on two methods:"
echo "   KnowNo   ours 0.4535 (4 runs, 204)   AmbiK 0.5387 (4 runs, 200)   drop 0.0853"
echo "   LAP      ours 0.5073 (4 runs, 204)   AmbiK ?      (4 runs, 200)"
echo "AmbiK's LAP was 0.5500 as a single run on 100 items; expect it to move."
