# What the enumeration is worth, per dataset

Run 2026-12-05. The `cot-only` arm removes the enumeration entirely: the model
reasons step by step and answers one yes/no question. Everything else is held
fixed, so the difference measures what the enumeration contributes.

| dataset | full enumeration | cot-only | enumeration is worth |
|---|---|---|---|
| our_504 `calib_60` | **0.7417** | 0.5167 | **+0.2250**, CI [+0.1500, +0.3000], significant |
| AmbiK `test200` | 0.6250 sd 0.0180 | 0.6317 sd 0.0225 | -0.0067, CI [-0.0433, +0.0600], ns |

Both are 3-repeat means on AmbiK and single runs on calib_60.

## Per sub-type on our_504

| sub-type | full | cot-only | enumeration worth |
|---|---|---|---|
| spatial | 1.0000 | 0.6000 | +0.4000 |
| instrumental | 0.8500 | 0.5000 | +0.3500 |
| sequential | 0.6000 | 0.3000 | +0.3000 |
| parametric | 0.6500 | 0.5000 | +0.1500 |
| referential | 0.8000 | 0.7000 | +0.1000 |
| preconditional | 0.5500 | 0.5000 | +0.0500 |

## Why the two datasets differ

Asked directly whether a step is ambiguous, the model separates the two halves
by +0.034 on our_504 (mean proxy 1.167 ambiguous against 1.133 clear) and by
+0.26 on AmbiK (1.56 against 1.30).

So direct self-report already works on AmbiK and is near useless on our_504.
Our items are minimal pairs differing by one resolving detail, and a model asked
"is this ambiguous?" says no. The enumeration does not ask it to judge; it makes
it attempt to produce readings, and the second reading surfaces as a by-product.
AmbiK's ambiguities are coarser, a choice between named items, so the direct
question catches them and the enumeration adds nothing.

## What this settles for the paper

1. The enumeration is motivated, and the ablation proves it: +0.2250 on our
   dataset, significant.
2. The motivation is dataset-dependent, and honestly so. On naturalistic
   multi-step instructions the enumeration buys nothing, which is consistent
   with its recall collapsing there: the intended reading is off the ballot on
   46% of AmbiK test items against 24% of our clear items.
3. It explains why the published baselines sit at 0.48-0.51 on our_504 while
   reaching 0.52-0.56 on AmbiK. Every one of them reads the model's own
   uncertainty in some form, and that signal is nearly absent on minimal pairs.
4. Combined with Proposition 1, the account is complete: the method is a
   two-sample test on the singleton rate, the singleton rate carries signal only
   when the enumeration has decent recall, and recall is a measurable property
   of the dataset rather than of the decision rule.

## Outstanding

`cot-only` on `test_444` (888 calls) to confirm the +0.2250 on the test split
rather than the calibration split. The direction is unlikely to change given the
size of the effect and the consistency across five of six sub-types, but the
headline number should come from test_444.
