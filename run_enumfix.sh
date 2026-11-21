#!/usr/bin/env bash
# ITEM 7: the enumeration fix, measured head to head against the published method.
#
# DIAGNOSIS, from reading all 16 items that ever enumerated 8 or more readings. The blow-ups are
# not quantifiers, which is what was assumed on 2026-11-18. The model invents a slot the
# instruction never raised and enumerates the scene across it, often breaking the constraints the
# instruction does state:
#     ambik_0817_clear  both fillings named, yet 66 readings over the second filling
#     unamb_S01         no destination asked for, yet 25 readings over destinations
#     unamb_R13         target named, yet 14 readings over other targets
#     ambik_0466_amb    "meat" -> 21 readings including cottage cheese, milk, beef broth
#     ambik_0526_amb    "another fruit" -> 42 readings including cucumber, tomato, radish
#
# THREE of those five are CLEAR items, where the runaway count fires a false alarm and costs
# accuracy directly. So this is not only a cost and variance problem as previously recorded.
#
# WHY NOT A CAP. Measured on 2026-11-18: capping at 10 costs two points, because it truncates
# genuine and spurious enumerations alike. These rules remove the spurious ones by construction
# and leave a genuine choice such as "which meat" intact and still above one.
#
# PREDICTION, recorded before the run. False alarms should fall on both datasets, so the clear
# half improves. Genuinely ambiguous items keep more than one reading, so the ambiguous half
# should hold. Expected direction: up on both, with the larger gain on AmbiK, which had 21 of
# the 23 blow-up item-runs.
#
# ~404 calls.
set -e
U=data/paired/unscreened/tmpl_ef_102.json
A=data/ambik/ambik_sample200_instructions.json

echo "########## enumfix on the unscreened 102 ##########"
python src/run_intervention.py --name unscr102 --scope step --ablate enumfix --data "$U"
echo "########## enumfix on AmbiK ##########"
python src/run_intervention.py --name ambik200 --scope step --ablate enumfix --data "$A"

echo
echo "COMPARE AGAINST the published method on the same items:"
echo "   unscreened 102   0.7745   AUROC 0.7793   false alarms 4/102    max n seen 25"
echo "   AmbiK            0.6250   AUROC 0.6373   (3-run mean, sd 0.0180)  max n seen 156"
echo
echo "Then, with no further API calls:"
echo "   python src/compare_enumfix.py"
