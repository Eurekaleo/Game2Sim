# Assets and reuse

| File or folder | What it is | Made by | Source | License | Changes |
|---|---|---|---|---|---|
| `env/scene.py` | Table, press, gripper, food proxies and service plates | Task implementation with Codex | Procedural MuJoCo primitives | Apache-2.0 | Original |
| `media/` | Two silent H.264 videos from logged simulated motion | Task implementation with Codex | `render.py` and the seed 0 trials | Apache-2.0 | Score and camera inset added |
| `logs/` | One gzip JSON recording for each seed | Task implementation with Codex | Recorded by `env/cell.py` during winning trials | Apache-2.0 | Lossless compression |
| `results/` | Measurements, event traces and trial table | Task implementation with Codex | Local simulations, Game2Sim runner | Apache-2.0 | CSV and JSONL |

There are no external asset downloads. Invoke `run_trials.py` to build the scene from Python. The task includes no vendor CAD, game artwork, gameplay footage, logos, music, third-party code assets or font files. Robot specifications linked in NOTES.md informed the approximations. Optional movie rendering uses an installed font or Pillow's default. The simulation itself needs no renderer unless the camera is requested.

Each linked recording is a complete state log including its scene XML. The archive is part of the task folder. A public review requires the files to be reachable at a fixed commit. This working copy is local until released.
