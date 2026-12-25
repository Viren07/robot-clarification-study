"""SCENES S11 to S31, written 2026-11-16 for the 250-pair expansion.

WHY THESE EXIST. At 102 pairs over 10 scenes the dataset runs 10.2 pairs per scene against
AmbiK's 2.1 over 47. That concentration is the most obvious reviewer objection to the result, and
no amount of extra items fixes it. 250 pairs over 31 scenes is 8.1 per scene, which is a stated
compromise rather than an oversight.

These scenes carry only `objects`. The legacy `items` lists in items_a/b/c belong to the own100
era; build_paired.py reads scene_text() which uses `objects` alone.

HOW EACH SCENE IS BUILT. Every scene deliberately carries affordances for all six sub-types, so
an author is never forced to reach outside it:

  TWO-VARIANT PAIRS      one named thing in two forms (smoked vs sweet paprika). For referential
                         and instrumental items. At least three per scene.
  THREE-LOCATION TRIPLE  the same object in three places (counter, cupboard, fridge). For spatial
                         items. Exactly one per scene, so spatial items cannot collide.
  TWO-VARIANT TOOL       one tool in two forms (wooden vs metal spoon). For instrumental items,
                         which S1 could not support and which forced two scene moves on
                         2026-11-16.
  SETTABLE APPLIANCE     something with a level or duration (oven, burner, timer). For parametric.
  MULTI-STEP WORK        a task with a natural order and a natural precondition. For sequential
                         and preconditional.

No scene repeats another's theme, and no object list is copied between scenes.
"""

S11 = dict(
    name="Soup and stew kitchen",
    objects=("a stovetop, an oven, a fridge, a freezer, a counter, a kitchen table, a cupboard, a sink, "
             "a large stockpot, a small saucepan, a cast iron dutch oven, a carton of chicken stock, "
             "a carton of vegetable stock, a can of diced tomatoes, a can of crushed tomatoes, "
             "dried thyme, fresh thyme, a yellow onion, a red onion, three carrots, two celery stalks, "
             "a head of garlic, a bag of dried lentils on the counter, a bag of dried lentils in the cupboard, "
             "a bag of dried lentils on the kitchen table, heavy cream, whole milk, a wooden spoon, "
             "a metal ladle, a long-handled wooden spoon, a fine mesh sieve, a colander, a cutting board, "
             "a chef's knife, salt, black peppercorns, ground black pepper, a stick blender, "
             "a glass storage container, a plastic storage container, a soup bowl, a timer"),
)

S12 = dict(
    name="Rice and grain bowl kitchen",
    objects=("a stovetop, a rice cooker, a microwave, a fridge, a counter, a kitchen table, a cupboard, a sink, "
             "a bag of white rice, a bag of brown rice, a bag of quinoa, a bag of pearl barley, "
             "a measuring cup, a measuring jug, a small saucepan with a lid, a medium saucepan with a lid, "
             "a bottle of soy sauce on the counter, a bottle of soy sauce in the cupboard, "
             "a bottle of soy sauce in the fridge door, toasted sesame oil, plain sesame oil, "
             "rice vinegar, white vinegar, a cucumber, two spring onions, a block of firm tofu, "
             "a block of silken tofu, a bag of frozen edamame, pickled ginger, a jar of kimchi, "
             "sesame seeds, a wooden paddle, a metal spoon, a fine grater, a coarse grater, "
             "a shallow serving bowl, a deep serving bowl, a fork, chopsticks, a timer"),
)

S13 = dict(
    name="Stir fry kitchen",
    objects=("a stovetop, an extractor fan, a fridge, a freezer, a counter, a kitchen table, a cupboard, a sink, "
             "a carbon steel wok, a nonstick wok, a small frying pan, a bottle of light soy sauce, "
             "a bottle of dark soy sauce, oyster sauce, hoisin sauce, a bulb of fresh ginger, "
             "a jar of ground ginger, a bag of frozen peas on the top freezer shelf, "
             "a bag of frozen peas on the bottom freezer shelf, a bag of frozen peas in the freezer door, "
             "a red bell pepper, a green bell pepper, a bag of beansprouts, two chicken breasts, "
             "a bottle of groundnut oil, a bottle of sunflower oil, "
             "a packet of rice noodles, a packet of egg noodles, cornflour, plain flour, "
             "a wooden spatula, a metal spatula, a pair of long tongs, a ladle, a cutting board, "
             "a cleaver, a paring knife, a serving platter, a dinner plate, a timer, a kettle"),
)

