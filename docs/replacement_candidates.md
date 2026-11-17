# Replacement candidates, generated 2026-11-16

Scored over the 2 available `final102` screen runs. An item "does its job" when the method
behaves WRONGLY on it: silent on an ambiguous item (a miss), or asking on a clear item (a
false alarm). Cut 0.075.

| | fails 2/2 | fails 1/2 | works 2/2 | total |
|---|---|---|---|---|
| ambiguous | **42** | 15 | 45 | 102 |
| clear | **42** | 20 | 40 | 102 |

Replacing the 2/2 failures alone frees 84 of 204 slots.

## Tier 1, replace first: ambiguous items CAUGHT in both runs

The method asks every time. These contribute nothing and are the clearest wins.

| id | sub-type | scene | mean runner-up | instruction |
|---|---|---|---|---|
| `amb_C11` | preconditional | S4 | 0.4034 | Add the garlic to the frying pan of browned ground beef and stir it through. |
| `amb_P12` | parametric | S2 | 0.3962 | Slice the loaf of rye bread with the bread knife and put two slices on the blue plate. |
| `amb_I11` | instrumental | S10 | 0.3789 | Make a peanut butter sandwich with the sliced bread, wrap it, and put it in the blue lun |
| `amb_Q13` | sequential | S5 | 0.3694 | Brew the chamomile tea in the red mug with water from the electric kettle and then stir  |
| `amb_R06` | referential | S5 | 0.3621 | Brew the black tea in the white mug with water from the electric kettle, sweeten it, sti |
| `amb_P04` | parametric | S5 | 0.3364 | Heat the water in the electric kettle and brew the green tea in the blue mug. |
| `amb_C10` | preconditional | S3 | 0.3280 | Cream the unsalted butter with the white sugar in the large mixing bowl using the stand  |
| `amb_S14` | spatial | S5 | 0.3125 | Put the strawberries away and put the pitcher in the cupboard. |
| `amb_S09` | spatial | S9 | 0.3104 | Put the apples away, then put the potatoes and the onions in the pantry cupboard. |
| `amb_P01` | parametric | S7 | 0.3028 | Load the four dirty bowls into the dishwasher, add a dishwasher tablet, and start it. |
| `amb_R04` | referential | S4 | 0.3011 | Heat some oil in the frying pan, add the chopped onions and cook them until soft, then s |
| `amb_S16` | spatial | S10 | 0.2744 | Put the packed red lunch box away and put the napkins in the cupboard. |
| `amb_R09` | referential | S10 | 0.2639 | Put the granola bar in the green lunch box, then add the carrots and the apple. |
| `amb_C15` | preconditional | S5 | 0.2621 | Blend three oranges with the whole milk in the blender and pour it into the tall glass. |
| `amb_P14` | parametric | S8 | 0.2620 | Scoop the chocolate ice cream into the ceramic bowl and drizzle the caramel sauce over i |
| `amb_S17` | spatial | S3 | 0.2592 | Put the baked cake from the cooling rack away and put the rolling pin in the cupboard. |
| `amb_I13` | instrumental | S3 | 0.2508 | Grease the baking sheet with the salted butter, then spoon the cookie dough onto it. |
| `amb_P15` | parametric | S4 | 0.2503 | Add the salt to the large pot of boiling water and then add the penne. |
| `amb_I04` | instrumental | S6 | 0.2411 | Take the cucumber from the fridge, rinse it in the sink, slice it on a cutting board wit |
| `amb_R16` | referential | S4 | 0.2272 | Stir the jarred sauce into the drained penne and plate it in the two pasta bowls. |
| `amb_Q03` | sequential | S7 | 0.2214 | Wash the dirty frying pan and then the four dirty bowls in the sink, and leave them on t |
| `amb_R13` | referential | S8 | 0.2200 | Drizzle the sauce over the two scoops of vanilla ice cream in the glass bowl and add the |
| `amb_Q14` | sequential | S8 | 0.2138 | Scoop the chocolate ice cream into the glass bowl and then scoop the strawberry ice crea |
| `amb_P16` | parametric | S6 | 0.2098 | Pour the Caesar dressing over the mixed salad in the large salad bowl and toss it with t |
| `amb_S11` | spatial | S7 | 0.2038 | Scrape the plate of food scraps away and rinse the plate in the sink. |
| `amb_I03` | instrumental | S1 | 0.2000 | Pour the leftover soup from the saucepan into a food container, put the lid on, and put  |
| `amb_C09` | preconditional | S5 | 0.1889 | Grind the coffee beans in the coffee grinder and brew them in the French press. |
| `amb_C17` | preconditional | S8 | 0.1867 | Cut the cake with the cake knife and put two slices on the ceramic plate. |
| `amb_C14` | preconditional | S3 | 0.1852 | Put the nonstick baking sheet of cookie dough in the oven and set the timer. |
| `amb_C02` | preconditional | S3 | 0.1844 | Take the nonstick baking sheet out of the oven and put it on the wire cooling rack. |
| `amb_I08` | instrumental | S6 | 0.1827 | Peel the carrots over the sink, slice them on the wooden cutting board, and put the slic |
| `amb_S03` | spatial | S5 | 0.1784 | Pour the oat milk into the tall glass and stir in the jar of honey. |
| `amb_C08` | preconditional | S4 | 0.1757 | Drain the spaghetti in the colander, then tip it into the large pot. |
| `amb_I17` | instrumental | S3 | 0.1631 | Pour the cookie dough into the pan and put it in the oven. |
| `amb_S07` | spatial | S9 | 0.1496 | Unpack the shopping bag and put the carton of milk and the butter in the fridge. |
| `amb_R02` | referential | S3 | 0.1411 | Cream the butter and the brown sugar in the large mixing bowl with the stand mixer, then |
| `amb_Q02` | sequential | S6 | 0.1333 | Peel the carrots and then slice the cucumber on the wooden cutting board, and put both i |
| `amb_S08` | spatial | S9 | 0.1326 | Put the raw ground beef away, then put the carton of milk and the butter in the fridge. |
| `amb_C16` | preconditional | S2 | 0.1290 | Put the wrapped sandwich from the counter on the blue plate and take it to the kitchen t |
| `amb_S01` | spatial | S1 | 0.1157 | Bring me the jar of honey and put it on the kitchen table with a spoon. |
| `amb_S13` | spatial | S2 | 0.1004 | Put the wrapped sandwich from the counter away and put the bowl of grapes on the kitchen |
| `amb_R03` | referential | S3 | 0.0929 | Beat the sugar into the cookie dough in the large mixing bowl, then spoon the dough onto |

