#!/usr/bin/env bash
# Re-adopt every conformal result after the qhat_from fix. NO API CALLS.
#
# qhat_from used np.quantile(level, method="higher"), which indexes by ceil(level*(n-1)) and
# returned one calibration score too high. Split conformal wants the ceil((n+1)(1-eps))-th
# smallest. Measured impact before the fix (src/validate_conformal.py):
#     KnowNo   AmbiK  0.0000   ours294 -0.0153
#     LAP      AmbiK -0.0050   ours294 -0.0085
#     LofreeCP AmbiK -0.0150   ours294 -0.0051
#
# Every runner resumes from its cached per-item file, so these commands recompute only the
# quantile and the summary. An OPENAI_API_KEY must be present because the client is constructed,
# but no request is sent as long as the caches are intact. Watch for "reusing cached" lines; if
# any run starts printing new [test n/N] lines with fresh content, stop it, because that means a
# cache was not found and you are paying for it.
set -e
CO=data/paired/final330/calib330_36.json
C27=data/paired/final102/final_calib27.json
AC=data/ambik/ambik_calib100_instructions.json
AD=data/ambik/ambik_sample200_instructions.json

echo "########## KnowNo ##########"
python src/run_knowno_v3.py --name ambik200 --truth judge --calib "$AC" --data "$AD"
python src/run_knowno_v3.py --name final294 --truth judge --calib "$CO" --data data/paired/final330/test330_294.json
python src/run_knowno_v3.py --name unscr30  --truth judge --calib "$CO" --data data/paired/unscreened/tmpl_e_30.json

echo "########## LAP (super) ##########"
python src/run_lap.py --name ambik200 --variant super --calib-data "$AC" --test-data "$AD" \
  --calib-knowno results/ambik/knowno_v3/ambik_calib100_instructions__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl \
  --test-knowno  results/ambik/knowno_v3/ambik200__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl
python src/run_lap.py --name final294 --variant super --calib-data "$CO" \
  --test-data data/paired/final330/test330_294.json \
  --calib-knowno results/final330/knowno_v3/calib330_36__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl \
  --test-knowno  results/final330/knowno_v3/final294__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl
python src/run_lap.py --name unscr30 --variant super --calib-data "$CO" \
  --test-data data/paired/unscreened/tmpl_e_30.json \
  --calib-knowno results/final330/knowno_v3/calib330_36__knowno_v3__gpt-4o-mini__truth-judge__calib.jsonl \
  --test-knowno  results/unscr30__knowno_v3__gpt-4o-mini__truth-judge__test.jsonl

echo "########## LofreeCP ##########"
python src/run_lofreecp.py --name ambik200 --truth judge --calib "$AC" --data "$AD"
python src/run_lofreecp.py --name final294 --truth judge --calib "$CO" --data data/paired/final330/test330_294.json
python src/run_lofreecp.py --name unscr30  --truth judge --calib "$CO" --data data/paired/unscreened/tmpl_e_30.json

echo "########## LAP (prompt), derived from the super caches, pure python ##########"
python src/emit_lap_prompt.py

echo
echo "Binary, No Help and our method use no conformal quantile and are unaffected."
