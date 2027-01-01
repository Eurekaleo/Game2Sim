# [Proposal] Overcooked! 2 — when should two robots serve the first meal?

[Public proposal #41](https://github.com/primorLee/Game2Sim/issues/41) · This file records the current implementation.

## Task

- **Catalog** · Overcooked! 2 (`overcooked-2`), time pressure.
- **Part** · Preserve the peculiarity of a recipe introduction. Preparation is untimed until the first valid meal starts service. The task uses a new tabletop cell with five cutting boards and five plates at a pass.
- **Decision** · Prepare all five portions before serving the first, or serve each immediately. Both teams perform the same operations with identical servo limits. The challenge is to fit enough work inside the service window.
- **Scope** · One repeated order avoids a second decision about matching order types. Exclude ingredient retrieval, navigation, throw dynamics as a player tool, tipping and the star system. Test delivered-meal progress.
- **End** · The fifth acceptable meal wins. Attempting to serve a whole portion ends the trial unsuccessfully. Service expires 30 simulated seconds after the first meal. A separate 120 s cap catches idle policies.
- **Length and variation** · About 46 simulated seconds for a full batch. Seeds vary all ten station coordinates. Five distinct meals score independently. The three kinds of action are pressing, grasping and placing. Lifting belongs to the grasp.

Unlike [the two-robot cooking proposal](https://github.com/primorLee/Game2Sim/issues/35), both plans here are strictly sequential. There is no stove and no overlap between preparation and service. The independent decision is how much to prepare before triggering the clock.

## Rules and robot

- [Steam discussion of the first service](https://steamcommunity.com/app/728880/discussions/0/1735462352497179721/) and a [TrueAchievements guide](https://www.trueachievements.com/a257111/a-grand-dining-experience-achievement) independently describe the timer and advance preparation. A [two-player guide](https://www.youtube.com/watch?v=JHRqJHRCHmk) describes cutting and plating. The [Steam achievement guide](https://steamcommunity.com/sharedfiles/filedetails/?id=1473402034) corroborates the cumulative delivered-meals counter. Five meals and the 30 s service window are benchmark choices. Details and sources are in RULES.md.
- Two simplified XYZ gantries share one table. One operates a press. One operates a coupled two-finger gripper. Their travel, command speed and load are bounded using the igus DLE-RG-0001 and Robotiq 2F-85 specifications. This removes locomotion while retaining coordination of the two workstations.
- MuJoCo 3.3.7 with Python 3.12 on a Windows CPU. Headless trials need no GPU.
- Both camera views are available to the model, including the same wrist image used in the video inset. The 44° overview frames both gantries.

## Test plan

1. Prepare five before first service. Compare with preparing one at a time.
2. Disable only the service clock and replay the serial schedule.
3. Attempt uncut service. Disable only the cut requirement to confirm the shortcut can physically finish.
4. Run all four standard conditions on the same 16 seeds, plus seeded layout scans and timestep checks.

In an [exploratory sweep](results/batches.csv), preparing three at a time was sufficient on all three extra seeds, 806–808. Five is a reference strategy. Larger batches delay first service and leave fewer operations inside the timed window. Total untimed throughput on a given layout stayed constant.

All scene geometry, footage and traces come from this task, intended for Apache-2.0 distribution. The textures are three [Poly Haven CC0 maps](https://polyhaven.com/license). No game files are needed. See the [overview](media/kitchen.png) and the [wrist camera at the first cutting station](media/wrist.png).

## Team

- Candidate contact · @Eurekaleo. Human review and contribution details are pending. Codex assisted with the design, implementation, experiments and documentation.
- First video · Local prototype on 1 January 2027. Public release date pending.
- Maintainer input requested · Is the delivered-meal achievement metric suitable for this specific time-pressure task? Is the two-gantry abstraction acceptable?
