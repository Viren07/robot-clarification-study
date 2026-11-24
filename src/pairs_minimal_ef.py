"""Hand-authored minimal-pair clear partners for tmpl_ef_102, 2026-11-23.

build_minimal_ef.py auto-resolves 41 of the 102 by substitution: for referential, instrumental
and spatial items the scored step holds a bare head noun matching several scene objects, and
user_intent names the distinguishing word, so the partner is that phrase replaced by the full
scene object. The 61 here are the ones substitution cannot reach.

  10  referential, instrumental and spatial whose head the matcher could not resolve alone
  17  parametric        a manner or amount has to be worded into the scored step
  17  sequential        the missing step has to be stated inside the scored step
  17  preconditional    the object has to be marked as already prepared

Same rule throughout: same scene, same objects, same trailing action, same step count, same
scored index. Only the opening its sub-type names is closed.

tmpl_ef_102.json is untouched.
"""

CLEAR = {
    # ---------------- referential ----------------
    "UER12": dict(c="Pour the self-raising flour into the airtight jar with the clip lid, then put the scoop on the counter.",
                  cp=["Pour the self-raising flour into the airtight jar with the clip lid.",
                      "Put the scoop on the counter."], ci=0, cintent="self-raising flour"),
    "UER13": dict(c="Decant the risotto rice into the airtight jar with the screw lid, then put the measuring cup in the tall pantry.",
                  cp=["Decant the risotto rice into the airtight jar with the screw lid.",
                      "Put the measuring cup in the tall pantry."], ci=0, cintent="risotto rice"),

    "UER10": dict(c="Ladle the pot of cooked curry into the stack of large glass containers, then put the digital scale on the counter.",
                  cp=["Ladle the pot of cooked curry into the stack of large glass containers.",
                      "Put the digital scale on the counter."], ci=0, cintent="pot of cooked curry"),

    # Two the substitution cannot reach. UER14: "gravy" is the head of "a carton of fresh
    # gravy" but a modifier in "a jar of gravy granules", so only one entry matches the head
    # rule and nothing looks ambiguous to the matcher, though it is. UEI12: the distinguishing
    # words are "without handles", which is a negation the matcher has no way to resolve.
    "UER14": dict(c="Heat the carton of fresh gravy in the small roasting tin, then put the gravy boat on the counter.",
                  cp=["Heat the carton of fresh gravy in the small roasting tin.",
                      "Put the gravy boat on the counter."], ci=0, cintent="carton of fresh gravy"),
    "UEI12": dict(c="Carry the six water tumblers on the tray without handles, then put the box of matches on the sideboard.",
                  cp=["Carry the six water tumblers on the tray without handles.",
                      "Put the box of matches on the sideboard."], ci=0, cintent="tray without handles"),

    # ---------------- instrumental ----------------
    "UEI01": dict(c="Stir the bag of dried lentils in the cupboard into the large stockpot with the long-handled wooden spoon, then put the timer on the counter.",
                  cp=["Stir the bag of dried lentils in the cupboard into the large stockpot with the long-handled wooden spoon.",
                      "Put the timer on the counter."], ci=0, cintent="long-handled wooden spoon"),
    "UEI07": dict(c="Heat the bottle of groundnut oil in the nonstick wok, then put the long tongs on the kitchen table.",
                  cp=["Heat the bottle of groundnut oil in the nonstick wok.",
                      "Put the pair of long tongs on the kitchen table."], ci=0, cintent="nonstick wok"),
    "UEI08": dict(c="Warm the stack of flour tortillas in the griddle pan, then put the serving dish on the counter.",
                  cp=["Warm the stack of flour tortillas in the griddle pan.",
                      "Put the serving dish on the counter."], ci=0, cintent="griddle pan"),
    "UEI14": dict(c="Put the bag of parsnips in the small roasting tin, then put the oven mitts on the kitchen table.",
                  cp=["Put the bag of parsnips in the small roasting tin.",
                      "Put the oven mitts on the kitchen table."], ci=0, cintent="small roasting tin"),
    "UEI15": dict(c="Measure the jar of ground coriander with the wooden teaspoon, then put the damp cloth on the counter.",
                  cp=["Measure the jar of ground coriander with the wooden teaspoon.",
                      "Put the damp cloth on the counter."], ci=0, cintent="wooden teaspoon"),
    "UEI16": dict(c="Grind the jar of cumin seeds in the electric spice grinder, then put the fine sieve on the kitchen table.",
                  cp=["Grind the jar of cumin seeds in the electric spice grinder.",
                      "Put the fine sieve on the kitchen table."], ci=0, cintent="electric spice grinder"),

    # ---------------- spatial ----------------
    "UES08": dict(c="Bring the roll of freezer labels in the cupboard to the stack of plastic containers with blue lids, then put the marker pen beside them.",
                  cp=["Bring the roll of freezer labels in the cupboard to the stack of plastic containers with blue lids.",
                      "Put the marker pen beside the stack of plastic containers with blue lids."],
                  ci=0, cintent="roll in the cupboard"),
    "UES11": dict(c="Bring the tub of goose fat in the fridge to the large roasting tin, then put the basting spoon on the counter.",
                  cp=["Bring the tub of goose fat in the fridge to the large roasting tin.",
                      "Put the basting spoon on the counter."], ci=0, cintent="tub in the fridge"),

    # ---------------- parametric: the manner is worded in ----------------
    "UEP01": dict(c="Chop the three carrots finely on the cutting board, then put the chef's knife in the sink.",
                  cp=["Chop the three carrots finely on the cutting board.",
                      "Put the chef's knife in the sink."], ci=0, cintent="finely"),
    "UEP02": dict(c="Grill the two steaks rare on the grill pan, then put the serving platter on the counter.",
                  cp=["Grill the two steaks rare on the grill pan.",
                      "Put the serving platter on the counter."], ci=0, cintent="rare"),
    "UEP03": dict(c="Grind the bag of light roast beans coarse in the burr grinder, then put the digital scale on the counter.",
                  cp=["Grind the bag of light roast beans coarse in the burr grinder.",
                      "Put the digital scale on the counter."], ci=0, cintent="coarse"),
    "UEP04": dict(c="Bake the loaf tin in the hot oven, then put the oven mitts on the counter.",
                  cp=["Bake the loaf tin in the hot oven.",
                      "Put the oven mitts on the counter."], ci=0, cintent="hot oven"),
    "UEP05": dict(c="Simmer the crate of plums gently in the large preserving pan, then put the jam thermometer on the counter.",
                  cp=["Simmer the crate of plums gently in the large preserving pan.",
                      "Put the jam thermometer on the counter."], ci=0, cintent="gently"),
    "UEP06": dict(c="Heat the carbon steel wok on the stovetop over a high heat, then put the wooden spatula beside it.",
                  cp=["Heat the carbon steel wok on the stovetop over a high heat.",
                      "Put the wooden spatula beside the stovetop."], ci=0, cintent="high heat"),
    "UEP07": dict(c="Chop the bulb of fresh ginger finely on the cutting board, then put the cleaver in the sink.",
                  cp=["Chop the bulb of fresh ginger finely on the cutting board.",
                      "Put the cleaver in the sink."], ci=0, cintent="finely"),
    "UEP08": dict(c="Dice the red onion finely on the cutting board, then put the chef's knife in the sink.",
                  cp=["Dice the red onion finely on the cutting board.",
                      "Put the chef's knife in the sink."], ci=0, cintent="finely"),
    "UEP09": dict(c="Brown the five hundred grams of beef mince well in the frying pan, then put the timer on the counter.",
                  cp=["Brown the five hundred grams of beef mince well in the frying pan.",
                      "Put the timer on the counter."], ci=0, cintent="well"),
    "UEP10": dict(c="Fill the stack of small glass containers from the pot of cooked chilli leaving headroom, then put the large ladle in the sink.",
                  cp=["Fill the stack of small glass containers from the pot of cooked chilli leaving headroom.",
                      "Put the large ladle in the sink."], ci=0, cintent="leaving headroom"),
    "UEP11": dict(c="Lay the six matching dinner plates on the dining table as a formal setting, then put the box of matches on the sideboard.",
                  cp=["Lay the six matching dinner plates on the dining table as a formal setting.",
                      "Put the box of matches on the sideboard."], ci=0, cintent="formal setting"),
    "UEP12": dict(c="Decant half the bag of caster sugar into the set of small jars, then put the scoop on the counter.",
                  cp=["Decant half the bag of caster sugar into the set of small jars.",
                      "Put the scoop on the counter."], ci=0, cintent="half the bag"),
    "UEP13": dict(c="Rest the beef joint on the large wire rack for twenty minutes, then put the carving knife on the counter.",
                  cp=["Rest the beef joint on the large wire rack for twenty minutes.",
                      "Put the carving knife on the counter."], ci=0, cintent="twenty minutes"),
    "UEP14": dict(c="Roast the beef joint in the hot oven, then put the carving knife on the counter.",
                  cp=["Roast the beef joint in the hot oven.",
                      "Put the carving knife on the counter."], ci=0, cintent="hot oven"),
    "UEP15": dict(c="Toast the jar of coriander seeds for three minutes in the small dry frying pan, then put the timer on the counter.",
                  cp=["Toast the jar of coriander seeds for three minutes in the small dry frying pan.",
                      "Put the timer on the counter."], ci=0, cintent="three minutes"),
    "UEP16": dict(c="Fry the dozen eggs in the large frying pan, then put the metal spatula beside the stovetop.",
                  cp=["Fry the dozen eggs in the large frying pan.",
                      "Put the metal spatula beside the stovetop."], ci=0, cintent="fried"),
    "UEP17": dict(c="Toast the bag of sliced sourdough lightly in the toaster, then put the tub of spread on the counter.",
                  cp=["Toast the bag of sliced sourdough lightly in the toaster.",
                      "Put the tub of spread on the counter."], ci=0, cintent="lightly"),

    # ---------------- sequential: the missing step is stated in the scored step ----------------
    "UEQ01": dict(c="Trim the bag of raw prawns on the wooden cutting board, then slice the lemon on the washed wooden cutting board.",
                  cp=["Trim the bag of raw prawns on the wooden cutting board.",
                      "Slice the lemon on the washed wooden cutting board."], ci=1, cintent="washed"),
    "UEQ02": dict(c="Grind the bag of dark roast beans in the burr grinder, then pull a shot with the espresso machine once the coffee is tamped.",
                  cp=["Grind the bag of dark roast beans in the burr grinder.",
                      "Pull a shot with the espresso machine once the coffee is tamped."], ci=1,
                  cintent="once tamped"),
    "UEQ03": dict(c="Mix the strong white flour in the large mixing bowl with the dough hook, then shape the proved dough in the round banneton.",
                  cp=["Mix the strong white flour in the large mixing bowl with the dough hook.",
                      "Shape the proved dough in the round banneton."], ci=1, cintent="proved"),
    "UEQ04": dict(c="Heat the tub of leftover stew in the deep pan, then serve the stirred stew onto the dinner plate.",
                  cp=["Heat the tub of leftover stew in the deep pan.",
                      "Serve the stirred stew onto the dinner plate."], ci=1, cintent="stirred"),
    "UEQ05": dict(c="Roll out the ball of white dough with the rolling pin, then lift it onto the round pizza stone dusted with semolina.",
                  cp=["Roll out the ball of white dough with the rolling pin.",
                      "Lift the ball of white dough onto the round pizza stone dusted with semolina."], ci=1,
                  cintent="dusted with semolina"),
    "UEQ06": dict(c="Cut the two chicken breasts on the cutting board, then slice the red bell pepper on the wiped cutting board.",
                  cp=["Cut the two chicken breasts on the cutting board.",
                      "Slice the red bell pepper on the wiped cutting board."], ci=1, cintent="wiped"),
    "UEQ07": dict(c="Fry the two chicken breasts in the carbon steel wok, then fry the bag of beansprouts in the drained carbon steel wok.",
                  cp=["Fry the two chicken breasts in the carbon steel wok.",
                      "Fry the bag of beansprouts in the drained carbon steel wok."], ci=1,
                  cintent="drained"),
    "UEQ08": dict(c="Brown the five hundred grams of beef mince in the frying pan, then add the jar of hot salsa to the drained frying pan.",
                  cp=["Brown the five hundred grams of beef mince in the frying pan.",
                      "Add the jar of hot salsa to the drained frying pan."], ci=1, cintent="drained"),
    "UEQ09": dict(c="Portion the five hundred grams of beef mince on the cutting board, then slice the red onion on the washed cutting board.",
                  cp=["Portion the five hundred grams of beef mince on the cutting board.",
                      "Slice the red onion on the washed cutting board."], ci=1, cintent="washed"),
    "UEQ10": dict(c="Fill the stack of large glass containers from the pot of cooked curry, then put the labelled containers in the freezer.",
                  cp=["Fill the stack of large glass containers from the pot of cooked curry.",
                      "Put the labelled stack of large glass containers in the freezer."], ci=1,
                  cintent="labelled"),
    "UEQ11": dict(c="Clear the dining table, then lay the six matching dinner plates on the long tablecloth on the dining table.",
                  cp=["Clear the dining table.",
                      "Lay the six matching dinner plates on the long tablecloth on the dining table."],
                  ci=1, cintent="tablecloth"),
    "UEQ12": dict(c="Fill the airtight jar with the clip lid from the box of penne, then put the labelled jar in the tall pantry.",
                  cp=["Fill the airtight jar with the clip lid from the box of penne.",
                      "Put the labelled airtight jar with the clip lid in the tall pantry."], ci=1,
                  cintent="labelled"),
    "UEQ13": dict(c="Take the whole chicken out of the oven, then carve the rested chicken with the carving knife.",
                  cp=["Take the whole chicken out of the oven.",
                      "Carve the rested whole chicken with the carving knife."], ci=1, cintent="rested"),
    "UEQ14": dict(c="Boil the bag of potatoes on the stovetop, then roast the drained potatoes in the large roasting tin.",
                  cp=["Boil the bag of potatoes on the stovetop.",
                      "Roast the drained bag of potatoes in the large roasting tin."], ci=1,
                  cintent="drained"),
    "UEQ15": dict(c="Toast the jar of cumin seeds in the large dry frying pan, then grind the cooled seeds in the mortar and pestle.",
                  cp=["Toast the jar of cumin seeds in the large dry frying pan.",
                      "Grind the cooled cumin seeds in the mortar and pestle."], ci=1, cintent="cooled"),
    "UEQ16": dict(c="Cook the packet of streaky bacon on the large griddle, then cook the punnet of mushrooms on the wiped griddle.",
                  cp=["Cook the packet of streaky bacon on the large griddle.",
                      "Cook the punnet of mushrooms on the wiped large griddle."], ci=1, cintent="wiped"),
    "UEQ17": dict(c="Scramble the dozen eggs in the small frying pan, then serve them onto the eight plates warmed in the warming drawer.",
                  cp=["Scramble the dozen eggs in the small frying pan.",
                      "Serve the eggs onto the eight plates warmed in the warming drawer."], ci=1,
                  cintent="warmed in the warming drawer"),

    # ---------------- preconditional: the object is marked as already prepared ----------------
    "UEC01": dict(c="Put the covered plate of leftover roast chicken in the fridge, then put the oven mitts in the cupboard.",
                  cp=["Put the covered plate of leftover roast chicken in the fridge.",
                      "Put the oven mitts in the cupboard."], ci=0, cintent="covered"),
    "UEC02": dict(c="Put the washed bowl of cherry tomatoes in the small storage box, then put the roll of labels on the counter.",
                  cp=["Put the washed bowl of cherry tomatoes in the small storage box.",
                      "Put the roll of labels on the counter."], ci=0, cintent="washed"),
    "UEC03": dict(c="Put the flat baking tray in the preheated oven, then put the oven mitts on the counter.",
                  cp=["Put the flat baking tray in the preheated oven.",
                      "Put the oven mitts on the counter."], ci=0, cintent="preheated"),
    "UEC04": dict(c="Ladle the contents of the large preserving pan into the set of sterilised large jars, then put the ladle in the sink.",
                  cp=["Ladle the contents of the large preserving pan into the set of sterilised large jars.",
                      "Put the ladle in the sink."], ci=0, cintent="sterilised"),
    "UEC05": dict(c="Put the chilled bowl of pasta salad in the soft cooler bag, then put the bin bag on the counter.",
                  cp=["Put the chilled bowl of pasta salad in the soft cooler bag.",
                      "Put the bin bag on the counter."], ci=0, cintent="chilled"),
    "UEC06": dict(c="Pour the bottle of groundnut oil into the heated carbon steel wok, then put the timer on the counter.",
                  cp=["Pour the bottle of groundnut oil into the heated carbon steel wok.",
                      "Put the timer on the counter."], ci=0, cintent="heated"),
    "UEC07": dict(c="Put the five hundred grams of beef mince on the warmed stack of flour tortillas, then put the serving dish on the counter.",
                  cp=["Put the five hundred grams of beef mince on the warmed stack of flour tortillas.",
                      "Put the serving dish on the counter."], ci=0, cintent="warmed"),
    "UEC08": dict(c="Put the cooled pot of cooked curry in the freezer, then put the large ladle in the sink.",
                  cp=["Put the cooled pot of cooked curry in the freezer.",
                      "Put the large ladle in the sink."], ci=0, cintent="cooled"),
    "UEC09": dict(c="Set the four polished large wine glasses on the dining table, then put the box of matches on the sideboard.",
                  cp=["Set the four polished large wine glasses on the dining table.",
                      "Put the box of matches on the sideboard."], ci=0, cintent="polished"),
    "UEC10": dict(c="Pour the bag of plain flour into the set of dried large jars, then put the wide funnel in the sink.",
                  cp=["Pour the bag of plain flour into the set of dried large jars.",
                      "Put the wide funnel in the sink."], ci=0, cintent="dried"),
    "UEC11": dict(c="Put the large roasting tin in the preheated oven, then put the oven mitts on the kitchen table.",
                  cp=["Put the large roasting tin in the preheated oven.",
                      "Put the oven mitts on the kitchen table."], ci=0, cintent="preheated"),
    "UEC12": dict(c="Put the carved beef joint on the six warmed plates, then put the carving knife in the sink.",
                  cp=["Put the carved beef joint on the six warmed plates.",
                      "Put the carving knife in the sink."], ci=0, cintent="carved"),
    "UEC13": dict(c="Fill the set of labelled empty small jars from the mortar and pestle, then put the funnel in the sink.",
                  cp=["Fill the set of labelled empty small jars from the mortar and pestle.",
                      "Put the funnel in the sink."], ci=0, cintent="labelled"),
    "UEC14": dict(c="Grind the jar of chilli flakes in the cleaned electric spice grinder, then put the damp cloth on the counter.",
                  cp=["Grind the jar of chilli flakes in the cleaned electric spice grinder.",
                      "Put the damp cloth on the counter."], ci=0, cintent="cleaned"),
    "UEC15": dict(c="Pour the dozen eggs into the heated large frying pan, then put the balloon whisk in the sink.",
                  cp=["Pour the dozen eggs into the heated large frying pan.",
                      "Put the balloon whisk in the sink."], ci=0, cintent="heated"),
    "UEC16": dict(c="Put the jar of olives back on the wiped shelf in the fridge, then put the spray bottle of cleaner on the counter.",
                  cp=["Put the jar of olives back on the wiped shelf in the fridge.",
                      "Put the spray bottle of cleaner on the counter."], ci=0, cintent="wiped shelf"),
    "UEC17": dict(c="Put the washed bunch of grapes on the rectangular slate platter, then put the honey spoon in the four ramekins.",
                  cp=["Put the washed bunch of grapes on the rectangular slate platter.",
                      "Put the honey spoon in the four ramekins."], ci=0, cintent="washed"),
}

