"""Seeded scene, Game2Sim entry point, and tools for independent policies."""

from math import dist
import random

from env.rules import Game, GOAL
from policies import plans


def layout(seed):
    rng = random.Random(seed)

    def row(offset):
        return [((i - 2) * 0.105 + rng.randint(-3, 3) / 1000,
                 (offset + rng.randint(-30, 30)) / 1000) for i in range(GOAL)]

    return {"boards": row(95), "plates": row(-95)}


def describe(seed):
    start = layout(seed)
    boards, plates = start["boards"], start["plates"]
    problems = []
    for row in (boards, plates):
        if any(abs(x) > 0.25 or abs(y) > 0.25 for x, y in row):
            problems.append("outside reach")
        # Includes the open fingers. Both rails park beyond the opposite work row.
        if any(right[0] - left[0] < 0.096 for left, right in zip(row, row[1:])):
            problems.append("pitch too small")
    if min(y for _, y in boards) - max(y for _, y in plates) < 0.10:
        problems.append("rows overlap")
    return {"layout": start, "problems": problems,
            "transfer_m": round(sum(dist(b, p) for b, p in zip(boards, plates)), 4),
            "widest_m": round(max(dist(b, p) for b, p in zip(boards, plates)), 4)}


def run(plan, seed, rules_off=(), *, dt=0.002):
    from env.cell import Cell, Finished

    game = Game(rules_off)
    start = layout(seed)
    cell = Cell(game, start, dt)
    try:
        getattr(plans, plan)(Actions(cell))
        cell.wait(120)
    except Finished:
        pass
    finally:
        cell.close(plan, seed)
    return dict(completed=game.completed, timed_out=game.timed_out,
                seconds=game.seconds, source_score=game.score,
                benchmark_score=100 * game.score / GOAL, start=start,
                events=game.events, notes=game.events[-1]["event"])


class Actions:
    """Expose camera, joints, score and physical tools to policies."""

    def __init__(self, cell):
        self.move = cell.move
        self.wait = cell.wait
        self.observe = cell.observe
        self.prepare = cell.prepare
        self.deliver = cell.deliver
        self.count = GOAL
