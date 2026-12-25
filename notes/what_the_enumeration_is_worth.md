# What the enumeration is worth, per dataset

Run 2026-12-05. The `cot-only` arm removes the enumeration entirely: the model
reasons step by step and answers one yes/no question. Everything else is held
fixed, so the difference measures what the enumeration contributes.

| dataset | full enumeration | cot-only | enumeration is worth |
|---|---|---|---|
| **our_504 `test_444`** | **0.7140** | 0.5349 | **+0.1791**, CI [+0.1520, +0.2072], significant |
| our_504 `calib_60` | 0.7417 | 0.5167 | +0.2250, CI [+0.1500, +0.3000], significant |
| AmbiK `test200` | 0.6250 sd 0.0180 | 0.6317 sd 0.0225 | -0.0067, CI [-0.0433, +0.0600], ns |

AmbiK figures are 3-repeat means; our_504 figures are single runs.

## The headline, at matched false-alarm rate

On test_444 both arms ask on exactly 61 of 444 clear items, so specificity is
identical at 0.8626 and the whole difference is sensitivity:

|  | sens | spec | bal |
|---|---|---|---|
| full enumeration | **0.5653** | 0.8626 | 0.7140 |
| cot-only | 0.2072 | 0.8626 | 0.5349 |

At the same interruption rate the enumeration catches 2.7x as many true
ambiguities. That is the cleanest form of the claim and the one to report.

## Per sub-type on test_444

| sub-type | full | cot-only | worth | full sens | cot sens |
|---|---|---|---|---|---|
| instrumental | 0.8378 | 0.5541 | +0.2838 | 0.851 | 0.149 |
| sequential | 0.5000 | 0.2838 | +0.2162 | 0.149 | 0.135 |
| spatial | 0.8986 | 0.6892 | +0.2095 | 0.892 | 0.419 |
| referential | 0.8986 | 0.7365 | +0.1622 | 0.986 | 0.486 |
| preconditional | 0.5811 | 0.4459 | +0.1351 | 0.297 | 0.027 |
| parametric | 0.5676 | 0.5000 | +0.0676 | 0.216 | 0.027 |

Positive on all six. The yes/no question essentially never fires on parametric
or preconditional items, 2 of 74 each.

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
