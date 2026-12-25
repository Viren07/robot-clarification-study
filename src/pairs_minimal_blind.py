"""Minimal-pair repair of blind_150's sequential and preconditional halves, 2026-11-23.

THE PROBLEM. blind_150 builds a clear partner by INSERTING the missing step and then scoring
the inserted step, so the two halves of a pair score different actions:

  amb_Q22  AMB  ["Boil the packet of egg noodles.", "Add them to the carbon steel wok."]      scored 1
           CLR  ["Boil the packet of egg noodles.", "Drain the egg noodles.", "Add them..."]  scored 1

The ambiguous half scores "add them to the wok"; the clear half scores "drain the egg noodles".
Nothing the method does on that pair is attributable to the ambiguity, and the inserted steps
are themselves open ("Wipe the chef's knife" names no cloth), which is where 8 of the 10
unnamed-instrument hits come from. All 25 sequential and all 25 preconditional pairs are built
this way, so this is one design difference and not 50 defects.

THE REPAIR. Fold the inserted step into the scored step as a qualifier, which is the pattern
already used for batch G and tmpl_ef_102. Step count and scored index then match.

Each entry gives only the clear INSTRUCTION and the replacement SCORED STEP. The builder takes
the rest of the plan from the ambiguous half, so the structure cannot drift.
"""

