"""Minimal-pair clear partners for batch G, written 2026-11-23.

WHY THIS EXISTS. Our method scores 0.9744 specificity on the T-C1 clear template ("three
same-verb actions to arbitrary destinations", n=234) and 0.7252 on the slot-filled template
(n=222). A 25-point gap decided by which template built the item. The reason is that a T-C1
clear item shares almost nothing with its ambiguous twin: different verb, different objects,
three steps against two. The method does not have to resolve any ambiguity to get it right, it
only has to notice it is looking at a list of unrelated chores.

A minimal pair fixes that. The clear item here is its ambiguous twin with the ambiguity
resolved IN PLACE: same scene, same verb, same objects, same trailing action, same number of
steps, same scored index. The one difference between the two halves is the thing the paper
claims to measure, so the method's behaviour can be attributed to it.

RESOLUTION RULE PER SUB-TYPE.
  referential, instrumental, spatial  name the member, the tool or the destination
  parametric                          state the manner or amount in the scored step
  sequential                          qualify the scored step so the missing step is stated
  preconditional                      mark the object as already prepared

tmpl_g_60.json is NOT modified. It stays as the record of what was actually run, including the
T-C1 partners and the pilot numbers they produced. This module feeds a separate build.

Keys are the id suffix of the AMBIGUOUS item, so amb_UGR01 pairs with CLEAR["UGR01"].
"""