S14 = dict(
    name="Taco and wrap kitchen",
    objects=("a stovetop, an oven, a fridge, a counter, a kitchen table, a cupboard, a sink, "
             "a stack of corn tortillas, a stack of flour tortillas, a packet of large wraps, "
             "a tin of black beans, a tin of refried beans, a jar of mild salsa, a jar of hot salsa, "
             "sour cream, plain yoghurt, a block of cheddar, a bag of grated cheese, "
             "a bag of shredded lettuce on the counter, a bag of shredded lettuce in the fridge, "
             "a bag of shredded lettuce on the kitchen table, two avocados, a lime, a red onion, "
             "fresh coriander, ground cumin, smoked paprika, sweet paprika, five hundred grams of beef mince, "
             "a frying pan, a griddle pan, a wooden spoon, a slotted spoon, a potato masher, "
             "a cutting board, a chef's knife, a serving dish, a warmed plate, a cold plate, a timer"),
)

S15 = dict(
    name="Pizza kitchen",
    objects=("an oven, a stovetop, a fridge, a counter, a kitchen table, a cupboard, a sink, "
             "a ball of white dough, a ball of wholemeal dough, a jar of passata, a tin of chopped tomatoes, "
             "a ball of fresh mozzarella, a bag of grated mozzarella, a wedge of parmesan, "
             "a wedge of pecorino, fresh basil, dried oregano, a packet of pepperoni on the counter, "
             "a packet of pepperoni in the fridge, a packet of pepperoni in the cupboard, "
             "two mushrooms, a red onion, a green pepper, olive oil, semolina flour, plain flour, "
             "a round pizza stone, a rectangular baking tray, a wooden pizza peel, a metal pizza peel, "
             "a rolling pin, a pizza wheel, a bread knife, a pastry brush, a wire cooling rack, "
             "oven mitts, a serving board, a timer"),
)

S16 = dict(
    name="Marinade and grill prep kitchen",
    objects=("a stovetop, a grill pan, an outdoor grill, a fridge, a counter, a kitchen table, a cupboard, a sink, "
             "four chicken thighs, two steaks, a packet of halloumi, light soy sauce, dark soy sauce, "
             "runny honey, set honey, wholegrain mustard, smooth mustard, a lemon, a lime, "
             "a bottle of olive oil on the counter, a bottle of olive oil in the cupboard, "
             "a bottle of olive oil on the kitchen table, two sprigs of rosemary, dried rosemary, "
             "a head of garlic, coarse sea salt, fine table salt, a shallow glass dish, a deep glass dish, "
             "a zip bag, a silicone brush, a bristle brush, a pair of tongs, a meat thermometer, "
             "a cutting board, a carving knife, a serving platter, cling film, foil, a timer"),
)

S17 = dict(
    name="Smoothie and blending kitchen",
    objects=("a blender, a stick blender, a fridge, a freezer, a counter, a kitchen table, a cupboard, a sink, "
             "a bag of frozen berries, a punnet of fresh berries, two bananas, a bag of frozen banana slices, "
             "a carton of oat milk, a carton of almond milk, plain yoghurt, greek yoghurt, "
             "a jar of peanut butter on the counter, a jar of peanut butter in the cupboard, "
             "a jar of peanut butter in the fridge, runny honey, maple syrup, a bag of spinach, "
             "a bag of kale, a scoop of protein powder, ground flaxseed, whole flaxseed, "
             "a tray of ice cubes, a tall glass, a short glass, a travel cup with a screw lid, "
             "a travel cup with a flip lid, a long spoon, a short spoon, a fine sieve, "
             "a measuring jug, a chopping board, a paring knife, a reusable straw, a tea towel"),
)

S18 = dict(
    name="Coffee bar kitchen",
    objects=("an espresso machine, a filter coffee machine, a kettle, a counter, a kitchen table, a cupboard, "
             "a fridge, a sink, a bag of light roast beans, a bag of dark roast beans, "
             "a tin of ground coffee, a box of coffee pods, a burr grinder, a blade grinder, "
             "a bag of white sugar on the counter, a bag of white sugar in the cupboard, "
             "a bag of white sugar on the kitchen table, brown sugar, a bottle of vanilla syrup, "
             "a bottle of caramel syrup, whole milk, oat milk, a milk jug, a milk frother, "
             "a paper filter, a reusable metal filter, a tamper, a knock box, a small espresso cup, "
             "a large espresso cup, a tall latte glass, a ceramic mug, a travel mug, a teaspoon, "
             "a long spoon, a digital scale, a timer, a damp cloth"),
)