## Tier 1, replace first: clear items the method NEVER falsely asks on

Dead weight on the half where you already score lowest.

| id | sub-type | scene | mean runner-up | instruction |
|---|---|---|---|---|
| `unamb_C04` | preconditional | S6 | 0.0039 | Rinse the cherry tomatoes and put them in the large salad bowl, then put the croutons an |
| `unamb_C07` | preconditional | S2 | 0.0039 | Let the pot of tomato soup cool and pour it into the plastic thermos, then pour the bott |
| `unamb_C12` | preconditional | S9 | 0.0039 | Thaw the raw chicken breasts from the freezer and cook them, then put the frozen peas in |
| `unamb_C16` | preconditional | S2 | 0.0039 | Unwrap the sandwich from the counter and put it on the blue plate, then put the bowl of  |
| `unamb_I16` | instrumental | S8 | 0.0039 | Serve the pie onto the ceramic plate with a spoon, then put the brownies on the glass pl |
| `unamb_Q09` | sequential | S2 | 0.0039 | Wipe the butter knife after the mustard and spread the mayonnaise on the white bread, th |
| `unamb_R01` | referential | S3 | 0.0039 | Put the whole wheat flour in the large mixing bowl, then add the brown sugar and the bak |
| `unamb_R02` | referential | S3 | 0.0039 | Cream the unsalted butter and the brown sugar in the large mixing bowl, then fold in the |
| `unamb_R11` | referential | S5 | 0.0039 | Pour the almond milk into the blender, then add the strawberries to the blender and add  |
| `unamb_S08` | spatial | S9 | 0.0039 | Put the raw ground beef in the freezer, then put the frozen peas in the freezer and put  |
| `unamb_S15` | spatial | S9 | 0.0039 | Put the butter in the freezer, then put the frozen peas in the freezer and put the ice c |
| `unamb_Q08` | sequential | S1 | 0.0042 | Wipe the knife after the butter and spread the strawberry jam on the toast, then spread  |
| `unamb_S01` | spatial | S1 | 0.0042 | Bring the jar of honey from the cupboard, then bring the peanut butter and bring the str |
| `unamb_Q15` | sequential | S10 | 0.0043 | Seal the sandwich bag of cheese sticks and put the crackers in another sandwich bag, the |
| `unamb_S09` | spatial | S9 | 0.0043 | Put the apples in the pantry cupboard, then put the potatoes and the onions in the pantr |
| `unamb_C10` | preconditional | S3 | 0.0047 | Let the unsalted butter soften and cream it with the white sugar in the large mixing bow |
| `unamb_R09` | referential | S10 | 0.0047 | Put the chocolate granola bar in the green lunch box, then put the carrots in it and put |
| `unamb_C08` | preconditional | S4 | 0.0049 | Drain the spaghetti in the colander and rinse it under the tap, then rinse the penne and |
| `unamb_S11` | spatial | S7 | 0.0053 | Scrape the plate of food scraps into the compost bin, then put the two empty cans in the |
| `unamb_C03` | preconditional | S7 | 0.0055 | Rinse the glass jar with the screw-top lid and put it in the recycling bin, then put the |
| `unamb_P01` | parametric | S7 | 0.0059 | Start the dishwasher on the intensive cycle, then empty the recycling bin and empty the  |
| `unamb_I02` | instrumental | S2 | 0.0060 | Pour the tomato soup from the pot into the plastic thermos, then put the bowl of chips a |
| `unamb_C15` | preconditional | S5 | 0.0064 | Peel the three oranges and blend them with the whole milk, then put the strawberries in  |
| `unamb_R05` | referential | S4 | 0.0066 | Grate the mozzarella over the spaghetti in the two pasta bowls, then grind black pepper  |
| `unamb_R08` | referential | S2 | 0.0070 | Lay the sliced turkey on the rye bread, then add the tomato and add the head of lettuce. |
| `unamb_P02` | parametric | S4 | 0.0078 | Simmer the pot of tomato sauce on low heat, then grate the parmesan and chop the garlic. |
| `unamb_Q01` | sequential | S4 | 0.0094 | Wash the cutting board after the raw chicken and slice the onions on it, then slice the  |
| `unamb_C05` | preconditional | S8 | 0.0095 | Put the lid on the tub of chocolate ice cream and return it to the freezer, then return  |
| `unamb_P05` | parametric | S3 | 0.0099 | Bake the cookie dough on the nonstick baking sheet in the oven on a low heat, then set t |
| `unamb_Q16` | sequential | S9 | 0.0100 | Label the freezer bag of raw ground beef with the marker and pack the raw chicken breast |
| `unamb_R17` | referential | S10 | 0.0128 | Put the yogurt cup with the blueberry label in the blue lunch box, then put the crackers |
| `unamb_I13` | instrumental | S3 | 0.0131 | Grease the nonstick baking sheet with the salted butter, then spoon the cookie dough ont |
| `unamb_P17` | parametric | S5 | 0.0132 | Brew the coffee beans strong in the French press, then pour it into the red mug and put  |
| `unamb_Q02` | sequential | S6 | 0.0171 | Rinse the wooden cutting board after the carrots and slice the cucumber on it, then slic |
| `unamb_Q17` | sequential | S6 | 0.0171 | Spin the washed spinach dry in the salad spinner and dress it with the Caesar dressing,  |
| `unamb_S05` | spatial | S7 | 0.0191 | Wash the dirty mug from the kitchen table with the sponge, then wash the dirty saucepan  |
| `unamb_I17` | instrumental | S3 | 0.0214 | Pour the cookie dough into the springform pan, then line the muffin tray with parchment  |
| `unamb_I08` | instrumental | S6 | 0.0274 | Peel the carrots over the sink with the paring knife, then peel the cucumber and the avo |
| `unamb_C14` | preconditional | S3 | 0.0477 | Preheat the oven and put the nonstick baking sheet of cookie dough in it, then set the t |
| `unamb_I14` | instrumental | S4 | 0.0495 | Serve the pot of tomato sauce over the spaghetti with the wooden spoon, then grate the p |
| `unamb_I15` | instrumental | S7 | 0.0578 | Clean the dirty frying pan with the scrub brush and dish soap, then clean the dirty sauc |
| `unamb_Q10` | sequential | S4 | 0.0602 | Turn the stovetop off and take the pot of tomato sauce off it, then take the frying pan  |

