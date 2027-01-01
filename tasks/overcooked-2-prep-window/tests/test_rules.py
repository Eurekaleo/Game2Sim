import unittest

from env.rules import CAP, GOAL, LIMIT, STROKES, Game
from policies import plans


def deliver(game, i, plate=None):
    for _ in range(STROKES):
        game.happen("stroke", i)
    game.happen("plate", i, plate=i if plate is None else plate)


class Ideal:
    """Use rough pilot motion times with perfect contact and no simulator."""

    count = GOAL

    def __init__(self, game):
        self.game = game

    def prepare(self, i):
        self.game.tick(4)
        for _ in range(STROKES):
            self.game.happen("stroke", i)

    def deliver(self, i):
        self.game.tick(5)
        self.game.happen("plate", i, plate=i)


class Rules(unittest.TestCase):
    def test_plans(self):
        for plan, off, last in (
            (plans.win, (), "batch_complete"),
            (plans.lose, (), "service_clock_expired"),
            (plans.lose, ("service_clock",), "batch_complete"),
            (plans.shortcut, (), "uncut_delivery"),
            (plans.shortcut, ("require_cut",), "batch_complete"),
        ):
            with self.subTest(plan=plan, off=off):
                game = Game(off)
                plan(Ideal(game))
                self.assertEqual(game.events[-1]["event"], last)

    def test_first_only_and_expiry_wins_ties(self):
        game = Game()
        game.tick(LIMIT + 1)
        self.assertFalse(game.over)
        deliver(game, 0)
        game.tick(LIMIT - .002)
        deliver(game, 1)
        self.assertEqual(game.remaining, .002)
        game.tick(.002)
        deliver(game, 2)
        self.assertEqual(game.score, 2)
        self.assertTrue(game.timed_out)

    def test_repeat(self):
        game = Game()
        deliver(game, 0)
        deliver(game, 0, 1)
        deliver(game, 1, 0)
        self.assertEqual(game.score, 1)

    def test_incomplete_portion(self):
        game = Game()
        for _ in range(STROKES - 1):
            game.happen("stroke", 0)
        game.happen("plate", 0, plate=0)
        self.assertTrue(game.over)
        self.assertFalse(game.timed_out)
        self.assertIsNone(game.first)
        self.assertEqual(game.score, 0)

    def test_cap_independent_of_service(self):
        game = Game(("service_clock",))
        game.tick(CAP)
        self.assertTrue(game.timed_out)
        self.assertEqual(game.events[-1]["event"], "benchmark_timeout")

    def test_unknown_rule(self):
        with self.assertRaises(ValueError):
            Game(("clock",))

    def test_fifth_meal_must_arrive_before_the_deadline(self):
        for elapsed, allowed in ((LIMIT - .002, True), (LIMIT, False), (LIMIT + .002, False)):
            with self.subTest(elapsed=elapsed):
                game = Game()
                for i in range(GOAL - 1):
                    deliver(game, i)
                game.tick(elapsed)
                deliver(game, GOAL - 1)
                self.assertEqual(game.completed, allowed)
                self.assertEqual(game.timed_out, not allowed)
                self.assertEqual(game.score, GOAL if allowed else GOAL - 1)
                last = "batch_complete" if allowed else "service_clock_expired"
                self.assertEqual(game.events[-1]["event"], last)

    def test_late_first_meal_does_not_extend_episode(self):
        game = Game()
        game.tick(CAP - 1)
        deliver(game, 0)
        game.tick(1)
        self.assertEqual(game.score, 1)
        self.assertTrue(game.timed_out)
        self.assertEqual(game.events[-1]["event"], "benchmark_timeout")