S19 = dict(
    name="Batch cooking and portioning kitchen",
    objects=("an oven, a stovetop, a fridge, a freezer, a counter, a kitchen table, a cupboard, a sink, "
             "a large roasting tin, a small roasting tin, a pot of cooked chilli, a pot of cooked curry, "
             "a tray of roasted vegetables, a bowl of cooked rice, a bowl of cooked pasta, "
             "a stack of small glass containers, a stack of large glass containers, "
             "a stack of plastic containers with blue lids, a stack of plastic containers with clear lids, "
             "a roll of freezer labels on the counter, a roll of freezer labels in the cupboard, "
             "a roll of freezer labels on the kitchen table, a marker pen, a pencil, "
             "a large ladle, a small ladle, a serving spoon, a slotted spoon, a digital scale, "
             "a measuring jug, a cooling rack, a wide funnel, a narrow funnel, cling film, foil, "
             "freezer bags, sandwich bags, a tea towel, oven mitts, a timer"),
)

S20 = dict(
    name="Leftovers and reheating kitchen",
    objects=("a microwave, an oven, an air fryer, a stovetop, a fridge, a freezer, a counter, a kitchen table, a cupboard, a sink, "
             "a covered bowl of leftover rice, a covered bowl of leftover noodles, "
             "a plate of leftover roast chicken, a plate of leftover pizza, a tub of leftover soup, "
             "a tub of leftover stew, half a loaf of bread on the counter, half a loaf of bread in the cupboard, "
             "half a loaf of bread in the fridge, a microwave-safe lid, a vented microwave cover, "
             "a glass dish, a ceramic dish, a shallow pan, a deep pan, a wooden spoon, a silicone spatula, "
             "a pair of tongs, a dinner plate, a side plate, a soup bowl, a food thermometer, "
             "oven mitts, a damp cloth, cling film, foil, a bin, a compost caddy, a timer"),
)

S21 = dict(
    name="Table setting and serving kitchen",
    objects=("a kitchen table, a dining table, a counter, a cupboard, a sideboard, a sink, "
             "six matching dinner plates, six matching side plates, four large wine glasses, "
             "four small wine glasses, six water tumblers, a stack of cloth napkins on the counter, "
             "a stack of cloth napkins in the cupboard, a stack of cloth napkins on the sideboard, "
             "a packet of paper napkins, six forks, six knives, six dessert spoons, six soup spoons, "
             "a long tablecloth, a short tablecloth, two cork trivets, two metal trivets, "
             "a carafe of water, a bottle of red wine, a bottle of white wine, a pepper mill, "
             "a salt cellar, a serving platter, a serving bowl, a pair of salad tongs, "
             "a cake slice, a tray with handles, a tray without handles, two candles, a box of matches"),
)

S22 = dict(
    name="Fridge organizing kitchen",
    objects=("a fridge, a freezer, a counter, a kitchen table, a cupboard, a sink, a bin, a compost caddy, "
             "a half-full carton of whole milk, an unopened carton of whole milk, "
             "an open packet of sliced ham, an unopened packet of sliced ham, a jar of olives, "
             "a jar of gherkins, a wilting bag of spinach, a fresh bag of spinach, "
             "a tub of butter on the top shelf, a tub of butter on the middle shelf, "
             "a tub of butter in the fridge door, two eggs in a carton, a bowl of cherry tomatoes, "
             "a cucumber, a bag of carrots, a block of cheese wrapped in paper, "
             "a block of cheese wrapped in film, a plate of leftovers covered with foil, "
             "a plate of leftovers covered with a plate, a damp cloth, a dry cloth, "
             "a spray bottle of cleaner, a roll of kitchen paper, a small storage box, a large storage box, "
             "a marker pen, a roll of labels, a shopping list, a pen"),
)

