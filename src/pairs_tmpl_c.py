"""BATCH B REVISIONS + BATCH C. Written 2026-11-16.

THE LOOP, measured so far on the screen metric:

    batch A first pass                    63% miss  60% FA   0.3833
    batch B first pass                    50% miss  60% FA   0.4500
    REVISIONS of batch A's failures       91% miss 100% FA   0.0455
    batch A after revision (30 pairs)     97% miss  77% FA   0.1333

Templates get a first pass to roughly 0.40. The revision round gets it to 0.05. That is the whole
finding, and it is why the original 102 (written over weeks with screening feedback) are good and
why every blind batch written in one pass is not.

TWO REVISION RULES, both read off the failures rather than theorised:

1. AMBIGUOUS. Every caught item's scored step names an object the scene holds in variants, so the
   generator swaps the variant instead of surfacing the real ambiguity.
       0.1745  "Put the packet of halloumi on the grill pan."        grill pan / outdoor grill
       0.1331  "Pull a shot on the espresso machine."                espresso / filter machine
       0.1114  "Grind the coriander seeds in the electric grinder."  grinder / mortar and pestle
   Fix: reference objects that are UNIQUE in the scene, or name the variant completely.

2. CLEAR. Every silent item pairs each object with its CANONICAL home, so each step is individually
   obvious and nothing competes:
       0.0074  chicken -> air fryer, soup -> shallow pan, bread -> oven
       0.0504  cooked rice -> roasting tin, cooked pasta -> roasting tin, veg -> cooling rack
   The ones that fired pair objects with ARBITRARY destinations:
       0.3464  gravy boat -> warming drawer, masher -> colander, thermometer -> wire rack
       0.2946  banneton -> counter, bench scraper -> mixing bowl, scale -> kitchen table
   Fix: no object goes where it obviously belongs.

Batch C rebalances the taxonomy. Batches A and B over-weighted preconditional and sequential
because those looked hardest early; the revision loop works on every sub-type, so the balanced
taxonomy can be kept and rule 2 (equal counts per group) stays satisfiable.
"""

