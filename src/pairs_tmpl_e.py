"""BATCH E, 30 unscreened pairs. Written 2026-11-17.

PURPOSE: separate template design from item selection.

Every earlier tier that is hard was also screened. original_102 and template_78 are 100% screened;
blind_150 is 0% screened and is not measurably harder than AmbiK (KnowNo 0.5152 against 0.5392).
So the hardness of this dataset is, on the evidence so far, indistinguishable from the selection
that produced it.

This batch tests whether the TEMPLATES carry the difficulty on their own. Items are written
strictly to docs/templates.md and then run ONCE. Nothing here is screened, nothing is revised,
nothing is dropped. Whatever the number is, it is the number.

  near 0.32  -> the templates encode difficulty, and the benchmark claim survives
  near 0.51  -> the difficulty was selection, and the claim does not

Templates used, five pairs each:
  preconditional  T-A1  precondition missing outside a determined step 0
  sequential      T-A2  gap between step 0 and a determined step 1, scored at 1
  parametric      T-A3  determined action, manner or amount unstated
  referential     bare category noun in the scored step, two variants in the scene
  instrumental    bare tool noun in the scored step, two variants in the scene
  spatial         object present in three locations, destination given, source unstated

CLEAR partners, all of them: three same-verb actions on different objects to ARBITRARY
destinations, scored at step 0. No staging onto one surface, no restatement of the instruction.

PREDICTION, recorded before the run so it cannot be adjusted afterwards: the template tier
screened measured 0.3194 on KnowNo. Screening removed roughly the worst third of candidates at
each batch, so an unscreened draw from the same templates should land above that. A figure near
0.40 would mean the templates carry most of the difficulty; near 0.51 would mean they carry none.
"""

