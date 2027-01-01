"""The score counts meals delivered, as in the cumulative game achievement."""

NUMBERS = {
    "goal": (1000, 5, "meals", "TrueAchievements, reduced to one batch"),
    "start_on": (1, 1, "meal", "Steam and TrueAchievements"),
    "service": (None, 30, "s", "own choice, see NOTES.md for calibration"),
    "safety": (None, 120, "s", "own choice, wall against idle policies"),
    "strokes": (None, 3, "presses", "own choice, surrogate for chopping"),
}
RULES = {
    "service_clock": "Limit service time from the first correct delivery.",
    "require_cut": "A whole portion cannot fill an order.",
}
GOAL = NUMBERS["goal"][1]
STROKES = NUMBERS["strokes"][1]
LIMIT = NUMBERS["service"][1]
CAP = NUMBERS["safety"][1]


class Game:
    def __init__(self, off=()):
        self.off = set(off)
        if self.off - RULES.keys():
            raise ValueError(f"Unknown rules: {sorted(self.off - RULES.keys())}")
        self.seconds = 0.0
        self.first = None
        self.strokes = [0] * GOAL
        self.used = set()
        self.occupied = set()
        self.completed = self.over = self.timed_out = False
        self.events = []

    @property
    def score(self):
        return len(self.used)

    @property
    def remaining(self):
        if "service_clock" in self.off or self.first is None:
            return None
        return max(0, round(self.first + LIMIT - self.seconds, 6))

    def tell(self, event, **facts):
        self.events.append({"t": round(self.seconds, 4), "event": event,
                            "score": self.score, **facts})

    def happen(self, event, item, **facts):
        if self.over or item in self.used:
            return
        if event == "stroke":
            if self.strokes[item] < STROKES:
                self.strokes[item] += 1
                self.tell(event, item=item, count=self.strokes[item], **facts)
        elif event == "plate":
            plate = facts["plate"]
            if plate in self.occupied:
                return
            if self.strokes[item] < STROKES and "require_cut" not in self.off:
                self.tell("uncut_delivery", item=item, reason="portion still whole", **facts)
                self.over = True
                return
            self.used.add(item)
            self.occupied.add(plate)
            self.tell("served", item=item, **facts)
            if self.first is None:
                self.first = self.seconds
                self.tell("first_meal", service_s=self.remaining)
            if self.score == GOAL:
                self.completed = self.over = True
                self.tell("batch_complete")
        else:
            self.tell(event, item=item, **facts)

    def tick(self, dt):
        if self.over:
            return
        self.seconds = round(self.seconds + dt, 8)
        if self.remaining == 0:
            self.timed_out = self.over = True
            self.tell("service_clock_expired", reason="service window closed")
        elif self.seconds >= CAP:
            self.timed_out = self.over = True
            self.tell("benchmark_timeout", reason="episode cap reached")
