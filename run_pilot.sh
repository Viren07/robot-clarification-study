#!/usr/bin/env bash
# BATCH G PILOT: 60 unscreened pairs, 10 per sub-type, 10 per scene, on six NEW scenes
# (S32-S37). Decides whether the remaining 192 pairs toward 504 are worth writing.
#
# WHY ONLY TWO METHODS. A full six-method pass on 504 pairs costs about 30,000 calls, 25,000 of
# them LofreeCP at 20 samples per item. This pilot is about 480 calls. If the templates do not
# transfer to new scenes, that is 480 spent instead of 30,000.
#
# WHY NEW SCENES. docs/templates.md was derived on S1-S10 and every unscreened item already
# lives on S11-S31. Measuring the templates on either would measure them on the material they
# were fitted to.
#
# PREDICTION, recorded before the run. The unscreened 102 measured 0.4314 on KnowNo pooled, on
# the corrected split-conformal quantile. If the templates are a recipe that transfers, this
# batch lands within about 0.05, so 0.38 to 0.48. Near 0.50 means the earlier batches were
# carrying scene-specific structure from S11-S31 and the scale-up does not hold. Far below 0.38
# is equally informative: it would mean the earlier batches were diluted by their scenes.
#
# Per sub-type at n=10 the interval is about +/-0.31, so the per-type ordering here means
# nothing. Read the pooled figure only.
set -e
D=data/paired/unscreened/tmpl_g_60.json
C=data/paired/final330/calib330_36.json
CK=results/final330/knowno_v3/calib330_36__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl

if [ ! -f "$D" ]; then echo "missing $D -- run: python src/build_pilot.py"; exit 1; fi

echo "########## 1  KnowNo, ~360 calls ##########"
python src/run_knowno_v3.py --name pilotg60 --truth judge --calib "$C" --data "$D"

echo "########## 2  our method, ~120 calls ##########"
python src/run_intervention.py --name pilotg60 --scope step --data "$D"

echo
echo "THEN, free:"
echo "   python src/report_pilot.py"
echo
echo "COMPARE AGAINST (AmbiK / ours294 / unscreened 102), corrected quantile:"
echo "   KnowNo    0.5400 / 0.4269 / 0.4314      <- pass band for this batch: 0.38 to 0.48"
echo "   OURS      0.6250 / 0.7143 / 0.7745"
