# Negative result: the opendims arm. Do not rerun it.

Run 2026-11-30 on calib_60, both arms, same items, same code version.

| sub-type | full bal | sens | spec | opendims bal | sens | spec |
|---|---|---|---|---|---|---|
| referential | 0.8000 | 0.90 | 0.70 | 0.6000 | 1.00 | 0.20 |
| instrumental | 0.8500 | 0.80 | 0.90 | 0.5500 | 1.00 | 0.10 |
| spatial | 1.0000 | 1.00 | 1.00 | 0.4500 | 0.90 | 0.00 |
| parametric | 0.6500 | 0.50 | 0.80 | 0.5000 | 0.90 | 0.10 |
| sequential | 0.6000 | 0.30 | 0.90 | 0.5000 | 1.00 | 0.00 |
| preconditional | 0.5500 | 0.30 | 0.80 | 0.5000 | 0.80 | 0.20 |
| **pooled** | **0.7417** | 0.63 | 0.85 | **0.5167** | 0.93 | 0.10 |

Paired bootstrap over the 60 pairs, opendims minus full: **-0.2250, 95% CI
[-0.3083, -0.1417]**.

## The diagnosis was right and the cure was wrong

Sensitivity rose on every sub-type, which confirms the model can generate the
missing reading once the prompt permits it. Capability was never the limit.
But the permission proved unconditional and specificity fell to 0.10. The
"a dimension already fixed is settled" rule did not bite: mean readings on
clear items went from 1.167 to 2.383, against 1.900 to 2.917 on ambiguous
items, so both distributions shifted up by about 1.1 and the separation
*shrank* from +0.733 to +0.533. It added noise, not signal.

What it invents on already-resolved instructions:

- `unamb_I18` "Stir **the bag of dried lentils in the cupboard** into the
  large stockpot" produced readings for lentils *on the counter* and *on the
  kitchen table*. It invented scene objects, which the untouched object
  constraint was meant to forbid.
- `unamb_P35` "Decant **both** bags of plain flour" produced quantity 2,
  quantity 1, and "one bag".

## Salvage routes, all closed, all checked for free

| rule | bal |
|---|---|
| full alone | 0.7417 |
| AND with full | 0.7250 |
| OR with full | 0.5333 |
| best count threshold on opendims (k=3) | 0.5500 |

## The finding this buys

The object-grounding constraint is not a filter bolted onto the method, it is
the discriminator itself. Grounding works because it cannot be satisfied
spuriously: an object the scene does not contain is catchable. Quantity,
duration and prior state have no external referent, so licence to enumerate
them is licence to hallucinate ambiguity.

So G2 and G3 are unreachable *within an enumerate-and-count architecture*,
and for a structural reason rather than a capability one. This is the same
reason the slot planner failed: probing a step in isolation gave it no
referent either. Any working method must supply a referent per dimension.

The arm stays in the code as `--ablate opendims` so the result is
reproducible. It is a reported negative arm, not a candidate.
