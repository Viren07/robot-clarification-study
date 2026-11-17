#!/usr/bin/env bash
# The unscreened template test. 30 pairs written strictly to docs/templates.md, never screened,
# never revised. One run, whatever it says.
#
# Calibrated on calib330_36, the same held-out set the 294-pair results used, so the number is
# directly comparable to the tier figures in docs/results_table.md:
#     template_78 (screened)  0.3194
#     original_102 (screened) 0.4333
#     blind_150 (unscreened)  0.5152
set -e
D=data/paired/unscreened/tmpl_e_30.json
C=data/paired/final330/calib330_36.json

python src/run_knowno_v3.py --name unscr30 --truth judge --calib "$C" --data "$D"
