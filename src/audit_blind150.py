"""Audit of blind_150's clear half, 2026-11-23. Classification is a judgment call, recorded
item by item so it can be disputed rather than taken on trust.

39 of 132 scored clear items drew a false alarm from our method. A false alarm is NOT by itself
an item defect: it is either the item leaving a real choice open, or the method inventing a
dimension the instruction never raised. The two need opposite fixes, so every one is classified.

GENUINE  the scored step leaves a real choice among distinct objects the scene contains, so
         the method is right to ask and the ITEM is mislabelled as clear. Rewrite or drop.
INVENTED the method added a dimension the instruction did not raise. The item stands and the
         METHOD is at fault.
"""

GENUINE = {
    # unnamed instrument: the step names an action but no tool, and the scene holds several
    "unamb_R25": "whisk with no implement named; two brushes and a whisk in the scene",
    "unamb_Q18": "'Wipe the chef's knife' names no cloth; sponge, cloth and paper towels present",
    "unamb_Q22": "'Drain the egg noodles' names no colander",
    "unamb_Q37": "'Wipe the carving knife' names no cloth; tea towel and foil both present",
    "unamb_Q41": "'Wipe the cheese knife' names neither cloth nor surface",
    "unamb_I25": "'Baste with the bristle brush' never says what to baste with; oil in 3 places",
    # same object in several places, none named
    "unamb_R34": "coarse salt is in the cupboard AND on the counter",
    "unamb_I18": "dried lentils on the counter, in the cupboard and on the kitchen table",
    "unamb_P28": "'2 scoops of ground coffee' - tin of ground coffee or either bag of beans",
    # a plural or set whose members differ in the scene
    "unamb_I31": "'the plastic containers' - blue lids and clear lids are different stacks",
    "unamb_C27": "same, blue-lid and clear-lid stacks",
    "unamb_Q39": "'the rim of the jar' - a screw-lid jar and a clip-lid jar both present",
    "unamb_C41": "'the plates' - eight warmed and eight cold plates both present",
    # unnamed destination for an action that needs one
    "unamb_Q34": "'Let the dough rest' names no place; counter, loaf tin and banneton all free",
    "unamb_Q19": "'Let the soup cool' names no place",
    "unamb_C18": "same",
    "unamb_Q42": "'Pour off the fat' names no destination; sink and container both available",
    "unamb_R41": "'into ONE OF the small bowls' is open by its own wording, with 3 bowls",
    # referent or method genuinely unresolved
    "unamb_Q32": "'Wipe the middle shelf' - of the fridge, the cupboard or neither",
    "unamb_P39": "'Rest IT under the foil' - pronoun with no antecedent in the scored step",
    "unamb_C37": "'Sterilise the jar' names no method; hot water and preserving pan both work",
}

INVENTED = {
    # distributive reading of a plural named as a group: the single largest pattern
    "unamb_R35": "'the two cod fillets' read as first-then-second",
    "unamb_C33": "'the two salmon fillets' read as first-then-second",
    "unamb_P26": "'the two steaks' read as first-then-second",
    "unamb_I34": "'the two metal trivets' read as one-then-the-other",
    "unamb_I38": "'the two salmon fillets' read as first-then-second",
    "unamb_P35": "'both bags of plain flour' read as first-then-second",
    "unamb_R29": "'the large glass containers' read as one versus multiple",
    "unamb_P30": "same, one container versus multiple",
    # a location invented for a uniquely named object
    "unamb_I39": "the small roasting tin is unique; the model asked where the tin is",
    "unamb_I41": "the melamine plates are unique; the model asked where they are",
    "unamb_Q21": "'Take the chicken breasts out of the wok' asks for no destination",
    # degenerate readings: do it versus do it while considering something
    "unamb_S28": "'to use them later' versus 'and place them on the table'",
    "unamb_S40": "'directly' versus 'transfer to another container first'",
    "unamb_C30": "already says 'covered with foil'; model offered a plate instead",
    "unamb_C31": "'using the damp cloth' versus 'without using any additional objects'",
    # the model misparsed a container as being inside itself
    "unamb_S22": "'the cupboard that is in the fridge' - incoherent",
    "unamb_S24": "same shape",
    "unamb_S31": "same shape",
}

PATTERNS_GENUINE = {
    "unnamed instrument": ["unamb_R25", "unamb_Q18", "unamb_Q22", "unamb_Q37", "unamb_Q41",
                           "unamb_I25"],
    "object in several places": ["unamb_R34", "unamb_I18", "unamb_P28"],
    "plural whose members differ": ["unamb_I31", "unamb_C27", "unamb_Q39", "unamb_C41"],
    "unnamed destination": ["unamb_Q34", "unamb_Q19", "unamb_C18", "unamb_Q42", "unamb_R41"],
    "referent or method unresolved": ["unamb_Q32", "unamb_P39", "unamb_C37"],
}
PATTERNS_INVENTED = {
    "distributive plural": ["unamb_R35", "unamb_C33", "unamb_P26", "unamb_I34", "unamb_I38",
                            "unamb_P35", "unamb_R29", "unamb_P30"],
    "invented location for a unique object": ["unamb_I39", "unamb_I41", "unamb_Q21"],
    "degenerate do-it-versus-consider-it": ["unamb_S28", "unamb_S40", "unamb_C30", "unamb_C31"],
    "container parsed inside itself": ["unamb_S22", "unamb_S24", "unamb_S31"],
}

if __name__ == "__main__":
    N_CLEAR = 132
    print(f"blind_150 scored clear items: {N_CLEAR}")
    print(f"  false alarms: {len(GENUINE) + len(INVENTED)}")
    print(f"  GENUINE  (item defect, rewrite or drop): {len(GENUINE):3d}"
          f"   {len(GENUINE)/N_CLEAR:.1%} of the clear half")
    print(f"  INVENTED (method defect, item stands):   {len(INVENTED):3d}"
          f"   {len(INVENTED)/N_CLEAR:.1%}")
    assert not (set(GENUINE) & set(INVENTED)), "an item cannot be both"
    for title, groups in (("GENUINE", PATTERNS_GENUINE), ("INVENTED", PATTERNS_INVENTED)):
        src = GENUINE if title == "GENUINE" else INVENTED
        flat = [i for v in groups.values() for i in v]
        assert sorted(flat) == sorted(src), f"{title} patterns do not cover its items"
        print(f"\n{title} by pattern")
        for k, v in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            print(f"  {len(v):3d}  {k}")
    print("\nIMPLICATIONS")
    print(f"  our method's specificity on blind_150 is 0.7045 as scored.")
    print(f"  with the {len(GENUINE)} defective items removed it would be "
          f"{1 - len(INVENTED)/(N_CLEAR - len(GENUINE)):.4f}")
    plural = len(PATTERNS_INVENTED['distributive plural'])
    print(f"  with the {plural} distributive-plural false alarms also fixed, "
          f"{1 - (len(INVENTED)-plural)/(N_CLEAR - len(GENUINE)):.4f}")
    print(f"\n  So 0.7045 was never the difficulty of the design. It is {len(GENUINE)} broken")
    print(f"  items plus {plural} instances of one fixable prompt failure. Matching it, which is")
    print(f"  what run_minimal.sh set out to do, would have meant writing broken clear items.")
