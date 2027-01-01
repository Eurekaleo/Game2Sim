"""Save actual overview and wrist-camera renders of the calibration scene."""
from pathlib import Path

from PIL import Image
import mujoco as mj

from env.trial import layout
from env.cell import Cell
from env.rules import Game
from env.finish import camera_model, show_frame


def main():
    directory = Path("media")
    directory.mkdir(exist_ok=True)
    cell = Cell(Game(), layout(50), .002)
    model = camera_model(cell.xml)
    data = mj.MjData(model)
    with mj.Renderer(model, 768, 1024) as camera:
        for name in ("kitchen", "wrist"):
            if name == "wrist":
                cell.prepare(0)
                cell.move("gripper", (*cell.boards[0], .095), .066)
            show_frame(model, data, cell.d.qpos, cell.game.strokes)
            camera.update_scene(data, camera=name)
            Image.fromarray(camera.render()).save(directory / f"{name}.png")


if __name__ == "__main__":
    main()
