"""Ten new scenes, S38-S47, written 2026-11-24 for the remaining 210 pairs.

DESIGNED FROM THE SHORTFALL, not written and then mined. The release needs 34 referential,
33 instrumental, 34 parametric, 39 spatial, 35 sequential and 35 preconditional pairs, and
spatial is short by the most because nine of blind_150's eighteen drops were spatial: it and
tmpl_ef_102 had written the same "one object in three locations" items on the same scenes.

So every scene here carries, deliberately:
  THREE location triplicates  one object in three named places, for spatial. S1-S10 carry one
                              apiece, which is why they cannot cover a 39-pair shortfall.
  TWO naming pairs            two members of one category distinguished by a word, for
                              referential
  TWO tool pairs              two implements that do the same job, for instrumental
  A settable action           something whose manner, amount or duration is not implied, for
                              parametric
  A real intermediate step    an action that must happen between two others, for sequential
  A real precondition         something that must hold before an action, for preconditional
  Spare uniquely named objects and odd destinations, so a clear partner can be resolved without
  colliding with the ambiguous half.

S37 produced two duplicate collisions at ten pairs per scene, so these are built wider: the
target density is ten to eleven pairs per scene with room left over.
"""

PREFIX = "You are a robot in a kitchen. The kitchen contains: "