## Tier 2, borderline: works in one run of two

Keep for now; re-screen with more runs before deciding. These flip, so 2 runs cannot separate them.

| id | sub-type | scene | mean runner-up | instruction |
|---|---|---|---|---|
| `amb_R05` | referential | S4 | 0.2187 | Plate the spaghetti in the two pasta bowls, spoon the tomato sauce over it, grate cheese |
| `amb_C13` | preconditional | S7 | 0.1636 | Wash the dirty saucepan in the sink and stand it on the counter to dry. |
| `amb_I02` | instrumental | S2 | 0.1595 | Pour the tomato soup from the pot into a thermos, screw the lid on tightly, and put the  |
| `amb_I06` | instrumental | S3 | 0.1498 | Mix the cookie dough in the large mixing bowl, then spoon it onto the nonstick baking sh |
| `amb_R07` | referential | S4 | 0.1488 | Brown the meat in the frying pan with the olive oil, stir it into the pot of tomato sauc |
| `amb_I12` | instrumental | S6 | 0.1478 | Slice the cherry tomatoes with the knife on the wooden cutting board and put them in the |
| `amb_S12` | spatial | S7 | 0.1348 | Put the empty pizza box away and wipe the kitchen table with the paper towels. |
| `amb_R08` | referential | S2 | 0.1132 | Make a sandwich: put two slices of rye bread on the cutting board, lay the sliced meat o |
| `amb_P09` | parametric | S7 | 0.1091 | Rinse the dirty cutting board under the tap and stand it by the sink to dry. |
| `amb_Q11` | sequential | S3 | 0.1049 | Mix the cookie dough in the large mixing bowl and then roll it out with the rolling pin. |
| `amb_P17` | parametric | S5 | 0.0970 | Brew the coffee beans in the French press and pour it into the red mug. |
| `amb_I09` | instrumental | S7 | 0.0908 | Wash the four dirty bowls, dry them with the dish towel, and stack them in the cupboard. |
| `amb_R11` | referential | S5 | 0.0796 | Pour the milk into the blender with the strawberries and blend it. |
| `amb_Q12` | sequential | S4 | 0.0774 | Add the canned tomatoes to the pot of tomato sauce and then add the mozzarella. |
| `amb_P03` | parametric | S1 | 0.0769 | Toast two slices of the white bread in the toaster, then spread the butter on them. |
| `unamb_C09` | preconditional | S5 | 0.0443 | Boil water in the electric kettle and brew the coffee in the French press, then brew the |
| `unamb_R04` | referential | S4 | 0.0464 | Heat the vegetable oil in the frying pan, then add the chopped onions and the mushrooms  |
| `unamb_I09` | instrumental | S7 | 0.0486 | Wash the four dirty bowls by hand in the sink, then wash the dirty cutlery and the dirty |
| `unamb_C11` | preconditional | S4 | 0.0704 | Take the frying pan off the heat and add the garlic to it, then add the black pepper to  |
| `unamb_C02` | preconditional | S3 | 0.0849 | Put on the oven mitts and take the nonstick baking sheet out of the oven, then take out  |
| `unamb_P15` | parametric | S4 | 0.0935 | Add a tablespoon of salt to the large pot of boiling water, then add the penne to the wa |
| `unamb_I01` | instrumental | S4 | 0.0987 | Bring the medium pot of water to a boil on the stovetop, then add the salt and the olive |
| `unamb_Q14` | sequential | S8 | 0.1089 | Put the lid back on the tub of chocolate ice cream and scoop the strawberry ice cream in |
| `unamb_C13` | preconditional | S7 | 0.1158 | Empty the sink and wash the dirty saucepan in it, then wash the dirty cutting board and  |
| `unamb_I03` | instrumental | S1 | 0.1160 | Pour the leftover soup from the saucepan into the glass food container, then put the pla |
| `unamb_P11` | parametric | S6 | 0.1276 | Slice the cucumber thinly on the plastic cutting board, then slice the red onion thinly  |
| `unamb_P14` | parametric | S8 | 0.1394 | Put three scoops of chocolate ice cream in the ceramic bowl, then drizzle the caramel sa |
| `unamb_P06` | parametric | S5 | 0.1411 | Blend the strawberries and the whole milk on low, then pour it into the tall glass and a |
| `unamb_S17` | spatial | S3 | 0.1447 | Put the baked cake from the cooling rack in the fridge, then put the tub of vanilla fros |
| `unamb_Q12` | sequential | S4 | 0.1495 | Add the canned tomatoes to the pot of tomato sauce and stir it, then add the salt to the |
| `unamb_I06` | instrumental | S3 | 0.1574 | Mix the cookie dough in the large mixing bowl with the whisk, then fold in the chocolate |
| `unamb_I05` | instrumental | S7 | 0.1634 | Wash the dirty mug from the counter and dry it with the paper towels, then wash the dirt |
| `unamb_Q11` | sequential | S3 | 0.1902 | Let the cookie dough rest and then roll it out with the rolling pin, then line the nonst |
| `unamb_P08` | parametric | S4 | 0.1977 | Put the frying pan of penne under the oven grill to brown the top, then grate more parme |
| `unamb_P13` | parametric | S1 | 0.2224 | Take four of the eggs and scramble them in the frying pan, then toast two slices of the  |

## Where the dead ambiguous items sit, by sub-type

| sub-type | caught 2/2 | of | rate |
|---|---|---|---|
| spatial | 10 | 17 | 59% |
| preconditional | 9 | 17 | 53% |
| referential | 7 | 17 | 41% |
| instrumental | 6 | 17 | 35% |
| parametric | 6 | 17 | 35% |
| sequential | 4 | 17 | 24% |

PARTIAL fit with the authoring rule, stated honestly. The rule predicts that object-centred
ambiguity is caught most and order-centred least. Spatial worst (59%) and sequential best (24%)
both fit. But preconditional at 53% is second worst and the rule does not predict that, and
referential sits mid-table at 41% when the rule puts it near the top.

So the rule explains the two ends and not the middle. Preconditional ambiguity is a MISSING step,
which on reflection is a candidate the generator does enumerate readily ("preheat the oven first"
is an obvious alternative next action), so it may belong on the object-like side after all. That
is a post-hoc reading and is not part of the pre-registered test.
