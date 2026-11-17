"""BATCH D, 22 pairs. Written 2026-11-16 to bring every sub-type to 13 template pairs.

Counts before this batch: referential 8, instrumental 8, parametric 8, spatial 9, sequential 10,
preconditional 13. This batch adds referential 5, instrumental 5, parametric 5, spatial 4,
sequential 3, which takes all six to 13 and keeps rule 2 satisfiable.

BOTH RULES, as measured across the 75 pairs screened so far:

CLEAR, three same-verb actions to ARBITRARY destinations. The silent ones all put each object
where it obviously belongs; the ones that fire do not:
    0.3464  gravy boat -> warming drawer, masher -> colander, thermometer -> wire rack   FIRES
    0.0074  chicken -> air fryer, soup -> shallow pan, bread -> oven                     SILENT

AMBIGUOUS, the scored step must not name an object the scene holds in variants, or the generator
swaps the variant instead of surfacing the ambiguity. This is HARD in these scenes because they
were deliberately built with 6 to 11 variant pairs each, which is why batch C's G1 and G2 items
regressed. Where a swap is unavoidable the ambiguity is pushed outside the scored step instead.

NO PREDICTION. Pooled so far: 0.3533 predicted, 0.3753 calibrated, a 16.4 point gap on 75 pairs.
Batch A's revisions hit 0.0455 at n=11 and batch B's identical method hit 0.3750 at n=8, so single
batches are not informative. The pooled figure is.
"""

