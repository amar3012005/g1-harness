"""Broken looks, a memory that stops fitting, and a fallen robot."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skill"))
import eyes
rng = np.random.default_rng(0)
class B:
    L = {}; F = {}; t = 0.
    def look(s): return s.L
    def feel(s): return s.F
    def where(s): return dict(x=0., y=0., heading=0., seconds=s.t)
n = np.nan
bad = [None, {}, {"ground": None}, {"ground": np.zeros((3, 3))}, {"ground": np.full((65, 53), n)},
       {"ground": np.full((65, 53), np.inf), "me": [n, 0, 0], "seconds": n},
       {"ground": np.zeros((65, 53)), "lowest": None, "ahead": [1, 2], "points": np.zeros((2, 2)), "picture": np.zeros((5, 5))},
       {"picture": np.full((240, 320, 3), [230, 110, 20], np.uint8), "points": np.full((240, 320, 3), n)}]
for q in bad:
    b, m = B(), {}; b.L = q
    for f in ({}, None, {"lean_ahead_deg": n}):
        b.F = f; s = eyes.see(b, m)
        assert len(s) == 10 and not m["eyes"]["errors"], (q, m["eyes"]["errors"])
b, m = B(), {}
w1, w2 = (np.repeat(np.repeat(rng.uniform(0, .16, (13, 11)), 5, 0), 5, 1)[:65, :53] for _ in range(2))
log = []
for k in range(45):
    b.t = .1 * k; b.L = {"ground": (w1 if k < 15 else w2).copy(), "me": [0, 0, 0.], "seconds": b.t}
    log.append(eyes.see(b, m)["map_ok"])
print("fits:", "".join("01"[v] for v in log), "errors", m["eyes"]["errors"])
assert all(log[:15]) and not log[16] and log[-1]
class Fallen(B):
    def look(s): raise RuntimeError("fallen")
try: eyes.see(Fallen(), {}); assert False
except RuntimeError: print("RuntimeError goes through")