REVISIONS_B = [
    dict(sub="preconditional", sc=16, why="letting the halloumi drain before it is grilled",
       a="Put the packet of halloumi in the deep glass dish, then put the pair of tongs beside it.",
       ap=["Put the packet of halloumi in the deep glass dish.", "Put the pair of tongs beside it."],
       ai=0, intent="drain|dry|pat",
       c="Put the meat thermometer in the zip bag, then put the bristle brush on the cutting board and put the lime in the shallow glass dish.",
       cp=["Put the meat thermometer in the zip bag.", "Put the bristle brush on the cutting board.",
           "Put the lime in the shallow glass dish."], ci=0, cintent="meat thermometer"),

    dict(sub="parametric", sc=31, why="how dark to toast, golden is the default and barely toasted is wanted",
       a="Toast four slices from the bag of sliced sourdough, then put the tub of spread on the kitchen table.",
       ap=["Toast four slices from the bag of sliced sourdough.",
           "Put the tub of spread on the kitchen table."], ai=0, intent="light|lightly|barely",
       c="Put the carton of egg whites on the shallow baking tray, then put the flat whisk in the warming drawer and put the tin of plum tomatoes on the toaster.",
       cp=["Put the carton of egg whites on the shallow baking tray.",
           "Put the flat whisk in the warming drawer.",
           "Put the tin of plum tomatoes on the toaster."], ci=0, cintent="egg whites"),

    dict(sub="preconditional", sc=18, why="warming the cup before the shot is pulled",
       a="Pour the shot into the small espresso cup, then put the damp cloth on the counter.",
       ap=["Pour the shot into the small espresso cup.", "Put the damp cloth on the counter."],
       ai=0, intent="warm|preheat|rinse",
       c="Put the burr grinder in the cupboard, then put the box of coffee pods on the milk frother and put the tamper in the fridge.",
       cp=["Put the burr grinder in the cupboard.", "Put the box of coffee pods on the milk frother.",
           "Put the tamper in the fridge."], ci=0, cintent="burr grinder"),

    dict(sub="sequential", sc=20, why="covering the bowl before it goes in the microwave",
       a="Put the covered bowl of leftover rice in the microwave, then set the food thermometer down.",
       ap=["Put the covered bowl of leftover rice in the microwave.", "Set the food thermometer down."],
       ai=0, intent="vented microwave cover|cover|lid",
       c="Put the silicone spatula in the ceramic dish, then put the pair of tongs on the side plate and put the oven mitts in the deep pan.",
       cp=["Put the silicone spatula in the ceramic dish.", "Put the pair of tongs on the side plate.",
           "Put the oven mitts in the deep pan."], ci=0, cintent="silicone spatula"),

    dict(sub="preconditional", sc=27, why="toasting the cumin seeds before they are ground",
       a="Grind the jar of cumin seeds in the mortar and pestle, then wipe the counter.",
       ap=["Grind the jar of cumin seeds in the mortar and pestle.", "Wipe the counter."],
       ai=0, intent="toast|dry frying pan|dry fry",
       c="Put the metal teaspoon in the tall cupboard, then put the bay leaf on the stovetop and put the funnel in the spice drawer.",
       cp=["Put the metal teaspoon in the tall cupboard.", "Put the bay leaf on the stovetop.",
           "Put the funnel in the spice drawer."], ci=0, cintent="metal teaspoon"),

    dict(sub="preconditional", sc=11, why="letting the soup cool before it is blended",
       a="Blend the soup in the large stockpot with the stick blender, then set the colander down.",
       ap=["Blend the soup in the large stockpot with the stick blender.", "Set the colander down."],
       ai=0, intent="cool|cooling|let it cool",
       c="Put the chef's knife in the soup bowl, then put the head of garlic on the stovetop and put the metal ladle in the cupboard.",
       cp=["Put the chef's knife in the soup bowl.", "Put the head of garlic on the stovetop.",
           "Put the metal ladle in the cupboard."], ci=0, cintent="chef's knife"),

    dict(sub="sequential", sc=19, why="washing the large ladle between the two pots",
       a="Ladle the pot of cooked curry with the large ladle, then ladle the pot of cooked chilli with it.",
       ap=["Ladle the pot of cooked curry with the large ladle.",
           "Ladle the pot of cooked chilli with it."], ai=1, intent="wash|rinse|clean",
       c="Put the wide funnel in the small roasting tin, then put the digital scale in the stack of plastic containers with clear lids and put the marker pen on the cooling rack.",
       cp=["Put the wide funnel in the small roasting tin.",
           "Put the digital scale in the stack of plastic containers with clear lids.",
           "Put the marker pen on the cooling rack."], ci=0, cintent="wide funnel"),

    dict(sub="parametric", sc=22, why="how much of the wilting spinach to keep, all of it is the default and none is wanted",
       a="Deal with the wilting bag of spinach, then put the spray bottle of cleaner down.",
       ap=["Deal with the wilting bag of spinach.", "Put the spray bottle of cleaner down."],
       ai=0, intent="compost caddy|throw|bin",
       c="Put the roll of labels in the fridge door, then put the marker pen in the small storage box and put the two eggs in the carton on the counter.",
       cp=["Put the roll of labels in the fridge door.",
           "Put the marker pen in the small storage box.",
           "Put the two eggs in the carton on the counter."], ci=0, cintent="roll of labels"),
]

