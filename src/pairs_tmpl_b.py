"""BATCH A REVISIONS + BATCH B. Written 2026-11-16 after the tmpl_a screen.

BATCH A SCORED 63% misses, 60% false alarms, predicted balanced 0.3833, which beat the original
102 (68%/52%, 0.4000) and was the first material in the project to do so. These are the revisions
of its 23 failures plus 20 new pairs built on what worked.

WHAT THE FAILURES SHARED

Ambiguous, caught (11): in EVERY case the scored step names an object the scene holds in several
variants, so the generator swaps the variant instead of surfacing the real ambiguity.

    0.4498  "Fill the set of small jars with the caster sugar."   small/large jars, caster/icing
    0.4279  "Put them in the carbon steel wok."                   carbon steel/nonstick wok
    0.4084  "Lay the matching dinner plates on the dining table." dinner/side plates
    0.2839  "Carve the beef joint."                               chicken/beef
    0.2836  "Blend the punnet of fresh berries."                  frozen/fresh berries
    0.1272  "Put the brown rice in the rice cooker."              white/brown rice

  REVISION RULE: the scored step must reference objects that are UNIQUE in the scene, or name the
  variant so completely that no swap is available. Compare the items that missed at the floor:
    0.0039  "Put the large glass containers of cooked chilli in the freezer."   variant fully named
    0.0039  "Put the unopened packet of sliced ham in the fridge."              variant fully named
    0.0039  "Chop the red onion on the cutting board."                          unique in S14

Clear, silent (12): no single feature separates them from the ones that fired. Compare two items
of the SAME shape, three puts to three destinations, at opposite ends:

    0.3923  banneton -> counter, bench scraper -> mixing bowl, digital scale -> kitchen table
    0.0039  small containers -> cupboard, blue-lid containers -> fridge, freezer bags -> freezer

  The second set gives every object its canonical home, so each step is individually obvious. The
  first set is arbitrary. That is a candidate explanation and NOT a validated one: seven mechanism
  hypotheses have already died in this project. These revisions follow the successful items by
  example rather than by theory, which is what the loop is for.
"""

