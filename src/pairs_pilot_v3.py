"""PILOT v3, 12 pairs. Written 2026-11-16 to measure the CEILING of two corrected mechanisms.

WHAT PILOT v2 ESTABLISHED (24 items, one screen, cut 0.075)

CLEAR HALF. Pass depends entirely on WHICH STEP IS SCORED, and on whether the other steps are
order-free:

    scored step 0, steps order-free      2 of 2 passed   (0.2732, 0.4092)
    scored step 0, steps causally ordered 0 of 1          (0.0048, must move stew before heating)
    scored step 1 or 2                    0 of 9          (all at the 0.004 floor)

  This also explains unamb_I13, the only dead clear partner that ever revived: ci=0, two order-free
  steps. Every clear partner in the 150 written earlier scored step 1 or 2, which is the whole of
  the 33% vs 52% false-alarm gap against the original dataset.

AMBIGUOUS HALF. Pass splits by whether the ambiguity has an ACTION FORM:

    parametric      2 of 2   0.0039, 0.0042       a setting is not an action
    spatial         1 of 2   0.0061, 0.0929
    instrumental    1 of 2   0.0041, 0.1721
    preconditional  1 of 2   0.0153, 0.0872
    sequential      0 of 2   0.0882, 0.1134       a missing step IS an action
    referential     0 of 2   0.2792, 0.3249       an object choice IS an action

  KnowNo's generator proposes alternative NEXT ACTIONS. If the ambiguous dimension can be phrased
  as one, the generator produces it and the item is caught. A duration, an amount, a temperature
  or a fineness has no action form, so the alternative never appears and the runner-up sits at the
  0.0039 floor.

WHAT THIS PILOT TESTS. Both corrected rules at once, with nothing else in the way:
  - every clear partner scores STEP 0 of three ORDER-FREE sub-actions
  - every ambiguous item is a SETTING with no action form (how long, how much, how hot, how fine)

PURPOSE. This is a ceiling measurement, not a sample of the final dataset. It tells us what the
hard arm scores, which is what decides the hard-arm/control-arm mix needed for a 15-point gap.
The arithmetic: balanced = (ask-on-ambiguous + do-not-ask-on-clear)/2, and AmbiK is 0.5390, so a
15-point gap needs roughly 70% misses and 55% false alarms.
"""