S23 = dict(
    name="Pantry restocking kitchen",
    objects=("a cupboard, a tall pantry, a counter, a kitchen table, a fridge, a sink, "
             "two bags of plain flour, one bag of self-raising flour, a bag of caster sugar, "
             "a bag of icing sugar, a tin of chickpeas, a tin of butter beans, "
             "a jar of dried oregano on the counter, a jar of dried oregano in the cupboard, "
             "a jar of dried oregano in the tall pantry, a box of penne, a box of fusilli, "
             "a bag of long grain rice, a bag of risotto rice, a bottle of sunflower oil, "
             "a bottle of rapeseed oil, a packet of baking powder, a packet of bicarbonate of soda, "
             "an airtight jar with a clip lid, an airtight jar with a screw lid, a set of small jars, "
             "a set of large jars, a wide funnel, a narrow funnel, a scoop, a measuring cup, "
             "a step stool, a roll of labels, a marker pen, a pencil, a damp cloth, a shopping bag on the counter, "
             "a shopping bag on the kitchen table, a bin"),
)

S24 = dict(
    name="Bread and dough kitchen",
    objects=("an oven, a stand mixer, a counter, a kitchen table, a cupboard, a fridge, a sink, "
             "a bag of strong white flour, a bag of strong wholemeal flour, a sachet of fast action yeast, "
             "a block of fresh yeast, a jar of sourdough starter on the counter, "
             "a jar of sourdough starter in the fridge, a jar of sourdough starter in the cupboard, "
             "fine salt, coarse salt, runny honey, caster sugar, a bottle of olive oil, "
             "a block of butter, a loaf tin, a round banneton, a baking stone, a flat baking tray, "
             "a dough hook, a paddle attachment, a plastic dough scraper, a metal bench scraper, "
             "a rolling pin, a lame, a bread knife, a large mixing bowl, a small mixing bowl, "
             "a clean tea towel, a damp tea towel, a wire cooling rack, a digital scale, "
             "a measuring jug, oven mitts, a spray bottle of water, a timer"),
)

S25 = dict(
    name="Seafood prep kitchen",
    objects=("a stovetop, an oven, a fridge, a freezer, a counter, a kitchen table, a cupboard, a sink, "
             "two salmon fillets, two cod fillets, a bag of raw prawns, a bag of cooked prawns, "
             "a lemon, a lime, a bunch of fresh dill, a jar of dried dill, "
             "a bottle of white wine vinegar on the counter, a bottle of white wine vinegar in the cupboard, "
             "a bottle of white wine vinegar in the fridge door, a block of butter, a bottle of olive oil, "
             "coarse sea salt, fine table salt, a plastic cutting board, a wooden cutting board, "
             "a filleting knife, a paring knife, a pair of fish tweezers, a pair of kitchen scissors, "
             "a nonstick frying pan, a stainless steel frying pan, a fish spatula, a slotted spoon, "
             "a shallow baking dish, a deep baking dish, a colander, a bowl of ice, a dinner plate, "
             "kitchen paper, a bin, a timer"),
)

S26 = dict(
    name="Roast dinner kitchen",
    objects=("an oven, a stovetop, a warming drawer, a fridge, a counter, a kitchen table, a cupboard, a sink, "
             "a whole chicken, a beef joint, a bag of potatoes, a bag of parsnips, two carrots, "
             "a head of broccoli, a jar of gravy granules, a carton of fresh gravy, "
             "a tub of goose fat on the counter, a tub of goose fat in the fridge, "
             "a tub of goose fat in the cupboard, a bottle of sunflower oil, a block of butter, "
             "fresh rosemary, dried rosemary, a large roasting tin, a small roasting tin, "
             "a large wire rack, a small wire rack, "
             "a carving knife, a paring knife, a two-pronged carving fork, a four-pronged carving fork, "
             "a pair of tongs, a basting spoon, a gravy boat, "
             "a potato masher, a colander, a meat thermometer, oven mitts, a tea towel, foil, "
             "a serving platter, six warmed plates, a timer"),
)

S27 = dict(
    name="Spice and seasoning station",
    objects=("a counter, a kitchen table, a spice drawer, a tall cupboard, a fridge, a sink, a stovetop, "
             "a jar of smoked paprika, a jar of sweet paprika, a jar of ground cumin, a jar of cumin seeds, "
             "a jar of ground coriander, a jar of coriander seeds, a jar of chilli flakes, "
             "a jar of chilli powder, a jar of turmeric on the counter, a jar of turmeric in the spice drawer, "
             "a jar of turmeric in the tall cupboard, a cinnamon stick, a jar of ground cinnamon, "
             "whole black peppercorns, ground black pepper, coarse sea salt, fine table salt, "
             "a bay leaf, a jar of dried thyme, a mortar and pestle, an electric spice grinder, "
             "a small dry frying pan, a large dry frying pan, a metal teaspoon, a wooden teaspoon, "
             "a fine sieve, a funnel, a set of empty small jars, a set of empty large jars, "
             "a roll of labels, a marker pen, a damp cloth, a timer"),
)