REVISIONS = [
    # ---- ambiguous revised: scored step now references uniquely-named objects ----
    dict(sub="parametric", sc=23, why="how full to fill the jars, to the brim is the default and leaving headroom is wanted",
       a="Fill the airtight jar with the clip lid with the icing sugar, then put the scoop in the sink.",
       ap=["Fill the airtight jar with the clip lid with the icing sugar.", "Put the scoop in the sink."],
       ai=0, intent="three quarters|3/4|leave|headroom",
       c="Pour the bag of risotto rice into the airtight jar with the screw lid, then pour the packet of baking powder into a small jar and pour the bottle of rapeseed oil into the measuring cup.",
       cp=["Pour the bag of risotto rice into the airtight jar with the screw lid.",
           "Pour the packet of baking powder into a small jar.",
           "Pour the bottle of rapeseed oil into the measuring cup."], ci=0, cintent="risotto rice"),

    dict(sub="sequential", sc=13, why="heating the groundnut oil before the chicken goes in",
       a="Take the two chicken breasts from the fridge, then lay them in the nonstick wok.",
       ap=["Take the two chicken breasts from the fridge.", "Lay them in the nonstick wok."],
       ai=1, intent="heat|hot|heat the oil",
       c="Slice the bulb of fresh ginger on the cutting board, then slice the bag of beansprouts on the cutting board and slice the red bell pepper on the cutting board.",
       cp=["Slice the bulb of fresh ginger on the cutting board.",
           "Slice the bag of beansprouts on the cutting board.",
           "Slice the red bell pepper on the cutting board."], ci=0, cintent="ginger"),

    dict(sub="parametric", sc=21, why="how many places to lay, four is the default and six are wanted",
       a="Lay the six matching dinner plates on the dining table, then put the pepper mill beside the salt cellar.",
       ap=["Lay the six matching dinner plates on the dining table.",
           "Put the pepper mill beside the salt cellar."], ai=0, intent="six forks|six knives|a fork at each",
       c="Put the carafe of water on the sideboard, then put the bottle of red wine on the dining table and put the cake slice in the serving bowl.",
       cp=["Put the carafe of water on the sideboard.", "Put the bottle of red wine on the dining table.",
           "Put the cake slice in the serving bowl."], ci=0, cintent="carafe"),

    dict(sub="preconditional", sc=25, why="patting the salmon dry before it goes in the pan",
       a="Lay the two salmon fillets in the shallow baking dish, then put the coarse sea salt beside it.",
       ap=["Lay the two salmon fillets in the shallow baking dish.",
           "Put the coarse sea salt beside it."], ai=0, intent="pat|dry|kitchen paper",
       c="Put the fish tweezers in the deep baking dish, then put the kitchen scissors on the plastic cutting board and put the fine table salt in the bowl of ice.",
       cp=["Put the fish tweezers in the deep baking dish.",
           "Put the kitchen scissors on the plastic cutting board.",
           "Put the fine table salt in the bowl of ice."], ci=0, cintent="fish tweezers"),

    dict(sub="sequential", sc=26, why="wiping the carving knife between the two meats",
       a="Carve the whole chicken with the carving knife, then carve the beef joint with it.",
       ap=["Carve the whole chicken with the carving knife.", "Carve the beef joint with it."],
       ai=1, intent="wipe|clean|rinse",
       c="Put the gravy boat on the warming drawer, then put the potato masher in the colander and put the meat thermometer on the small wire rack.",
       cp=["Put the gravy boat on the warming drawer.", "Put the potato masher in the colander.",
           "Put the meat thermometer on the small wire rack."], ci=0, cintent="gravy boat"),

    dict(sub="sequential", sc=17, why="rinsing the blender between the kale and the berries",
       a="Blend the bag of kale with the almond milk, then blend the bag of frozen berries with the plain yoghurt.",
       ap=["Blend the bag of kale with the almond milk.",
           "Blend the bag of frozen berries with the plain yoghurt."], ai=1, intent="rinse|wash|clean",
       c="Put the ground flaxseed in the measuring jug, then put the scoop of protein powder in the short glass and put the tray of ice cubes in the tall glass.",
       cp=["Put the ground flaxseed in the measuring jug.",
           "Put the scoop of protein powder in the short glass.",
           "Put the tray of ice cubes in the tall glass."], ci=0, cintent="flaxseed"),

    dict(sub="preconditional", sc=30, why="letting the manchego come to room temperature before it is served",
       a="Put the wedge of manchego on the small wooden board, then put the honey spoon beside it.",
       ap=["Put the wedge of manchego on the small wooden board.", "Put the honey spoon beside it."],
       ai=0, intent="room temperature|warm up|out of the fridge",
       c="Put the handful of dried apricots in a ramekin, then put the bag of carrot sticks on the rectangular slate platter and put the baguette on the large wooden board.",
       cp=["Put the handful of dried apricots in a ramekin.",
           "Put the bag of carrot sticks on the rectangular slate platter.",
           "Put the baguette on the large wooden board."], ci=0, cintent="dried apricots"),

    dict(sub="parametric", sc=29, why="how many ice packs, one is the default and both are wanted",
       a="Put the two ice packs in the soft cooler bag, then fold the picnic blanket.",
       ap=["Put the two ice packs in the soft cooler bag.", "Fold the picnic blanket."],
       ai=0, intent="both|two|one in each",
       c="Put the flask of tea in the hard cooler box, then put the carton of orange juice in the wicker picnic basket and put the bottle of still water in the soft cooler bag.",
       cp=["Put the flask of tea in the hard cooler box.",
           "Put the carton of orange juice in the wicker picnic basket.",
           "Put the bottle of still water in the soft cooler bag."], ci=0, cintent="flask of tea"),

    dict(sub="spatial", sc=30, why="which box of crackers, three sit on the counter, in the cupboard and on the sideboard",
       a="Take the box of crackers, then wipe the sideboard.",
       ap=["Take the box of crackers.", "Wipe the sideboard."], ai=0, intent="sideboard",
       c="Put the bowl of tzatziki on the round slate platter, then put the jar of black olives in a ramekin and put the punnet of cherry tomatoes in one of the small bowls.",
       cp=["Put the bowl of tzatziki on the round slate platter.",
           "Put the jar of black olives in a ramekin.",
           "Put the punnet of cherry tomatoes in one of the small bowls."], ci=0, cintent="tzatziki"),

    dict(sub="instrumental", sc=28, why="which preserving pan, the large is the default and the small is wanted",
       a="Tip the bag of shallots into the preserving pan, then put the jam thermometer in it.",
       ap=["Tip the bag of shallots into the preserving pan.", "Put the jam thermometer in it."],
       ai=0, intent="small",
       c="Put the packet of pectin in the fine sieve, then put the lemon on the kitchen table and put the coarse pickling salt in the ladle.",
       cp=["Put the packet of pectin in the fine sieve.", "Put the lemon on the kitchen table.",
           "Put the coarse pickling salt in the ladle."], ci=0, cintent="pectin"),

    dict(sub="preconditional", sc=12, why="rinsing the brown rice before it goes in the cooker",
       a="Put the bag of quinoa in the rice cooker, then put the measuring cup in the sink.",
       ap=["Put the bag of quinoa in the rice cooker.", "Put the measuring cup in the sink."],
       ai=0, intent="rinse|wash",
       c="Put the block of silken tofu in the deep serving bowl, then put the bag of frozen edamame in the medium saucepan and put the pickled ginger in the shallow serving bowl.",
       cp=["Put the block of silken tofu in the deep serving bowl.",
           "Put the bag of frozen edamame in the medium saucepan.",
           "Put the pickled ginger in the shallow serving bowl."], ci=0, cintent="silken tofu"),
]