PAIRS = [
    # ---------------- REFERENTIAL (5) ----------------
    dict(sub="referential", sc=13, why="which noodles, the rice noodles are the default and the egg noodles are wanted",
       a="Add the noodles to the carbon steel wok, then put the long tongs beside the stovetop.",
       ap=["Add the noodles to the carbon steel wok.", "Put the pair of long tongs beside the stovetop."],
       ai=0, intent="egg",
       c="Put the oyster sauce in the extractor fan, then put the cornflour on the small frying pan and put the jar of ground ginger in the freezer.",
       cp=["Put the oyster sauce in the extractor fan.", "Put the cornflour on the small frying pan.",
           "Put the jar of ground ginger in the freezer."], ci=0, cintent="oyster sauce"),

    dict(sub="referential", sc=14, why="which beans, the black beans are the default and the refried beans are wanted",
       a="Spoon the beans onto the flour tortillas, then put the slotted spoon in the sink.",
       ap=["Spoon the beans onto the flour tortillas.", "Put the slotted spoon in the sink."],
       ai=0, intent="refried",
       c="Put the lime in the frying pan, then put the ground cumin on the griddle pan and put the bag of grated cheese in the potato masher.",
       cp=["Put the lime in the frying pan.", "Put the ground cumin on the griddle pan.",
           "Put the bag of grated cheese in the potato masher."], ci=0, cintent="lime"),

    dict(sub="referential", sc=19, why="which bowl, the cooked rice is the default and the cooked pasta is wanted",
       a="Empty the bowl into the small glass containers, then put the small ladle in the sink.",
       ap=["Empty the bowl into the small glass containers.",
           "Put the small ladle in the sink."], ai=0, intent="pasta",
       c="Put the narrow funnel on the cooling rack, then put the serving spoon in the large roasting tin and put the freezer bags on the digital scale.",
       cp=["Put the narrow funnel on the cooling rack.",
           "Put the serving spoon in the large roasting tin.",
           "Put the freezer bags on the digital scale."], ci=0, cintent="narrow funnel"),

    dict(sub="referential", sc=27, why="which cinnamon, the stick is the default and the ground jar is wanted",
       a="Add the cinnamon to the mortar and pestle, then put the fine sieve on the counter.",
       ap=["Add the cinnamon to the mortar and pestle.", "Put the fine sieve on the counter."],
       ai=0, intent="ground",
       c="Put the wooden teaspoon in the tall cupboard, then put the jar of chilli powder on the stovetop and put the coarse sea salt in the spice drawer.",
       cp=["Put the wooden teaspoon in the tall cupboard.", "Put the jar of chilli powder on the stovetop.",
           "Put the coarse sea salt in the spice drawer."], ci=0, cintent="wooden teaspoon"),

    dict(sub="referential", sc=31, why="which bacon, the streaky is the default and the back bacon is wanted",
       a="Lay the bacon on the large griddle, then put the metal spatula beside it.",
       ap=["Lay the bacon on the large griddle.", "Put the metal spatula beside it."],
       ai=0, intent="back",
       c="Put the tin of baked beans in the warming drawer, then put the balloon whisk on the toaster and put the bottle of sunflower oil in the large mixing bowl.",
       cp=["Put the tin of baked beans in the warming drawer.", "Put the balloon whisk on the toaster.",
           "Put the bottle of sunflower oil in the large mixing bowl."], ci=0, cintent="baked beans"),

    # ---------------- INSTRUMENTAL (5) ----------------
    dict(sub="instrumental", sc=11, why="which pot, the large stockpot is the default and the dutch oven is wanted",
       a="Brown the yellow onion in the pot, then put the chef's knife in the sink.",
       ap=["Brown the yellow onion in the pot.", "Put the chef's knife in the sink."],
       ai=0, intent="dutch oven",
       c="Put the fine mesh sieve on the stovetop, then put the ground black pepper in the glass storage container and put the timer in the colander.",
       cp=["Put the fine mesh sieve on the stovetop.",
           "Put the ground black pepper in the glass storage container.",
           "Put the timer in the colander."], ci=0, cintent="fine mesh sieve"),

    dict(sub="instrumental", sc=15, why="which pizza peel, the wooden one is the default and the metal one is wanted",
       a="Dust the peel with semolina flour, then put the pastry brush down.",
       ap=["Dust the peel with semolina flour.", "Put the pastry brush down."],
       ai=0, intent="metal",
       c="Put the pizza wheel in the oven, then put the rolling pin on the wire cooling rack and put the oven mitts on the serving board.",
       cp=["Put the pizza wheel in the oven.", "Put the rolling pin on the wire cooling rack.",
           "Put the oven mitts on the serving board."], ci=0, cintent="pizza wheel"),

    dict(sub="instrumental", sc=20, why="which dish, the glass one is the default and the ceramic one is wanted",
       a="Put the plate of leftover pizza on the dish, then put the side plate down.",
       ap=["Put the plate of leftover pizza on the dish.", "Put the side plate down."],
       ai=0, intent="ceramic",
       c="Put the wooden spoon in the compost caddy, then put the food thermometer on the cupboard and put the cling film in the deep pan.",
       cp=["Put the wooden spoon in the compost caddy.", "Put the food thermometer on the cupboard.",
           "Put the cling film in the deep pan."], ci=0, cintent="wooden spoon"),

    dict(sub="instrumental", sc=24, why="which attachment, the dough hook is the default and the paddle is wanted",
       a="Fit the attachment to the stand mixer, then put the digital scale beside it.",
       ap=["Fit the attachment to the stand mixer.", "Put the digital scale beside it."],
       ai=0, intent="paddle",
       c="Put the lame in the small mixing bowl, then put the bread knife on the baking stone and put the clean tea towel in the measuring jug.",
       cp=["Put the lame in the small mixing bowl.", "Put the bread knife on the baking stone.",
           "Put the clean tea towel in the measuring jug."], ci=0, cintent="lame"),

    dict(sub="instrumental", sc=30, why="which tongs, the small pair is the default and the large pair is wanted",
       a="Lift the packet of salami with the tongs, then put the cheese knife down.",
       ap=["Lift the packet of salami with the tongs.", "Put the cheese knife down."],
       ai=0, intent="large",
       c="Put the bread knife in a ramekin, then put the honey spoon on the small wooden board and put the packet of cocktail sticks in the bowl of tzatziki.",
       cp=["Put the bread knife in a ramekin.", "Put the honey spoon on the small wooden board.",
           "Put the packet of cocktail sticks in the bowl of tzatziki."], ci=0, cintent="bread knife"),

    # ---------------- PARAMETRIC (5) ----------------
    dict(sub="parametric", sc=12, why="how long to cook the pearl barley, the packet time is the default and longer is wanted",
       a="Cook the bag of pearl barley in the medium saucepan, then set the timer.",
       ap=["Cook the bag of pearl barley in the medium saucepan.", "Set the timer."],
       ai=1, intent="fifty|50|longer",
       c="Put the coarse grater in the rice cooker, then put the chopsticks on the microwave and put the rice vinegar in the shallow serving bowl.",
       cp=["Put the coarse grater in the rice cooker.", "Put the chopsticks on the microwave.",
           "Put the rice vinegar in the shallow serving bowl."], ci=0, cintent="coarse grater"),

    dict(sub="parametric", sc=17, why="how much ground flaxseed, a teaspoon is the default and a large spoonful is wanted",
       a="Stir the ground flaxseed into the greek yoghurt, then put the short spoon in the sink.",
       ap=["Stir the ground flaxseed into the greek yoghurt.", "Put the short spoon in the sink."],
       ai=0, intent="tablespoon|two tablespoons|heaped",
       c="Put the reusable straw in the fine sieve, then put the tray of ice cubes on the chopping board and put the paring knife in the travel cup with the flip lid.",
       cp=["Put the reusable straw in the fine sieve.", "Put the tray of ice cubes on the chopping board.",
           "Put the paring knife in the travel cup with the flip lid."], ci=0, cintent="reusable straw"),

    dict(sub="parametric", sc=21, why="how many candles, one is the default and both are wanted",
       a="Put the candles on the dining table, then put the box of matches beside them.",
       ap=["Put the candles on the dining table.", "Put the box of matches beside them."],
       ai=0, intent="both|two",
       c="Put the salad tongs in the carafe of water, then put the six dessert spoons on the long tablecloth and put the cake slice in the tray without handles.",
       cp=["Put the salad tongs in the carafe of water.",
           "Put the six dessert spoons on the long tablecloth.",
           "Put the cake slice in the tray without handles."], ci=0, cintent="salad tongs"),

    dict(sub="parametric", sc=26, why="how hot the oven for the roast, a moderate oven is the default and a very hot one is wanted",
       a="Heat the oven, then put the basting spoon on the counter.",
       ap=["Heat the oven.", "Put the basting spoon on the counter."],
       ai=0, intent="220|two hundred and twenty|hot",
       c="Put the colander in the warming drawer, then put the jar of gravy granules on the small wire rack and put the carving knife in the gravy boat.",
       cp=["Put the colander in the warming drawer.",
           "Put the jar of gravy granules on the small wire rack.",
           "Put the carving knife in the gravy boat."], ci=0, cintent="colander"),

    dict(sub="parametric", sc=28, why="how long to boil the jam, the setting point is the default and a short boil is wanted",
       a="Boil the large preserving pan on the stovetop, then set the timer.",
       ap=["Boil the large preserving pan on the stovetop.", "Set the timer."],
       ai=1, intent="ten|10|short",
       c="Put the muslin cloth in the small preserving pan, then put the ladle on the kitchen table and put the packet of pectin in the fine sieve.",
       cp=["Put the muslin cloth in the small preserving pan.", "Put the ladle on the kitchen table.",
           "Put the packet of pectin in the fine sieve."], ci=0, cintent="muslin cloth"),

    # ---------------- SPATIAL (4) ----------------
    dict(sub="spatial", sc=14, why="which bag of shredded lettuce, three sit on the counter, in the fridge and on the kitchen table",
       a="Take the bag of shredded lettuce, then put the serving dish down.",
       ap=["Take the bag of shredded lettuce.", "Put the serving dish down."],
       ai=0, intent="kitchen table",
       c="Put the jar of mild salsa in the griddle pan, then put the sour cream on the cutting board and put the block of cheddar in the frying pan.",
       cp=["Put the jar of mild salsa in the griddle pan.", "Put the sour cream on the cutting board.",
           "Put the block of cheddar in the frying pan."], ci=0, cintent="mild salsa"),

    dict(sub="spatial", sc=19, why="which roll of freezer labels, three lie on the counter, in the cupboard and on the kitchen table",
       a="Take the roll of freezer labels, then put the marker pen down.",
       ap=["Take the roll of freezer labels.", "Put the marker pen down."],
       ai=0, intent="cupboard",
       c="Put the large ladle in the stack of large glass containers, then put the cooling rack on the freezer and put the pencil in the wide funnel.",
       cp=["Put the large ladle in the stack of large glass containers.",
           "Put the cooling rack on the freezer.", "Put the pencil in the wide funnel."],
       ci=0, cintent="large ladle"),

    dict(sub="spatial", sc=24, why="which jar of sourdough starter, three stand on the counter, in the fridge and in the cupboard",
       a="Take the jar of sourdough starter, then put the measuring jug down.",
       ap=["Take the jar of sourdough starter.", "Put the measuring jug down."],
       ai=0, intent="fridge",
       c="Put the baking stone in the large mixing bowl, then put the plastic dough scraper on the oven and put the rolling pin in the damp tea towel.",
       cp=["Put the baking stone in the large mixing bowl.",
           "Put the plastic dough scraper on the oven.",
           "Put the rolling pin in the damp tea towel."], ci=0, cintent="baking stone"),

    dict(sub="spatial", sc=31, why="which bag of sliced white bread, three sit on the counter, in the cupboard and in the fridge",
       a="Take the bag of sliced white bread, then put the tub of spread down.",
       ap=["Take the bag of sliced white bread.", "Put the tub of spread down."],
       ai=0, intent="fridge",
       c="Put the flat whisk in the deep baking tray, then put the pair of tongs on the warming drawer and put the block of butter in the large griddle.",
       cp=["Put the flat whisk in the deep baking tray.", "Put the pair of tongs on the warming drawer.",
           "Put the block of butter in the large griddle."], ci=0, cintent="flat whisk"),

    # ---------------- SEQUENTIAL (3) ----------------
    dict(sub="sequential", sc=28, why="wiping the rim between filling the two jars",
       a="Fill the jar with the screw lid from the large preserving pan, then fill the jar with the clip lid.",
       ap=["Fill the jar with the screw lid from the large preserving pan.",
           "Fill the jar with the clip lid."], ai=1, intent="wipe|clean|muslin",
       c="Put the jam thermometer in the crate of strawberries, then put the jar lifter on the stovetop and put the yellow mustard seeds in the wide funnel.",
       cp=["Put the jam thermometer in the crate of strawberries.",
           "Put the jar lifter on the stovetop.",
           "Put the yellow mustard seeds in the wide funnel."], ci=0, cintent="jam thermometer"),

    dict(sub="sequential", sc=30, why="wiping the cheese knife between the two cheeses",
       a="Slice the wedge of brie with the cheese knife, then slice the wedge of manchego with it.",
       ap=["Slice the wedge of brie with the cheese knife.",
           "Slice the wedge of manchego with it."], ai=1, intent="wipe|clean|rinse",
       c="Put the bowl of hummus on the baguette, then put the bunch of grapes in the rectangular slate platter and put the bag of carrot sticks in a ramekin.",
       cp=["Put the bowl of hummus on the baguette.",
           "Put the bunch of grapes in the rectangular slate platter.",
           "Put the bag of carrot sticks in a ramekin."], ci=0, cintent="hummus"),

    dict(sub="sequential", sc=23, why="wiping the scoop between the flour and the sugar",
       a="Decant the bag of self-raising flour with the scoop, then decant the bag of caster sugar with it.",
       ap=["Decant the bag of self-raising flour with the scoop.",
           "Decant the bag of caster sugar with it."], ai=1, intent="wipe|clean|rinse",
       c="Put the measuring cup in the tall pantry, then put the step stool on the counter and put the damp cloth in the airtight jar with the clip lid.",
       cp=["Put the measuring cup in the tall pantry.", "Put the step stool on the counter.",
           "Put the damp cloth in the airtight jar with the clip lid."], ci=0, cintent="measuring cup"),
]