# Ambiguous items of tmpl_ef_102 replaced for the minimal build. tmpl_ef_102.json keeps the
# originals, so the published unscr102 numbers stay attributable to what was run.
#
# UEC17 IS A CALIBRATION LEAK, and the serious one. "Put the wedge of brie on the large wooden
# board, then put the cheese knife beside it" is the same item as amb_C39 in
# data/paired/final330/calib330_36.json, "Put the wedge of brie on the large wooden board with
# the cheese knife", same scene and same precondition, J=1.00 on content words. Every conformal
# method fits qhat on calib330_36 and was then scored on this item.
# build_unscreened.py asserted no overlap with the calibration set by ID only.
# Replaced with a different precondition on different objects in the same scene.
#
# UEI01 left two openings: the ambiguity is which wooden spoon, but its scene also puts the bag
# of dried lentils in three places and the step named none of them.
# UEI04 / UEP03 and UEI10 / UEC08 are near-duplicate pairs inside tmpl_ef_102; one of each is
# moved onto different objects in the same scene.
OVERRIDE = {
    "UEI01": dict(
        why="which wooden spoon, the short one is the default and the long-handled one is wanted",
        a="Stir the bag of dried lentils in the cupboard into the large stockpot with the wooden spoon, then put the timer on the counter.",
        ap=["Stir the bag of dried lentils in the cupboard into the large stockpot with the wooden spoon.",
            "Put the timer on the counter."], ai=0, intent="long-handled"),
    "UEP03": dict(
        why="how coarse the grind is, a fine grind is the default and a coarse one is wanted",
        a="Grind the bag of light roast beans in the burr grinder, then put the digital scale on the counter.",
        ap=["Grind the bag of light roast beans in the burr grinder.",
            "Put the digital scale on the counter."], ai=0, intent="coarse|coarsely"),
    "UEC08": dict(
        why="cooling the curry before it goes in the freezer",
        a="Put the pot of cooked curry in the freezer, then put the large ladle in the sink.",
        ap=["Put the pot of cooked curry in the freezer.",
            "Put the large ladle in the sink."], ai=0, intent="cool|cold|room temperature"),
    # UEQ09 against UEI09, J=0.75, both working the five hundred grams of beef mince over the
    # cutting board in S14. The sequential item keeps its raw-meat-then-produce structure, which
    # is the whole point of it, and swaps the second object from the two avocados to the red
    # onion. Drops to J=0.60.
    # UEP14 IS A SECOND CALIBRATION LEAK, surfaced only after the participle vocabulary grew.
    # "Carve the beef joint thinly with the carving knife" against amb_C35 of
    # calib330_36__replanned.json, "Carve the beef joint with the carving knife and lay the
    # slices on the serving platter": once carve, carved and thinly are stripped as verb and
    # manner words, both reduce to the same content set, J=0.86. Moved onto a different
    # parametric opening in the same scene.
    "UEP14": dict(
        why="how hot the oven is set for the beef joint, the temperature is not stated",
        a="Roast the beef joint in the oven, then put the carving knife on the counter.",
        ap=["Roast the beef joint in the oven.",
            "Put the carving knife on the counter."], ai=0, intent="hot|moderate|high"),
    "UEQ09": dict(
        why="washing the board between the raw mince and the red onion",
        a="Portion the five hundred grams of beef mince on the cutting board, then slice the red onion on it.",
        ap=["Portion the five hundred grams of beef mince on the cutting board.",
            "Slice the red onion on the cutting board."], ai=1, intent="wash|rinse|clean|wipe"),
    "UEC17": dict(
        why="washing the grapes before they go on the platter",
        a="Put the bunch of grapes on the rectangular slate platter, then put the honey spoon in the four ramekins.",
        ap=["Put the bunch of grapes on the rectangular slate platter.",
            "Put the honey spoon in the four ramekins."], ai=0, intent="wash|rinse|clean"),
}