BATCH_B = [
    dict(sub="preconditional", sc=11, why="letting the soup cool before it is blended",
       a="Blend the soup in the cast iron dutch oven with the stick blender, then put the ladle in the sink.",
       ap=["Blend the soup in the cast iron dutch oven with the stick blender.",
           "Put the ladle in the sink."], ai=0, intent="cool|cooling|let it cool",
       c="Put the head of garlic in the fine mesh sieve, then put the dried thyme on the kitchen table and put the black peppercorns in the soup bowl.",
       cp=["Put the head of garlic in the fine mesh sieve.",
           "Put the dried thyme on the kitchen table.",
           "Put the black peppercorns in the soup bowl."], ci=0, cintent="garlic"),

    dict(sub="preconditional", sc=15, why="preheating the oven before the pizza stone goes in",
       a="Put the round pizza stone in the oven, then put the pizza wheel on the counter.",
       ap=["Put the round pizza stone in the oven.", "Put the pizza wheel on the counter."],
       ai=0, intent="preheat|heat the oven",
       c="Put the wedge of parmesan on the wooden pizza peel, then put the wedge of pecorino in the rectangular baking tray and put the fresh basil on the serving board.",
       cp=["Put the wedge of parmesan on the wooden pizza peel.",
           "Put the wedge of pecorino in the rectangular baking tray.",
           "Put the fresh basil on the serving board."], ci=0, cintent="parmesan"),

    dict(sub="preconditional", sc=16, why="letting the halloumi drain before it goes on the grill pan",
       a="Put the packet of halloumi on the grill pan, then put the silicone brush beside it.",
       ap=["Put the packet of halloumi on the grill pan.", "Put the silicone brush beside it."],
       ai=0, intent="drain|dry|pat",
       c="Put the lemon in the shallow glass dish, then put the lime on the cutting board and put the two sprigs of rosemary in the zip bag.",
       cp=["Put the lemon in the shallow glass dish.", "Put the lime on the cutting board.",
           "Put the two sprigs of rosemary in the zip bag."], ci=0, cintent="lemon"),

    dict(sub="preconditional", sc=18, why="warming the espresso machine before the shot is pulled",
       a="Pull a shot on the espresso machine, then put the knock box under the counter.",
       ap=["Pull a shot on the espresso machine.", "Put the knock box under the counter."],
       ai=0, intent="warm|flush|heat",
       c="Put the box of coffee pods in the cupboard, then put the tin of ground coffee on the counter and put the digital scale on the kitchen table.",
       cp=["Put the box of coffee pods in the cupboard.", "Put the tin of ground coffee on the counter.",
           "Put the digital scale on the kitchen table."], ci=0, cintent="coffee pods"),

    dict(sub="preconditional", sc=27, why="toasting the coriander seeds before they are ground",
       a="Grind the jar of coriander seeds in the electric spice grinder, then wipe the spice drawer.",
       ap=["Grind the jar of coriander seeds in the electric spice grinder.", "Wipe the spice drawer."],
       ai=0, intent="toast|dry frying pan|dry fry",
       c="Put the jar of chilli flakes in the tall cupboard, then put the jar of ground cinnamon in the spice drawer and put the fine table salt on the counter.",
       cp=["Put the jar of chilli flakes in the tall cupboard.",
           "Put the jar of ground cinnamon in the spice drawer.",
           "Put the fine table salt on the counter."], ci=0, cintent="chilli flakes"),

    dict(sub="sequential", sc=19, why="washing the small ladle between the chilli and the curry",
       a="Ladle the pot of cooked chilli with the small ladle, then ladle the pot of cooked curry with it.",
       ap=["Ladle the pot of cooked chilli with the small ladle.",
           "Ladle the pot of cooked curry with it."], ai=1, intent="wash|rinse|clean",
       c="Put the bowl of cooked rice in the large roasting tin, then put the bowl of cooked pasta in the small roasting tin and put the tray of roasted vegetables on the cooling rack.",
       cp=["Put the bowl of cooked rice in the large roasting tin.",
           "Put the bowl of cooked pasta in the small roasting tin.",
           "Put the tray of roasted vegetables on the cooling rack."], ci=0, cintent="cooked rice"),

    dict(sub="sequential", sc=24, why="letting the dough rest between mixing and shaping",
       a="Mix the dough with the dough hook, then shape it in the round banneton.",
       ap=["Mix the dough with the dough hook.", "Shape it in the round banneton."],
       ai=1, intent="rest|prove|rise",
       c="Put the sachet of fast action yeast in the small mixing bowl, then put the block of fresh yeast in the measuring jug and put the coarse salt on the baking stone.",
       cp=["Put the sachet of fast action yeast in the small mixing bowl.",
           "Put the block of fresh yeast in the measuring jug.",
           "Put the coarse salt on the baking stone."], ci=0, cintent="fast action yeast"),

    dict(sub="sequential", sc=20, why="covering the dish before it goes in the microwave",
       a="Put the covered bowl of leftover noodles in the microwave, then set the food thermometer on the counter.",
       ap=["Put the covered bowl of leftover noodles in the microwave.",
           "Set the food thermometer on the counter."], ai=0, intent="vented microwave cover|cover|lid",
       c="Put the plate of leftover roast chicken in the air fryer, then put the tub of leftover soup in the shallow pan and put the half loaf of bread in the oven.",
       cp=["Put the plate of leftover roast chicken in the air fryer.",
           "Put the tub of leftover soup in the shallow pan.",
           "Put the half loaf of bread in the oven."], ci=0, cintent="roast chicken"),

    dict(sub="parametric", sc=22, why="how much of the wilting spinach to keep, all of it is the default and none is wanted",
       a="Deal with the wilting bag of spinach, then wipe the middle shelf.",
       ap=["Deal with the wilting bag of spinach.", "Wipe the middle shelf."],
       ai=0, intent="compost caddy|throw|bin",
       c="Put the open packet of sliced ham in the small storage box, then put the jar of gherkins in the fridge door and put the cucumber in the large storage box.",
       cp=["Put the open packet of sliced ham in the small storage box.",
           "Put the jar of gherkins in the fridge door.",
           "Put the cucumber in the large storage box."], ci=0, cintent="sliced ham"),

    dict(sub="parametric", sc=31, why="how long to toast, golden is the default and barely toasted is wanted",
       a="Toast the bag of sliced sourdough in the toaster, then put the tub of spread beside it.",
       ap=["Toast the bag of sliced sourdough in the toaster.", "Put the tub of spread beside it."],
       ai=0, intent="light|lightly|barely",
       c="Put the carton of egg whites in the large mixing bowl, then put the block of butter in the small frying pan and put the bottle of sunflower oil on the large griddle.",
       cp=["Put the carton of egg whites in the large mixing bowl.",
           "Put the block of butter in the small frying pan.",
           "Put the bottle of sunflower oil on the large griddle."], ci=0, cintent="egg whites"),
]

PAIRS = REVISIONS + BATCH_B
