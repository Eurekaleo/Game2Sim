import unittest

from env.detect import Portion


class Sensors(unittest.TestCase):
    def setUp(self):
        self.p = Portion()

    def sense(self, contacts, position=(0, 0, .018), speed=0, dt=.02):
        return list(self.p.observe(dt, position, speed, contacts, [(0, 0), (.1, 0)]))

    def test_complete_press_and_separate(self):
        both = {"press", "board"}
        self.assertFalse(self.sense({"press"}, dt=1))
        self.assertFalse(self.sense(both, dt=.059))
        self.assertTrue(self.sense(both, dt=.001))
        self.assertFalse(self.sense(both, dt=.2))
        self.sense(set(), dt=.06)
        self.assertFalse(self.sense(both, dt=.1))
        self.sense(set(), dt=.08)
        self.assertTrue(self.sense(both, dt=.06))

    def test_moving_or_held_fails(self):
        for contacts, speed in (({0, "left"}, 0), ({0}, .02), ({"board"}, 0)):
            self.assertFalse(self.sense(contacts, speed=speed, dt=1))
        self.assertFalse(self.sense({0}, (.013, 0, .018), dt=1))
        self.assertFalse(self.sense({0}, dt=.08))
        self.assertFalse(self.sense({1}, (.1, 0, .018), dt=.04))
        self.assertEqual(self.sense({1}, (.1, 0, .018), dt=.08), [("plate", {"plate": 1})])

    def test_both_fingers_needed_for_lift(self):
        self.assertFalse(self.sense({"left"}, (0, 0, .06), dt=.05))
        self.assertFalse(self.sense({"left", "right"}, dt=.05))
        self.assertTrue(self.sense({"left", "right"}, (0, 0, .06), dt=.05))