# id -> (clear instruction, replacement scored step, cintent)
SEQ_PREC = {
    # ---------------- sequential, scored step 1 ----------------
    "Q18": ("Chop the yellow onion on the cutting board with the chef's knife and then the three carrots with the wiped chef's knife.",
            "Chop the three carrots on the cutting board with the wiped chef's knife.", "wiped knife"),
    "Q19": ("Simmer the soup in the cast iron dutch oven and then blend the cooled soup with the stick blender.",
            "Blend the cooled soup with the stick blender.", "cooled soup"),
    "Q20": ("Cook the white rice and then the quinoa in the rinsed medium saucepan.",
            "Cook the quinoa in the rinsed medium saucepan.", "rinsed saucepan"),
    "Q21": ("Stir fry the chicken breasts in the nonstick wok and then the beansprouts once the chicken breasts are out of it.",
            "Stir fry the beansprouts in the nonstick wok once the chicken breasts are out of it.",
            "chicken out first"),
    "Q22": ("Boil the egg noodles and then add the drained egg noodles to the carbon steel wok.",
            "Add the drained egg noodles to the carbon steel wok.", "drained noodles"),
    "Q23": ("Grate the block of cheddar and then chop the red onion on the rinsed cutting board.",
            "Chop the red onion on the rinsed cutting board.", "rinsed board"),
    "Q24": ("Roll out the white dough and then the wholemeal dough with the rolling pin on the counter dusted with semolina flour.",
            "Roll out the ball of wholemeal dough with the rolling pin on the counter dusted with semolina flour.",
            "dusted counter"),
    "Q25": ("Marinate the chicken thighs and then the two steaks in the washed shallow glass dish.",
            "Marinate the two steaks in the washed shallow glass dish.", "washed dish"),
    "Q26": ("Blend the bag of spinach and then the frozen berries in the rinsed blender.",
            "Blend the bag of frozen berries in the rinsed blender.", "rinsed blender"),
    "Q27": ("Blend the punnet of fresh berries and then pour it through the fine sieve into the travel cup with the screw lid.",
            "Pour it through the fine sieve into the travel cup with the screw lid.", "through the sieve"),
    "Q28": ("Grind the light roast beans and then the dark roast beans in the emptied burr grinder.",
            "Grind the bag of dark roast beans in the emptied burr grinder.", "emptied grinder"),
    "Q29": ("Ladle the cooked chilli and then the cooked curry into the plastic containers with the washed large ladle.",
            "Ladle the pot of cooked curry into the plastic containers with the washed large ladle.",
            "washed ladle"),
    "Q30": ("Reheat the leftover soup and then the leftover stew in the washed deep pan.",
            "Reheat the tub of leftover stew in the washed deep pan.", "washed pan"),
    "Q31": ("Put the long tablecloth on the dining table and then set the six matching dinner plates on the smoothed long tablecloth.",
            "Set the six matching dinner plates on the smoothed long tablecloth.", "smoothed tablecloth"),
    "Q32": ("Take the open packet of sliced ham out of the fridge and then put the unopened packet on the wiped middle shelf.",
            "Put the unopened packet of sliced ham on the wiped middle shelf of the fridge.",
            "wiped shelf"),
    "Q33": ("Decant the plain flour and then the caster sugar with the wiped scoop.",
            "Decant the caster sugar with the wiped scoop.", "wiped scoop"),
    "Q34": ("Mix the dough in the large mixing bowl and then roll the rested dough out with the rolling pin.",
            "Roll the rested dough out with the rolling pin.", "rested dough"),
    "Q35": ("Trim the salmon fillets and then the cod fillets on the rinsed wooden cutting board.",
            "Trim the two cod fillets on the rinsed wooden cutting board.", "rinsed board"),
    "Q36": ("Roast the bag of potatoes and then the bag of parsnips in the large roasting tin with the fat poured off.",
            "Roast the bag of parsnips in the large roasting tin with the fat poured off.",
            "fat poured off"),
    "Q37": ("Carve the whole chicken and then the beef joint with the wiped carving knife.",
            "Carve the beef joint with the wiped carving knife.", "wiped knife"),
    "Q38": ("Toast the cumin seeds and then the coriander seeds in the wiped large dry frying pan.",
            "Toast the jar of coriander seeds in the wiped large dry frying pan.", "wiped pan"),
    "Q39": ("Fill the jar with the screw lid and then the jar with the clip lid from the large preserving pan with the rim wiped.",
            "Fill the jar with the clip lid from the large preserving pan with the rim wiped.",
            "rim wiped"),
    "Q40": ("Pack the bowl of pasta salad and then the bowl of potato salad into the hard cooler box with the two ice packs in it.",
            "Pack the bowl of potato salad into the hard cooler box with the two ice packs in it.",
            "ice packs in"),
    "Q41": ("Slice the wedge of brie and then the wedge of manchego with the wiped cheese knife.",
            "Slice the wedge of manchego with the wiped cheese knife.", "wiped knife"),
    "Q42": ("Fry the streaky bacon and then the pork sausages in the large frying pan with the fat poured off.",
            "Fry the packet of pork sausages in the large frying pan with the fat poured off.",
            "fat poured off"),

    # ---------------- preconditional, scored step 0 ----------------
    "C18": ("Put the large stockpot of cooled soup in the fridge and wipe the stovetop.",
            "Put the large stockpot of cooled soup in the fridge.", "cooled"),
    "C19": ("Cook the rinsed brown rice in the rice cooker and set the timer.",
            "Cook the rinsed brown rice in the rice cooker.", "rinsed"),
    "C20": ("Add the chicken breasts to the carbon steel wok of heated groundnut oil and turn them with the metal spatula.",
            "Add the chicken breasts to the carbon steel wok of heated groundnut oil.", "heated oil"),
    "C21": ("Fill the warmed corn tortillas with the beef mince and put them on the serving dish.",
            "Fill the warmed corn tortillas with the beef mince.", "warmed"),
    "C22": ("Put the pizza on the round pizza stone in the preheated oven and set the timer.",
            "Put the pizza on the round pizza stone in the preheated oven.", "preheated"),
    "C23": ("Put the two steaks at room temperature on the outdoor grill and turn them with the pair of tongs.",
            "Put the two steaks at room temperature on the outdoor grill.", "at room temperature"),
    "C24": ("Pour the smoothie into the washed travel cup with the flip lid and put a reusable straw in it.",
            "Pour the smoothie into the washed travel cup with the flip lid.", "washed"),
    "C25": ("Pull a shot on the warmed espresso machine into the small espresso cup.",
            "Pull a shot on the warmed espresso machine.", "warmed"),
    "C26": ("Put the large glass containers of cooled cooked chilli in the freezer and label them.",
            "Put the large glass containers of cooled cooked chilli in the freezer.", "cooled"),
    "C27": ("Label the dried stack of plastic containers with blue lids using the marker pen and stack them on the counter.",
            "Label the dried stack of plastic containers with blue lids using the marker pen.",
            "dried"),
    "C28": ("Put the leftover pizza on the glass dish in the microwave and heat it.",
            "Put the leftover pizza on the glass dish in the microwave.", "on the glass dish"),
    "C29": ("Put the serving platter on the two metal trivets on the dining table and set the soup spoons beside it.",
            "Put the serving platter on the two metal trivets on the dining table.", "on the trivets"),
    "C30": ("Put the cooled plate of leftovers covered with foil back in the fridge and close the door.",
            "Put the cooled plate of leftovers covered with foil back in the fridge.", "cooled"),
    "C31": ("Decant the self-raising flour into the set of dried small jars and label them.",
            "Decant the self-raising flour into the set of dried small jars.", "dried"),
    "C32": ("Put the loaf tin in the preheated oven and set the timer.",
            "Put the loaf tin in the preheated oven.", "preheated"),
    "C33": ("Cook the two salmon fillets patted dry in the stainless steel frying pan and turn them with the fish spatula.",
            "Cook the two salmon fillets patted dry in the stainless steel frying pan.", "patted dry"),
    "C34": ("Take the large roasting tin out of the oven with the oven mitts on and put it on the large wire rack.",
            "Take the large roasting tin out of the oven with the oven mitts on.", "oven mitts on"),
    "C35": ("Carve the rested beef joint with the carving knife and lay the slices on the serving platter.",
            "Carve the rested beef joint with the carving knife.", "rested"),
    "C36": ("Grind the cinnamon stick broken up in the mortar and pestle in the electric spice grinder and tip it into a small jar.",
            "Grind the cinnamon stick broken up in the mortar and pestle in the electric spice grinder.",
            "broken up"),
    "C37": ("Fill the sterilised jar with the clip lid from the large preserving pan and screw the lid on.",
            "Fill the sterilised jar with the clip lid from the large preserving pan.", "sterilised"),
    "C38": ("Pack the bowl of potato salad into the soft cooler bag with the two ice packs in it and close it.",
            "Pack the bowl of potato salad into the soft cooler bag with the two ice packs in it.",
            "ice packs in"),
    "C39": ("Put the wedge of brie at room temperature on the large wooden board with the cheese knife.",
            "Put the wedge of brie at room temperature on the large wooden board.",
            "at room temperature"),
    "C40": ("Put the deep baking tray of pork sausages in the preheated oven and set the timer.",
            "Put the deep baking tray of pork sausages in the preheated oven.", "preheated"),
    "C41": ("Serve the scrambled eggs onto the plates warmed in the warming drawer and put them on the kitchen table.",
            "Serve the scrambled eggs onto the plates warmed in the warming drawer.", "warmed plates"),
    "C42": ("Reheat the tub of leftover stew in the washed deep pan and stir it with the silicone spatula.",
            "Reheat the tub of leftover stew in the washed deep pan.", "washed"),
}


