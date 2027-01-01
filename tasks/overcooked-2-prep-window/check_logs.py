"""Check the packaged recordings against their trial rows without a simulator."""
import csv
import gzip
import json
from pathlib import Path


def inspect(seed, row):
    path = Path("logs") / f"win-{seed}-normal-2ms.json.gz"
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        record = json.load(stream)
    events = [json.loads(line) for line in Path(row["trace_ref"]).read_text().splitlines()]
    frames = record["frames"]
    if record["events"] != events or record["seed"] != seed or record["plan"] != "win":
        raise ValueError(f"{path} does not match the winning trace")
    if frames[0]["t"] != 0 or frames[-1]["t"] != float(row["seconds"]):
        raise ValueError(f"{path} does not cover the whole trial")
    fields = {"joints", "velocity", "targets", "bodies", "quat", "cameras",
              "rotation", "contacts", "grasped", "action", "served", "events"}
    previous = 0
    for frame in frames:
        if not fields <= frame.keys() or not 0 <= frame["t"] - previous <= .050001:
            raise ValueError(f"{path} incomplete at {frame['t']}")
        previous = frame["t"]
        expected = events[frame["events"] - 1]["score"] if frame["events"] else 0
        if frame["served"] != expected:
            raise ValueError(f"{path} score mismatch at {previous}")
    for name, count in (("stroke", 15), ("lift", 5), ("served", 5)):
        if sum(e["event"] == name for e in events) != count:
            raise ValueError(f"{path} unexpected {name} count")
    if events[-1]["event"] != "batch_complete" or frames[-1]["served"] != 5:
        raise ValueError(f"{path} incomplete meal batch")
    return len(frames)


if __name__ == "__main__":
    with Path("results/trials.csv").open(encoding="utf-8") as stream:
        rows = {int(r["seed"]): r for r in csv.DictReader(stream) if r["condition"] == "win"}
    declared = set(json.loads(Path("task.json").read_text())["seeds"])
    seeds = sorted(declared | rows.keys())
    samples = sum(inspect(seed, rows[seed]) for seed in seeds)
    print(f"Validated {samples} frames in {len(seeds)} winning recordings.")
