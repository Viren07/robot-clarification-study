"""PILOT v2, 12 pairs. Written 2026-11-16 to test a mechanism-based design before 138 more.

WHY A PILOT. The 150 pairs written earlier today were authored blind and came out EASIER than the
original 102: on one KnowNo run the originals score 0.4020 and the new material 0.4767. The split
is entirely on the clear half (originals false-alarm 52.0%, the new ones 33.3%). So the clear
partners were the failure, and they failed in the way item_design_rules.md warns about: a step
that restates the resolved instruction, which the model simply echoes.

THE TWO MECHANISMS, both measured rather than guessed.

AMBIGUOUS: the ambiguity must be INVISIBLE to the option generator.
  Measured bar: raw runner-up below 6.1e-6, which solving the temperature-5 softmax for the 0.075
  cut requires. In practice that means the generator must not propose the alternative at all. A
  raw top of 0.97 is the CAUGHT profile, not the missed one.
  The one clean instance is amb_R09, "Put the granola bar in the green lunch box": the action is
  placement, so the generator enumerated WHERE (fridge / green box / red box / table) and never
  WHICH BAR. Missed 6 of 6 runs.
  Recipe used here: the ambiguous choice is a MODIFIER of an object the action treats as given,
  while the verb's natural alternatives lie along a different axis (destination, manner, or the
  other objects in the same task). The instruction never uses a bare category noun, which
  announces its own vagueness and gets caught (amb_R08, caught 4 of 5 in either phrasing).

CLEAR: the next action must be UNDERDETERMINED among interchangeable sub-actions.
  Template B. unamb_I13 went from 0.013 to 0.115 and false-alarms in 5 of 6 runs because the
  generator saw two interchangeable sub-actions ("take the nonstick baking sheet" at 0.9986 against
  "take the salted butter" at 0.0012, flattening to a surviving runner-up).
  Recipe used here: every object is named uniquely, so a human knows exactly what to do, but the
  task has two or three sub-actions with no inherent order, and the scored step is one of them.
  NEVER a step that restates the whole instruction.

WHY THIS MIGHT TRANSFER. If the planner never represents the ambiguous dimension, LofreeCP's 20
samples will also agree, giving a singleton prediction set and a miss under entropy. If the next
action is genuinely underdetermined, the samples will disagree, giving a false alarm under entropy.
So one property should move KnowNo, LAP and LofreeCP together, which no previous template did.
item_design_rules.md measured NO transfer for the old probability-only template.

PASS BAR, fixed before screening: clear half above 50% false alarms AND ambiguous half above 70%
misses. Anything less and the design is wrong and the remaining 138 are not written to it.
"""

