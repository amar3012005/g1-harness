"""Do the old legs' own comparison (0.6 m around) or my map_rise turn a plain step into a bar right across?"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from ground_test import *
eyes, legs = load("skill/eyes.py"), load("before/legs.py")
for n, h in ((1, .06), (1, .08), (3, .05), (3, .08), (3, -.08)):
    g = Ground(3, True); g.things = []; X = FX[:, None] + .1 * FY[None]
    g.Z = g.base = g.base * 0 + sum(np.where(X > 1.6 + .36 * k, h, 0.) for k in range(n)); b = Bot(g, 1); mem = {}
    while b.x < .8: b.step(.25); s = eyes.see(b, mem)
    H = s["map_height"]; out = []
    for rise in (H - legs._usual(H), s["map_rise"]):
        rise = np.nan_to_num(rise); rock = (rise > .05) & (legs._count(rise > .05, 2) >= 5); hole = (rise < -.06) & (legs._count(rise < -.06, 1) >= 3)
        q = (rock | hole)[42:75, 45:76]; out.append(100 * q.any(axis=0).mean())
    print("%d step(s) of %+.2f: old comparison bars %.0f %% of the width, map_rise %.0f %%" % (n, h, *out), "kinds 3-5:", int((s["map_kind"][42:75, 45:76] >= 3).sum()))
