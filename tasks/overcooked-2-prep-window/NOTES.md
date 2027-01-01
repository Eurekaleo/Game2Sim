# Development notes

## The brief

The [proposal](PROPOSAL.md) describes the five-meal decision. Both reference schedules are serial. For each seed their identical physical moves are regrouped by a single batch size. No gripper movement overlaps press movement. There is no stove. The timed portion of each trace begins on first service. The preparatory portion has only a 120 s episode guard.

## Measurements of the robot

These are simulated proxies informed by the [igus DLE-RG-0001 specification](https://www.igus.com/product/dle-rg-0001?artnr=DLE-RG-0001) and [Robotiq 2F-85 specification](https://robotiq.com/products/adaptive-grippers). The thermal limits, backlash and screw drives of the commercial mechanisms are outside the model. The press and the contact parameters are design choices. The two gantries are fixed, and there is no wheelbase or turning circle to test.

| Measure | Robot result or setting | Reference |
|---|---|---|
| Travel | X/Y ±250 mm, tool Z 10–110 mm | igus 500 × 500 × 100 mm |
| Reach | Board and plate centers within ±213 mm X, ±125 mm Y. Both tools can park at ±219 mm Y. | 160 layout checks in [layouts.csv](results/layouts.csv) |
| Load | Follower stage carries a 1.00 kg gripper and one 0.075 kg portion. The press has a 0.43 kg tool. Each moving shaft adds 0.32 kg. | 2.5 kg gantry and 5 kg gripper payload limits |
| Grip | 20 N per jaw cap, pad friction coefficient 1.5, 60 N nominal tangential capacity at saturation versus 0.736 N weight | Robotiq force range starts at 20 N. Pad friction and contact model are own choices |
| Aperture | Commanded 66 mm open, 36 mm closed on a 44 mm block. Smallest sampled grasp span 43.43 mm with pad compliance. | 85 mm full stroke. No internal linkage simulation |
| Speed | 0.388 m/s press, 0.389 m/s gripper, 0.388 m/s loaded. Peak sampled span rate 0.130 m/s | igus 0.5 m/s and Robotiq 0.150 m/s maximum |
| Force | 24 N axis cap with gravity compensation on the vertical tooling. Commanded press face targets 1.5 mm below the free top | Own choice near the static load scale of 2.5 kg. No force calibration on real ingredients |
| Action times | Seed 50 first three press events at 1.574, 2.388 and 3.198 s. First accepted plate at 25.414 s for the batch plan | 2 ms physics, 20 Hz sampled poses |

## Timing and controls

[Development runs](results/pilots.csv) compare the two schedules without the service clock on disjoint seeds 50–57. All sixteen completed. From the first accepted plate to the fifth, batch preparation took 19.550–21.650 s and immediate service took 36.324–37.390 s. The 30 s limit lies inside this gap. It is a benchmark choice. The detector never reads the plan name. An independent 120 s upper bound lets a no-op policy terminate.

[Step sensitivity](results/sensitivity.csv) compares all conditions and the shortcut control with a 1 ms and a 2 ms step on development seed 50. Outcomes and meal counts agreed. Offsetting the grip from the food is possible with the lower-level interface. The reference tools assume nominal fixture locations, so no robustness to placement noise or perception errors is claimed.

## Failed, and why

- The first version ran the vertical shaft through the horizontal beam. The self-contact limited the initial 210 mm X stroke to less than 0.5 mm. The revised beam is offset 30 mm from the shaft, with a sled spanning the gap. Self-collisions remain enabled.
- The [round-plate pilot](results/pilots-round-plate.csv) lost two clock-free trials, seeds 52 and 55. At 37.5 s on seed 52 the fourth released portion jittered on a single cylinder contact and later drifted more than 12 mm. Square plates provide a box contact manifold. The detector thresholds were kept fixed. Both failed seeds now finish. The regression test replays seed 52.
- The first pass used plain geometry. The current cameras show a textured countertop, rounded plates, a press and gripper with separate guide rails, salmon portions, condiment bowls and utensils. Cuts appear as transverse grooves after actual contact. They do not fracture the rigid body. The patterned dishes and food have a 3 mm edge radius in the camera model and square collision bounds. Condiments, chopsticks, lighting and cabinets are visual details outside the operational stroke. The [overview](media/kitchen.png) and [wrist view](media/wrist.png) await review in the proposal.

## Reproduction details

The runner reports one row per condition and seed. Each trial writes its own complete gzip JSON recording in the ignored `recordings/` directory. The 16 declared winning logs and four further wins on seeds 500–503 are also included under `logs/`. The XML recreates the model. Each frame contains timestamps, joint coordinates and velocities, control targets, bodies, quaternions, camera transforms, contact geom pairs, grasped portion indices, readiness, score, service time and action. The frame's event count indexes the event stream. The final frame is recorded on exit. Raw simulation durations exclude the video hold.

From this task folder, use the following to regenerate both silent movies from the logs.

```sh
python -m pip install Pillow==13.0.0 imageio-ffmpeg==0.8.2
python corner.py
python ../../skills/game2sim/scripts/run_trials.py . --replay --seeds 0 --only win,lose
python render.py win
python render.py lose
```

To regenerate the development measurements, call `python diagnostics.py`. The earlier round-plate pilot is a historical record. Its physics configuration is superseded. The 160-layout scan can be repeated from the repository root with `python skills/game2sim/scripts/scan_layouts.py tasks/overcooked-2-prep-window --seeds 200-359`.

## Local replay

Code a48b03c generated the 68-row trial table in 4829937. A fresh clone at 4829937 used a separate Python 3.12 environment with the two declared packages and their dependencies. Four shares of 17 trials reproduced all numbers and event traces on the same Windows machine. The no-op policy reached the 120 s guard at zero score. The archive check validated first delivery and timeout classification in 68 traces, plus 18,593 samples across 20 winning recordings.

An earlier 42° overview clipped the top of the press shaft by about 3.4 pixels at 720p. On seed 806 the revised 44° overview kept all 39 moving robot geometry bounds inside the frame across 790 samples of the serial schedule. The framing test checks image boundaries only. Some objects may still hide each other. The model receives both the overhead view and the same wrist camera that appears in the video inset.

An exploratory [batch-size sweep](results/batches.csv) on seeds 806–808 varied the repeated batch size from one to five with the service clock enabled and disabled. Run `python diagnostics.py --batches` in this folder to repeat the 30 comparisons. Sizes one and two timed out on all three seeds. Sizes three, four and five each completed all three. The untimed totals for a given layout were equal across all sizes. Preparing more portions before first service shifts work outside the service window. It does not raise throughput. This small sweep does not establish a universal minimum batch size.

The seed 0 movies were rendered from those trial logs and sampled at 24 points each for inspection. Remaining limitations include a stylized rigid food proxy, manually selected reflectance, and no physical displacement caused by decorative kitchen props. Geometry at the grasp surfaces is common to the camera and the simulation except for the small edge bevels and the drawn marks.

## Open

[Proposal #41](https://github.com/primorLee/Game2Sim/issues/41) is public. Human verification of the source interpretation, clock calibration, simplified mechanism and release terms is pending. The reviewer should judge whether the cumulative delivered-meals goal captures this time-pressure question. Independent reproduction on another operating system and a gameplay comparison remain open.