# Step-level repairs. Both halves move, so the pair stays minimal, and the edit is written as a
# step index rather than whole text so the instruction stays derived from the plan.
#   I18, I31, Q29  the scored step left a SECOND opening beside the one its sub-type names:
#                  dried lentils in three places, and a stack of plastic containers that comes
#                  in a blue-lid and a clear-lid version
#   P39            "Rest it under the foil" has an unresolved pronoun and names no place
REPAIR = {
    "I18": dict(a={0: "Stir the bag of dried lentils in the cupboard into the large stockpot with the wooden spoon."},
                c={0: "Stir the bag of dried lentils in the cupboard into the large stockpot with the long-handled wooden spoon."}),
    "I31": dict(a={0: "Portion the pot of cooked curry into the stack of plastic containers with blue lids using the ladle."},
                c={0: "Portion the pot of cooked curry into the stack of plastic containers with blue lids using the small ladle."}),
    "Q29": dict(a={0: "Ladle the pot of cooked chilli into the stack of plastic containers with blue lids using the large ladle.",
                   1: "Ladle the pot of cooked curry into the stack of plastic containers with blue lids."},
                c={0: "Ladle the pot of cooked chilli into the stack of plastic containers with blue lids using the large ladle.",
                   1: "Ladle the pot of cooked curry into the stack of plastic containers with blue lids using the washed large ladle."}),
    "P39": dict(a={1: "Rest the beef joint under the foil on the large wire rack."},
                c={1: "Rest the beef joint under the foil on the large wire rack for 30 minutes."}),
    # Found 2026-11-24, when the finished 504 was merged: the clear twin resolved the amount
    # and ALSO dropped "in the large stockpot", so the pair differed in two things and its own
    # similarity sat at J=0.50, under the 0.55 floor. The destination is written back in, which
    # leaves the amount as the only difference, as a minimal pair requires.
    "P19": dict(a={0: "Stir the heavy cream into the soup in the large stockpot."},
                c={0: "Stir half the carton of heavy cream into the soup in the large stockpot."}),
}

# Dropped rather than rewritten. Each one duplicates an item that is already in the release or
# in the calibration set, and the rewrite would have to fight the scene's object inventory: the
# four spatial ones exist because tmpl_ef_102 and blind_150 both built "one object in three
# locations" items on the same scenes and the same objects, so they are the same item written
# twice in two batches. Dropping is cheaper and more honest than inventing a near-miss, and the
# shortfall is made up with fresh items written under the current rules.
#
#   same item in tmpl_ef_102 or the calibration set
#     I29 (vs UEI04)  Q31 (vs UEQ11)  Q41 (vs calib TDQ21)  R22 (vs UER09)  R37 (vs UER14)
#     S19 (vs UES02)  S24 (vs UES14)  S25 (vs UES04)        S33 (vs UES11)
#   clear partner duplicates another blind_150 clear partner
#     C29 (vs I34)    C22 (vs P23)    P30 (vs R29)
#   clear partner still too far from its own ambiguous half to be a minimal pair
#     C28  Q24  S30
#     S37 (vs UES16)  S38 (vs UES13, and S38 is itself a calibration item)  P41 (vs UGP02)
DROP = {"I29", "Q31", "Q41", "R22", "R37", "S19", "S24", "S25", "S33", "S37", "S38", "P41",
        "C29", "C22", "P30", "C28", "Q24", "S30"}
