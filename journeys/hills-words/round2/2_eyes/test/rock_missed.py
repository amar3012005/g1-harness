"""Rocks that are not mostly tall or loose: what does the surface beside them look like?"""
import sys, math; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from ground_test import *
eyes = load(sys.argv[1]); np.set_printoptions(linewidth=200, precision=2, suppress=True); shown = set()
for seed in range(int(sys.argv[2]), int(sys.argv[3])):
    g = Ground(seed, False, True); b = Bot(g, seed); mem = {}
    while b.x < 6 and b.t < 25:
        b.step(.25); s = eyes.see(b, mem); K, H = s["map_kind"], s["map_height"]
        for q, (kind, x, y, r, h) in enumerate(g.things):
            dd = math.hypot(x - b.x, y - b.y); ff = math.cos(b.h) * (x - b.x) + math.sin(b.h) * (y - b.y)
            if kind == "rock" and h >= .18 and .7 < dd < 1.6 and ff > .8 * dd:
                c = np.hypot(GX - x, GY - y) < r * .7
                if np.isin(K[c], (3, 5)).mean() <= .5:
                    print(seed, q, "xy %.2f %.2f r %.2f h %.2f dist %.1f" % (x, y, r, h, dd), np.bincount(K[c], minlength=6), "rise", np.nanmedian(s["map_rise"][c]))
                    if (seed, q) not in shown:
                        shown.add((seed, q)); i, j = round((x + 1) / C), round((y + 3) / C)
                        print("true ground along y", g.tb[i, max(0, j - 24):j + 25:3]); print("map          ", H[i, max(0, j - 24):j + 25:3]); print("map_ground   ", s["map_ground"][i, max(0, j - 24):j + 25:3])
                        print("map along x", H[i - 12:i + 13:2, j]); print("angle deg", math.degrees(g.ang))
