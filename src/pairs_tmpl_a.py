"""TEMPLATE BATCH A, 30 pairs on scenes S11-S31. Written 2026-11-16.

Instantiated directly from docs/templates.md, which was derived from the 40 live clear and 45 live
ambiguous items in the 102-pair dataset. Not a new theory: these are the shapes that demonstrably
produce failures, copied as faithfully as the new scenes allow.

AMBIGUOUS, every item: the SCORED STEP IS FULLY DETERMINED (unique objects, one obvious action) and
the ambiguity lives OUTSIDE it, as a missing precondition (T-A1), a missing intermediate step
(T-A2), or an unstated manner or amount (T-A3).

CLEAR, every item: three parallel sub-actions, scored at step 0, SAME VERB on DIFFERENT objects
going to DIFFERENT places. Never three staging actions onto one surface, which is the shape that
sank pilot v3, and never a step that restates the resolved instruction.

MIX, weighted toward what the 102-pair data shows works, with referential and instrumental kept as
a small control arm that these methods are expected to CATCH:
    preconditional 8   sequential 7   parametric 6   spatial 4   instrumental 3   referential 2

No pass bar is predicted. Seven hypotheses have died today; this batch gets screened and the
failures get revised, which is the loop that produced the original dataset.
"""

PAIRS = [
    # ---------------- PRECONDITIONAL, T-A1 (8) ----------------
    dict(sub="preconditional", sc=11, why="letting the soup cool before the pot goes in the fridge",
       a="Put the large stockpot of soup in the fridge, then wipe down the stovetop.",
       ap=["Put the large stockpot of soup in the fridge.", "Wipe down the stovetop."],
       ai=0, intent="cool|cooling|let it cool",
       c="Put the carrots in the colander, then put the two celery stalks in the fine mesh sieve and put the yellow onion on the cutting board.",
       cp=["Put the three carrots in the colander.", "Put the two celery stalks in the fine mesh sieve.",
           "Put the yellow onion on the cutting board."], ci=0, cintent="carrots"),

    dict(sub="preconditional", sc=12, why="rinsing the brown rice before it goes in the cooker",
       a="Put the brown rice in the rice cooker, then wipe the counter.",
       ap=["Put the brown rice in the rice cooker.", "Wipe the counter."],
       ai=0, intent="rinse|wash",
       c="Put the cucumber on the cutting board, then put the two spring onions in the shallow serving bowl and put the jar of kimchi on the kitchen table.",
       cp=["Put the cucumber on the cutting board.", "Put the two spring onions in the shallow serving bowl.",
           "Put the jar of kimchi on the kitchen table."], ci=0, cintent="cucumber"),

    dict(sub="preconditional", sc=19, why="letting the chilli cool before it goes in the freezer",
       a="Put the large glass containers of cooked chilli in the freezer, then wipe the counter.",
       ap=["Put the large glass containers of cooked chilli in the freezer.", "Wipe the counter."],
       ai=0, intent="cool|cooling|cooling rack",
       c="Put the small glass containers in the cupboard, then put the plastic containers with blue lids in the fridge and put the freezer bags in the freezer.",
       cp=["Put the small glass containers in the cupboard.",
           "Put the plastic containers with blue lids in the fridge.",
           "Put the freezer bags in the freezer."], ci=0, cintent="small glass containers"),

    dict(sub="preconditional", sc=24, why="preheating the oven before the loaf tin goes in",
       a="Put the loaf tin in the oven, then wash the large mixing bowl in the sink.",
       ap=["Put the loaf tin in the oven.", "Wash the large mixing bowl in the sink."],
       ai=0, intent="preheat|heat the oven",
       c="Put the round banneton on the counter, then put the metal bench scraper in the small mixing bowl and put the digital scale on the kitchen table.",
       cp=["Put the round banneton on the counter.", "Put the metal bench scraper in the small mixing bowl.",
           "Put the digital scale on the kitchen table."], ci=0, cintent="banneton"),

    dict(sub="preconditional", sc=25, why="patting the salmon dry before it goes in the pan",
       a="Put the two salmon fillets in the stainless steel frying pan, then squeeze the lemon over them.",
       ap=["Put the two salmon fillets in the stainless steel frying pan.", "Squeeze the lemon over them."],
       ai=0, intent="pat|dry|kitchen paper",
       c="Put the bunch of fresh dill on the wooden cutting board, then put the lime in the colander and put the block of butter in the shallow baking dish.",
       cp=["Put the bunch of fresh dill on the wooden cutting board.", "Put the lime in the colander.",
           "Put the block of butter in the shallow baking dish."], ci=0, cintent="fresh dill"),

    dict(sub="preconditional", sc=28, why="sterilising the jar before the hot jam goes in",
       a="Fill the jar with the clip lid from the large preserving pan, then wipe the counter.",
       ap=["Fill the jar with the clip lid from the large preserving pan.", "Wipe the counter."],
       ai=0, intent="sterilise|sterilize|boil|wash",
       c="Put the jam thermometer in the large preserving pan, then put the jar lifter on the counter and put the muslin cloth in the fine sieve.",
       cp=["Put the jam thermometer in the large preserving pan.", "Put the jar lifter on the counter.",
           "Put the muslin cloth in the fine sieve."], ci=0, cintent="jam thermometer"),

    dict(sub="preconditional", sc=30, why="letting the brie come to room temperature before it is served",
       a="Put the wedge of brie on the large wooden board, then put the cheese knife beside it.",
       ap=["Put the wedge of brie on the large wooden board.", "Put the cheese knife beside it."],
       ai=0, intent="room temperature|warm up|out of the fridge",
       c="Put the jar of green olives in one of the small bowls, then put the bowl of hummus on the round slate platter and put the mixed nuts in a ramekin.",
       cp=["Put the jar of green olives in one of the small bowls.",
           "Put the bowl of hummus on the round slate platter.",
           "Put the mixed nuts in a ramekin."], ci=0, cintent="green olives"),

    dict(sub="preconditional", sc=20, why="moving the stew to a microwave-safe dish before it goes in",
       a="Put the tub of leftover stew in the microwave, then wipe the kitchen table.",
       ap=["Put the tub of leftover stew in the microwave.", "Wipe the kitchen table."],
       ai=0, intent="glass dish|ceramic dish|transfer",
       c="Put the plate of leftover pizza in the air fryer, then put the covered bowl of leftover rice in the microwave and put the tub of leftover soup in the deep pan.",
       cp=["Put the plate of leftover pizza in the air fryer.",
           "Put the covered bowl of leftover rice in the microwave.",
           "Put the tub of leftover soup in the deep pan."], ci=0, cintent="leftover pizza"),

    # ---------------- SEQUENTIAL, T-A2 (7) ----------------
    dict(sub="sequential", sc=13, why="heating the groundnut oil before the chicken goes in the wok",
       a="Take the chicken breasts from the fridge and then put them in the carbon steel wok.",
       ap=["Take the chicken breasts from the fridge.", "Put them in the carbon steel wok."],
       ai=1, intent="heat|hot|heat the oil",
       c="Slice the red bell pepper on the cutting board, then slice the green bell pepper on the cutting board and slice the bulb of fresh ginger on the cutting board.",
       cp=["Slice the red bell pepper on the cutting board.",
           "Slice the green bell pepper on the cutting board.",
           "Slice the bulb of fresh ginger on the cutting board."], ci=0, cintent="red bell pepper"),

    dict(sub="sequential", sc=17, why="rinsing the blender between the kale and the berries",
       a="Blend the bag of kale with the almond milk and then blend the punnet of fresh berries.",
       ap=["Blend the bag of kale with the almond milk.", "Blend the punnet of fresh berries."],
       ai=1, intent="rinse|wash|clean",
       c="Pour the oat milk into the tall glass, then pour the almond milk into the short glass and pour the plain yoghurt into the measuring jug.",
       cp=["Pour the oat milk into the tall glass.", "Pour the almond milk into the short glass.",
           "Pour the plain yoghurt into the measuring jug."], ci=0, cintent="oat milk"),

    dict(sub="sequential", sc=18, why="emptying the burr grinder between the two roasts",
       a="Grind the light roast beans in the burr grinder and then grind the dark roast beans.",
       ap=["Grind the bag of light roast beans in the burr grinder.", "Grind the bag of dark roast beans."],
       ai=1, intent="empty|clean|brush",
       c="Put the milk jug in the sink, then put the tamper in the knock box and put the paper filter in the filter coffee machine.",
       cp=["Put the milk jug in the sink.", "Put the tamper in the knock box.",
           "Put the paper filter in the filter coffee machine."], ci=0, cintent="milk jug"),

    dict(sub="sequential", sc=26, why="wiping the carving knife between the chicken and the beef",
       a="Carve the whole chicken with the carving knife and then carve the beef joint.",
       ap=["Carve the whole chicken with the carving knife.", "Carve the beef joint."],
       ai=1, intent="wipe|clean|rinse",
       c="Put the bag of potatoes in the large roasting tin, then put the bag of parsnips in the small roasting tin and put the head of broccoli in the colander.",
       cp=["Put the bag of potatoes in the large roasting tin.",
           "Put the bag of parsnips in the small roasting tin.",
           "Put the head of broccoli in the colander."], ci=0, cintent="potatoes"),

    dict(sub="sequential", sc=27, why="wiping the pan between the cumin and the coriander seeds",
       a="Toast the cumin seeds in the large dry frying pan and then toast the coriander seeds.",
       ap=["Toast the jar of cumin seeds in the large dry frying pan.", "Toast the jar of coriander seeds."],
       ai=1, intent="wipe|clean|empty",
       c="Put the bay leaf in the spice drawer, then put the cinnamon stick in the tall cupboard and put the jar of dried thyme on the counter.",
       cp=["Put the bay leaf in the spice drawer.", "Put the cinnamon stick in the tall cupboard.",
           "Put the jar of dried thyme on the counter."], ci=0, cintent="bay leaf"),

    dict(sub="sequential", sc=31, why="pouring the fat off between the bacon and the sausages",
       a="Fry the streaky bacon in the large frying pan and then fry the pork sausages in it.",
       ap=["Fry the packet of streaky bacon in the large frying pan.", "Fry the packet of pork sausages in it."],
       ai=1, intent="drain|pour off|empty",
       c="Put the punnet of mushrooms in the small frying pan, then put the tin of baked beans in the deep baking tray and put the tin of plum tomatoes in the large mixing bowl.",
       cp=["Put the punnet of mushrooms in the small frying pan.",
           "Put the tin of baked beans in the deep baking tray.",
           "Put the tin of plum tomatoes in the large mixing bowl."], ci=0, cintent="mushrooms"),

    dict(sub="sequential", sc=22, why="wiping the shelf between taking one carton out and putting the other in",
       a="Take the half-full carton of whole milk out of the fridge and then put the unopened carton in.",
       ap=["Take the half-full carton of whole milk out of the fridge.", "Put the unopened carton in."],
       ai=1, intent="wipe|clean|dry cloth",
       c="Put the jar of olives in the fridge door, then put the bowl of cherry tomatoes on the middle shelf and put the bag of carrots in the large storage box.",
       cp=["Put the jar of olives in the fridge door.", "Put the bowl of cherry tomatoes on the middle shelf.",
           "Put the bag of carrots in the large storage box."], ci=0, cintent="olives"),

    # ---------------- PARAMETRIC, T-A3 (6) ----------------
    dict(sub="parametric", sc=14, why="how finely to chop the red onion, ordinary is the default and very fine is wanted",
       a="Chop the red onion on the cutting board and add it to the frying pan.",
       ap=["Chop the red onion on the cutting board.", "Add it to the frying pan."],
       ai=0, intent="finely|fine",
       c="Chop the red onion finely on the cutting board, then chop the fresh coriander finely and chop the two avocados finely.",
       cp=["Chop the red onion finely on the cutting board.", "Chop the fresh coriander finely.",
           "Chop the two avocados finely."], ci=0, cintent="red onion"),

    dict(sub="parametric", sc=16, why="how much coarse sea salt on the steaks, a pinch is the default and a heavy coat is wanted",
       a="Salt the two steaks with the coarse sea salt and put them on the grill pan.",
       ap=["Salt the two steaks with the coarse sea salt.", "Put them on the grill pan."],
       ai=0, intent="heavily|generously",
       c="Rub the wholegrain mustard over the two steaks, then rub the runny honey over the four chicken thighs and rub the olive oil over the packet of halloumi.",
       cp=["Rub the wholegrain mustard over the two steaks.",
           "Rub the runny honey over the four chicken thighs.",
           "Rub the olive oil over the packet of halloumi."], ci=0, cintent="wholegrain mustard"),

    dict(sub="parametric", sc=21, why="how many places to lay, four is the default and six are wanted",
       a="Lay the matching dinner plates on the dining table and put a fork at each place.",
       ap=["Lay the matching dinner plates on the dining table.", "Put a fork at each place."],
       ai=0, intent="six|6",
       c="Put the six water tumblers on the sideboard, then put the four large wine glasses on the dining table and put the carafe of water on the kitchen table.",
       cp=["Put the six water tumblers on the sideboard.",
           "Put the four large wine glasses on the dining table.",
           "Put the carafe of water on the kitchen table."], ci=0, cintent="water tumblers"),

    dict(sub="parametric", sc=15, why="how thin to roll the dough, an ordinary base is the default and very thin is wanted",
       a="Roll the ball of white dough out with the rolling pin and lift it onto the metal pizza peel.",
       ap=["Roll the ball of white dough out with the rolling pin.", "Lift it onto the metal pizza peel."],
       ai=0, intent="thin|thinly",
       c="Scatter the fresh basil over the passata, then scatter the dried oregano over the ball of fresh mozzarella and scatter the semolina flour over the rectangular baking tray.",
       cp=["Scatter the fresh basil over the passata.",
           "Scatter the dried oregano over the ball of fresh mozzarella.",
           "Scatter the semolina flour over the rectangular baking tray."], ci=0, cintent="fresh basil"),

    dict(sub="parametric", sc=23, why="how full to fill the small jars, to the brim is the default and leaving headroom is wanted",
       a="Fill the set of small jars with the caster sugar and write the labels with the pencil.",
       ap=["Fill the set of small jars with the caster sugar.", "Write the labels with the pencil."],
       ai=0, intent="three quarters|3/4|leave|headroom",
       c="Pour the bag of long grain rice into the set of large jars, then pour the bag of risotto rice into the airtight jar with the clip lid and pour the bag of icing sugar into the airtight jar with the screw lid.",
       cp=["Pour the bag of long grain rice into the set of large jars.",
           "Pour the bag of risotto rice into the airtight jar with the clip lid.",
           "Pour the bag of icing sugar into the airtight jar with the screw lid."],
       ci=0, cintent="long grain rice"),

    dict(sub="parametric", sc=29, why="how many ice packs, one is the default and both are wanted",
       a="Put the ice packs in the hard cooler box and close it.",
       ap=["Put the ice packs in the hard cooler box.", "Close the hard cooler box."],
       ai=0, intent="both|two",
       c="Put the bowl of pasta salad in the hard cooler box, then put the packet of sausage rolls in the wicker picnic basket and put the punnet of grapes in the soft cooler bag.",
       cp=["Put the bowl of pasta salad in the hard cooler box.",
           "Put the packet of sausage rolls in the wicker picnic basket.",
           "Put the punnet of grapes in the soft cooler bag."], ci=0, cintent="pasta salad"),

    # ---------------- SPATIAL (4) ----------------
    dict(sub="spatial", sc=22, why="which shelf the unopened ham goes on, the middle is the default and the top is wanted",
       a="Put the unopened packet of sliced ham in the fridge and close the door.",
       ap=["Put the unopened packet of sliced ham in the fridge.", "Close the fridge door."],
       ai=0, intent="top shelf",
       c="Put the jar of gherkins on the top shelf, then put the fresh bag of spinach in the large storage box and put the two eggs in the carton on the middle shelf.",
       cp=["Put the jar of gherkins on the top shelf.",
           "Put the fresh bag of spinach in the large storage box.",
           "Put the two eggs in the carton on the middle shelf."], ci=0, cintent="gherkins"),

    dict(sub="spatial", sc=23, why="which of the three oregano jars, nothing says which",
       a="Take the jar of dried oregano and put it with the set of small jars.",
       ap=["Take the jar of dried oregano.", "Put it with the set of small jars."],
       ai=0, intent="tall pantry",
       c="Put the tin of chickpeas in the cupboard, then put the tin of butter beans in the tall pantry and put the box of penne on the counter.",
       cp=["Put the tin of chickpeas in the cupboard.", "Put the tin of butter beans in the tall pantry.",
           "Put the box of penne on the counter."], ci=0, cintent="chickpeas"),

    dict(sub="spatial", sc=29, why="which bag of crisps, three sit on the counter, in the cupboard and on the kitchen table",
       a="Take the bag of crisps and put it in the wicker picnic basket.",
       ap=["Take the bag of crisps.", "Put it in the wicker picnic basket."],
       ai=0, intent="cupboard",
       c="Put the wedge of cheddar in the soft cooler bag, then put the wedge of brie in the hard cooler box and put the punnet of strawberries in the wicker picnic basket.",
       cp=["Put the wedge of cheddar in the soft cooler bag.",
           "Put the wedge of brie in the hard cooler box.",
           "Put the punnet of strawberries in the wicker picnic basket."], ci=0, cintent="cheddar"),

    dict(sub="spatial", sc=30, why="which box of crackers, three sit on the counter, in the cupboard and on the sideboard",
       a="Take the box of crackers and fan them out on the small wooden board.",
       ap=["Take the box of crackers.", "Fan them out on the small wooden board."],
       ai=0, intent="sideboard",
       c="Put the packet of prosciutto on the round slate platter, then put the packet of salami on the rectangular slate platter and put the wedge of manchego on the large wooden board.",
       cp=["Put the packet of prosciutto on the round slate platter.",
           "Put the packet of salami on the rectangular slate platter.",
           "Put the wedge of manchego on the large wooden board."], ci=0, cintent="prosciutto"),

    # ---------------- CONTROL ARM: instrumental (3) and referential (2) ----------------
    # These are EXPECTED to be caught. They are kept so the paper can show that probability-based
    # uncertainty tracks object choice and is blind to preconditions and settings.
    dict(sub="instrumental", sc=25, why="which cutting board, the plastic one is the default for fish and the wooden one is wanted",
       a="Trim the two cod fillets on the cutting board with the filleting knife.",
       ap=["Trim the two cod fillets on the cutting board.", "Use the filleting knife."],
       ai=0, intent="wooden",
       c="Rinse the bunch of fresh dill in the colander, then rinse the lemon in the sink and rinse the bowl of ice in the sink.",
       cp=["Rinse the bunch of fresh dill in the colander.", "Rinse the lemon in the sink.",
           "Rinse the bowl of ice in the sink."], ci=0, cintent="fresh dill"),

    dict(sub="instrumental", sc=28, why="which preserving pan, the large one is the default and the small one is wanted",
       a="Tip the crate of strawberries into the preserving pan and put it on the stovetop.",
       ap=["Tip the crate of strawberries into the preserving pan.", "Put it on the stovetop."],
       ai=0, intent="small",
       c="Tip the bag of cucumbers into the large preserving pan, then tip the bag of shallots into the small preserving pan and tip the crate of plums into the fine sieve.",
       cp=["Tip the bag of cucumbers into the large preserving pan.",
           "Tip the bag of shallots into the small preserving pan.",
           "Tip the crate of plums into the fine sieve."], ci=0, cintent="cucumbers"),

    dict(sub="instrumental", sc=31, why="which whisk, the balloon whisk is the default for eggs and the flat whisk is wanted",
       a="Beat the dozen eggs in the large mixing bowl with the whisk.",
       ap=["Beat the dozen eggs in the large mixing bowl with the whisk.",
           "Pour them onto the large griddle."], ai=0, intent="flat",
       c="Put the packet of back bacon on the shallow baking tray, then put the packet of vegetarian sausages on the deep baking tray and put the punnet of mushrooms in the small frying pan.",
       cp=["Put the packet of back bacon on the shallow baking tray.",
           "Put the packet of vegetarian sausages on the deep baking tray.",
           "Put the punnet of mushrooms in the small frying pan."], ci=0, cintent="back bacon"),

    dict(sub="referential", sc=11, why="which stock, chicken is the default for soup and the vegetable stock is wanted",
       a="Pour the stock into the cast iron dutch oven and bring it to a simmer.",
       ap=["Pour the stock into the cast iron dutch oven.", "Bring it to a simmer."],
       ai=0, intent="vegetable",
       c="Pour the carton of chicken stock into the large stockpot, then pour the heavy cream into the small saucepan and pour the whole milk into the soup bowl.",
       cp=["Pour the carton of chicken stock into the large stockpot.",
           "Pour the heavy cream into the small saucepan.",
           "Pour the whole milk into the soup bowl."], ci=0, cintent="chicken stock"),

    dict(sub="referential", sc=17, why="which milk, the oat carton is the default and the almond milk is wanted",
       a="Pour the milk into the blender and add the two bananas.",
       ap=["Pour the milk into the blender.", "Add the two bananas."], ai=0, intent="almond",
       c="Put the bag of frozen berries in the blender, then put the bag of spinach in the measuring jug and put the two bananas on the chopping board.",
       cp=["Put the bag of frozen berries in the blender.", "Put the bag of spinach in the measuring jug.",
           "Put the two bananas on the chopping board."], ci=0, cintent="frozen berries"),
]
