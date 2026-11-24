#!/usr/bin/env bash
# THE HEADLINE RUN. Six methods on the finished 504-pair dataset, with repeats.
#
# Test set   data/paired/release/test_444.json    888 items, 444 pairs, 74 per sub-type
# Calib set  data/paired/release/calib_60.json    120 items,  60 pairs, 10 per sub-type
#
# Both come from src/build_final.py. This is the first split in the project that is drawn from
# one pool: calib330_36 was retired for breaking exchangeability, and calib_tmp36 was built to
# be thrown away as soon as the full 504 existed. Numbers from this run are paper numbers.
#
# ORDERED BY VALUE PER CREDIT. Each stage stands alone, so stopping between stages loses
# nothing. A full pass is roughly 30,000 calls and LofreeCP is about 25,000 of them, which is
# why it goes last.
#
#   stage 1   No Help + Binary + KnowNo r1 + LAP r1 + ours r1      ~5,500 calls
#   stage 2   KnowNo, LAP and ours, repeats r2 and r3               ~9,000 calls
#   stage 3   LofreeCP r1                                           ~20,000 calls, 20 samples
#                                                                   per item at temperature 1
#   stage 4   per-sub-type breakdown across every method            free, reads the cache
#
# Run one stage with:  STAGE=1 bash run_final504.sh
# One run per method, no repeats:  STAGE=once bash run_final504.sh   (stages 1, 3 and 4)
# Check every command line without paying:  DRY=1 STAGE=once bash run_final504.sh
#
# THE THRESHOLD IS NOT THE EXPLANATION, and the band below already accounts for it. calib_60
# will not reproduce calib_tmp36's qhat of 0.7435, which was the strictest in the project and
# made KnowNo ask on only 13.6% of ambiguous items. Across 27 cached KnowNo runs on this
# lineage, spanning keep-thresholds from 0.054 to 0.257, balanced accuracy stayed in 0.3725 to
# 0.5147 with no relationship to the threshold (r = -0.148). See docs/harder_than_ambik.md.
# So expect KnowNo's ask RATES to move from rel258's and its balanced accuracy not to.
#
# PREDICTIONS, recorded before the run, from the 258-pair go/no-go:
#     KnowNo   0.44 to 0.54      the conformal method at or near chance on minimal pairs
#     OURS     0.68 to 0.79      and the gap between them is the claim
# Per sub-type, ours should stay high on the three resolvable by substitution and fall on the
# other three: spatial, referential and instrumental near 0.89 to 0.99, and parametric,
# sequential and preconditional near 0.52 to 0.60. KnowNo should be flat across all six, near
# 0.43 to 0.55, with no sub-type structure at all. A flat profile for OUR method would
# contradict the paper's central finding, and a sloped profile for KnowNo would weaken it.
set -e
DRY="${DRY:-}"
R=""
if [ -n "$DRY" ]; then R="--dry-run"; echo "DRY RUN: no API calls, argument check only"; fi
D=data/paired/release/test_444.json
C=data/paired/release/calib_60.json
CK=results/calib_60__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl
STAGE="${STAGE:-all}"

echo "########## 0  rebuild from the pair modules so disk matches source ##########"
python src/build_release_new.py
python src/build_final.py

if [ ! -f "$D" ]; then echo "missing $D"; exit 1; fi

if [ "$STAGE" = "all" ] || [ "$STAGE" = "1" ] || [ "$STAGE" = "once" ]; then
  echo "########## stage 1a  No Help + Binary, no calibration needed ##########"
  python src/run_binary_nohelp.py --data "$D" --tag final504 --plan-steps $R

  echo "########## stage 1b  KnowNo r1, judge-labelled ##########"
  python src/run_knowno_v3.py --name final504 --truth judge --calib "$C" --data "$D" $R

  echo "########## stage 1c  LAP r1, reuses KnowNo's generation ##########"
  # LAP reads KnowNo's real calibration and test passes, which a dry run does not write: it
  # writes __dry-run__...__DRYRUN__ instead. So a dry run cannot check LAP's own arguments,
  # and skipping is the honest behaviour rather than crashing the whole script under set -e.
  if [ -n "$DRY" ] && [ ! -f "$CK" ]; then
    echo "(dry run: LAP skipped, it needs KnowNo's real calibration pass at $CK)"
  else
    python src/run_lap.py --name final504 --variant super \
      --calib-data "$C" --test-data "$D" \
      --calib-knowno "$CK" \
      --test-knowno results/final504__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl $R
  fi

  echo "########## stage 1d  our method r1 ##########"
  python src/run_intervention.py --name final504 --scope step --data "$D" $R
fi

if [ "$STAGE" = "all" ] || [ "$STAGE" = "2" ]; then
  for i in 2 3; do
    echo "########## stage 2  repeat r$i  KnowNo ##########"
    python src/run_knowno_v3.py --name "final504_r$i" --truth judge --calib "$C" --data "$D"
    echo "########## stage 2  repeat r$i  LAP ##########"
    python src/run_lap.py --name "final504_r$i" --variant super \
      --calib-data "$C" --test-data "$D" \
      --calib-knowno "$CK" \
      --test-knowno "results/final504_r${i}__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl"
    echo "########## stage 2  repeat r$i  ours ##########"
    python src/run_intervention.py --name "final504_r$i" --scope step --data "$D"
  done
  echo "########## spread across repeats ##########"
  python src/report_repeats.py --prefix final504 --data "$D"
fi

if [ "$STAGE" = "all" ] || [ "$STAGE" = "3" ] || [ "$STAGE" = "once" ]; then
  echo "########## stage 3  LofreeCP r1, the expensive one ##########"
  python src/run_lofreecp.py --name final504 --truth judge --calib "$C" --data "$D" $R
fi

if [ "$STAGE" = "all" ] || [ "$STAGE" = "4" ] || [ "$STAGE" = "once" ]; then
  echo "########## stage 4  per-sub-type breakdown, free, reads the cache ##########"
  if [ -n "$DRY" ]; then echo "(skipped in a dry run: there is nothing cached to report)";
  else python src/report_final.py; fi
fi

echo
echo "On the 258-pair go/no-go: KnowNo 0.4826 [0.4515, 0.5136], ours 0.7422 [0.7068, 0.7777]."
echo "Reference on AmbiK 200: No Help 0.50, Binary 0.52, KnowNo 0.5456, LAP 0.55, ours 0.5900."