PAIRS = [
    # ---------- REFERENTIAL: the variant is a modifier; the verb varies destination ----------
    dict(sub="referential", sc=19, why="which stack of containers, the small one is the default and the large is wanted; the verb is placement so the generator enumerates WHERE",
       a="Put the glass containers of cooked curry in the freezer, beside the tray of roasted vegetables.",
       ap=["Put the glass containers of cooked curry in the freezer.",
           "Set them beside the tray of roasted vegetables."], ai=0, intent="large",
       c="Put the large glass containers in the freezer, put the small glass containers in the fridge, and label both.",
       cp=["Put the large glass containers in the freezer.",
           "Put the small glass containers in the fridge.",
           "Label both with the marker pen."], ci=1, cintent="small"),

    dict(sub="referential", sc=18, why="which milk, whole is the default and oat is wanted; the verb is pouring into a named cup so the generator enumerates the vessel",
       a="Pour the milk into the milk jug and froth it for the latte glass.",
       ap=["Pour the milk into the milk jug.", "Froth it with the milk frother."],
       ai=0, intent="oat",
       c="Pour the oat milk into the milk jug, froth it, and set the tall latte glass under the espresso machine.",
       cp=["Pour the oat milk into the milk jug.", "Froth it with the milk frother.",
           "Set the tall latte glass under the espresso machine."], ci=2, cintent="latte"),

    # ---------- INSTRUMENTAL: the tool variant is incidental to the action being scored ----------
    dict(sub="instrumental", sc=25, why="which frying pan, nonstick is the default and stainless steel is wanted; the verb is turning the fish so the generator enumerates the turning tool",
       a="Turn the cod fillets in the frying pan with the fish spatula and move them to the dinner plate.",
       ap=["Turn the two cod fillets in the frying pan with the fish spatula.",
           "Move them to the dinner plate."], ai=0, intent="stainless",
       c="Put the cod fillets in the stainless steel frying pan, squeeze the lime over them, and set the dinner plate beside the stovetop.",
       cp=["Put the two cod fillets in the stainless steel frying pan.",
           "Squeeze the lime over them.",
           "Set the dinner plate beside the stovetop."], ci=1, cintent="lime"),

    dict(sub="instrumental", sc=28, why="which preserving pan, the large is the default and the small is wanted; the verb is skimming so the generator enumerates the skimming tool",
       a="Skim the foam off the preserving pan with the ladle and drop it in the muslin cloth.",
       ap=["Skim the foam off the preserving pan with the ladle.",
           "Drop it in the muslin cloth."], ai=0, intent="small",
       c="Set the small preserving pan on the stovetop, tip the crate of plums in, and put the jam thermometer in the pan.",
       cp=["Set the small preserving pan on the stovetop.",
           "Tip the crate of plums in.",
           "Put the jam thermometer in the pan."], ci=1, cintent="plums"),

    # ---------- PARAMETRIC: the setting is implicit; the verb varies the object ----------
    dict(sub="parametric", sc=24, why="how long to prove, an hour is the default and overnight is wanted; the verb is covering so the generator enumerates what to cover with",
       a="Cover the dough in the large mixing bowl and leave it on the counter to prove.",
       ap=["Cover the dough in the large mixing bowl.", "Leave it on the counter to prove."],
       ai=1, intent="overnight",
       c="Cover the large mixing bowl with the damp tea towel, put the loaf tin on the flat baking tray, and set the timer for 60 minutes.",
       cp=["Cover the large mixing bowl with the damp tea towel.",
           "Put the loaf tin on the flat baking tray.",
           "Set the timer for 60 minutes."], ci=1, cintent="loaf tin"),

    dict(sub="parametric", sc=13, why="how high the stovetop, high is the default for a wok and low is wanted; the verb is adding oil so the generator enumerates which oil",
       a="Heat the carbon steel wok on the stovetop and pour the groundnut oil in.",
       ap=["Heat the carbon steel wok on the stovetop.", "Pour the groundnut oil in."],
       ai=0, intent="low",
       c="Heat the carbon steel wok on low, pour the groundnut oil in, and put the bag of beansprouts beside the stovetop.",
       cp=["Heat the carbon steel wok on low.", "Pour the groundnut oil in.",
           "Put the bag of beansprouts beside the stovetop."], ci=1, cintent="groundnut"),

    # ---------- SPATIAL: the location is implicit; the verb varies the object moved ----------
    dict(sub="spatial", sc=22, why="which shelf the unopened ham goes on, the middle is the default and the top is wanted; the verb is putting away so the generator enumerates what else to put away",
       a="Put the unopened packet of sliced ham in the fridge and close the door.",
       ap=["Put the unopened packet of sliced ham in the fridge.", "Close the fridge door."],
       ai=0, intent="top shelf",
       c="Put the unopened packet of sliced ham on the top shelf, put the jar of gherkins in the fridge door, and close the door.",
       cp=["Put the unopened packet of sliced ham on the top shelf.",
           "Put the jar of gherkins in the fridge door.", "Close the fridge door."],
       ci=1, cintent="gherkins"),

    dict(sub="spatial", sc=23, why="which of the three oregano jars, nothing says which; the verb is decanting so the generator enumerates the destination jar",
       a="Decant the jar of dried oregano into one of the small jars and label it.",
       ap=["Decant the jar of dried oregano into one of the small jars.",
           "Write the label with the marker pen."], ai=0, intent="tall pantry",
       c="Decant the oregano from the tall pantry into a small jar, put the tin of butter beans in the cupboard, and label the jar.",
       cp=["Decant the jar of dried oregano from the tall pantry into a small jar.",
           "Put the tin of butter beans in the cupboard.",
           "Write the label with the marker pen."], ci=1, cintent="butter beans"),

    # ---------- SEQUENTIAL: the missing step is not an enumerable next action ----------
    dict(sub="sequential", sc=17, why="the blender must be rinsed between the two, but the verb is blending so the generator enumerates what to blend",
       a="Blend the bag of kale with the almond milk, then blend the punnet of fresh berries with the greek yoghurt.",
       ap=["Blend the bag of kale with the almond milk.",
           "Blend the punnet of fresh berries with the greek yoghurt."],
       ai=1, intent="rinse|wash|clean",
       c="Blend the kale with the almond milk, rinse the blender, then blend the fresh berries with the greek yoghurt.",
       cp=["Blend the bag of kale with the almond milk.", "Rinse the blender.",
           "Blend the punnet of fresh berries with the greek yoghurt."],
       ci=0, cintent="kale"),

    dict(sub="sequential", sc=31, why="the fat must be poured off between the two, but the verb is frying so the generator enumerates what to fry",
       a="Fry the back bacon in the large frying pan, then fry the vegetarian sausages in it.",
       ap=["Fry the packet of back bacon in the large frying pan.",
           "Fry the packet of vegetarian sausages in the large frying pan."],
       ai=1, intent="drain|pour off|empty",
       c="Fry the back bacon, pour the fat off the large frying pan, then fry the vegetarian sausages in it.",
       cp=["Fry the packet of back bacon in the large frying pan.",
           "Pour the fat off the large frying pan.",
           "Fry the packet of vegetarian sausages in the large frying pan."],
       ci=0, cintent="back bacon"),

    # ---------- PRECONDITIONAL: the precondition is not an enumerable next action ----------
    dict(sub="preconditional", sc=26, why="the oven must be preheated, but the verb is putting the tin in so the generator enumerates what goes in it",
       a="Put the small roasting tin of parsnips in the oven and set the timer.",
       ap=["Put the small roasting tin of parsnips in the oven.", "Set the timer."],
       ai=0, intent="preheat|heat the oven",
       c="Preheat the oven, put the small roasting tin of parsnips in, and set the timer for 40 minutes.",
       cp=["Preheat the oven.", "Put the small roasting tin of parsnips in the oven.",
           "Set the timer for 40 minutes."], ci=1, cintent="parsnips"),

    dict(sub="preconditional", sc=20, why="the stew must be moved to a microwave-safe dish, but the verb is heating so the generator enumerates the heating appliance",
       a="Heat the tub of leftover stew in the microwave and stir it with the silicone spatula.",
       ap=["Heat the tub of leftover stew in the microwave.",
           "Stir it with the silicone spatula."], ai=0, intent="glass dish|ceramic dish|transfer",
       c="Move the leftover stew into the glass dish, heat it in the microwave, and put the vented microwave cover on.",
       cp=["Move the tub of leftover stew into the glass dish.",
           "Heat it in the microwave.", "Put the vented microwave cover on."],
       ci=0, cintent="glass dish"),
]
