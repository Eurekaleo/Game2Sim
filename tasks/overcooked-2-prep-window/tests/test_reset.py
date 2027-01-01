import unittest
from importlib.util import find_spec

from env.rules import Game
from env.trial import describe, layout, run


class Layout(unittest.TestCase):
    def test_reach_and_variation(self):
        self.assertNotEqual(layout(50), layout(51))
        for seed in range(200, 360):
            self.assertFalse(describe(seed)["problems"])


@unittest.skipUnless(find_spec("mujoco"), "needs MuJoCo")
class Reset(unittest.TestCase):
    def test_stillness_and_reset(self):
        from env.cell import Cell
        import numpy as np

        a, b = [Cell(Game(), layout(50), .002) for _ in range(2)]
        np.testing.assert_array_equal(a.start_qpos, b.start_qpos)
        a.wait(60)
        self.assertFalse(a.game.events)
        self.assertEqual(a.game.score, 0)
        np.testing.assert_allclose(a.start_qpos, a.d.qpos, atol=.0001)

    def test_plate_stability_regression(self):
        trial = run("lose", 52, ("service_clock",))
        self.assertEqual(trial["source_score"], 5)
        self.assertEqual(sum(e["event"] == "lift" for e in trial["events"]), 5)

    def test_shortcut_really_carries_it(self):
        self.assertEqual(run("shortcut", 50)["notes"], "uncut_delivery")
        self.assertTrue(run("shortcut", 50, ("require_cut",))["completed"])
