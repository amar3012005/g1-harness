"""From raw sensor numbers to sentences.  A language model cannot act on ten readings a second, but it can act on 'one finger went empty while I lifted'.
Three layers: Sample (numbers now), Event (what changed, whose business it is), and pictures only when the words do not explain it.
Everything here is felt by the robot itself; the true places in the simulator never come in."""
from dataclasses import dataclass, field, asdict

HOLD = .9          # sum of the finger loads (Nm) above which something is in the hand
FINGER = .3        # a finger below this feels nothing
FULL = 1.          # closing command above which the fingers should be on the part
THUMB = -1.        # the last thumb joint: less bent than this and the part is only between the fingertips (measured on the filter)


@dataclass
class Sample:
    t: float
    loads: list                      # 7 finger joints: 3 thumb, 2 + 2 fingers
    angles: list
    closed: float                    # closing command 0 .. 1.3
    hand: list                       # x, y, z (m), felt
    hand_lean: float = 0.            # deg away from upright
    body_lean: float = 0.            # deg
    speed: float = 0.                # commanded walking speed
    move: str = ""                   # what the skill is doing
    goal: list | None = None         # where the hand should end up in this move
    settled: bool = False            # the move is over


@dataclass
class Event:
    t: float
    owner: str
    kind: str
    text: str
    bad: bool = True
    facts: dict = field(default_factory=dict)
    def __str__(self): return "%6.1f s  [%s] %s" % (self.t, self.owner, self.text)


def snapshot(s):
    """the state now, in one line"""
    return "hand at %.2f %.2f %.2f m, leaning %.0f deg; finger loads thumb %.1f, first %.1f, second %.1f; closing command %.1f; body leaning %.0f deg; doing: %s" % (*s.hand, s.hand_lean, max(s.loads[:3]), max(s.loads[3:5]), max(s.loads[5:]), s.closed, s.body_lean, s.move or "nothing")


class Watcher:
    """feed() it samples in order; it says what changed"""
    def __init__(self): self.events = []; self.last = None; self.held = False; self.top = 0.; self.on = {}; self.start = None; self.far = 0.; self.close_since = None

    def _say(self, s, owner, kind, text, bad=True, **facts): e = Event(round(s.t, 2), owner, kind, text, bad, facts); self.events.append(e); return e

    def _once(self, s, key, true, *a, clear=None, **k):
        """tell it when it begins, not ten times a second"""
        if true and not self.on.get(key): self.on[key] = True; self._say(s, *a, **k)
        elif (not true if clear is None else clear): self.on[key] = False

    def feed(self, s):
        n = len(self.events); p = self.last; load = sum(s.loads); one, two = max(s.loads[3:5]), max(s.loads[5:]); doing = s.move or "standing still"
        # hand
        if load > HOLD and s.closed > .5 and not self.held: self.held = True; self.top = load; self._say(s, "hand", "holding", "I feel something in my hand (load %.1f)" % load, False)
        if self.held:
            self.top = max(self.top * .995, load)
            if load < HOLD * .6:
                self.held = False
                if s.closed > .5 and "opening" not in s.move: self._say(s, "hand", "lost", "finger load fell from %.1f to %.1f while %s: my hand is empty" % (self.top, load, doing), before=round(self.top, 2), after=round(load, 2))
                else: self._say(s, "hand", "let go", "I let go", False)
        self.close_since = (self.close_since or s.t) if s.closed > FULL else None; ready = self.held and self.close_since is not None and s.t - self.close_since > .8
        self._once(s, "one", ready and min(one, two) < FINGER, "hand", "one finger empty", "one finger feels nothing while the other carries %.1f: I hold the part at its edge" % max(one, two), clear=not ready or min(one, two) > 2 * FINGER)
        self._once(s, "tips", ready and s.angles[2] > THUMB, "hand", "fingertips", "my thumb is stretched (%.2f): the part is between my fingertips, not in my palm" % s.angles[2], clear=not ready or s.angles[2] < THUMB - .05)
        # arm
        d = None if s.goal is None else sum((a - b) ** 2 for a, b in zip(s.hand, s.goal)) ** .5
        if p is None or s.move != p.move: self.start = d; self.near = d; self.on["away"] = False
        if d is not None and self.start is not None:
            self._once(s, "away", d > self.start + .04 and d > .05, "arm", "jumped away", "my hand moved %.0f cm away from its goal while %s" % (100 * (d - self.start), doing), clear=False, size=round(d - self.start, 4), doing=doing)
            self.near = min(self.near, d)
            self._once(s, "past", self.near < .02 and d > .045, "arm", "swung past", "my hand reached its goal and swung %.1f cm past it while %s" % (100 * d, doing), clear=d < .02, size=round(d, 4), doing=doing)
            if s.settled and d > .02: self._say(s, "arm", "stopped short", "%s ended with my hand %.0f mm from where it should be" % (doing, 1000 * d), size=round(d, 4), doing=doing)
        self.since = s.t if p is None or s.move != p.move else getattr(self, "since", s.t)
        self._once(s, "lean", self.held and "press" in s.move and s.t - self.since > 2 and s.hand_lean > 8, "arm", "hand leaning", "my hand leans %.0f degrees while I set the part down" % s.hand_lean, clear=s.hand_lean < 4, size=round(s.hand_lean, 1))
        # legs
        self._once(s, "tilt", s.body_lean > 15, "legs", "body leaning", "my body leans %.0f degrees while %s" % (s.body_lean, doing), clear=s.body_lean < 8)
        self._once(s, "fell", s.body_lean > 55, "legs", "fell", "I am falling (%.0f degrees)" % s.body_lean, clear=False)
        self.last = s; return self.events[n:]

    def bad(self): return [e for e in self.events if e.bad]


class Usual:
    """what also happens when all goes well.  Only what is rare in good runs, or clearly bigger than there, counts as the point where a run went wrong"""
    def __init__(self, table=None): self.table = table or {}
    @staticmethod
    def key(e): return e["kind"] + "|" + e["facts"].get("doing", "")
    @classmethod
    def learn(cls, runs):
        """runs: the events (dicts) of successful runs"""
        n = len(runs); seen = {}
        for r in runs:
            big = {}
            for e in r:
                if e["bad"]: big[cls.key(e)] = max(big.get(cls.key(e), 0), abs(e["facts"].get("size", 0)))
            for k, v in big.items(): seen.setdefault(k, []).append(v)
        return cls(dict(runs=n, seen={k: dict(share=round(len(v) / n, 3), big=sorted(v)[min(len(v) - 1, int(.9 * len(v)))]) for k, v in seen.items()}))
    def strange(self, e):
        if not e["bad"]: return False
        if self.table.get("runs", 0) < 8: return True                    # too little experience: everything bad is worth a look
        u = self.table["seen"].get(self.key(e))
        return u is None or u["share"] < .25 or abs(e["facts"].get("size", 0)) > 1.2 * u["big"] > 0


def as_dict(e): return asdict(e)
