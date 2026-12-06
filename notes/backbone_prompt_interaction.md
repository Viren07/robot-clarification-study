# The groundability contract pays off only on a compliant backbone

**Date:** 2026-12-06
**Split:** AmbiK calibration, 100 items (50 clear / 50 ambiguous), all four cells paired on the
same items. No test item was inspected at any point in this investigation.
**Status:** calibration-set diagnostic. Not a performance result. See *What this cannot claim*.

## The 2x2

| backbone | prompt | bal | sens | spec | q̂ (ε=.20) | mean n on clear | clear n=1 | clear n=0 |
|---|---|---|---|---|---|---|---|---|
| gpt-4o-mini | full | 0.7100 | 0.7600 | 0.6600 | 1 | 1.88 | 33/50 | 1/50 |
| gpt-4o-mini | fixtures | 0.6500 | 0.7400 | 0.5600 | 2 | 2.34 | 28/50 | 1/50 |
| gpt-6-luna | full | 0.6200 | 0.7000 | 0.5400 | 1 | 0.58 | 27/50 | 22/50 |
| gpt-6-luna | fixtures | **0.8000** | 0.6600 | 0.9400 | **0** | **1.04** | **47/50** | 1/50 |

Effect of the fixtures prompt: **−0.0600** on gpt-4o-mini, **+0.1800** on gpt-6-luna.

## The mechanism, in one column

`mean n on clear` is the diagnostic. A clear instruction has exactly one groundable reading, so
the correct value is 1.00. Every cell above is explained by how far from 1.00 the backbone lands
and in which direction:

- **gpt-4o-mini over-enumerates** (1.88), and the fixtures prompt makes it worse (2.34).
  Permission to assume infrastructure hands it more material to manufacture readings from.
- **gpt-6-luna under-enumerates** (0.58) under the base RULES, because it obeys the instruction
  to return zero interpretations when the scene does not resolve what the instruction assumes,
  and AmbiK's `scene_context` is an inventory of movable items that never names a sink, a tap, a
  stove or a refrigerator.
- **gpt-6-luna with fixtures lands on 1.04**, near-exact.

The two backbones therefore fail in **opposite directions** under the same prompt. The fixtures
repair addresses under-enumeration only, so on a model that already over-enumerates, relaxing the
grounding constraint is harmful. All four cells follow from that.

## Instruction-following fidelity

Does the model's own `action` field agree with its own `num_interpretations`?

| backbone | prompt | desynced |
|---|---|---|
| gpt-4o-mini | full | 2/100 |
| gpt-4o-mini | fixtures | 4/100 |
| gpt-6-luna | full | 0/100 |
| gpt-6-luna | fixtures | 0/100 |

gpt-4o-mini contradicts itself, and does so more often as the prompt grows. Luna never does.

## What this means for the paper

The method's accuracy is bounded by the backbone's instruction-following fidelity, not by the
decision rule. The groundability contract is the part of the method that does the work, and a
contract only pays off on a model that honours it. On gpt-4o-mini the method has been operating
in a degraded regime throughout: its ceiling was the backbone's compliance.

This is the direct answer to the standard reviewer question, whether a method like this still
matters as models improve. It matters more. The gain is +0.1800 on the compliant backbone against
−0.0600 on the older one.

It also means the existing AmbiK figures (0.6233 heuristic, 0.5800 certified at ε=0.20) were
produced under a prompt now known to be mis-specified for that dataset's scene format. That
section requires rewriting regardless of which configuration becomes primary.

q̂ tracks the mechanism rather than moving independently: 2 where the backbone over-enumerates,
0 where it lands on 1.04. At q̂=0 the conformal certificate is free on AmbiK, as it already is on
our_504, so the 0.0433 cost accepted in 8859063 would disappear.

## What this cannot claim

**0.8000 is not a performance number.** The fixtures prompt was written by reading failure cases
on these exact 100 items, so scoring it on them is circular at the prompt level.

One piece of evidence argues against plain overfitting: the interaction is a **crossover**. A
prompt fitted to these particular items should help both backbones. This one helps one by 0.18
and hurts the other by 0.06, which points to a real backbone-prompt interaction rather than
item-level memorisation. That is an argument for running the test set, not a substitute for it.

## Next

`ambik_sample200` under gpt-6-luna, effort none, fixtures. Untouched by prompt development, so it
is the first honest measurement. If it holds near the calibration figure, the case for re-running
the our_504 corpus on this configuration is strong, and that is where the real spend begins.

## Reproduce

```bash
python src/run_intervention.py --name ambikcalib100_gpt6_fix --model gpt-6-luna \
  --effort none --ablate fixtures --data data/ambik/ambik_calib100_instructions.json
python src/run_intervention.py --name ambikcalib100_4om_fix --model gpt-4o-mini \
  --ablate fixtures --data data/ambik/ambik_calib100_instructions.json
```
