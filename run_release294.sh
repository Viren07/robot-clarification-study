#!/usr/bin/env bash
# GO / NO-GO on the repaired release. 294 pairs, KnowNo and our method only.
#
# WHAT IT DECIDES. blind_150's repair rewrote 50 clear partners and regenerated all 264 of its
# instructions from their plan steps. If that removed the difficulty, writing the remaining 210
# pairs on the same design is wasted. About 2,500 calls here protects the ~30,000 a full
# six-method pass on 504 pairs will cost.
#
# THESE ARE NOT PAPER NUMBERS. The calibration split is throwaway (see src/build_release.py):
# the real one is drawn from the finished 504 so it represents every component. The final qhat
# will differ and the test pool will be larger.
#
# PREDICTION, recorded before the run. The minimal-pair readings so far were KnowNo 0.4962 on
# blind_150 and 0.4750 on batch G, ours 0.6742 and 0.7583. On the repaired 258-pair test split:
#     KnowNo  0.42 to 0.54      above 0.55 means the repair removed the difficulty
#     OURS    0.63 to 0.80      below 0.60 means the repair broke our method's signal too
# A KnowNo figure near 0.50 with ours near 0.70 is the expected result and is a pass: it says
# the conformal method is at chance on minimal pairs while enumeration is not.
set -e
D=data/paired/release/test_tmp258.json
C=data/paired/release/calib_tmp36.json

if [ ! -f "$D" ]; then echo "missing $D -- run: python src/build_release.py"; exit 1; fi

echo "########## 1  KnowNo, ~1,900 calls (calibration + test) ##########"
python src/run_knowno_v3.py --name rel258 --truth judge --calib "$C" --data "$D"

echo "########## 2  our method, ~520 calls ##########"
python src/run_intervention.py --name rel258 --scope step --data "$D"

echo
echo "THEN, free:   python src/report_release.py"