S28 = dict(
    name="Preserving and pickling kitchen",
    objects=("a stovetop, a large preserving pan, a small preserving pan, a counter, a kitchen table, "
             "a cupboard, a fridge, a sink, a crate of strawberries, a crate of plums, "
             "a bag of cucumbers, a bag of shallots, a bag of granulated sugar, a bag of preserving sugar, "
             "a bottle of white vinegar on the counter, a bottle of white vinegar in the cupboard, "
             "a bottle of white vinegar on the kitchen table, a bottle of cider vinegar, "
             "a packet of pectin, a lemon, coarse pickling salt, fine table salt, yellow mustard seeds, "
             "black mustard seeds, a jar with a screw lid, a jar with a clip lid, a set of small jars, "
             "a set of large jars, a wide funnel, a narrow funnel, a jam thermometer, a ladle, "
             "a long wooden spoon, a jar lifter, a pair of tongs, a fine sieve, a muslin cloth, "
             "a saucer in the freezer, a roll of labels, a marker pen, a timer"),
)

S29 = dict(
    name="Picnic packing kitchen",
    objects=("a counter, a kitchen table, a fridge, a freezer, a cupboard, a sink, "
             "a wicker picnic basket, a soft cooler bag, a hard cooler box, two ice packs, "
             "a bowl of pasta salad, a bowl of potato salad, a packet of sausage rolls, "
             "a wedge of cheddar, a wedge of brie, a punnet of grapes, a punnet of strawberries, "
             "a bag of crisps on the counter, a bag of crisps in the cupboard, "
             "a bag of crisps on the kitchen table, a bottle of still water, a bottle of sparkling water, "
             "a carton of orange juice, a flask of tea, a stack of paper plates, a stack of melamine plates, "
             "plastic cutlery, metal cutlery, a stack of paper cups, a stack of plastic cups, "
             "a roll of kitchen paper, a packet of wet wipes, a picnic blanket, a tablecloth, "
             "cling film, foil, sandwich bags, a bottle opener, a small knife, a bin bag"),
)

S30 = dict(
    name="Party platter kitchen",
    objects=("a counter, a kitchen table, a sideboard, a fridge, a cupboard, an oven, a sink, "
             "a wedge of brie, a wedge of manchego, a packet of prosciutto, a packet of salami, "
             "a jar of green olives, a jar of black olives, a bowl of hummus, a bowl of tzatziki, "
             "a box of crackers on the counter, a box of crackers in the cupboard, "
             "a box of crackers on the sideboard, a baguette, a bag of pitta bread, "
             "a punnet of cherry tomatoes, a cucumber, a bag of carrot sticks, a bunch of grapes, "
             "a handful of dried apricots, a bowl of mixed nuts, a large wooden board, a small wooden board, "
             "a round slate platter, a rectangular slate platter, a cheese knife, a bread knife, "
             "a pair of small tongs, a pair of large tongs, four small bowls, four ramekins, "
             "a stack of cocktail napkins, a packet of cocktail sticks, a honey spoon, a timer"),
)

S31 = dict(
    name="Breakfast for a crowd kitchen",
    objects=("a stovetop, an oven, a warming drawer, a toaster, a large griddle, a fridge, a counter, "
             "a kitchen table, a cupboard, a sink, a dozen eggs, a carton of egg whites, "
             "a packet of streaky bacon, a packet of back bacon, a packet of pork sausages, "
             "a packet of vegetarian sausages, a tin of baked beans, a tin of plum tomatoes, "
             "a punnet of mushrooms, a bag of sliced white bread on the counter, "
             "a bag of sliced white bread in the cupboard, a bag of sliced white bread in the fridge, "
             "a bag of sliced sourdough, a block of butter, a tub of spread, a bottle of sunflower oil, "
             "a large frying pan, a small frying pan, a shallow baking tray, a deep baking tray, "
             "a metal spatula, a silicone spatula, a pair of tongs, a balloon whisk, a flat whisk, "
             "a large mixing bowl, eight warmed plates, eight cold plates, a serving spoon, "
             "oven mitts, a tea towel, a timer"),
)
