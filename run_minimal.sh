#!/usr/bin/env bash
# Batch G, MINIMAL-PAIR build. Same 60 ambiguous items as the pilot (two replaced, see
# pairs_minimal_g.OVERRIDE); the clear partners are rewritten as slot-filled twins.
#
# WHAT THIS TESTS. On the T-C1 clear template our method scores 0.9744 specificity (n=234); on
# slot-filled clear items, 0.7252 (n=222). If the minimal-pair conversion is doing its job, this
# run should land near the slot-filled figure, NOT near the pilot's 1.000.
#
# PREDICTION, recorded before the run:
#   our specificity drops from 1.000 to roughly 0.70-0.82
#   our balanced accuracy drops from 0.7917 to roughly 0.64-0.72
#   KnowNo moves toward its blind_150 figure of 0.4962 and away from the pilot's 0.3750
# A specificity that stays above 0.95 means the conversion did not remove the cue and the
# problem is in the ambiguous items, not the clear ones.
set -e
D=data/paired/minimal/tmpl_g_60_mp.json
C=data/paired/final330/calib330_36.json

if [ ! -f "$D" ]; then echo "missing $D -- run: python src/build_minimal.py"; exit 1; fi

echo "########## 1  KnowNo, ~360 calls ##########"
python src/run_knowno_v3.py --name mingp60 --truth judge --calib "$C" --data "$D"

echo "########## 2  our method, ~120 calls ##########"
python src/run_intervention.py --name mingp60 --scope step --data "$D"

echo
echo "THEN, free:   python src/report_minimal.py"
echo
echo "REFERENCE, our method's specificity by clear template:"
echo "   T-C1, three same-verb actions   0.9744  (n=234)"
echo "   slot filled, minimal pair       0.7252  (n=222)"
echo "   batch G pilot, T-C1             1.0000  (n=60)"
