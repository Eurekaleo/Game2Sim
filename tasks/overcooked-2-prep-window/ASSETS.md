# Assets and reuse

| File or folder | What it is | Made by | Source | License | Changes |
|---|---|---|---|---|---|
| `env/scene.py`, `env/finish.py` | Counter, press, gripper, portions, plates and surrounding kitchen props | Task implementation with Codex | Procedural MuJoCo geometry | Apache-2.0 | Original |
| `env/textures/american_walnut_veneer.png` | Board grain | Jenelle van Heerden | [Poly Haven](https://polyhaven.com/a/american_walnut_veneer) | CC0 | 1k diffuse JPG converted to PNG |
| `env/textures/granite_tile.png` | Work surface | Charlotte Baglioni | [Poly Haven](https://polyhaven.com/a/granite_tile) | CC0 | 1k diffuse JPG converted to PNG |
| `env/textures/wood_table_001.png` | Pass and cabinet wood | Dimitrios Savva and Rico Cilliers | [Poly Haven](https://polyhaven.com/a/wood_table_001) | CC0 | 1k diffuse JPG converted to PNG |
| `media/` | Two silent H.264 videos and two camera views | Task implementation with Codex | `render.py` on seed 0, `corner.py` on seed 50 | Apache-2.0 | Score and camera inset added to videos |
| `logs/` | One gzip JSON recording for each seed | Task implementation with Codex | Recorded by `env/cell.py` during winning trials | Apache-2.0 | Lossless compression |
| `results/` | Measurements, event traces and trial table | Task implementation with Codex | Local simulations, Game2Sim runner | Apache-2.0 | CSV and JSONL |

All assets are included. No additional asset downloads are needed. The [Poly Haven license](https://polyhaven.com/license) permits reuse under CC0. Invoke `run_trials.py` to build the scene from Python. The task includes no vendor CAD, game artwork, gameplay footage, logos, music, third-party code assets or font files. Robot specifications linked in NOTES.md informed the approximations. Optional movie rendering uses an installed font or Pillow's default. The simulation itself needs no renderer unless the camera is requested.

Each linked recording is a complete state log including its scene XML. The archive is part of the task folder. A public review requires the files to be reachable at a fixed commit. This working copy is local until released.
