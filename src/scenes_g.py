"""Six new scenes, S32-S37, written 2026-11-23 for the batch G pilot.

Scenes S1-S10 are where docs/templates.md was derived, and S11-S31 already carry every
unscreened item. Writing the pilot on those would test the templates on the material they were
fitted to. These six are new, which is the condition the remaining 252 pairs would be written
under, so the pilot measures the thing we actually want to know.

Each scene is built to support all six sub-types without strain:
  - at least two members of one named category (referential)
  - at least two plausible tools for one action (instrumental)
  - an action whose manner or amount is settable (parametric)
  - at least two plausible destinations (spatial)
  - a task with a real intermediate step (sequential)
  - a task with a real precondition (preconditional)
  - enough uniquely named objects and odd destinations for the clear template

Full scene_context strings, not object lists, so this module has no dependency on
build_paired.SC and the pilot can be built without touching the existing dataset.
"""

PREFIX = "You are a robot in a kitchen. The kitchen contains: "

_OBJECTS = {
    32: (  # bread making
        "an oven, a stovetop, a sink, a counter, a kitchen table, a cupboard, a fridge, "
        "a stand mixer with a dough hook, a bag of strong white flour, a bag of strong wholemeal "
        "flour, a bag of rye flour, a sachet of instant yeast, a jar of dried active yeast, "
        "a tub of fresh yeast in the fridge, fine sea salt, caster sugar, a bottle of olive oil, "
        "a jug of water, a large mixing bowl, a small mixing bowl, a plastic dough scraper, "
        "a metal bench scraper, a rolling pin, a wooden proving basket, a cane proving basket, "
        "a loaf tin, a round cake tin, a baking stone, a flat baking tray, a wire cooling rack, "
        "a clean tea towel, a damp tea towel, a dusting shaker of flour, a sharp lame, "
        "a bread knife, a digital scale, a dough thermometer, a timer, oven mitts, "
        "a pastry brush, a spray bottle of water, a tub of butter, "
        "a bowl of risen dough on the counter, a bowl of cold dough from the fridge"
    ),
    33: (  # grill prep
        "a gas grill with high, medium and low burners, a charcoal grill, a counter, "
        "a kitchen table, a sink, a fridge, a cool box, a pack of chicken thighs, "
        "a pack of chicken breasts, a pack of pork chops, a tray of beef skewers, "
        "a tray of vegetable skewers, a bowl of soy marinade, a bowl of yoghurt marinade, "
        "a bowl of chimichurri, a bottle of barbecue sauce, a bottle of hot sauce, "
        "a basting brush, a silicone brush, a pair of long tongs, a pair of short tongs, "
        "a wire grill brush, a meat thermometer, a packet of wooden skewers, "
        "a packet of metal skewers, a bag of charcoal, a bottle of lighter fluid, "
        "a chimney starter, a large chopping board, a small chopping board, a clean platter, "
        "a used platter, a roll of foil, a box of matches, a spray bottle of oil, "
        "a bowl of coarse salt, a pepper grinder, oven gloves, a bucket of soapy water, "
        "a damp cloth"
    ),
    34: (  # preserving and jam
        "a stovetop, an oven, a sink, a counter, a kitchen table, a cupboard, a fridge, "
        "a large preserving pan, a medium saucepan, a stockpot of simmering water, "
        "a tray of empty jam jars, a tray of sterilised jam jars, a box of new lids, "
        "a box of used lids, a punnet of strawberries, a punnet of raspberries, "
        "a bowl of blackcurrants, three lemons, a bag of granulated sugar, "
        "a bag of preserving sugar, a bottle of liquid pectin, a sachet of powdered pectin, "
        "a jam thermometer, a sugar thermometer, a long wooden spoon, a slotted spoon, "
        "a wide funnel, a narrow funnel, a jar lifter, a ladle, a fine sieve, a coarse sieve, "
        "a roll of labels, a marker pen, a kitchen scale, a clean tea towel, a damp cloth, "
        "a wire cooling rack, a muslin cloth, a bowl of fruit scraps, a compost caddy"
    ),
    35: (  # fish preparation
        "a sink, a counter, a kitchen table, a fridge, a freezer, a stovetop, "
        "a whole sea bass on ice, a whole trout on ice, two salmon fillets, two cod fillets, "
        "a bag of raw prawns, a filleting knife, a chef's knife, a pair of fish tweezers, "
        "a pair of kitchen scissors, a fish scaler, a boning board, a plastic chopping board, "
        "a wooden chopping board, a tray of crushed ice, a bowl of iced water, a lemon, a lime, "
        "a bunch of dill, a bunch of parsley, a jar of capers, a bottle of white wine, "
        "a tub of unsalted butter, a bottle of olive oil, coarse sea salt, "
        "cracked black pepper, a roll of greaseproof paper, a roll of foil, "
        "a shallow baking dish, a deep baking dish, a steamer basket, a nonstick frying pan, "
        "a cast iron frying pan, a fish slice, a pair of long tongs, "
        "a plate of lemon wedges, a bin for trimmings, a damp cloth, a clean tea towel"
    ),
    36: (  # rice and grains
        "a rice cooker with white, brown and quick settings, a stovetop, a sink, a counter, "
        "a kitchen table, a cupboard, a fridge, a bag of basmati rice, a bag of jasmine rice, "
        "a bag of short grain rice, a bag of brown rice, a bag of pearl barley, "
        "a bag of quinoa, a bag of couscous, a measuring cup, a measuring jug, "
        "a fine mesh sieve, a coarse colander, a medium saucepan with a tight lid, "
        "a large saucepan with a loose lid, a shallow pan, a wooden spatula, a rice paddle, "
        "a fork, a carton of chicken stock, a carton of vegetable stock, "
        "a jug of boiling water, a jug of cold water, a tub of salted butter, "
        "a bottle of sesame oil, fine salt, a bay leaf, a cinnamon stick, two serving bowls, "
        "a wide serving dish, a flat tray, a clean tea towel, a timer, a kitchen scale, "
        "a sealed container, an open container, a bowl of cooked rice on the counter, "
        "a bowl of cooked barley in the fridge"
    ),
    37: (  # packing a picnic cooler
        "a cool box with a hard lid, a soft cooler bag, a counter, a kitchen table, a fridge, "
        "a freezer, a sink, three ice packs in the freezer, a bag of ice, "
        "a box of sandwiches, a box of wraps, a tub of potato salad, a tub of coleslaw, "
        "a punnet of cherry tomatoes, a bag of carrot sticks, a block of cheddar, "
        "a wedge of brie, a packet of crackers, a packet of crisps, a bunch of bananas, "
        "a bowl of cherries, a bottle of still water, a bottle of sparkling water, "
        "a carton of apple juice, a flask of coffee, four plastic plates, four paper plates, "
        "four plastic cups, a set of cutlery, a roll of kitchen paper, a pack of wet wipes, "
        "a picnic blanket, a bin bag, a chopping board, a bread knife, a small cutting knife, "
        "a tub with a snap lid, a tub with a screw lid, a zip bag, a cling film roll, "
        "a shopping bag on the counter, a shopping bag on the floor"
    ),
}

SCENES = {k: PREFIX + v + "." for k, v in _OBJECTS.items()}


def scene_text(k):
    return SCENES[k]
