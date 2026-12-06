# Second backbone: gpt-6-luna

**Date:** 2026-12-06
**Backbone:** `gpt-6-luna`, `reasoning_effort="none"` (the only GPT-6 setting that still
returns logprobs and accepts `temperature`, so the only one where the logprob baselines
could ever be run). Temperature 0, deterministic, single pass.
**Spend:** roughly 2,000 calls, under one dollar.

## Headline

**Best configuration: `gpt-6-luna` + the `fixtures` arm, our_504 = 0.7297, false-ask 0.0833,
bound holds at eps 0.20 with q-hat 0.**

Balanced accuracy against `gpt-4o-mini` + full (0.7140) is +0.0157 at p = 0.2852: a tie. The
false-ask rate is where the backbone pays, dropping 0.1374 to 0.0833, a **39.3% relative
reduction at McNemar p = 0.00877**, with no significant sensitivity cost (-0.0225, p = 0.2820).
For a planner that interrupts a person, that is the axis that matters.

The `fixtures` repair is itself significant on Luna: +0.0339, CI [+0.0111, +0.0570], p = 0.0054.

### Correction to an earlier claim in this file

An earlier revision stated that a stronger backbone *widens* the method's blindness on
sequential and preconditional ambiguity. That was wrong: it was the zero-enumeration prompt
defect, not a backbone property.

| | P(1\|amb) | P(1\|clr) | bal |
|---|---|---|---|
| sequential, 4o full | 0.8514 | 0.8514 | 0.5000 |
| sequential, luna full | 0.9324 | **0.8108** | 0.4392 |
| sequential, luna fixtures | 0.9189 | 0.9324 | 0.5068 |
| preconditional, 4o full | 0.7027 | 0.8649 | 0.5811 |
| preconditional, luna full | 0.9324 | **0.6486** | 0.3581 |
| preconditional, luna fixtures | 0.9054 | 0.9459 | 0.5203 |

The below-chance figures came from `P(1|clr)` collapsing, not from worse detection. With the
prompt repaired both backbones sit at chance. The correct limitation: **enumeration is blind to
ordering and precondition ambiguity on both backbones equally**, with `P(1|amb)` at 0.85 to 0.92
throughout. The backbone does not touch it.

What is robust is the substitution side: instrumental 0.8378 to 0.9122, spatial 0.8986 to
0.9797, referential 0.8986 to 0.9257, consistent across the prompt change.

## our_504, the primary result

| | q̂ | bal | sens | spec | FA | bound | false asks: zero / over |
|---|---|---|---|---|---|---|---|
| `gpt-4o-mini`, full | 0 | 0.7140 | 0.5653 | 0.8626 | 0.1374 | holds | 3 / 58 |
| `gpt-6-luna`, full | 0 | 0.6959 | 0.5383 | 0.8536 | 0.1464 | holds | 48 / 17 |
| **`gpt-6-luna`, fixtures** | 0 | **0.7297** | 0.5428 | **0.9167** | **0.0833** | holds | **2 / 35** |

The three configurations fail differently on clear items. `gpt-4o-mini` over-enumerates (58
items); Luna under-enumerates to zero under the base prompt (48 items) but over-enumerates on
only 17, three times fewer. The `fixtures` arm removes the zero failure without importing
`gpt-4o-mini`'s over-enumeration, which is why it wins on specificity.

Paired on 888 items: delta **−0.0180**, 95% CI [−0.0467, +0.0104], McNemar 76 / 92,
p = 0.2471. A tie, point estimate slightly against the newer model.

q̂ = 0 on both, so the certified rule *is* the shipped rule and the certificate is free.

### The crossover underneath the tie

| sub-type | `gpt-4o-mini` | `gpt-6-luna` | delta |
|---|---|---|---|
| referential | 0.8986 | 0.9527 | +0.0541 |
| instrumental | 0.8378 | 0.8919 | +0.0541 |
| spatial | 0.8986 | 0.9797 | +0.0811 |
| parametric | 0.5676 | 0.5541 | −0.0135 |
| sequential | 0.5000 | 0.4392 | −0.0608 |
| preconditional | 0.5811 | 0.3581 | **−0.2230** |

The gains and losses cancel. Substitution sub-types move toward ceiling; ordering and
precondition sub-types fall below chance.

Below chance is anti-prediction, and the mechanism is in Proposition 1: `P(1|amb)` is
**0.9324** for both sequential and preconditional. On 93% of those ambiguous items the
planner enumerates exactly one groundable reading and acts.

That follows from what the method asks. Sequential and preconditional ambiguity is not about
*which object to ground*; it concerns order and prior state. A model that grounds more
decisively answers "one" more confidently, so a stronger backbone pushes the method toward
ceiling where it works and further below chance where it does not.

**Limitation, stated properly:** enumeration over groundable readings detects substitution
ambiguity and is blind to ordering and precondition ambiguity. A stronger backbone widens
that blindness rather than closing it.

Proposition 1 holds to 0.000000 across all six sub-types on the new backbone, which is
evidence the identity is structural rather than fitted to one model.

## AmbiK, the robustness check

