"""Regenerate disjoint calibration and timestep comparisons from this directory."""
import csv
import sys
from pathlib import Path
from env.trial import Actions, Game, layout, run
from policies import plans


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


def batch_probe(seed, size, off):
    from env.cell import Cell, Finished

    game = Game(("service_clock",) if off else ())
    cell = Cell(game, layout(seed), .002)
    try:
        plans.serve(Actions(cell), size)
        cell.wait(120)
    except Finished:
        pass
    finally:
        cell.close(f"batch-{size}", seed)
    return [seed, size, int(off), game.first, game.seconds,
            round(game.seconds - game.first, 3), game.score, game.events[-1]["event"]]


def batches():
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(batch_probe, seed, size, off)
                for seed in range(806, 809) for size in range(1, 6) for off in (False, True)]
        rows = [job.result() for job in jobs]
    with Path("results/batches.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["seed", "batch", "clock_off", "first_meal_s", "finish_s",
                         "service_elapsed_s", "meals", "last_event"])
        writer.writerows(rows)


if __name__ == "__main__" and sys.argv[1:] == ["--batches"]:
    batches()
elif __name__ == "__main__":
    calibration()
    sensitivity()
