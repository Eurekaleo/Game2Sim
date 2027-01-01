"""Contact tests. No dependency on MuJoCo or a plan name."""

from math import hypot


class Held:
    """Emit one edge per continuous hold. Require separation to reset."""

    def __init__(self, duration, rearm=0.05):
        self.duration, self.rearm = duration, rearm
        self.on = False
        self.pending = 0.0

    def step(self, dt, valid):
        if self.on == bool(valid):
            self.pending = 0.0
            return False
        self.pending += dt
        if self.pending + 1e-9 < (self.rearm if self.on else self.duration):
            return False
        self.pending = 0.0
        self.on = not self.on
        return self.on


class Portion:
    def __init__(self):
        self.cut = Held(0.06, 0.08)
        self.lift = Held(0.04)
        self.plate = Held(0.12)
        self.last_plate = None

    def observe(self, dt, pos, speed, touches, plates):
        """A press needs the board underneath. A delivery needs a plate and release."""
        x, y, z = pos
        if self.cut.step(dt, "press" in touches and "board" in touches):
            yield "stroke", {}
        if self.lift.step(dt, z > 0.045 and {"left", "right"} <= touches):
            yield "lift", {"height_m": round(float(z), 4)}
        plate = next((j for j, (px, py) in enumerate(plates)
                      if j in touches and hypot(x - px, y - py) <= 0.012), None)
        if plate != self.last_plate:
            self.plate = Held(0.12)
            self.last_plate = plate
        stable = (plate is not None and speed < 0.02
                  and not touches.intersection({"left", "right", "press", "palm"}))
        if self.plate.step(dt, stable):
            yield "plate", {"plate": plate}
