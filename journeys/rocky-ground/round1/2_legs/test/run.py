import numpy as np, sys
from sim import *
def show(n, r, b, notes=False):
    print(n, r)
    if notes:
        for x in b.notes[:25]: print("    ", x)
ok = 0; bad = 0; lands = 0
for s in range(12):
    r, b = run(world(s, pole=(7., [-1, 0, .8][s % 3])), seed=s); ok += r["end"] == "reached"; bad += len(r["bad"]); lands += r["lands"]
    show("rocks%d" % s, r, b, r["end"] != "reached")
print("REACHED", ok, "of 12, bad landings", bad, "of", lands)
w = world(1)
show("flat", *run(world(0, n=(0, 0, 0))))
show("slowlegs", *run(w, gain=.7))
show("shoves", *run(w, shove=((12, 150, 0), (20, 0, -220), (30, 40, 250))), True)
show("wall", *run(world(2, wall=True)), True)
show("late pole", *run(w, lambda s, b: {**s, "pole_xy": [7., 0.], "pole_sure": "guess"}), True)
show("empty", *run(w, lambda s, b: {}))
show("none", *run(w, lambda s, b: None))
show("map lost 20-26", *run(w, lambda s, b: {**s, "map_ok": not 20 < b.t < 26}))
def nan(s, b):
    r = b.r
    for q in r.choice(list(s), 2, replace=False):
        s[q] = [None, float("nan"), [float("nan")]*2][r.integers(3)]
    return s
show("nan", *run(w, nan))
show("allnan", *run(w, lambda s, b: {**s, "map_height": np.full((NX, NY), np.nan)}))