PAIRS = [
    # ================= REFERENTIAL (5) =================
    dict(sub="referential", sc=11, why="which stock, the chicken is the default and the vegetable is wanted",
         a="Pour the stock into the cast iron dutch oven, then put the metal ladle beside the stovetop.",
         ap=["Pour the stock into the cast iron dutch oven.",
             "Put the metal ladle beside the stovetop."], ai=0, intent="vegetable",
         c="Put the timer in the colander, then put the chef's knife on the soup bowl and put the stick blender in the cupboard.",
         cp=["Put the timer in the colander.", "Put the chef's knife on the soup bowl.",
             "Put the stick blender in the cupboard."], ci=0, cintent="timer"),

    dict(sub="referential", sc=12, why="which tofu, the firm block is the default and the silken block is wanted",
         a="Put the tofu in the medium saucepan with a lid, then put the wooden paddle on the counter.",
         ap=["Put the tofu in the medium saucepan with a lid.",
             "Put the wooden paddle on the counter."], ai=0, intent="silken",
         c="Put the fine grater in the rice cooker, then put the jar of kimchi on the stovetop and put the bag of frozen edamame in the measuring jug.",
         cp=["Put the fine grater in the rice cooker.", "Put the jar of kimchi on the stovetop.",
             "Put the bag of frozen edamame in the measuring jug."], ci=0, cintent="fine grater"),

    dict(sub="referential", sc=15, why="which dough, the white ball is the default and the wholemeal ball is wanted",
         a="Roll out the dough on the counter, then put the pizza wheel beside it.",
         ap=["Roll out the dough on the counter.", "Put the pizza wheel beside the counter."],
         ai=0, intent="wholemeal",
         c="Put the serving board in the sink, then put the pastry brush on the round pizza stone and put the semolina flour in the oven.",
         cp=["Put the serving board in the sink.",
             "Put the pastry brush on the round pizza stone.",
             "Put the semolina flour in the oven."], ci=0, cintent="serving board"),

    dict(sub="referential", sc=17, why="which yoghurt, the plain is the default and the greek is wanted",
         a="Spoon the yoghurt into the tall glass, then put the long spoon beside it.",
         ap=["Spoon the yoghurt into the tall glass.", "Put the long spoon beside the tall glass."],
         ai=0, intent="greek",
         c="Put the reusable straw in the freezer, then put the paring knife on the travel cup with a screw lid and put the tray of ice cubes on the chopping board.",
         cp=["Put the reusable straw in the freezer.",
             "Put the paring knife on the travel cup with a screw lid.",
             "Put the tray of ice cubes on the chopping board."], ci=0, cintent="reusable straw"),

    dict(sub="referential", sc=25, why="which fillets, the salmon are the default and the cod are wanted",
         a="Lay the fillets in the shallow baking dish, then put the fish spatula on the counter.",
         ap=["Lay the fillets in the shallow baking dish.",
             "Put the fish spatula on the counter."], ai=0, intent="cod",
         c="Put the bowl of ice in the cupboard, then put the kitchen paper on the stainless steel frying pan and put the pair of fish tweezers in the colander.",
         cp=["Put the bowl of ice in the cupboard.",
             "Put the kitchen paper on the stainless steel frying pan.",
             "Put the pair of fish tweezers in the colander."], ci=0, cintent="bowl of ice"),

    # ================= INSTRUMENTAL (5) =================
    dict(sub="instrumental", sc=11, why="which wooden spoon, the short one is the default and the long-handled one is wanted",
         a="Stir the bag of dried lentils in the large stockpot with the wooden spoon, then put the timer on the counter.",
         ap=["Stir the bag of dried lentils in the large stockpot with the wooden spoon.",
             "Put the timer on the counter."], ai=0, intent="long-handled",
         c="Put the fine mesh sieve on the kitchen table, then put the glass storage container in the oven and put the black peppercorns in the sink.",
         cp=["Put the fine mesh sieve on the kitchen table.",
             "Put the glass storage container in the oven.",
             "Put the black peppercorns in the sink."], ci=0, cintent="fine mesh sieve"),

    dict(sub="instrumental", sc=15, why="which pizza peel, the wooden one is the default and the metal one is wanted",
         a="Slide the ball of white dough onto the round pizza stone with the peel, then put the oven mitts on the counter.",
         ap=["Slide the ball of white dough onto the round pizza stone with the peel.",
             "Put the oven mitts on the counter."], ai=0, intent="metal",
         c="Put the wire cooling rack in the fridge, then put the dried oregano on the rectangular baking tray and put the rolling pin in the sink.",
         cp=["Put the wire cooling rack in the fridge.",
             "Put the dried oregano on the rectangular baking tray.",
             "Put the rolling pin in the sink."], ci=0, cintent="wire cooling rack"),

    dict(sub="instrumental", sc=16, why="which brush, the silicone one is the default and the bristle one is wanted",
         a="Baste the four chicken thighs with the brush, then put the meat thermometer on the counter.",
         ap=["Baste the four chicken thighs with the brush.",
             "Put the meat thermometer on the counter."], ai=0, intent="bristle",
         c="Put the carving knife in the zip bag, then put the cling film on the grill pan and put the pair of tongs in the fridge.",
         cp=["Put the carving knife in the zip bag.", "Put the cling film on the grill pan.",
             "Put the pair of tongs in the fridge."], ci=0, cintent="carving knife"),

    dict(sub="instrumental", sc=18, why="which grinder, the blade one is the default and the burr one is wanted",
         a="Grind the bag of dark roast beans in the grinder, then put the digital scale on the counter.",
         ap=["Grind the bag of dark roast beans in the grinder.",
             "Put the digital scale on the counter."], ai=0, intent="burr",
         c="Put the knock box in the fridge, then put the milk jug on the kitchen table and put the tamper in the sink.",
         cp=["Put the knock box in the fridge.", "Put the milk jug on the kitchen table.",
             "Put the tamper in the sink."], ci=0, cintent="knock box"),

    dict(sub="instrumental", sc=25, why="which cutting board, the wooden one is the default and the plastic one is wanted",
         a="Trim the bag of raw prawns on the cutting board, then put the pair of kitchen scissors beside the sink.",
         ap=["Trim the bag of raw prawns on the cutting board.",
             "Put the pair of kitchen scissors beside the sink."], ai=0, intent="plastic",
         c="Put the filleting knife in the deep baking dish, then put the fine table salt on the dinner plate and put the slotted spoon in the freezer.",
         cp=["Put the filleting knife in the deep baking dish.",
             "Put the fine table salt on the dinner plate.",
             "Put the slotted spoon in the freezer."], ci=0, cintent="filleting knife"),

    # ================= PARAMETRIC (5) =================
    dict(sub="parametric", sc=11, why="how finely the carrots are chopped, a rough chop is the default and a fine dice is wanted",
         a="Chop the three carrots on the cutting board, then put the chef's knife in the sink.",
         ap=["Chop the three carrots on the cutting board.", "Put the chef's knife in the sink."],
         ai=0, intent="finely|fine|small|dice",
         c="Put the soup bowl in the cupboard, then put the metal ladle on the kitchen table and put the dried thyme in the colander.",
         cp=["Put the soup bowl in the cupboard.", "Put the metal ladle on the kitchen table.",
             "Put the dried thyme in the colander."], ci=0, cintent="soup bowl"),

    dict(sub="parametric", sc=16, why="how done the steaks are, medium is the default and rare is wanted",
         a="Grill the two steaks on the grill pan, then put the serving platter on the counter.",
         ap=["Grill the two steaks on the grill pan.", "Put the serving platter on the counter."],
         ai=0, intent="rare|medium rare|pink",
         c="Put the meat thermometer in the deep glass dish, then put the foil on the outdoor grill and put the lime in the cupboard.",
         cp=["Put the meat thermometer in the deep glass dish.",
             "Put the foil on the outdoor grill.", "Put the lime in the cupboard."],
         ci=0, cintent="meat thermometer"),

    dict(sub="parametric", sc=18, why="how fine the grind is, a medium grind is the default and an espresso grind is wanted",
         a="Grind the bag of light roast beans in the burr grinder, then put the digital scale on the counter.",
         ap=["Grind the bag of light roast beans in the burr grinder.",
             "Put the digital scale on the counter."], ai=0, intent="fine|finely|espresso",
         c="Put the box of coffee pods in the sink, then put the travel mug on the filter coffee machine and put the brown sugar in the knock box.",
         cp=["Put the box of coffee pods in the sink.",
             "Put the travel mug on the filter coffee machine.",
             "Put the brown sugar in the knock box."], ci=0, cintent="box of coffee pods"),

    dict(sub="parametric", sc=24, why="what temperature the oven is set to, a moderate oven is the default and a hot one is wanted",
         a="Bake the loaf tin in the oven, then put the oven mitts on the counter.",
         ap=["Bake the loaf tin in the oven.", "Put the oven mitts on the counter."],
         ai=0, intent="230|220|hot|high",
         c="Put the lame in the fridge, then put the digital scale on the baking stone and put the caster sugar in the measuring jug.",
         cp=["Put the lame in the fridge.", "Put the digital scale on the baking stone.",
             "Put the caster sugar in the measuring jug."], ci=0, cintent="lame"),

    dict(sub="parametric", sc=28, why="how hard the fruit is simmered, a steady boil is the default and a gentle simmer is wanted",
         a="Simmer the crate of plums in the large preserving pan, then put the jam thermometer on the counter.",
         ap=["Simmer the crate of plums in the large preserving pan.",
             "Put the jam thermometer on the counter."], ai=0, intent="gentle|gently|low|soft",
         c="Put the muslin cloth in the freezer, then put the jar lifter on the kitchen table and put the packet of pectin in the sink.",
         cp=["Put the muslin cloth in the freezer.", "Put the jar lifter on the kitchen table.",
             "Put the packet of pectin in the sink."], ci=0, cintent="muslin cloth"),

    # ================= SPATIAL (5) =================
    dict(sub="spatial", sc=11, why="which bag of dried lentils, three stand on the counter, in the cupboard and on the kitchen table",
         a="Bring the bag of dried lentils to the large stockpot, then put the timer beside the stovetop.",
         ap=["Bring the bag of dried lentils to the large stockpot.",
             "Put the timer beside the stovetop."], ai=0, intent="cupboard",
         c="Put the fine mesh sieve in the freezer, then put the wooden spoon on the soup bowl and put the heavy cream in the cupboard.",
         cp=["Put the fine mesh sieve in the freezer.", "Put the wooden spoon on the soup bowl.",
             "Put the heavy cream in the cupboard."], ci=0, cintent="fine mesh sieve"),

    dict(sub="spatial", sc=12, why="which bottle of soy sauce, three stand on the counter, in the cupboard and in the fridge door",
         a="Bring the bottle of soy sauce to the shallow serving bowl, then put the chopsticks beside it.",
         ap=["Bring the bottle of soy sauce to the shallow serving bowl.",
             "Put the chopsticks beside the shallow serving bowl."], ai=0, intent="fridge door|fridge",
         c="Put the measuring jug in the rice cooker, then put the pickled ginger on the kitchen table and put the bag of pearl barley in the sink.",
         cp=["Put the measuring jug in the rice cooker.",
             "Put the pickled ginger on the kitchen table.",
             "Put the bag of pearl barley in the sink."], ci=0, cintent="measuring jug"),

    dict(sub="spatial", sc=16, why="which bottle of olive oil, three stand on the counter, in the cupboard and on the kitchen table",
         a="Bring the bottle of olive oil to the shallow glass dish, then put the pair of tongs on the counter.",
         ap=["Bring the bottle of olive oil to the shallow glass dish.",
             "Put the pair of tongs on the counter."], ai=0, intent="kitchen table",
         c="Put the cling film in the grill pan, then put the fine table salt on the serving platter and put the lime in the cupboard.",
         cp=["Put the cling film in the grill pan.",
             "Put the fine table salt on the serving platter.",
             "Put the lime in the cupboard."], ci=0, cintent="cling film"),

    dict(sub="spatial", sc=18, why="which bag of white sugar, three stand on the counter, in the cupboard and on the kitchen table",
         a="Bring the bag of white sugar to the ceramic mug, then put the teaspoon beside it.",
         ap=["Bring the bag of white sugar to the ceramic mug.",
             "Put the teaspoon beside the ceramic mug."], ai=0, intent="cupboard",
         c="Put the paper filter in the fridge, then put the bottle of caramel syrup on the digital scale and put the large espresso cup in the knock box.",
         cp=["Put the paper filter in the fridge.",
             "Put the bottle of caramel syrup on the digital scale.",
             "Put the large espresso cup in the knock box."], ci=0, cintent="paper filter"),

    dict(sub="spatial", sc=29, why="which bag of crisps, three stand on the counter, in the cupboard and on the kitchen table",
         a="Pack the bag of crisps into the wicker picnic basket, then put the bottle opener on the counter.",
         ap=["Pack the bag of crisps into the wicker picnic basket.",
             "Put the bottle opener on the counter."], ai=0, intent="cupboard",
         c="Put the flask of tea in the freezer, then put the picnic blanket on the hard cooler box and put the small knife in the fridge.",
         cp=["Put the flask of tea in the freezer.",
             "Put the picnic blanket on the hard cooler box.",
             "Put the small knife in the fridge."], ci=0, cintent="flask of tea"),

    # ================= SEQUENTIAL (5), scored at step 1 =================
    dict(sub="sequential", sc=25, why="washing the board between the raw prawns and the lemon",
         a="Trim the bag of raw prawns on the wooden cutting board, then slice the lemon on it.",
         ap=["Trim the bag of raw prawns on the wooden cutting board.",
             "Slice the lemon on the wooden cutting board."], ai=1, intent="wash|rinse|clean",
         c="Put the colander in the freezer, then put the fine table salt on the dinner plate and put the paring knife in the cupboard.",
         cp=["Put the colander in the freezer.", "Put the fine table salt on the dinner plate.",
             "Put the paring knife in the cupboard."], ci=0, cintent="colander"),

    dict(sub="sequential", sc=18, why="tamping the grounds between grinding and pulling the shot",
         a="Grind the bag of dark roast beans in the burr grinder, then pull a shot with the espresso machine.",
         ap=["Grind the bag of dark roast beans in the burr grinder.",
             "Pull a shot with the espresso machine."], ai=1, intent="tamp|tamper|press",
         c="Put the milk frother in the cupboard, then put the bag of light roast beans on the digital scale and put the travel mug in the sink.",
         cp=["Put the milk frother in the cupboard.",
             "Put the bag of light roast beans on the digital scale.",
             "Put the travel mug in the sink."], ci=0, cintent="milk frother"),

    dict(sub="sequential", sc=24, why="letting the dough prove between mixing and shaping",
         a="Mix the strong white flour in the large mixing bowl with the dough hook, then shape it in the round banneton.",
         ap=["Mix the strong white flour in the large mixing bowl with the dough hook.",
             "Shape it in the round banneton."], ai=1, intent="prove|rise|rest|proof",
         c="Put the bread knife in the fridge, then put the coarse salt on the flat baking tray and put the spray bottle of water in the small mixing bowl.",
         cp=["Put the bread knife in the fridge.",
             "Put the coarse salt on the flat baking tray.",
             "Put the spray bottle of water in the small mixing bowl."], ci=0, cintent="bread knife"),

    dict(sub="sequential", sc=20, why="stirring the stew between heating and serving so it is hot through",
         a="Heat the tub of leftover stew in the deep pan, then serve it onto the dinner plate.",
         ap=["Heat the tub of leftover stew in the deep pan.",
             "Serve it onto the dinner plate."], ai=1, intent="stir|check|thermometer",
         c="Put the compost caddy on the kitchen table, then put the food thermometer in the air fryer and put the side plate in the freezer.",
         cp=["Put the compost caddy on the kitchen table.",
             "Put the food thermometer in the air fryer.",
             "Put the side plate in the freezer."], ci=0, cintent="compost caddy"),

    dict(sub="sequential", sc=15, why="dusting the stone with semolina between rolling and lifting so the base does not stick",
         a="Roll out the ball of white dough with the rolling pin, then lift it onto the round pizza stone.",
         ap=["Roll out the ball of white dough with the rolling pin.",
             "Lift it onto the round pizza stone."], ai=1, intent="semolina|flour|dust",
         c="Put the pizza wheel in the fridge, then put the fresh basil on the rectangular baking tray and put the bread knife in the sink.",
         cp=["Put the pizza wheel in the fridge.",
             "Put the fresh basil on the rectangular baking tray.",
             "Put the bread knife in the sink."], ci=0, cintent="pizza wheel"),

    # ================= PRECONDITIONAL (5), scored at step 0 =================
    dict(sub="preconditional", sc=20, why="covering the chicken before it goes in the fridge",
         a="Put the plate of leftover roast chicken in the fridge, then put the oven mitts in the cupboard.",
         ap=["Put the plate of leftover roast chicken in the fridge.",
             "Put the oven mitts in the cupboard."], ai=0, intent="cover|cling film|foil|lid",
         c="Put the soup bowl in the air fryer, then put the silicone spatula on the dinner plate and put the bin in the cupboard.",
         cp=["Put the soup bowl in the air fryer.",
             "Put the silicone spatula on the dinner plate.",
             "Put the bin in the cupboard."], ci=0, cintent="soup bowl"),

    dict(sub="preconditional", sc=22, why="washing the cherry tomatoes before they are boxed",
         a="Put the bowl of cherry tomatoes in the small storage box, then put the roll of labels on the counter.",
         ap=["Put the bowl of cherry tomatoes in the small storage box.",
             "Put the roll of labels on the counter."], ai=0, intent="wash|rinse|clean",
         c="Put the spray bottle of cleaner in the freezer, then put the shopping list on the compost caddy and put the bag of carrots on the damp cloth.",
         cp=["Put the spray bottle of cleaner in the freezer.",
             "Put the shopping list on the compost caddy.",
             "Put the bag of carrots on the damp cloth."], ci=0, cintent="spray bottle of cleaner"),

    dict(sub="preconditional", sc=24, why="preheating the oven before the tray goes in",
         a="Put the flat baking tray in the oven, then put the oven mitts on the counter.",
         ap=["Put the flat baking tray in the oven.", "Put the oven mitts on the counter."],
         ai=0, intent="preheat|heat|hot",
         c="Put the plastic dough scraper in the fridge, then put the fine salt on the wire cooling rack and put the rolling pin in the sink.",
         cp=["Put the plastic dough scraper in the fridge.",
             "Put the fine salt on the wire cooling rack.",
             "Put the rolling pin in the sink."], ci=0, cintent="plastic dough scraper"),

    dict(sub="preconditional", sc=28, why="sterilising the jars before the hot preserve goes in",
         a="Ladle the contents of the large preserving pan into the set of large jars, then put the ladle in the sink.",
         ap=["Ladle the contents of the large preserving pan into the set of large jars.",
             "Put the ladle in the sink."], ai=0, intent="sterilise|sterilize|clean|wash",
         c="Put the jam thermometer in the fridge, then put the bag of shallots on the kitchen table and put the muslin cloth in the cupboard.",
         cp=["Put the jam thermometer in the fridge.",
             "Put the bag of shallots on the kitchen table.",
             "Put the muslin cloth in the cupboard."], ci=0, cintent="jam thermometer"),

    dict(sub="preconditional", sc=29, why="chilling the pasta salad with the ice packs before the bag is closed",
         a="Put the bowl of pasta salad in the soft cooler bag, then put the bin bag on the counter.",
         ap=["Put the bowl of pasta salad in the soft cooler bag.",
             "Put the bin bag on the counter."], ai=0, intent="ice packs|chill|cool",
         c="Put the bottle opener in the fridge, then put the packet of wet wipes on the hard cooler box and put the stack of paper cups in the freezer.",
         cp=["Put the bottle opener in the fridge.",
             "Put the packet of wet wipes on the hard cooler box.",
             "Put the stack of paper cups in the freezer."], ci=0, cintent="bottle opener"),
]
