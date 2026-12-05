# Graded conformal sets on AmbiK: the enumeration stage is the bottleneck

Run 2026-12-05. `ambik200_graded`, 285 API calls, cap 4, scene filter 0.3,
option temperature 5.0, eps 0.05, calibrated on `ambik_calib100`.

## Result: does not beat the count rule, and the guarantee fails

| method | bal | margin vs intervention planner |
|---|---|---|
| intervention planner (count rule) | **0.6407** | |
| graded conformal, pooled calibration | 0.6027 | -0.0380, CI [-0.0947, +0.0201], ns |
| graded conformal, Mondrian bucket | 0.5600 | **-0.0807, CI [-0.1474, -0.0118], SIG** |
| KnowNo | 0.5388 | |

Mondrian by ballot size made it worse, not better. Bucketing gave the 2-option
ballots a lower threshold (0.004 against pooled 0.0046), which retained more
options, pushed more sets past size one, and cut specificity from 0.5106 to
0.4043. With 113 of 189 items on 2-option ballots that dominated the result.

## Coverage fails at every level, by 2.2 to 7.5 sigma

| target | achieved | sigma off | bal |
|---|---|---|---|
| 0.95 | 0.7831 | -7.5 | 0.6027 |
| 0.90 | 0.7037 | -6.4 | 0.6353 |
| 0.80 | 0.6243 | -4.3 | 0.5884 |
| 0.70 | 0.5397 | -3.4 | 0.5203 |

sd of realised coverage for split conformal is sqrt(eps(1-eps)/n) at n=96, so
these are far outside finite-sample variation. Not a tight-target problem: the
calibration is invalid at every setting.

## Root cause

The intended reading is absent from the ballot on **28.1% of calibration items
and 46.6% of test items**. The nonconformity distribution is therefore two
spikes rather than a spread:

| | model's probability on the true option |
|---|---|
| truth on the ballot | median 0.99, so nonconformity ~0.01 |
| truth off the ballot | median 0.005, so nonconformity ~0.995 |

The mixture weight is the off-ballot rate. Calibration puts 28% of its mass on
the high spike, so the 95th percentile falls inside it and qhat is 0.995,
giving a threshold near zero. Test puts 47% of its mass there, where the only
correct answer is "not listed" and the model scores it at a median of 0.005,
right at the threshold. About half of those fail, which is the observed 0.8095.

So the two splits are not exchangeable, and the non-exchangeability is not an
accident of the sampling: it is a difference in how often the generation stage
succeeds.

## The finding worth reporting

The bottleneck is enumeration recall, not the decision rule. On 47% of AmbiK
test items the planner never lists what the user meant, and no scoring layer or
calibration can grade an option that is not on the ballot.

This is why the count rule wins. It never requires the intended reading to be
present: it asks whenever more than one reading exists, correct or not. Every
scoring-based method, this one and KnowNo alike, needs the intended reading on
the ballot in order to score it. On naturalistic instructions, where
enumeration recall is poor, the simple rule is structurally advantaged.

It also explains the dataset split in all of this session's results. our_504 is
templated and single-step-scoped, so enumeration is reliable there (577 of 884
items yield exactly one reading, max 7). AmbiK is free-form and multi-step, so
enumeration both misses the truth half the time and occasionally blows up to
300 readings. The method is not dataset-sensitive by accident; it is sensitive
to a measurable property of the generation stage.

## Not blamed: the benchmark

KnowNo's own AmbiK runs achieve 0.815, 0.755 and 0.78 against a 0.80 target,
which is within about one sd. Their guarantee holds. The failure here is
specific to a nonconformity score built on a ballot the generation stage
populates unreliably, not to AmbiK's splits as such.
