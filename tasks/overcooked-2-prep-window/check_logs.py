"""Check the packaged recordings against their trial rows without a simulator."""
import csv
import gzip
import json
from pathlib import Path
from xml.etree import ElementTree as ET

from env.rules import LIMIT


def check_clock(row):
    events = [json.loads(line) for line in Path(row["trace_ref"]).read_text().splitlines()]
    starts = [e for e in events if e["event"] == "first_meal"]
    deliveries = [e for e in events if e["event"] == "served"]
    if len(starts) != int(bool(deliveries)) or (starts and starts[0]["t"] != deliveries[0]["t"]):
        raise ValueError(f"Invalid first service in {row['trace_ref']}")
    last = events[-1]["event"]
    if (int(row["timed_out"]) == 1) != (last in {"service_clock_expired", "benchmark_timeout"}):
        raise ValueError(f"Incorrect timeout classification in {row['trace_ref']}")
    if last == "service_clock_expired":
        if not starts or abs(float(row["seconds"])-starts[0]["t"]-LIMIT) > 1e-6:
            raise ValueError(f"Expiry mismatch in {row['trace_ref']}")
    if int(row["completed"]) and starts[0]["service_s"] is not None:
        if float(row["seconds"]) >= starts[0]["t"] + LIMIT - 1e-6:
            raise ValueError(f"Late service credited in {row['trace_ref']}")


def inspect(seed, row):
    path = Path("logs") / f"win-{seed}-normal-2ms.json.gz"
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        record = json.load(stream)
    events = [json.loads(line) for line in Path(row["trace_ref"]).read_text().splitlines()]
    frames = record["frames"]
    cameras = {c.get("name"): float(c.get("fovy"))
               for c in ET.fromstring(record["xml"]).iter("camera")}
    if cameras != {"kitchen": 44.0, "wrist": 61.0}:
        raise ValueError(f"{path} has unexpected camera settings: {cameras}")
    if record["events"] != events or record["seed"] != seed or record["plan"] != "win":
        raise ValueError(f"{path} does not match the winning trace")
    if frames[0]["t"] != 0 or frames[-1]["t"] != float(row["seconds"]):
        raise ValueError(f"{path} does not cover the whole trial")
    fields = {"joints", "velocity", "targets", "bodies", "quat", "cameras",
              "rotation", "contacts", "grasped", "action", "served", "events"}
    previous = 0
    first = next(e["t"] for e in events if e["event"] == "first_meal")
    for frame in frames:
        if not fields <= frame.keys() or not 0 <= frame["t"] - previous <= .050001:
            raise ValueError(f"{path} incomplete at {frame['t']}")
        previous = frame["t"]
        expected = events[frame["events"] - 1]["score"] if frame["events"] else 0
        if frame["served"] != expected:
            raise ValueError(f"{path} score mismatch at {previous}")
        clock = None if previous < first else round(first + LIMIT - previous, 6)
        if frame["remaining"] != clock or len(frame["cameras"]) != 2:
            raise ValueError(f"{path} clock or camera mismatch at {previous}")
    for name, count in (("stroke", 15), ("lift", 5), ("served", 5)):
        if sum(e["event"] == name for e in events) != count:
            raise ValueError(f"{path} unexpected {name} count")
    if events[-1]["event"] != "batch_complete" or frames[-1]["served"] != 5:
        raise ValueError(f"{path} incomplete meal batch")
    return len(frames)


if __name__ == "__main__":
    with Path("results/trials.csv").open(encoding="utf-8") as stream:
        trials = list(csv.DictReader(stream))
    for row in trials:
        check_clock(row)
    print(f"Validated first delivery and timeout classification in {len(trials)} trials.")
    rows = {int(r["seed"]): r for r in trials if r["condition"] == "win"}
    declared = set(json.loads(Path("task.json").read_text())["seeds"])
    seeds = sorted(declared | rows.keys())
    samples = sum(inspect(seed, rows[seed]) for seed in seeds)
    print(f"Validated {samples} frames in {len(seeds)} winning recordings.")