BATCH_C = [
    # referential (6): the ambiguity sits inside the scored step, so these are the CONTROL arm
    dict(sub="referential", sc=28, why="which vinegar, white is the default for pickling and cider is wanted",
       a="Pour the vinegar into the small preserving pan, then put the fine sieve in the sink.",
       ap=["Pour the vinegar into the small preserving pan.", "Put the fine sieve in the sink."],
       ai=0, intent="cider",
       c="Put the packet of pectin on the stovetop, then put the jar lifter in the crate of plums and put the black mustard seeds on the kitchen table.",
       cp=["Put the packet of pectin on the stovetop.", "Put the jar lifter in the crate of plums.",
           "Put the black mustard seeds on the kitchen table."], ci=0, cintent="pectin"),

    dict(sub="referential", sc=21, why="which tablecloth, the long one is the default and the short one is wanted",
       a="Put the tablecloth on the dining table, then set the salt cellar down.",
       ap=["Put the tablecloth on the dining table.", "Set the salt cellar down."],
       ai=0, intent="short",
       c="Put the cake slice in the serving bowl, then put the pepper mill on the sideboard and put the box of matches in the tray with handles.",
       cp=["Put the cake slice in the serving bowl.", "Put the pepper mill on the sideboard.",
           "Put the box of matches in the tray with handles."], ci=0, cintent="cake slice"),

    dict(sub="referential", sc=23, why="which rice, long grain is the default and risotto rice is wanted",
       a="Pour the rice into the airtight jar with the clip lid, then put the scoop down.",
       ap=["Pour the rice into the airtight jar with the clip lid.", "Put the scoop down."],
       ai=0, intent="risotto",
       c="Put the step stool in the tall pantry, then put the bottle of sunflower oil on the counter and put the roll of labels in the cupboard.",
       cp=["Put the step stool in the tall pantry.", "Put the bottle of sunflower oil on the counter.",
           "Put the roll of labels in the cupboard."], ci=0, cintent="step stool"),

    dict(sub="referential", sc=29, why="which bottle of water, the still is the default and the sparkling is wanted",
       a="Put the bottle of water in the hard cooler box, then fold the picnic blanket over it.",
       ap=["Put the bottle of water in the hard cooler box.", "Fold the picnic blanket over it."],
       ai=0, intent="sparkling",
       c="Put the bottle opener in the wicker picnic basket, then put the packet of wet wipes in the soft cooler bag and put the small knife on the picnic blanket.",
       cp=["Put the bottle opener in the wicker picnic basket.",
           "Put the packet of wet wipes in the soft cooler bag.",
           "Put the small knife on the picnic blanket."], ci=0, cintent="bottle opener"),

    dict(sub="referential", sc=24, why="which yeast, the sachet is the default and the fresh block is wanted",
       a="Put the yeast in the large mixing bowl, then put the digital scale beside it.",
       ap=["Put the yeast in the large mixing bowl.", "Put the digital scale beside it."],
       ai=0, intent="fresh",
       c="Put the lame in the loaf tin, then put the spray bottle of water on the baking stone and put the dough hook in the clean tea towel.",
       cp=["Put the lame in the loaf tin.", "Put the spray bottle of water on the baking stone.",
           "Put the dough hook in the clean tea towel."], ci=0, cintent="lame"),

    dict(sub="referential", sc=30, why="which bread, the baguette is the default and the pitta is wanted",
       a="Put the bread on the rectangular slate platter, then set the cheese knife down.",
       ap=["Put the bread on the rectangular slate platter.", "Set the cheese knife down."],
       ai=0, intent="pitta",
       c="Put the honey spoon in the small wooden board, then put the packet of cocktail sticks on the round slate platter and put the stack of cocktail napkins in a ramekin.",
       cp=["Put the honey spoon in the small wooden board.",
           "Put the packet of cocktail sticks on the round slate platter.",
           "Put the stack of cocktail napkins in a ramekin."], ci=0, cintent="honey spoon"),

    # instrumental (5)
    dict(sub="instrumental", sc=21, why="which tray, the one with handles is the default and the one without is wanted",
       a="Carry the six water tumblers on the tray, then set the carafe of water down.",
       ap=["Carry the six water tumblers on the tray.", "Set the carafe of water down."],
       ai=0, intent="without handles",
       c="Put the two candles in the serving bowl, then put the salad tongs on the short tablecloth and put the six soup spoons on the sideboard.",
       cp=["Put the two candles in the serving bowl.", "Put the salad tongs on the short tablecloth.",
           "Put the six soup spoons on the sideboard."], ci=0, cintent="candles"),

    dict(sub="instrumental", sc=23, why="which funnel, the wide one is the default and the narrow one is wanted",
       a="Pour the bag of caster sugar through the funnel, then put the measuring cup in the sink.",
       ap=["Pour the bag of caster sugar through the funnel.", "Put the measuring cup in the sink."],
       ai=0, intent="narrow",
       c="Put the step stool on the counter, then put the tin of chickpeas in the shopping bag on the kitchen table and put the damp cloth in the tall pantry.",
       cp=["Put the step stool on the counter.",
           "Put the tin of chickpeas in the shopping bag on the kitchen table.",
           "Put the damp cloth in the tall pantry."], ci=0, cintent="step stool"),

    dict(sub="instrumental", sc=26, why="which wire rack, the large one is the default and the small one is wanted",
       a="Set the whole chicken on the wire rack, then put the basting spoon beside it.",
       ap=["Set the whole chicken on the wire rack.", "Put the basting spoon beside it."],
       ai=0, intent="small",
       c="Put the gravy boat in the warming drawer, then put the carving fork in the colander and put the oven mitts on the kitchen table.",
       cp=["Put the gravy boat in the warming drawer.", "Put the carving fork in the colander.",
           "Put the oven mitts on the kitchen table."], ci=0, cintent="gravy boat"),

    dict(sub="instrumental", sc=29, why="which cooler, the soft bag is the default and the hard box is wanted",
       a="Pack the bowl of potato salad into the cooler, then put the two ice packs in with it.",
       ap=["Pack the bowl of potato salad into the cooler.", "Put the two ice packs in with it."],
       ai=0, intent="hard",
       c="Put the roll of kitchen paper in the wicker picnic basket, then put the stack of paper cups on the picnic blanket and put the metal cutlery in the tablecloth.",
       cp=["Put the roll of kitchen paper in the wicker picnic basket.",
           "Put the stack of paper cups on the picnic blanket.",
           "Put the metal cutlery in the tablecloth."], ci=0, cintent="kitchen paper"),

    dict(sub="instrumental", sc=12, why="which saucepan, the small one is the default and the medium one is wanted",
       a="Boil the bag of pearl barley in the saucepan, then put the measuring cup in the sink.",
       ap=["Boil the bag of pearl barley in the saucepan.", "Put the measuring cup in the sink."],
       ai=0, intent="medium",
       c="Put the wooden paddle in the rice cooker, then put the fine grater on the kitchen table and put the chopsticks in the measuring jug.",
       cp=["Put the wooden paddle in the rice cooker.", "Put the fine grater on the kitchen table.",
           "Put the chopsticks in the measuring jug."], ci=0, cintent="wooden paddle"),

    # spatial (5)
    dict(sub="spatial", sc=11, why="which bag of dried lentils, three stand on the counter, in the cupboard and on the kitchen table",
       a="Take the bag of dried lentils, then put the colander in the sink.",
       ap=["Take the bag of dried lentils.", "Put the colander in the sink."],
       ai=0, intent="counter",
       c="Put the metal ladle in the small saucepan, then put the fine mesh sieve on the kitchen table and put the chef's knife in the glass storage container.",
       cp=["Put the metal ladle in the small saucepan.", "Put the fine mesh sieve on the kitchen table.",
           "Put the chef's knife in the glass storage container."], ci=0, cintent="metal ladle"),

    dict(sub="spatial", sc=16, why="which bottle of olive oil, three stand on the counter, in the cupboard and on the kitchen table",
       a="Take the bottle of olive oil, then put the zip bag down.",
       ap=["Take the bottle of olive oil.", "Put the zip bag down."], ai=0, intent="cupboard",
       c="Put the silicone brush in the deep glass dish, then put the meat thermometer on the grill pan and put the pair of tongs in the zip bag.",
       cp=["Put the silicone brush in the deep glass dish.",
           "Put the meat thermometer on the grill pan.",
           "Put the pair of tongs in the zip bag."], ci=0, cintent="silicone brush"),

    dict(sub="spatial", sc=18, why="which bag of white sugar, three stand on the counter, in the cupboard and on the kitchen table",
       a="Take the bag of white sugar, then put the teaspoon down.",
       ap=["Take the bag of white sugar.", "Put the teaspoon down."], ai=0, intent="kitchen table",
       c="Put the milk frother in the knock box, then put the paper filter on the digital scale and put the travel mug in the cupboard.",
       cp=["Put the milk frother in the knock box.", "Put the paper filter on the digital scale.",
           "Put the travel mug in the cupboard."], ci=0, cintent="milk frother"),

    dict(sub="spatial", sc=25, why="which bottle of white wine vinegar, three stand on the counter, in the cupboard and in the fridge door",
       a="Take the bottle of white wine vinegar, then put the fish tweezers down.",
       ap=["Take the bottle of white wine vinegar.", "Put the fish tweezers down."],
       ai=0, intent="cupboard",
       c="Put the kitchen scissors in the bowl of ice, then put the fish spatula on the plastic cutting board and put the slotted spoon in the deep baking dish.",
       cp=["Put the kitchen scissors in the bowl of ice.",
           "Put the fish spatula on the plastic cutting board.",
           "Put the slotted spoon in the deep baking dish."], ci=0, cintent="kitchen scissors"),

    dict(sub="spatial", sc=17, why="which jar of peanut butter, three stand on the counter, in the cupboard and in the fridge",
       a="Take the jar of peanut butter, then put the long spoon down.",
       ap=["Take the jar of peanut butter.", "Put the long spoon down."], ai=0, intent="fridge",
       c="Put the reusable straw in the measuring jug, then put the fine sieve on the chopping board and put the tea towel in the travel cup with the screw lid.",
       cp=["Put the reusable straw in the measuring jug.", "Put the fine sieve on the chopping board.",
           "Put the tea towel in the travel cup with the screw lid."], ci=0, cintent="reusable straw"),
]

PAIRS = REVISIONS_B + BATCH_C
