# A five-meal preparation window in Overcooked! 2

A press prepares five portions and a gripper carries them onto clean plates. The first acceptable meal starts a 30-second service window. Waiting to serve that first dish can make the entire batch feasible.

[Kitchen overview](media/kitchen.png) · [View through the gripper camera](media/wrist.png)

## Task

- Task ID: `overcooked-2-prep-window`. [Proposal #41](https://github.com/primorLee/Game2Sim/issues/41) · [Design notes](PROPOSAL.md)
- Candidate contact: @Eurekaleo. Human authors, contributions and verification are pending. See the work record below.
- Ability: time pressure. Both plans are sequential. A single batch-size parameter chooses how many portions to prepare before serving. The [other proposed kitchen](https://github.com/primorLee/Game2Sim/issues/35) studies parallel cooking under an order deadline. Here no orders simmer and no work overlaps.
- A winning trial serves **five distinct meals** with **three action kinds**. The press makes 15 strokes. The gripper performs five grasps and five stable placements. Each grasp includes closing the pads and lifting. The [rules](RULES.md) use a delivered-meals achievement counter and a separate normalized score.

## Environment

MuJoCo 3.3.7 on Python 3.12. CPU simulation, optional OpenGL for images. Two fixed XYZ stages approximate igus DLE-RG-0001 travel and speed. The press handles cutting and the second stage carries a simplified Robotiq 2F-85. Fixed stages isolate scheduling from navigation. Portions are free rigid bodies. Press contact advances readiness by one step. They cannot fracture, deform or spill. Plates are fixed in the service pass. There is no customer AI, dishwashing, navigation or cooking heat.

The seed moves all boards and plates within the [measured workspace](NOTES.md). Seeds 50–57 are for calibration, 200–359 for layout scans and 0–15 for the reported plans. Four further seeds, 500–503, test the winning plan on previously unseen layouts. No training was done. Reserve 1000–1999 for future training. Model inference pauses simulation time.

**Policy contract.** Add a function `def my_plan(robot):` to `policies/plans.py`. It calls tools and returns nothing. `robot.observe()` returns synchronized `rgb` (480 × 640 overhead, 44° vertical field of view) and `wrist_rgb` (210 × 280, 61°). The latter uses the same camera and resolution as the video inset. Both are RGB uint8 arrays. Other fields are `gantries` in metres (press y/x/z, gripper y/x/z and two half apertures), `served`, `goal` and `clock` in seconds or `None` before service. The portions gain a crosswise cut with each accepted press. The ordered stations are numbered 0 to 4 from the left. No seed, object coordinates or grasp flag are sent to the model.

The same tools are available to scripts and models. `robot.prepare(i)` and `robot.deliver(i)` target calibrated fixture coordinates, never the live object pose. They can miss displaced portions and return no contact signal. `robot.move("press", (x,y,z))` or `robot.move("gripper", (x,y,z), opening)` commands a finite motion in metres. X and Y range from −0.25 to 0.25, Z from 0.01 to 0.11, and optional full aperture from 0.001 to 0.085. Commands interpolate at 500 Hz. `robot.wait(seconds)` lets physics continue. The trial ends on a terminal event or idles to a cap when a plan returns early.

## Run it

From the repository root in a clean Python 3.12 environment:

```sh
python -m pip install -r tasks/overcooked-2-prep-window/env/requirements.txt
python skills/game2sim/scripts/run_trials.py tasks/overcooked-2-prep-window --try nothing
python skills/game2sim/scripts/run_trials.py tasks/overcooked-2-prep-window --replay --only win --seeds 0
python skills/game2sim/scripts/run_trials.py tasks/overcooked-2-prep-window --try shortcut --off require_cut
python skills/game2sim/scripts/run_trials.py tasks/overcooked-2-prep-window --replay --endings
python skills/game2sim/scripts/check_task.py tasks/overcooked-2-prep-window --strict
```

Use `--try my_plan` with the runner for a custom policy. From the task directory, `python check_logs.py` verifies all winning recordings against their traces without a simulator. [NOTES.md](NOTES.md) includes calibration, timing sensitivity and movie regeneration.

## Results

<!-- results -->
| Condition | Plan | Completed | Timeouts | Mean time (s) | Mean score of the game | Mean benchmark score |
|---|---|---|---|---|---|---|
| Winning plan | `win` | 16/16 | 0 | 46.38 | 5 | 100 |
| Losing plan | `lose` | 0/16 | 16 | 39.52 | 4 | 80 |
| Losing plan, tested rule off | `lose` | 16/16 | 0 | 46.38 | 5 | 100 |
| Shortcut | `shortcut` | 0/16 | 0 | 5.09 | 0 | 0 |
| Winning plan, new seeds | `win` | 4/4 | 0 | 46.52 | 5 | 100 |
<!-- /results -->

The winning plan delays the start of service. The same amount of work takes the same total time on a given layout when the service clock is off. A [separate sweep](results/batches.csv) found that preparing three portions before first service was also sufficient on seeds 806–808. Preparing all five is one feasible schedule.

- Videos: [Win](media/win-0.mp4) and [loss](media/lose-0.mp4) on seed 0 at 1×. The last frame holds for 1.5 s. [Winning recordings](logs/) are included for every seed.
- Evidence covers local simulation. Game rules come from published player accounts. Neither plan was tested in the commercial game, on hardware or with a learned model. No claim of equal difficulty.
- The checker and replay are local. Independent review and GitHub CI are pending.

## Work record

Codex drafted this prototype, researched sources, implemented the environment, tested the scripts and rendered the videos. No human verification or time estimate is claimed. Before submission, the responsible person must inspect the results, confirm their contribution and distribution terms, and record their time. No assistance from the project leads is claimed. [Notes](NOTES.md) record two failed mechanical designs and the fixes.