| | calibration | q̂ | bal | FA | bound |
|---|---|---|---|---|---|
| `gpt-4o-mini`, full | `calib100` | 1 | 0.5800 | 0.1500 | **void** (see below) |
| `gpt-6-luna`, fixtures | `calib100` | 0 | 0.6350 | 0.2300 | **FAILED** |
| `gpt-6-luna`, fixtures | `calibpaired200` | 1 | **0.6000** | 0.1300 | **holds** |

Heuristic reference (`ask iff count != 1`) on the new configuration: 0.6350.
Heuristic on the old: 0.6233. Paired: McNemar 22 / 21, **p = 1.000**. A tie.

So the first valid AmbiK certificate in the project, at 0.6000, costing 0.0350 against the
uncertified rule.

## Three defects this exposed

### 1. The AmbiK certificate was never valid

Split conformal requires exchangeability between calibration and test. The two AmbiK splits
came from different CSVs and differed structurally:

| | pairing | instr | steps | safety share |
|---|---|---|---|---|
| `calib100` | **unpaired** | 154ch | 5.0 | 13% |
| `test200` | 100 pairs | 101ch | 7.0 | 40% |

AmbiK's calibration CSV stores one task per row, so it has no clear/ambiguous twins at all.
The bound held on `gpt-4o-mini` by luck; on Luna the luck ran out and FA came in at 0.2300
against a 0.20 target. The 0.5800 recorded as "certified at 80%" never was.

Fixed by `src/build_ambik_calib_paired.py`: 100 pairs held out from test200's own pool,
same `build()`, disjoint indices, matched type shares. Our own splits are identical on every
dimension, which is why the bound holds there robustly, and that contrast favours our
benchmark.

### 2. The nonconformity score acted on zero-reading items

`dev = |count - 1|` treats zero and two as equidistant from one. Two readings means "I could
act two ways"; zero means the planner grounded nothing and cannot act. At q̂ = 0, dev asks on
both, so the flaw was invisible on our_504. At q̂ = 1 on AmbiK, `dev(0) = 1` is not `> 1`, so
the certified rule **acted on all 11 zero-reading test items**.

Replaced by `asym`: zero maps to infinity and is a hard ask at any threshold; conformal
governs multiplicity alone. Free where q̂ = 0 (our_504 identical at 0.7140 and 0.6959), better
where q̂ ≥ 1 (AmbiK 0.5950 → 0.6000), safe in both.

### 3. Three instances of one bug in the scoring code

`--score` was silently ignored in `repeats_table` (711c67c), the `ours` conformal section
(996994b), and the Mondrian per-group false-ask rate (9778118). The third compared a raw
count against a dev-derived threshold and printed per-group FA of 0.808 to 0.909 while
overall specificity was 0.8896. All three are now score-driven. Two blocks of commentary also
carried `gpt-4o-mini`'s numbers hardcoded and misreported any other backbone.

## What GPT-6 does better, and it is not accuracy

| | desynced `action` vs own count |
|---|---|
| `gpt-4o-mini`, full | 2/100 |
| `gpt-4o-mini`, fixtures | 4/100 |
| `gpt-6-luna`, full | 0/100 |
| `gpt-6-luna`, fixtures | 0/100 |

Luna never contradicts its own output contract and `gpt-4o-mini` does so more as the prompt
grows. On the AmbiK calibration 2x2 the fixtures prompt was worth **+0.18 to Luna and −0.06
to `gpt-4o-mini`**: a specification pays off only on a model that honours it. That gain did
not transfer to test-set accuracy, but the compliance property is real and worth one sentence
in the paper.

## Also worth noting

A prompt-dataset interaction: the base RULES instruct zero interpretations when the scene does
not resolve the instruction, and AmbiK's `scene_context` is an inventory that never names a
sink, tap, stove or fridge. Luna obeys; `gpt-4o-mini` did not. Zero-count clear items went
44% (effort none) and 58% (effort medium) against `gpt-4o-mini`'s 2%, with 25 of 29 asking
about a missing fixture. The `fixtures` arm repairs this, cutting it to 5%.

The combination blow-up survives the backbone change and is now characterised exactly:
`n=351` on *"Take two items from fridge"*, which is C(27,2), with the model's own count
disagreeing with its list (351 against 378 = C(28,2)). The `enumfix` arm already forbids
listing combinations of two open choices; it is simply not in the `fixtures` arm.

## Not run

Every baseline on Luna (KnowNo, LAP, LofreeCP, Binary, No Help), so no comparison table exists
on this backbone. Repeats of either test pass. The `cot-only` arm, so whether enumeration still
pays at +0.1791 on a better backbone is unknown.

## Motivated next steps

- **`opendims` on Luna, 888 calls.** Built for exactly the sequential/preconditional failure,
  adding quantity, duration and prior state as enumerable dimensions. It scored 0.5090 on
  `gpt-4o-mini`, worse than `cot-only`, and given the compliance result that failure is
  plausibly the old backbone rather than the idea.
- **`fixtures` on Luna for our_504**, targeting the 48 of 444 zero-count clear items that are
  costing specificity (0.8536 against 0.8626).
- **`enumfix` combined with `fixtures`** on AmbiK, since they address different failures.