_OBJECTS = {
    38: (  # soup and stock
        "a stovetop, an oven, a sink, a counter, a kitchen table, a cupboard, a fridge, "
        "a large stockpot, a medium stockpot, a tall soup pot with a vented lid, "
        "a carton of chicken stock on the counter, a carton of chicken stock in the cupboard, "
        "a carton of chicken stock in the fridge, a tub of miso paste on the counter, "
        "a tub of miso paste in the fridge, a tub of miso paste on the kitchen table, "
        "a bundle of thyme on the counter, a bundle of thyme in the fridge, "
        "a bundle of thyme in the cupboard, a bag of red lentils, a bag of green lentils, "
        "a tin of butter beans, a tin of cannellini beans, a long-handled wooden spoon, "
        "a short wooden spoon, a slotted ladle, a plain ladle, a stick blender, "
        "a countertop blender, a fine chinois, a coarse colander, a bundle of bay leaves, "
        "coarse sea salt, cracked white pepper, a bulb of garlic, two onions, three celery "
        "sticks, a stack of wide soup bowls, a stack of narrow soup bowls, a flat tray, "
        "a wire cooling rack, a clean tea towel, a damp tea towel, a roll of labels, "
        "a marker pen, a kitchen scale, a timer"
    ),
    39: (  # pickling and fermenting
        "a stovetop, a sink, a counter, a kitchen table, a cupboard, a fridge, "
        "a tall fermenting crock, a squat fermenting crock, a medium saucepan, "
        "a bag of pickling salt on the counter, a bag of pickling salt in the cupboard, "
        "a bag of pickling salt on the kitchen table, a bottle of cider vinegar on the counter, "
        "a bottle of cider vinegar in the cupboard, a bottle of cider vinegar in the fridge, "
        "a jar of mustard seed on the counter, a jar of mustard seed in the spice drawer, "
        "a jar of mustard seed in the tall cupboard, a head of white cabbage, "
        "a head of red cabbage, a bunch of small cucumbers, a bunch of large cucumbers, "
        "a mandoline, a wide chef's knife, a wooden tamper, a glass weight, "
        "a set of wide-mouth jars, a set of narrow-mouth jars, a box of new lids, "
        "a box of used lids, a wide funnel, a narrow funnel, a fine sieve, a coarse sieve, "
        "a bundle of dill, a bulb of garlic, black peppercorns, a kitchen scale, "
        "a brine hydrometer, a clean muslin cloth, a damp muslin cloth, a roll of labels, "
        "a marker pen, a timer"
    ),
    40: (  # pastry and tarts
        "an oven, a fridge, a freezer, a counter, a kitchen table, a cupboard, a sink, "
        "a block of butter pastry on the counter, a block of butter pastry in the fridge, "
        "a block of butter pastry in the freezer, a bag of plain flour on the counter, "
        "a bag of plain flour in the cupboard, a bag of plain flour on the kitchen table, "
        "a punnet of raspberries on the counter, a punnet of raspberries in the fridge, "
        "a punnet of raspberries on the kitchen table, a tub of creme patissiere, "
        "a tub of whipped cream, a bag of caster sugar, a bag of icing sugar, "
        "a fluted tart tin, a plain tart tin, a tall rolling pin, a short rolling pin, "
        "a pastry brush, a silicone brush, a bag of baking beans, a sheet of parchment, "
        "a fine dusting sieve, a coarse dusting sieve, a palette knife, a serrated knife, "
        "a wire cooling rack, a flat serving board, a tall cake stand, a bowl of beaten egg, "
        "a jar of apricot glaze, oven mitts, a digital scale, a timer, a clean tea towel, "
        "a damp tea towel"
    ),
    41: (  # curry and spice paste
        "a stovetop, a sink, a counter, a kitchen table, a cupboard, a fridge, "
        "a heavy casserole, a light casserole, a wide frying pan, "
        "a tin of coconut milk on the counter, a tin of coconut milk in the cupboard, "
        "a tin of coconut milk in the fridge, a jar of tamarind paste on the counter, "
        "a jar of tamarind paste in the fridge, a jar of tamarind paste in the tall cupboard, "
        "a bag of basmati rice on the counter, a bag of basmati rice in the cupboard, "
        "a bag of basmati rice on the kitchen table, a packet of chicken thighs, "
        "a packet of chicken drumsticks, a bunch of fresh curry leaves, "
        "a jar of dried curry leaves, a granite mortar and pestle, an electric spice grinder, "
        "a wooden spatula, a metal spatula, a bulb of garlic, a knob of ginger, "
        "two green chillies, two red chillies, ground turmeric, ground coriander, "
        "a tub of plain yoghurt, a bag of cashews, a stack of deep bowls, "
        "a stack of shallow bowls, a flat serving dish, a fine sieve, a timer, "
        "a kitchen scale, a clean tea towel, a damp cloth"
    ),
    42: (  # noodles and broth
        "a stovetop, a sink, a counter, a kitchen table, a cupboard, a fridge, "
        "a tall noodle pot, a wide noodle pot, a small saucepan, "
        "a packet of ramen noodles on the counter, a packet of ramen noodles in the cupboard, "
        "a packet of ramen noodles in the fridge, a bottle of sesame oil on the counter, "
        "a bottle of sesame oil in the cupboard, a bottle of sesame oil on the kitchen table, "
        "a tub of chilli oil on the counter, a tub of chilli oil in the fridge, "
        "a tub of chilli oil in the tall cupboard, a packet of thick udon, "
        "a packet of thin soba, a tray of soft tofu, a tray of firm tofu, "
        "a spider strainer, a fine mesh strainer, a pair of long chopsticks, "
        "a pair of short chopsticks, a bag of beansprouts, a bunch of spring onions, "
        "a sheet of nori, a jar of pickled ginger, two soft-boiled eggs, "
        "a stack of deep ramen bowls, a stack of flat plates, a ladle, a slotted spoon, "
        "a timer, a kitchen scale, a clean tea towel, a damp cloth, a compost caddy"
    ),
    43: (  # cheese and charcuterie
        "a fridge, a counter, a kitchen table, a cupboard, a sink, "
        "a round wooden board, a rectangular slate board, a small marble board, "
        "a wedge of aged cheddar on the counter, a wedge of aged cheddar in the fridge, "
        "a wedge of aged cheddar on the kitchen table, a jar of fig jam on the counter, "
        "a jar of fig jam in the cupboard, a jar of fig jam in the fridge, "
        "a packet of oat crackers on the counter, a packet of oat crackers in the cupboard, "
        "a packet of oat crackers on the kitchen table, a wedge of soft brie, "
        "a wedge of hard manchego, a packet of thin prosciutto, a packet of thick salami, "
        "a wire cheese cutter, a flat cheese knife, a pair of small tongs, "
        "a pair of long tongs, a bunch of red grapes, a handful of walnuts, "
        "a tub of cornichons, a pot of honey, four small ramekins, two tall glasses, "
        "a stack of side plates, a bread knife, a loaf of walnut bread, "
        "a roll of greaseproof paper, a clean tea towel, a damp cloth, a bin for trimmings"
    ),
    44: (  # breakfast pastries and coffee
        "an oven, a counter, a kitchen table, a cupboard, a fridge, a sink, "
        "a drip coffee machine, a stovetop espresso pot, a tray of plain croissants on the "
        "counter, a tray of plain croissants in the fridge, a tray of plain croissants in the "
        "cupboard, a carton of whole milk on the counter, a carton of whole milk in the fridge, "
        "a carton of whole milk on the kitchen table, a bag of ground coffee on the counter, "
        "a bag of ground coffee in the cupboard, a bag of ground coffee in the fridge, "
        "a tray of almond croissants, a tray of pain au chocolat, a tub of salted butter, "
        "a tub of unsalted butter, a milk frother, a balloon whisk, a fine coffee filter, "
        "a coarse coffee filter, a jar of marmalade, a jar of lemon curd, a bowl of berries, "
        "a tall latte glass, a short espresso cup, a stack of warmed plates, "
        "a stack of cold plates, a serrated knife, a butter knife, a wire cooling rack, "
        "oven mitts, a timer, a kitchen scale, a clean tea towel, a damp cloth"
    ),
    45: (  # roasting vegetables
        "an oven, a stovetop, a sink, a counter, a kitchen table, a cupboard, a fridge, "
        "a deep roasting tray, a shallow roasting tray, a wide baking sheet, "
        "a bag of new potatoes on the counter, a bag of new potatoes in the cupboard, "
        "a bag of new potatoes in the fridge, a bottle of rapeseed oil on the counter, "
        "a bottle of rapeseed oil in the cupboard, a bottle of rapeseed oil on the kitchen "
        "table, a bundle of rosemary on the counter, a bundle of rosemary in the fridge, "
        "a bundle of rosemary in the tall cupboard, a bag of small carrots, "
        "a bag of large carrots, a head of broccoli, a head of cauliflower, "
        "a pair of silicone tongs, a pair of metal tongs, a wide fish slice, "
        "a narrow palette knife, a bulb of garlic, coarse sea salt, cracked black pepper, "
        "a jar of honey, a lemon, a stack of deep serving bowls, "
        "a stack of flat serving platters, a wire cooling rack, a flat tray, oven mitts, "
        "a timer, a kitchen scale, a clean tea towel, a damp cloth"
    ),
    46: (  # washing up and putting away
        "a sink, a dishwasher with eco, normal and intensive cycles, a counter, "
        "a kitchen table, a cupboard, a fridge, a drying rack, "
        "a bottle of dish soap on the counter, a bottle of dish soap in the cupboard, "
        "a bottle of dish soap under the sink, a roll of paper towels on the counter, "
        "a roll of paper towels in the cupboard, a roll of paper towels on the kitchen table, "
        "a packet of dishwasher tablets on the counter, "
        "a packet of dishwasher tablets in the cupboard, "
        "a packet of dishwasher tablets under the sink, a soft sponge, a scouring sponge, "
        "a stiff scrub brush, a soft bottle brush, a dirty frying pan, a dirty saucepan, "
        "a stack of dirty side plates, a stack of dirty dinner plates, four dirty wine glasses, "
        "four dirty tumblers, a dirty carving knife, a dirty bread knife, "
        "a tray of clean cutlery, a tray of dirty cutlery, a spray bottle of cleaner, "
        "a clean tea towel, a damp tea towel, a linen glass cloth, a bin bag, "
        "a recycling crate, a compost caddy, a timer"
    ),
    47: (  # tea and cake
        "a kitchen table, a counter, a cupboard, a fridge, a sink, an electric kettle, "
        "a stovetop, a tall teapot, a squat teapot, "
        "a tin of loose black tea on the counter, a tin of loose black tea in the cupboard, "
        "a tin of loose black tea on the kitchen table, a jug of whole milk on the counter, "
        "a jug of whole milk in the fridge, a jug of whole milk on the kitchen table, "
        "a tin of shortbread on the counter, a tin of shortbread in the cupboard, "
        "a tin of shortbread on the kitchen table, a tin of loose green tea, "
        "a box of herbal tea bags, a lemon sponge cake, a ginger loaf cake, "
        "a fine tea strainer, a coarse tea strainer, a long cake slice, a short palette knife, "
        "a bowl of sugar cubes, a jar of honey, a tall cake stand, a flat cake plate, "
        "six matching teacups, six mismatched mugs, a milk jug, a sugar bowl, "
        "a stack of small side plates, a bread knife, a tiered serving stand, "
        "a linen tablecloth, a cotton tablecloth, a clean tea towel, a damp cloth, a timer"
    ),
}

SCENES = {k: PREFIX + v + "." for k, v in _OBJECTS.items()}


def scene_text(k):
    return SCENES[k]
