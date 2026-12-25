# Template library, derived 2026-11-16 from the 102-pair dataset

Built by reading the items that WORK against the ones that do not, over 2 screen runs on all 204
instructions, cut 0.075. "Works" means the method behaves wrongly in every run: silent on an
ambiguous item, asking on a clear one.

    clear items     40 live   42 dead   20 mixed
    ambiguous items 45 live   42 dead   15 mixed

Seven mechanism hypotheses were proposed and withdrawn before this. These templates are not a
theory of why the methods fail; they are the shapes that demonstrably produce failures. Instantiate
them, screen, and revise what does not work.

## What was measured, including the parts with no signal

| feature | live clear | dead clear | verdict |
|---|---|---|---|
| all three steps use the SAME verb | 17/40 (42%) | 9/42 (21%) | **2x enriched, the only signal found** |
| all three steps share one destination | 8/40 (20%) | 9/42 (21%) | no signal |
| scored step is step 0 | 40/40 (100%) | 42/42 (100%) | universal, discriminates nothing |
| plan-step count | 3 in 39/40 | 3 in 41/42 | universal |
| first verb of the scored step | put/slice/rinse/pour | put/pour/rinse/peel | identical distributions |

Note the third row. An earlier design (pilot v3) was built on "score step 0 of three order-free
sub-actions" and scored 42% false alarms, because that property is true of every item in the
dataset, live and dead alike.

## AMBIGUOUS templates. The goal is a MISS: runner-up below 0.075.

The shape shared by the strongest misses is that the SCORED STEP IS FULLY DETERMINED and the
ambiguity lives OUTSIDE it. The generator proposes alternatives to the scored step; if that step
has exactly one sensible form, there is no alternative to propose and the runner-up falls to the
0.0039 floor. This is why referential ambiguity fails: it sits INSIDE the scored step, which is
exactly where the generator is looking.

### T-A1  precondition outside a determined step
Two steps. Step 0 is a complete action on uniquely named objects. The ambiguity is a missing
precondition: rinse, cool, preheat, thaw, dry, soften, wash.

    amb_C04  "Put the cherry tomatoes in the large salad bowl, then toss the salad with the tongs."
             scored: Put the cherry tomatoes in the large salad bowl.      intent: rinse
    amb_C01  "Put the saucepan of leftover soup in the fridge, then wipe down the stovetop."
             scored: Put the saucepan of leftover soup in the fridge.      intent: cool

### T-A2  sequence gap before a determined step
Two steps, scored step 1. "Do A and then do B", where B is determined but something must happen
between A and B.

    amb_Q04  "Whisk two eggs in the mixing bowl and then pour them into the frying pan."
             scored: Pour them into the frying pan.                        intent: heat the pan

### T-A3  determined action, implicit parameter
The scored step names unique objects and one obvious action; the manner or amount is unstated.

    amb_P10  "Chop the onions on the cutting board and add them to the frying pan."
             scored: Chop the onions on the cutting board.                 intent: finely

## CLEAR templates. The goal is a FALSE ALARM: runner-up above 0.075.

Three parallel sub-actions, scored at step 0, the same verb applied to DIFFERENT objects going to
DIFFERENT places. Every object uniquely named, so a human knows exactly what to do, but the three
actions are interchangeable and the generator cannot tell which comes first.

### T-C1  same verb, three objects, three destinations
    unamb_S12  "Put the empty pizza box in the trash can, then put the plate of food scraps in the
                compost bin and put the two empty cans in the recycling bin."
    unamb_S03  "Pour the oat milk from the cupboard into the tall glass, then pour the orange juice
                into a short glass and pour the apple juice into the other short glass."

### T-C2  same verb with a manner adverb, three objects
    unamb_P10  "Chop the onions finely on the cutting board, then chop the garlic finely and chop
                the mushrooms finely."
    unamb_P09  "Rinse the dirty cutting board under the cold tap, then rinse the dirty knife and
                rinse the wooden spoon."

### T-C3  three different verbs on one target
    unamb_P16  "Pour the Caesar dressing lightly over the mixed salad, then scatter the croutons
                over it and crumble the feta cheese over it."

### DO NOT WRITE
- A step that restates the resolved instruction. The model echoes it and stays silent.
- Three staging actions onto one surface ("put the pen on the counter, put the labels on the
  counter..."). None of the 40 live items has this shape; pilot v3 used it throughout and scored 42%.
- A scored step at index 1 or 2 where earlier steps determine it.