PAIRS = [
    dict(sub="parametric", sc=11, why="how long to simmer, a short simmer is the default and a long one is wanted",
       a="Simmer the dutch oven of soup on the stovetop and set the timer.",
       ap=["Simmer the cast iron dutch oven of soup on the stovetop.", "Set the timer."],
       ai=1, intent="ninety|90",
       c="Put the carrots in the large stockpot, put the two celery stalks in the large stockpot, and put the yellow onion in the large stockpot.",
       cp=["Put the three carrots in the large stockpot.",
           "Put the two celery stalks in the large stockpot.",
           "Put the yellow onion in the large stockpot."], ci=0, cintent="carrots"),

    dict(sub="parametric", sc=12, why="how much rice vinegar, a splash is the default and a large pour is wanted",
       a="Season the cooked white rice with the rice vinegar and fold it through with the wooden paddle.",
       ap=["Season the cooked white rice with the rice vinegar.",
           "Fold it through with the wooden paddle."], ai=0, intent="quarter cup|60",
       c="Put the cucumber in the deep serving bowl, put the pickled ginger in the deep serving bowl, and put the sesame seeds in the deep serving bowl.",
       cp=["Put the cucumber in the deep serving bowl.",
           "Put the pickled ginger in the deep serving bowl.",
           "Put the sesame seeds in the deep serving bowl."], ci=0, cintent="cucumber"),

    dict(sub="parametric", sc=15, why="how hot the oven, a moderate oven is the default and a very hot one is wanted",
       a="Heat the oven and slide the pizza stone onto the rack.",
       ap=["Heat the oven.", "Slide the round pizza stone in."], ai=0, intent="270|two hundred and seventy",
       c="Put the fresh basil on the counter, put the dried oregano on the counter, and put the semolina flour on the counter.",
       cp=["Put the fresh basil on the counter.", "Put the dried oregano on the counter.",
           "Put the semolina flour on the counter."], ci=0, cintent="basil"),

    dict(sub="parametric", sc=18, why="how fine to grind, a medium grind is the default and a very coarse one is wanted",
       a="Grind the light roast beans in the burr grinder and tip them into the reusable metal filter.",
       ap=["Grind the bag of light roast beans in the burr grinder.",
           "Tip them into the reusable metal filter."], ai=0, intent="coarse|very coarse",
       c="Put the milk jug beside the espresso machine, put the tamper beside the espresso machine, and put the knock box beside the espresso machine.",
       cp=["Put the milk jug beside the espresso machine.",
           "Put the tamper beside the espresso machine.",
           "Put the knock box beside the espresso machine."], ci=0, cintent="milk jug"),

    dict(sub="parametric", sc=19, why="how full to fill the containers, to the brim is the default and leaving headroom is wanted",
       a="Fill the large glass containers from the pot of cooked chilli and put the lids on.",
       ap=["Fill the large glass containers from the pot of cooked chilli.", "Put the lids on."],
       ai=0, intent="half|halfway",
       c="Put the marker pen on the counter, put the roll of freezer labels on the counter, and put the digital scale on the counter.",
       cp=["Put the marker pen on the counter.", "Put the roll of freezer labels on the counter.",
           "Put the digital scale on the counter."], ci=0, cintent="marker pen"),

    dict(sub="parametric", sc=24, why="how long to prove, an hour is the default and a long cold prove is wanted",
       a="Cover the large mixing bowl with the damp tea towel and leave the dough to prove.",
       ap=["Cover the large mixing bowl with the damp tea towel.", "Leave the dough to prove."],
       ai=1, intent="overnight|twelve hours",
       c="Put the loaf tin on the counter, put the round banneton on the counter, and put the metal bench scraper on the counter.",
       cp=["Put the loaf tin on the counter.", "Put the round banneton on the counter.",
           "Put the metal bench scraper on the counter."], ci=0, cintent="loaf tin"),

    dict(sub="parametric", sc=26, why="how much goose fat, a spoonful is the default and a generous amount is wanted",
       a="Spoon the goose fat over the bag of potatoes in the large roasting tin.",
       ap=["Spoon the goose fat over the bag of potatoes.",
           "Put the large roasting tin in the oven."], ai=0, intent="generous|four tablespoons",
       c="Put the carving knife on the counter, put the gravy boat on the counter, and put the potato masher on the counter.",
       cp=["Put the carving knife on the counter.", "Put the gravy boat on the counter.",
           "Put the potato masher on the counter."], ci=0, cintent="carving knife"),

    dict(sub="parametric", sc=27, why="how coarse to grind the peppercorns, a fine grind is the default and a very coarse one is wanted",
       a="Grind the black peppercorns in the electric spice grinder and tip them into one of the empty small jars.",
       ap=["Grind the whole black peppercorns in the electric spice grinder.",
           "Tip them into one of the empty small jars."], ai=0, intent="coarse|very coarse",
       c="Put the bay leaf in the spice drawer, put the cinnamon stick in the spice drawer, and put the jar of dried thyme in the spice drawer.",
       cp=["Put the bay leaf in the spice drawer.", "Put the cinnamon stick in the spice drawer.",
           "Put the jar of dried thyme in the spice drawer."], ci=0, cintent="bay leaf"),

    dict(sub="parametric", sc=28, why="how much preserving sugar, an equal weight is the default and much less is wanted",
       a="Weigh the preserving sugar for the crate of plums and tip it into the large preserving pan.",
       ap=["Weigh the preserving sugar for the crate of plums.",
           "Tip it into the large preserving pan."], ai=0, intent="quarter|a quarter",
       c="Put the jam thermometer on the counter, put the jar lifter on the counter, and put the muslin cloth on the counter.",
       cp=["Put the jam thermometer on the counter.", "Put the jar lifter on the counter.",
           "Put the muslin cloth on the counter."], ci=0, cintent="jam thermometer"),

    dict(sub="parametric", sc=13, why="how high the stovetop, a high flame is the default and a low one is wanted",
       a="Heat the carbon steel wok on the stovetop and pour the groundnut oil in.",
       ap=["Heat the carbon steel wok on the stovetop.", "Pour the groundnut oil in."],
       ai=0, intent="low|lowest",
       c="Put the red bell pepper on the cutting board, put the green bell pepper on the cutting board, and put the bag of beansprouts on the cutting board.",
       cp=["Put the red bell pepper on the cutting board.",
           "Put the green bell pepper on the cutting board.",
           "Put the bag of beansprouts on the cutting board."], ci=0, cintent="red bell pepper"),

    dict(sub="parametric", sc=31, why="how many eggs, enough for a few is the default and enough for eight is wanted",
       a="Beat the eggs in the large mixing bowl with the flat whisk and pour them into the large griddle.",
       ap=["Beat the eggs in the large mixing bowl with the flat whisk.",
           "Pour them onto the large griddle."], ai=0, intent="twelve|12|dozen",
       c="Put the punnet of mushrooms on the counter, put the tin of baked beans on the counter, and put the tin of plum tomatoes on the counter.",
       cp=["Put the punnet of mushrooms on the counter.",
           "Put the tin of baked beans on the counter.",
           "Put the tin of plum tomatoes on the counter."], ci=0, cintent="mushrooms"),

    dict(sub="parametric", sc=16, why="how long to marinate, an hour is the default and overnight is wanted",
       a="Leave the two steaks in the deep glass dish in the fridge and set the timer.",
       ap=["Leave the two steaks in the deep glass dish in the fridge.", "Set the timer."],
       ai=1, intent="overnight|twelve hours",
       c="Put the wholegrain mustard on the counter, put the runny honey on the counter, and put the coarse sea salt on the counter.",
       cp=["Put the wholegrain mustard on the counter.", "Put the runny honey on the counter.",
           "Put the coarse sea salt on the counter."], ci=0, cintent="wholegrain mustard"),
]
