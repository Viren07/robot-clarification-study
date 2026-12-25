#!/usr/bin/env bash
# DRIFT TEST, 2026-11-16.
#
# WHY. Re-running the corrected 102-pair dataset today moved every method DOWN by more than the
# four changed instructions can explain:
#
#   max possible effect of 2 ambiguous + 2 clear items = (2+2)/204 = 0.0196
#   observed   KnowNo -0.0307      LAP -0.0465        both exceed it
#
#   clear-half ask counts, zero overlap between the old and new run sets:
#       KnowNo  old 44,44,46,44   ->  new 50,48,49,50
#       LAP     old 53,52,54,54   ->  new 64,61,62,63
#
# The pipeline is identical (same eps, qhat, mc_temperature, and identical calibration stats
# 15/54 no-match and 1.37 mean true options, proving the calib cache was reused unchanged), and
# exactly 4 of 204 instructions differ. So the remaining candidate is that OpenAI's gpt-4o-mini
# snapshot changed between the old runs (Nov 9-15) and today. No system_fingerprint was stored,
# so it cannot be checked after the fact.
#
# THE TEST. Re-run AmbiK's 200-item sample today under a new name. AmbiK's data did not change at
# all, so any shift there is pure drift.
#
#   shift in AmbiK comparable to ours  ->  the model drifted. Every cross-date comparison is
#                                          invalid, and the whole AmbiK side must be re-run today
#                                          before the gap can be quoted.
#   AmbiK stable within its sd 0.0256 ->  the drift is specific to our items, which is a finding
#                                          in itself and needs its own explanation.
#
# Reference, AmbiK200 KnowNo measured Nov 15: runs 0.550, 0.535, 0.505, 0.565  mean 0.5387 sd 0.0256
set -e
D=data/ambik/ambik_sample200_instructions.json
C=data/ambik/ambik_calib100_instructions.json
echo "########## AmbiK 200, KnowNo, fresh run today (drift probe) ##########"
python src/run_knowno_v3.py --name ambik200_drift --truth judge --calib "$C" --data "$D"
echo
echo "Compare the balanced_accuracy below against the Nov 15 runs: 0.550 0.535 0.505 0.565"
echo "Inside that range  -> no drift, and our shift needs another explanation."
echo "Clearly below it   -> the model drifted; re-run the whole AmbiK side before quoting any gap."
