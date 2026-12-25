#!/usr/bin/env bash
# ABLATION of our method. Tier 1 item 3.
#
# The method is enumeration + a groundability constraint + the scene. Each arm removes exactly
# one, so the contribution of each can be read off. Without this the paper cannot say whether
# the enumeration does the work or whether any prompted reasoning would reach the same number.
#
#   full        the method as published. ALREADY RUN, nothing to do.
#   no-ground   enumerate, but drop "must be executable using objects described in the scene".
#   no-scene    keep enumeration and groundability wording, withhold the environment.
#   cot-only    no enumeration: reason step by step, then one yes/no question. This is the arm
#               that matters most, because if it matches `full` the enumeration is decorative.
#
# Two datasets, AmbiK and the unscreened 102, so the ablation is not read off one set.
# 3 arms x (200 + 204) items = about 1,200 calls. Cheaper than the 2,700 first estimated,
# because each arm is one call per item rather than one per option.
set -e
A=data/ambik/ambik_sample200_instructions.json
U=data/paired/unscreened/tmpl_ef_102.json

for V in no-ground no-scene cot-only; do
  echo "########## $V on the unscreened 102 ##########"
  python src/run_intervention.py --name unscr102 --scope step --ablate "$V" --data "$U"
  echo "########## $V on AmbiK ##########"
  python src/run_intervention.py --name ambik200 --scope step --ablate "$V" --data "$A"
done

echo
echo "REFERENCE, the full method already measured:"
echo "   unscreened 102   0.7745   AUROC 0.7793   false alarms 4/102"
echo "   AmbiK            0.6250   AUROC 0.6373   (mean of 3 runs, sd 0.0180)"
echo
echo "READ IT AS:"
echo "   cot-only close to full   -> the enumeration adds nothing, the method is a CoT prompt"
echo "   no-ground close to full  -> groundability adds nothing"
echo "   no-scene close to full   -> the scene adds nothing and the method is not grounded at all"
echo "   all three well below     -> every component earns its place"
