"""Make a silent 720p movie from the state log without rerunning the policy."""
import argparse
import gzip
import json
from pathlib import Path

import imageio_ffmpeg as ff
import mujoco as mj
from PIL import Image, ImageDraw, ImageFont

from env.scene import indicate_cuts
from env.rules import GOAL, LIMIT, STROKES


def typeface(size):
    for font in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(font, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def movie(plan, seed, seconds=None):
    record = Path("recordings") / f"{plan}-{seed}-normal-2ms.json.gz"
    with gzip.open(record, "rt", encoding="utf-8") as f:
        log = json.load(f)
    model = mj.MjModel.from_xml_string(log["xml"])
    data = mj.MjData(model)
    small, medium, large = map(typeface, (18, 23, 36))
    path = Path("media") / (f"{plan}-{seed}.mp4" if seconds is None else "test.mp4")
    path.parent.mkdir(exist_ok=True)
    out = ff.write_frames(str(path), (1280, 720), fps=20, codec="libx264",
                          quality=None, output_params=["-crf", "20", "-movflags", "+faststart"])
    out.send(None)
    ink, paper, mint, ice, gold = "#102332", "#eff7f8", "#58ddbd", "#9bb2bc", "#ffbc61"
    try:
        with mj.Renderer(model, 720, 960) as wide, mj.Renderer(model, 210, 280) as hand:
            for frame in log["frames"]:
                if seconds and frame["t"] >= seconds:
                    break
                data.qpos[:] = frame["joints"]
                mj.mj_forward(model, data)
                indicate_cuts(model, frame["cut"])
                wide.update_scene(data, camera="kitchen")
                hand.update_scene(data, camera="wrist")
                picture = Image.new("RGB", (1280, 720), ink)
                picture.paste(Image.fromarray(wide.render()), (0, 0))
                picture.paste(Image.fromarray(hand.render()), (980, 474))
                draw = ImageDraw.Draw(picture)

                def label(x, y, line, color=paper, font=small):
                    draw.text((x, y), line, font=font, fill=color)

                label(981, 22, "PREP WINDOW", mint, medium)
                label(981, 60, f"{plan.upper()}    /    seed {seed}    /    1x", ice)
                draw.line((981, 94, 1259, 94), fill="#2c4758", width=2)
                label(981, 113, "MEALS SERVED", ice)
                label(981, 139, f'{frame["served"]}  /  {GOAL}', paper, large)
                left = frame["remaining"]
                label(981, 206, "SERVICE CLOCK", ice)
                label(981, 233, "Waiting" if left is None else f"{left:05.2f} s",
                      gold if left is None or left < 5 else mint, large)
                for i, count in enumerate(frame["cut"]):
                    x = 981 + 57 * i
                    draw.rounded_rectangle((x, 302, x+47, 309), 3, fill="#334855")
                    if count:
                        draw.rounded_rectangle((x, 302, x+47 * count / STROKES, 309), 3, fill=mint)
                label(981, 324, f'Prepared  {frame["cut"].count(STROKES)} of {GOAL}', ice)
                label(981, 364, frame["action"], paper, medium)
                label(981, 442, "GRIPPER CAMERA", gold)
                label(981, 691, f'Elapsed  {frame["t"]:.2f} s', ice)
                final = frame["events"] == len(log["events"])
                if final:
                    draw.rectangle((0, 628, 960, 720), fill=ink)
                    result = "Service complete" if frame["served"] == GOAL else "Service clock expired"
                    label(38, 651, result, mint if frame["served"] == GOAL else gold, large)
                raw = picture.tobytes()
                out.send(raw)
                if final:
                    for _ in range(30):
                        out.send(raw)
                    break
    finally:
        out.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("plan", choices=("win", "lose"))
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--seconds", type=float)
    args = parser.parse_args()
    movie(args.plan, args.seed, args.seconds)
