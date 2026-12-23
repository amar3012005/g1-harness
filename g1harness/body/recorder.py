"""Listens to the G1 of the sandbox while a skill runs: ten samples a second and the name of the move, straight into the Watcher.  Import this only with the sandbox on the path."""
import functools, numpy as np
from ..events import Sample, Watcher, snapshot

MOVES = {"reach": "reaching", "nudge": "moving carefully", "squeeze": "closing my hand", "close_at": "closing my hand", "press": "pressing down", "let_go": "opening my hand", "grip": "moving my fingers", "swing": "swinging my arm", "tuck": "bringing my hand to my chest", "lift": "raising what I hold", "go": "walking", "walk": "walking", "turn": "turning", "wait": "waiting"}
AIMED = ("reach", "nudge")           # moves that promise a place for the hand; walking and swinging do not


class Recorder:
    def __init__(self, bot, every=5):
        self.bot, self.w, self.every = bot, bot._robot, every; self.watch = Watcher(); self.move = ""; self.goal = None; self.depth = 0; self._tick = self.w.tick
        def tick():
            self._tick()
            if self.w.steps % self.every == 0: self.sample()
        self.w.tick = tick
        for n in MOVES: setattr(bot, n, self._wrap(n, getattr(bot, n)))

    def sample(self, settled=False):
        w = self.w; a, l = w.fingers(); h, f, n = w.hand_now(); up = np.cross(f, n)
        s = Sample(w.steps * .02, np.abs(l[7:]).tolist(), a[7:].tolist(), float(w.h_goal[1]), h.tolist(), float(np.degrees(np.arccos(np.clip(abs(up[2]), 0, 1)))), float(w.tilt()), float(np.abs(w.v).max()), self.move, self.goal, settled); self.watch.feed(s)

    def _wrap(self, name, f):
        @functools.wraps(f)
        def g(*a, **k):
            if self.depth: return f(*a, **k)
            self.depth += 1; self.count = getattr(self, "count", 0) + 1; self.move = MOVES[name]; self.goal = [float(x) for x in a[0]] if name in AIMED else None; self.watch.last = None
            try: r = f(*a, **k); self.sample(settled=True); return r
            finally: self.depth -= 1; self.move = ""; self.goal = None
        return g

    def events(self, since=0.): return [e for e in self.watch.events if e.t >= since]
    def now(self): return snapshot(self.watch.last) if self.watch.last else ""
    def close(self): self.w.tick = self._tick
