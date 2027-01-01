"""Regenerate disjoint calibration and timestep comparisons from this directory."""
import csv
from pathlib import Path
from env.trial import run


def calibration():
    with Path("results/pilots.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["plan", "seed", "score", "first_meal_s", "finish_s", "service_elapsed_s"])
        for plan in ("win", "lose"):
            for seed in range(50, 58):
                trial = run(plan, seed, ("service_clock",))
                first = next(e["t"] for e in trial["events"] if e["event"] == "first_meal")
                writer.writerow([plan, seed, trial["source_score"], first, trial["seconds"],
                                 round(trial["seconds"] - first, 3)])


def sensitivity():
    variants = [("win", ()), ("lose", ()), ("lose", ("service_clock",)),
                ("shortcut", ()), ("shortcut", ("require_cut",))]
    with Path("results/sensitivity.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["plan", "off", "dt_ms", "seed", "score", "end_s", "event"])
        for dt in (.001, .002):
            for plan, off in variants:
                trial = run(plan, 50, off, dt=dt)
                writer.writerow([plan, ",".join(off), round(dt * 1000), 50,
                                 trial["source_score"], trial["seconds"], trial["notes"]])


if __name__ == "__main__":
    calibration()
    sensitivity()
