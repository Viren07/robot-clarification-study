#!/usr/bin/env bash
# The remaining methods on the unscreened 30 pairs. KnowNo is already done: 0.4167.
#
# WHY THIS MATTERS. The templates in docs/templates.md were derived from KnowNo's own screen
# metric, the runner-up probability under KnowNo's generation. So "the templates carry the
# hardness" is, so far, a statement about KnowNo and nothing else. These runs decide whether the
# templates encode difficulty that generalises or difficulty specific to the method they came
# from.
#
# WHAT EACH ONE IS WORTH, most informative first:
#   LofreeCP  the decisive one. Never screened against, and a different mechanism entirely
#             (sampling frequency and entropy, not a single-token probability). On AmbiK it sits
#             at 0.5012. docs/item_design_rules.md predicted in advance that probability-targeted
#             items leave it unmoved, and that prediction held on the 294-pair set (0.4524 ours
#             against 0.5012 AmbiK, a 4.9 point gap that does not clear zero). If LofreeCP drops
#             on unscreened template items, the templates generalise beyond the probability
#             signal, which is a NEW result and contradicts the earlier prediction.
#   OURS      does our own method also degrade on template items it has never seen? It scores
#             0.7143 on the 294-pair set, which includes the screened template tier. On items
#             from the same templates but never screened, a similar figure makes the method
#             claim considerably stronger.
#   LAP       cheap, since it reuses KnowNo's generation, but it is correlated with KnowNo by
#             construction so it is weak independent evidence.
#   Binary    asks on about 5% of items on any dataset, so it is floored and uninformative.
#   No Help   exactly 0.5000 by construction. Run only so the table has no gaps.
#
# Costs: LofreeCP about 1,200 calls, ours 60, LAP about 0 new generation, Binary and No Help 120.
set -e
D=data/paired/unscreened/tmpl_e_30.json
C=data/paired/final330/calib330_36.json
CK=results/final330/knowno_v3/calib330_36__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl
TK=results/unscr30__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl
STAGE="${STAGE:-1}"

if [ "$STAGE" = "all" ] || [ "$STAGE" = "1" ]; then
  echo "########## 1a  our method ##########"
  python src/run_intervention.py --name unscr30 --scope step --data "$D"

  echo "########## 1b  No Help + Binary ##########"
  python src/run_binary_nohelp.py --data "$D" --tag unscr30 --plan-steps

  echo "########## 1c  LAP, reusing KnowNo's generation ##########"
  python src/run_lap.py --name unscr30 --variant super \
    --calib-data "$C" --test-data "$D" --calib-knowno "$CK" --test-knowno "$TK"
fi

if [ "$STAGE" = "all" ] || [ "$STAGE" = "2" ]; then
  echo "########## 2  LofreeCP, the decisive one, ~1,200 calls ##########"
  python src/run_lofreecp.py --name unscr30 --truth judge --calib "$C" --data "$D"
fi

echo
echo "COMPARE AGAINST, same calibration, same backbone:"
echo "   method      AmbiK    ours 294   template_78   unscreened_30"
echo "   KnowNo      0.5392   0.4422     0.3194        0.4167  <- done"
echo "   LAP         0.5225   0.4439     0.2917        ?"
echo "   LofreeCP    0.5012   0.4524     0.4236        ?"
echo "   Binary      0.5300   0.5204     0.5278        ?"
echo "   OURS        0.6250   0.7143     -             ?"
