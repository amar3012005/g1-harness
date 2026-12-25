"""Where are the wrong hole / loose cells, and which holes and stones are missed?"""
import sys, math; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from ground_test import *
from collections import Counter
eyes = load(sys.argv[1]); C1 = Counter(); ms = Counter(); st = Counter()
for hard, seeds in ((True, range(400, 412)),):
    for seed in seeds:
        g = Ground(seed, False, hard); b = Bot(g, seed); mem = {}
        while b.x < 6 and b.t < 25:
            b.step(.25); s = eyes.see(b, mem); K, H = s["map_kind"], s["map_height"]
            f = math.cos(b.h) * (GX - b.x) + math.sin(b.h) * (GY - b.y); l = -math.sin(b.h) * (GX - b.x) + math.cos(b.h) * (GY - b.y)
            w = (f > .2) & (f < 3.1) & (abs(l) < 1.3) & g.free & (K >= 3)
            for i, j in zip(*np.nonzero(w)):
                d, k = min((math.hypot(GX[i, j] - x, GY[i, j] - y) - r, k) for k, x, y, r, _ in g.things)
                C1[int(K[i, j]), "dark" if np.isnan(H[i, j]) else "seen", ["level", "slope", "steps"][g.zmap[i, j]], k if d < .25 else "alone"] += 1
            for q, (kind, x, y, r, h) in enumerate(g.things):
                dd = math.hypot(x - b.x, y - b.y); ff = math.cos(b.h) * (x - b.x) + math.sin(b.h) * (y - b.y)
                if .7 < dd < 1.6 and ff > .8 * dd and kind != "rock":
                    c = np.hypot(GX - x, GY - y) < max(r * .7, .05)
                    if kind == "hole" and not (K[c] == 4).mean() > .5: ms[hard, seed, q, round(dd, 1), round(r, 2), round(h, 2), str(np.bincount(K[c], minlength=6))] += 1
                    if kind == "stone": st[round(h * 200) / 200, bool(np.isin(K[c], (3, 5)).any())] += 1
for a in C1.most_common(16): print(a)
print(ms)
for h in sorted({k[0] for k in st}): print("stone", h, "seen", st[h, True], "missed", st[h, False])
