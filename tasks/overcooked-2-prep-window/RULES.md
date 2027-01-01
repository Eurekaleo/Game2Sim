# Rules and evidence

## Rules

This task studies the decision to start service in a kitchen that permits advance preparation. The original is Overcooked! 2, released in 2018. The reports below refer to its introductory sashimi service. Build numbers were unavailable. Sources checked 1 January 2027.

- [Steam player discussion](https://steamcommunity.com/app/728880/discussions/0/1735462352497179721/) (August 2018). Players describe the first-delivery trigger and the tactic of chopping ahead. This does not establish a rule for every stage.
- [TrueAchievements](https://www.trueachievements.com/a257111/a-grand-dining-experience-achievement) (August 2018). A separate player reports pre-cutting ingredients before service and advancing the delivered-meals achievement.
- [Steam achievement guide](https://steamcommunity.com/sharedfiles/filedetails/?id=1473402034) and TrueAchievements both identify a cumulative goal of 1,000 meals.
- [Two-player guide description](https://www.youtube.com/watch?v=JHRqJHRCHmk) (January 2024). Sliced fish and shrimp, clean plates and handoffs are part of the recipe. Only the description was consulted.
- [Official game page](https://store.steampowered.com/app/728880/Overcooked_2/) gives the publisher, recipe and multiplayer context.

## Kept, changed, left out

| Mechanic | Original | Here | Reason and origin |
|---|---|---|---|
| First correct meal | Starts service in the cited introduction | First accepted plate starts the clock once | Kept from Steam players and TrueAchievements |
| Preparation | Slice and plate the requested ingredient | One standard portion, three separated press contacts while supported on a board | Own choice. The work proxy separates preparation time from serving time without simulated fracture |
| Serving | Deliver a plated meal to a window | Release one portion onto one of five stationary clean plates at the pass | Own choice. The pass combines plating and transfer to the customer |
| Progress | One additional meal per delivery toward 1,000 | Five meals in one round, one credit each | Source count kept. A short repeated batch lets both schedules finish in under a minute without the service clock |
| Service deadline | Timed service after first delivery, exact historical duration unverified | 30 s after first delivery | Own choice calibrated on seeds 50–57. No sourced duration is rescaled. No other source timer is modeled |
| Invalid serving | A whole ingredient does not fulfill a sliced order | `uncut_delivery` ends the batch immediately | Own choice. A failed whole-portion submission consumes a finite serving opportunity and rules out that shortcut. No claim about original retry behavior |
| Waiting | Preparation before first service can continue | Episode cap at 120 s, including preparation | Own choice to bound idle policies |
| Other systems | More ingredients, ingredient queues, clean dishes, movement, scoring bonuses and star thresholds | One visible batch and one order type. The plates already lie at the pass | Left out to isolate preparation scheduling. No star or tip estimate is reported |

## Scoring, start, and end

At reset, all five unprocessed portions rest on separate boards and no plate has been credited. Each prepared portion deposited on an unused plate adds one meal to `source_score`, the **delivered-meals counter**. This measures progress on the cumulative game achievement. It does not estimate level coins. The benchmark score is the fraction of five meals served, in percent.

A portion and a plate can each score only once. Credit is final at the service event even though the rigid body remains on the plate. A previously credited plate cannot serve the next customer. A complete fifth delivery wins. Expiry at precisely the deadline takes precedence over a delivery at that instant. Timeouts distinguish `service_clock_expired` from `benchmark_timeout`. Invalid service is a failure without a timeout. Disabling `service_clock` retains all other rules. Disabling `require_cut` is solely the shortcut control.

## Detectors and units

All thresholds here are design choices in SI units. The simulation advances by 0.002 s. The cut detector requires 0.060 s of continuous press–portion and board–portion contact, followed by at least 0.080 s of separation to rearm. A transverse groove appears after each accepted stroke. It affects no contact geometry. A diagnostic lift requires touching both pads above a 45 mm center height for 40 ms. A lift does not itself award a meal.

Delivery requires 120 ms of direct plate contact, center within 12 mm of the plate center in the horizontal plane, translational speed below 0.020 m/s and no contact with the press, palm or either pad. The speed is the norm of the three linear velocity components. Angular velocity is unchecked, so a portion rotating in place can qualify. The square plate has a half-width of 45 mm, leaving clearance around the 44 by 48 mm portion. A portion that falls out of reach remains in the scene until timeout. No tool can write the detector state or set a portion pose.