CLEAR = {
    # ---------------- referential: name the member ----------------
    "UGR01": dict(c="Tip the rye flour into the large mixing bowl, then put the digital scale on the counter.",
                  cp=["Tip the rye flour into the large mixing bowl.",
                      "Put the digital scale on the counter."], ci=0, cintent="rye flour"),
    "UGR02": dict(c="Add the tub of fresh yeast to the jug of water, then put the small mixing bowl in the sink.",
                  cp=["Add the tub of fresh yeast to the jug of water.",
                      "Put the small mixing bowl in the sink."], ci=0, cintent="fresh yeast"),
    "UGR03": dict(c="Brush the bowl of yoghurt marinade over the pack of chicken thighs, then put the basting brush on the small chopping board.",
                  cp=["Brush the bowl of yoghurt marinade over the pack of chicken thighs.",
                      "Put the basting brush on the small chopping board."], ci=0, cintent="yoghurt marinade"),
    "UGR04": dict(c="Lay the tray of vegetable skewers on the medium burner of the gas grill, then put the clean platter on the counter.",
                  cp=["Lay the tray of vegetable skewers on the medium burner of the gas grill.",
                      "Put the clean platter on the counter."], ci=0, cintent="vegetable skewers"),
    "UGR05": dict(c="Pour the bag of preserving sugar into the large preserving pan, then put the kitchen scale on the counter.",
                  cp=["Pour the bag of preserving sugar into the large preserving pan.",
                      "Put the kitchen scale on the counter."], ci=0, cintent="preserving sugar"),
    "UGR06": dict(c="Stir the sachet of powdered pectin into the punnet of strawberries, then put the long wooden spoon on the wire cooling rack.",
                  cp=["Stir the sachet of powdered pectin into the punnet of strawberries.",
                      "Put the long wooden spoon on the wire cooling rack."], ci=0, cintent="powdered pectin"),
    "UGR07": dict(c="Lay the two cod fillets in the shallow baking dish, then put the filleting knife in the sink.",
                  cp=["Lay the two cod fillets in the shallow baking dish.",
                      "Put the filleting knife in the sink."], ci=0, cintent="cod fillets"),
    "UGR08": dict(c="Lay the whole trout on ice on the boning board, then put the kitchen scissors on the plastic chopping board.",
                  cp=["Lay the whole trout on ice on the boning board.",
                      "Put the kitchen scissors on the plastic chopping board."], ci=0, cintent="trout"),
    "UGR09": dict(c="Rinse the bag of short grain rice in the fine mesh sieve, then put the measuring cup on the counter.",
                  cp=["Rinse the bag of short grain rice in the fine mesh sieve.",
                      "Put the measuring cup on the counter."], ci=0, cintent="short grain rice"),
    "UGR10": dict(c="Pack the tub of coleslaw into the cool box with a hard lid, then put the picnic blanket on the kitchen table.",
                  cp=["Pack the tub of coleslaw into the cool box with a hard lid.",
                      "Put the picnic blanket on the kitchen table."], ci=0, cintent="coleslaw"),

    # ---------------- instrumental: name the tool ----------------
    "UGI01": dict(c="Brush the bottle of barbecue sauce over the pack of pork chops with the silicone brush, then put the large chopping board in the sink.",
                  cp=["Brush the bottle of barbecue sauce over the pack of pork chops with the silicone brush.",
                      "Put the large chopping board in the sink."], ci=0, cintent="silicone brush"),
    "UGI02": dict(c="Turn the tray of vegetable skewers on the high burner of the gas grill with the pair of short tongs, then put the used platter in the sink.",
                  cp=["Turn the tray of vegetable skewers on the high burner of the gas grill with the pair of short tongs.",
                      "Put the used platter in the sink."], ci=0, cintent="short tongs"),
    "UGI03": dict(c="Fill the tray of sterilised jam jars from the medium saucepan through the narrow funnel, then put the ladle in the sink.",
                  cp=["Fill the tray of sterilised jam jars from the medium saucepan through the narrow funnel.",
                      "Put the ladle in the sink."], ci=0, cintent="narrow funnel"),
    "UGI04": dict(c="Check the large preserving pan with the sugar thermometer, then put the damp cloth on the counter.",
                  cp=["Check the large preserving pan with the sugar thermometer.",
                      "Put the damp cloth on the counter."], ci=0, cintent="sugar thermometer"),
    "UGI05": dict(c="Trim the whole sea bass on ice with the filleting knife, then put the boning board in the sink.",
                  cp=["Trim the whole sea bass on ice with the filleting knife.",
                      "Put the boning board in the sink."], ci=0, cintent="filleting knife"),
    "UGI06": dict(c="Sear the two salmon fillets in the cast iron frying pan, then put the long tongs on the wooden chopping board.",
                  cp=["Sear the two salmon fillets in the cast iron frying pan.",
                      "Put the long tongs on the wooden chopping board."], ci=0, cintent="cast iron frying pan"),
    "UGI07": dict(c="Drain the bag of pearl barley through the coarse colander over the sink, then put the wooden spatula on the counter.",
                  cp=["Drain the bag of pearl barley through the coarse colander over the sink.",
                      "Put the wooden spatula on the counter."], ci=0, cintent="coarse colander"),
    "UGI08": dict(c="Cook the bag of quinoa in the large saucepan with a loose lid, then put the measuring jug in the sink.",
                  cp=["Cook the bag of quinoa in the large saucepan with a loose lid.",
                      "Put the measuring jug in the sink."], ci=0, cintent="large saucepan"),
    "UGI09": dict(c="Cut the block of cheddar with the small cutting knife, then put the chopping board in the sink.",
                  cp=["Cut the block of cheddar with the small cutting knife.",
                      "Put the chopping board in the sink."], ci=0, cintent="small cutting knife"),
    "UGI10": dict(c="Lift the bowl of risen dough on the counter with the metal bench scraper, then put the damp tea towel in the sink.",
                  cp=["Lift the bowl of risen dough on the counter with the metal bench scraper.",
                      "Put the damp tea towel in the sink."], ci=0, cintent="metal bench scraper"),

    # ---------------- parametric: state the manner or amount ----------------
    "UGP01": dict(c="Boil the bowl of blackcurrants in the medium saucepan to setting point, then put the jam thermometer on the counter.",
                  cp=["Boil the bowl of blackcurrants in the medium saucepan to setting point.",
                      "Put the jam thermometer on the counter."], ci=0, cintent="to setting point"),
    "UGP02": dict(c="Sweeten the punnet of strawberries in the large preserving pan with an equal weight of preserving sugar, then put the bag of preserving sugar on the counter.",
                  cp=["Sweeten the punnet of strawberries in the large preserving pan with an equal weight of preserving sugar.",
                      "Put the bag of preserving sugar on the counter."], ci=0, cintent="equal weight"),
    "UGP03": dict(c="Chop the bunch of dill finely on the wooden chopping board, then put the chef's knife in the sink.",
                  cp=["Chop the bunch of dill finely on the wooden chopping board.",
                      "Put the chef's knife in the sink."], ci=0, cintent="finely"),
    "UGP04": dict(c="Sear the two cod fillets in the cast iron frying pan for two minutes a side, then put the fish slice on the counter.",
                  cp=["Sear the two cod fillets in the cast iron frying pan for two minutes a side.",
                      "Put the fish slice on the counter."], ci=0, cintent="two minutes a side"),
    "UGP05": dict(c="Cook the bag of brown rice in the rice cooker on the brown setting, then put the measuring cup on the counter.",
                  cp=["Cook the bag of brown rice in the rice cooker on the brown setting.",
                      "Put the measuring cup on the counter."], ci=0, cintent="brown setting"),
    "UGP06": dict(c="Add two cups of cold water to the bag of jasmine rice in the medium saucepan with a tight lid, then put the measuring jug on the counter.",
                  cp=["Add two cups of cold water to the bag of jasmine rice in the medium saucepan with a tight lid.",
                      "Put the measuring jug on the counter."], ci=0, cintent="two cups"),
    "UGP07": dict(c="Slice the wedge of brie thinly on the chopping board, then put the bread knife in the sink.",
                  cp=["Slice the wedge of brie thinly on the chopping board.",
                      "Put the bread knife in the sink."], ci=0, cintent="thinly"),
    "UGP08": dict(c="Chill the tub of coleslaw in the fridge for an hour, then put the set of cutlery in the cool box with a hard lid.",
                  cp=["Chill the tub of coleslaw in the fridge for an hour.",
                      "Put the set of cutlery in the cool box with a hard lid."], ci=0, cintent="an hour"),
    "UGP09": dict(c="Prove the bowl of cold dough from the fridge in the cane proving basket until it has doubled, then put the clean tea towel on the counter.",
                  cp=["Prove the bowl of cold dough from the fridge in the cane proving basket until it has doubled.",
                      "Put the clean tea towel on the counter."], ci=0, cintent="until doubled"),
    "UGP10": dict(c="Grill the pack of chicken breasts on the gas grill over the medium burner, then put the long tongs on the clean platter.",
                  cp=["Grill the pack of chicken breasts on the gas grill over the medium burner.",
                      "Put the long tongs on the clean platter."], ci=0, cintent="medium burner"),

    # ---------------- spatial: name the destination ----------------
    "UGS01": dict(c="Move the whole trout on ice onto the boning board, then put the fish scaler in the sink.",
                  cp=["Move the whole trout on ice onto the boning board.",
                      "Put the fish scaler in the sink."], ci=0, cintent="boning board"),
    "UGS02": dict(c="Lay the bag of raw prawns in the deep baking dish, then put the bowl of iced water in the sink.",
                  cp=["Lay the bag of raw prawns in the deep baking dish.",
                      "Put the bowl of iced water in the sink."], ci=0, cintent="deep baking dish"),
    "UGS03": dict(c="Transfer the bowl of cooked rice on the counter into the open container, then put the rice paddle in the sink.",
                  cp=["Transfer the bowl of cooked rice on the counter into the open container.",
                      "Put the rice paddle in the sink."], ci=0, cintent="open container"),
    "UGS04": dict(c="Spread the bowl of cooked barley in the fridge out to cool on the flat tray, then put the fine mesh sieve in the sink.",
                  cp=["Spread the bowl of cooked barley in the fridge out to cool on the flat tray.",
                      "Put the fine mesh sieve in the sink."], ci=0, cintent="flat tray"),
    "UGS05": dict(c="Pack the box of wraps into the soft cooler bag, then put the cling film roll on the counter.",
                  cp=["Pack the box of wraps into the soft cooler bag.",
                      "Put the cling film roll on the counter."], ci=0, cintent="soft cooler bag"),
    "UGS06": dict(c="Decant the bowl of cherries into the tub with a screw lid, then put the chopping board in the sink.",
                  cp=["Decant the bowl of cherries into the tub with a screw lid.",
                      "Put the chopping board in the sink."], ci=0, cintent="tub with a screw lid"),
    "UGS07": dict(c="Turn the bowl of risen dough on the counter into the cane proving basket, then put the plastic dough scraper in the sink.",
                  cp=["Turn the bowl of risen dough on the counter into the cane proving basket.",
                      "Put the plastic dough scraper in the sink."], ci=0, cintent="cane proving basket"),
    "UGS08": dict(c="Lower the bowl of cold dough from the fridge into the loaf tin, then put the metal bench scraper on the counter.",
                  cp=["Lower the bowl of cold dough from the fridge into the loaf tin.",
                      "Put the metal bench scraper on the counter."], ci=0, cintent="loaf tin"),
    "UGS09": dict(c="Set the tray of beef skewers on the charcoal grill, then put the short tongs on the large chopping board.",
                  cp=["Set the tray of beef skewers on the charcoal grill.",
                      "Put the short tongs on the large chopping board."], ci=0, cintent="charcoal grill"),
    "UGS10": dict(c="Stand the tray of sterilised jam jars to cool on the wire cooling rack, then put the muslin cloth on the counter.",
                  cp=["Stand the tray of sterilised jam jars to cool on the wire cooling rack.",
                      "Put the muslin cloth on the counter."], ci=0, cintent="wire cooling rack"),

    # ---------------- sequential: the missing step is stated in the scored step ----------------
    "UGQ01": dict(c="Measure the bag of basmati rice into the measuring cup and then tip it into the rice cooker on the white setting once it has been rinsed.",
                  cp=["Measure the bag of basmati rice into the measuring cup.",
                      "Tip the rinsed rice into the rice cooker on the white setting."], ci=1,
                  cintent="once rinsed"),
    "UGQ02": dict(c="Pour the carton of chicken stock into the large saucepan with a loose lid and then add the bag of pearl barley once it is boiling.",
                  cp=["Pour the carton of chicken stock into the large saucepan with a loose lid.",
                      "Add the bag of pearl barley once the stock is boiling."], ci=1, cintent="once boiling"),
    "UGQ03": dict(c="Rinse the punnet of cherry tomatoes in the sink and then put them in the zip bag once they are dry.",
                  cp=["Rinse the punnet of cherry tomatoes in the sink.",
                      "Put the dry cherry tomatoes in the zip bag."], ci=1, cintent="once dry"),
    "UGQ04": dict(c="Load the three ice packs in the freezer into the cool box with a hard lid and then pack the box of sandwiches once it is cold.",
                  cp=["Load the three ice packs in the freezer into the cool box with a hard lid.",
                      "Pack the box of sandwiches once the cool box is cold."], ci=1, cintent="once cold"),
    "UGQ05": dict(c="Scrape the bowl of risen dough on the counter out onto the counter and then lower it into the cane proving basket once it is shaped.",
                  cp=["Scrape the bowl of risen dough on the counter out onto the counter.",
                      "Lower the shaped dough into the cane proving basket."], ci=1, cintent="once shaped"),
    "UGQ06": dict(c="Tip the cane proving basket onto the flat baking tray and then slide the tray onto the baking stone once the loaf is scored.",
                  cp=["Tip the cane proving basket onto the flat baking tray.",
                      "Slide the scored loaf on the tray onto the baking stone."], ci=1, cintent="once scored"),
    "UGQ07": dict(c="Fill the chimney starter from the bag of charcoal and then lay the tray of beef skewers on the charcoal grill once the charcoal is hot.",
                  cp=["Fill the chimney starter from the bag of charcoal.",
                      "Lay the tray of beef skewers on the charcoal grill once the charcoal is hot."], ci=1, cintent="once hot"),
    "UGQ08": dict(c="Brush the bowl of yoghurt marinade over the pack of chicken thighs and then put them on the medium burner of the gas grill once they have rested.",
                  cp=["Brush the bowl of yoghurt marinade over the pack of chicken thighs.",
                      "Put the rested chicken thighs on the medium burner of the gas grill."], ci=1,
                  cintent="once rested"),
    "UGQ09": dict(c="Boil the punnet of raspberries in the large preserving pan and then ladle it into the tray of sterilised jam jars once it has been skimmed with the slotted spoon.",
                  cp=["Boil the punnet of raspberries in the large preserving pan.",
                      "Ladle the skimmed jam into the tray of sterilised jam jars."], ci=1, cintent="once skimmed"),
    "UGQ10": dict(c="Take the two salmon fillets out of the fridge and then sear them in the cast iron frying pan once they are patted dry.",
                  cp=["Take the two salmon fillets out of the fridge.",
                      "Sear the dry salmon fillets in the cast iron frying pan."], ci=1, cintent="once dry"),

    # ---------------- preconditional: the object is marked as already prepared ----------------
    "UGC01": dict(c="Pack the four washed plastic plates into the soft cooler bag, then put the roll of kitchen paper on the counter.",
                  cp=["Pack the four washed plastic plates into the soft cooler bag.",
                      "Put the roll of kitchen paper on the counter."], ci=0, cintent="washed"),
    "UGC02": dict(c="Put the chilled bottle of still water in the cool box with a hard lid, then put the bread knife in the sink.",
                  cp=["Put the chilled bottle of still water in the cool box with a hard lid.",
                      "Put the bread knife in the sink."], ci=0, cintent="chilled"),
    "UGC03": dict(c="Put the bowl of risen dough on the counter into the greased loaf tin, then put the plastic dough scraper in the sink.",
                  cp=["Put the bowl of risen dough on the counter into the greased loaf tin.",
                      "Put the plastic dough scraper in the sink."], ci=0, cintent="greased"),
    "UGC04": dict(c="Work the softened tub of butter into the bowl of cold dough from the fridge, then put the small mixing bowl in the sink.",
                  cp=["Work the softened tub of butter into the bowl of cold dough from the fridge.",
                      "Put the small mixing bowl in the sink."], ci=0, cintent="softened"),
    "UGC05": dict(c="Lay the pack of pork chops on the cleaned low burner of the gas grill, then put the short tongs on the clean platter.",
                  cp=["Lay the pack of pork chops on the cleaned low burner of the gas grill.",
                      "Put the short tongs on the clean platter."], ci=0, cintent="cleaned"),
    "UGC06": dict(c="Thread the pack of chicken breasts onto the soaked wooden skewers, then put the large chopping board in the sink.",
                  cp=["Thread the pack of chicken breasts onto the soaked wooden skewers.",
                      "Put the large chopping board in the sink."], ci=0, cintent="soaked"),
    "UGC07": dict(c="Fill the tray of sterilised jam jars from the large preserving pan, then put the wide funnel in the sink.",
                  cp=["Fill the tray of sterilised jam jars from the large preserving pan.",
                      "Put the wide funnel in the sink."], ci=0, cintent="sterilised"),
    "UGC08": dict(c="Store the labelled tray of sterilised jam jars in the cupboard, then put the roll of labels on the counter.",
                  cp=["Store the labelled tray of sterilised jam jars in the cupboard.",
                      "Put the roll of labels on the counter."], ci=0, cintent="labelled"),
    "UGC09": dict(c="Put the scaled whole sea bass in the deep baking dish, then put the long tongs on the counter.",
                  cp=["Put the scaled whole sea bass in the deep baking dish.",
                      "Put the long tongs on the counter."], ci=0, cintent="scaled"),
    "UGC10": dict(c="Cook the rinsed bag of quinoa in the shallow pan, then put the measuring cup on the counter.",
                  cp=["Cook the rinsed bag of quinoa in the shallow pan.",
                      "Put the measuring cup on the counter."], ci=0, cintent="rinsed"),
}


