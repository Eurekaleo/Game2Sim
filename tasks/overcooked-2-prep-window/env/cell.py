"""Bounded position servos and physical sensing for the two gantries."""
import json
import math
from pathlib import Path
import re

import mujoco as mj

from env.detect import Portion
from env.rules import GOAL, STROKES
from env.scene import model_xml


class Finished(Exception):
    """Signal a terminal state even halfway through an action."""


class Cell:
    def __init__(self, game, layout, dt):
        self.game, self.layout, self.dt = game, layout, dt
        self.boards, self.plates = layout["boards"], layout["plates"]
        self.xml = model_xml(layout, dt)
        self.m = m = mj.MjModel.from_xml_string(self.xml)
        self.d = d = mj.MjData(m)
        d.ctrl[:] = [0, .219, .095, 0, -.219, .095, .033, .033]
        self.food = {m.geom(f"food{i}").id: i for i in range(GOAL)}
        self.tags = {m.geom(name).id: name for name in ("press", "left", "right", "palm")}
        for i in range(GOAL):
            self.tags[m.geom(f"board{i}").id] = "board"
            self.tags[m.geom(f"dish{i}").id] = i
        self.detectors = [Portion() for _ in self.food]
        self.step = 0
        self.frames = []
        self.renderer = None
        self.wrist = None
        self.action = "reset"
        mj.mj_step(m, d, nstep=round(.3 / dt))
        self.pose = mj.MjData(m)
        self.start_qpos = d.qpos.copy()
        self._record()

    def _record(self):
        d, g = self.d, self.game
        # Bodies, joints and camera transforms refer to the same post-step pose.
        snap = self.pose
        snap.qpos[:] = d.qpos
        mj.mj_forward(self.m, snap)
        contacts = snap.contact.geom.tolist()
        gripped = [i for geom, i in self.food.items()
                   if all(any(geom in pair and self.m.geom(name).id in pair for pair in contacts)
                          for name in ("left", "right"))]
        self.frames.append(dict(t=g.seconds, joints=d.qpos.tolist(), velocity=d.qvel.tolist(),
                                targets=d.ctrl.tolist(), bodies=snap.xpos.tolist(), quat=snap.xquat.tolist(),
                                cameras=snap.cam_xpos.tolist(), rotation=snap.cam_xmat.tolist(),
                                contacts=contacts, grasped=gripped, action=self.action, served=g.score,
                                cut=g.strokes.copy(), remaining=g.remaining, events=len(g.events)))

    def close(self, plan, seed):
        import gzip
        if self.wrist:
            self.wrist.close()
        if self.renderer:
            self.renderer.close()
        self._record()
        folder = Path(__file__).resolve().parents[1] / "recordings"
        folder.mkdir(exist_ok=True)
        suffix = "-".join(sorted(self.game.off)) or "normal"
        tag = re.sub(r"[^a-zA-Z0-9_-]", "_", str(plan))
        path = folder / f"{tag}-{int(seed)}-{suffix}-{round(self.dt * 1000)}ms.json.gz"
        data = {"plan": plan, "seed": seed, "xml": self.xml, "frames": self.frames,
                "events": self.game.events, "off": sorted(self.game.off)}
        with gzip.open(path, "wt", encoding="utf-8", compresslevel=2) as f:
            f.write(json.dumps(data, separators=(",", ":")))

    def _advance(self):
        dt, d, game = self.dt, self.d, self.game
        mj.mj_step(self.m, d)
        game.tick(dt)
        touches = [set() for _ in self.food]
        for a, b in d.contact.geom.tolist():
            if a in self.food:
                touches[self.food[a]].add(self.tags.get(b))
            if b in self.food:
                touches[self.food[b]].add(self.tags.get(a))
        for i, detector in enumerate(self.detectors):
            pos = d.qpos[7 * i:7 * i + 3]
            speed = math.hypot(*d.qvel[6 * i:6 * i + 3])
            for event, facts in detector.observe(dt, pos, speed, touches[i], self.plates):
                game.happen(event, i, **facts)
        self.step += 1
        if self.step % round(.05 / dt) == 0:
            self._record()
        if game.over:
            raise Finished

    def wait(self, seconds):
        for _ in range(round(seconds / self.dt)):
            self._advance()

    def move(self, tool, xyz, opening=None):
        """Actuate the press or the gripper in m, optionally set total jaw span."""
        if tool not in ("press", "gripper"):
            raise ValueError("unknown tool")
        x, y, z = xyz
        if not (abs(x) <= .25 and abs(y) <= .25 and .01 <= z <= .11):
            raise ValueError("out of reach")
        dest = self.d.ctrl.copy()
        base = 0 if tool == "press" else 3
        dest[base:base+3] = xyz
        if opening is not None:
            if tool != "gripper" or not .001 <= opening <= .085:
                raise ValueError("invalid jaw command")
            dest[-2:] = opening * .5
        begin = self.d.ctrl.copy()
        delta = dest - begin
        travel = math.dist(xyz, begin[base:base+3])
        # Quintic interpolation gives peak speed 1.875*distance/duration.
        duration = max(.04, travel * 1.875 / .39, math.sqrt(travel * 5.78 / 3.0),
                       abs(delta[-1]) * 1.875 / .065)
        count = math.ceil(duration / self.dt)
        for i in range(1, count + 1):
            u = i / count
            self.d.ctrl[:] = begin + delta * (u ** 3 * (10 + u * (-15 + 6*u)))
            self._advance()
        self.wait(.08)

    def prepare(self, index):
        x, y = self.boards[index]
        self.action = f"Press  /  station {index+1}"
        self.move("press", (x, y, .095))
        for _ in range(STROKES):
            self.move("press", (x, y, .0345))
            self.wait(.09)
            self.move("press", (x, y, .075))
        self.move("press", (x, .219, .095))

    def deliver(self, index):
        x, y = self.boards[index]
        px, py = self.plates[index]
        self.action = f"Grip  /  station {index+1}"
        self.move("gripper", (x, y, .095), .066)
        self.move("gripper", (x, y, .018))
        self.move("gripper", (x, y, .018), .036)
        self.action = f"Carry  /  station {index+1}"
        self.move("gripper", (x, y, .095))
        self.move("gripper", (px, py, .095))
        self.move("gripper", (px, py, .019))
        self.action = f"Release  /  station {index+1}"
        self.move("gripper", (px, py, .019), .066)
        self.wait(.18)
        self.move("gripper", (px, py, .095))

    def observe(self):
        """Read both movie cameras at the same pose, encoders and order display."""
        from env.finish import camera_model, show_frame
        if self.renderer is None:
            self.visual = camera_model(self.xml)
            self.picture = mj.MjData(self.visual)
            self.renderer = mj.Renderer(self.visual, height=480, width=640, max_geom=2000)
            self.wrist = mj.Renderer(self.visual, height=210, width=280)
        show_frame(self.visual, self.picture, self.d.qpos, self.game.strokes)
        self.renderer.update_scene(self.picture, camera="kitchen")
        self.wrist.update_scene(self.picture, camera="wrist")
        return {"rgb": self.renderer.render(), "wrist_rgb": self.wrist.render(),
                "gantries": self.d.qpos[-8:].copy(),
                "served": self.game.score, "clock": self.game.remaining,
                "goal": GOAL}
