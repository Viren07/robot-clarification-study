# Non-determinism at temperature 0, on both backbones

**Date:** 2026-12-06
**Status:** retraction plus a measurement. Affects how every single-pass number in this repo
should be reported, not what any of them are.

## What I claimed, and why it was wrong

Earlier commits and messages stated that `reasoning_effort="none"` keeps `temperature` at 0,
"so it is deterministic and a single pass is a valid comparison". The first half is true. The
conclusion does not follow.

Measured directly: the same 20 items of `calib_60` run twice through `gpt-6-luna`,
`effort=none`, `fixtures`, `temperature=0`:

| | differing across the two runs |
|---|---|
| `num_interpretations` | **0 / 20** |
| listed interpretations | 2 / 20 |
| raw model output | 2 / 20 |

So the decision was stable on every item, but the text was not. Both differing items are pure
paraphrase of a single reading:

> A: "Stir the bag of dried lentils located in the cupboard into the large stockpot using the
> wooden spoon."
> B: "Pour the dried lentils from the bag in the cupboard into the large stockpot and stir
> them with the wooden spoon."

## This is an API property, not a GPT-6 property

Measured on `gpt-4o-mini`'s own three AmbiK repeats, 200 items:

| backbone | text varies | **count varies** |
|---|---|---|
| `gpt-6-luna` | 2/20 (10%) | **0/20** |
| `gpt-4o-mini` | 138/200 (69%) | **37/200 (18.5%)** |

`gpt-4o-mini` is substantially *less* stable, and it varies at the level that changes the
method's decision, not merely its wording. The sample sizes and splits differ (20 items of
`calib_60` against 200 of `ambik_test200`), so this is indicative rather than a matched
comparison, but the direction is consistent with every other compliance measurement in
`notes/backbone_prompt_interaction.md`.

## What this does and does not change

**Does not change any reported number.** The runs are what they are.

**Does not bias the backbone comparison.** `final504` (gpt-4o-mini) and `t444_gpt6_fix`
(gpt-6-luna) are both single-pass on `test_444`, so neither side gained from repeat selection.
The −0.0180 and +0.0157 figures stand as computed.

**Does mean every single-pass figure lacks a standard deviation.** That includes the our_504
headline on both backbones. The AmbiK figures carry sd 0.0161 from three repeats; the our_504
figures carry none, and a reviewer will ask.

**Does mean `gpt-4o-mini`'s single-pass numbers are the shakier ones**, given 18.5% count
variation across its own repeats.

## Fix

Two further repeats of `test_444` on each of the two headline configurations, 3,552 calls:

```bash
for r in r2 r3; do
  python src/run_intervention.py --name t444_4om_$r --model gpt-4o-mini \
    --data data/paired/release/test_444.json
  python src/run_intervention.py --name t444_gpt6_fix_$r --model gpt-6-luna \
    --effort none --ablate fixtures --data data/paired/release/test_444.json
done
```

That gives both 0.7140 and 0.7297 an sd and lets the +0.0157 be tested across draws rather
than on one each.

## Separate disclosure item

`model_resolved`, newly captured in 036842f, comes back as the bare alias `gpt-6-luna`: the API
exposes no dated snapshot for this model. The paper cannot pin exact weights and should say so.