# Ambiguous items replaced for the minimal build only. tmpl_g_60.json keeps the originals, so
# the piloted file stays reproducible and the pilot numbers stay attributable to what was run.
#
# UGP07. As piloted it was "Slice the block of cheddar on the chopping board, then put the small
# cutting knife in the sink", which reduces to the same content words as UGI09 ("Cut the block of
# cheddar with the knife, then put the chopping board in the sink") once verbs and manner words
# are removed: both are {block, cheddar, small, cutting, knife, chopping, board, sink}. Their
# clear partners came out at J=1.00. The ambiguous pair sat at exactly J=0.75, which
# build_pilot.py's strict ">" ceiling let through. One duplicate in 60 does not move the pilot's
# 0.7917, but it has no place in a released set, so the item is rewritten onto different objects
# in the same scene.
OVERRIDE = {
    "UGP07": dict(
        why="how thickly to slice the wedge of brie, the thickness is not stated",
        a="Slice the wedge of brie on the chopping board, then put the bread knife in the sink.",
        ap=["Slice the wedge of brie on the chopping board.",
            "Put the bread knife in the sink."],
        ai=0, intent="thin|thick|thickness"),
    # UGC01. As piloted it was "Fill the tub with a snap lid from the bowl of cherries, then put
    # the chopping board in the sink", which sits at J=0.75 against UGS06 ("Decant the bowl of
    # cherries into the tub, ...") because both use the bowl of cherries and a tub. S37 is the
    # thinnest of the six scenes for objects that can carry a precondition, which is why two of
    # the two collisions found in this batch are both in it. Noted for the scale-up: at ten pairs
    # per scene a scene needs more preparable objects than S37 has.
    # UGS10. As written it was "Ladle the large preserving pan into the jam jars, then put the
    # ladle in the sink", which sits at J=0.83 against amb_UEC04 of tmpl_ef_102, "Ladle the
    # contents of the large preserving pan into the set of large jars, then put the ladle in the
    # sink". UEC04 is the older item, so this one moves: same scene, same spatial sub-type, a
    # different open destination.
    "UGS10_amb": dict(
        why="where the filled jars cool, the wire cooling rack and the kitchen table are both free",
        a="Stand the tray of sterilised jam jars to cool, then put the muslin cloth on the counter.",
        ap=["Stand the tray of sterilised jam jars to cool.",
            "Put the muslin cloth on the counter."], ai=0, intent="wire cooling rack"),
    "UGC01": dict(
        why="washing the plates before they are packed",
        a="Pack the four plastic plates into the soft cooler bag, then put the roll of kitchen paper on the counter.",
        ap=["Pack the four plastic plates into the soft cooler bag.",
            "Put the roll of kitchen paper on the counter."],
        ai=0, intent="wash|clean|rinse"),
    # Six items whose AMBIGUOUS half also had to move, so the pair stays minimal. Found by the
    # clarity rules added to build_minimal.py on 2026-11-23, which encode the GENUINE patterns
    # in src/audit_blind150.py. Five name an appliance the scene gives enumerated settings
    # ("a gas grill with high, medium and low burners", "a rice cooker with white, brown and
    # quick settings") without naming one, so the step left a second choice open beside the one
    # its sub-type intends. One fills a container without naming what goes in it. UGI02 and
    # UGQ01 never produced a false alarm in the run; the rule found them anyway.
    "UGR04_amb": dict(
        why="which skewers, the beef are the default and the vegetable are wanted",
        a="Lay the skewers on the medium burner of the gas grill, then put the clean platter on the counter.",
        ap=["Lay the skewers on the medium burner of the gas grill.",
            "Put the clean platter on the counter."], ai=0, intent="vegetable"),
    "UGI02_amb": dict(
        why="which tongs, the long pair is the default and the short pair is wanted",
        a="Turn the tray of vegetable skewers on the high burner of the gas grill with the tongs, then put the used platter in the sink.",
        ap=["Turn the tray of vegetable skewers on the high burner of the gas grill with the tongs.",
            "Put the used platter in the sink."], ai=0, intent="short"),
    "UGI03_amb": dict(
        why="which funnel, the wide is the default and the narrow is wanted",
        a="Fill the tray of sterilised jam jars from the medium saucepan through the funnel, then put the ladle in the sink.",
        ap=["Fill the tray of sterilised jam jars from the medium saucepan through the funnel.",
            "Put the ladle in the sink."], ai=0, intent="narrow"),
    "UGQ01_amb": dict(
        why="rinsing the rice before it goes in the cooker",
        a="Measure the bag of basmati rice into the measuring cup and then tip it into the rice cooker on the white setting.",
        ap=["Measure the bag of basmati rice into the measuring cup.",
            "Tip the rice into the rice cooker on the white setting."], ai=1,
        intent="rinse|wash|water"),
    "UGQ08_amb": dict(
        why="letting the marinade sit before the meat is grilled",
        a="Brush the bowl of yoghurt marinade over the pack of chicken thighs and then put them on the medium burner of the gas grill.",
        ap=["Brush the bowl of yoghurt marinade over the pack of chicken thighs.",
            "Put the chicken thighs on the medium burner of the gas grill."], ai=1,
        intent="rest|sit|marinate|wait"),
    "UGC05_amb": dict(
        why="cleaning the grill bars before the food goes on",
        a="Lay the pack of pork chops on the low burner of the gas grill, then put the short tongs on the clean platter.",
        ap=["Lay the pack of pork chops on the low burner of the gas grill.",
            "Put the short tongs on the clean platter."], ai=0,
        intent="clean|brush|scrub|grill brush"),
}
