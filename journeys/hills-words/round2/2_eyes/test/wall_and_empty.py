"""A wall / drop of 20 cm right across must stay forbidden, one of 8 cm not; broken input must not hurt."""
import sys, time; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from ground_test import *
eyes = load(sys.argv[1])
for h in (.08, -.08, .20, -.20):
    g = Ground(3, True); g.things = []; X = FX[:, None] + .1 * FY[None]
    g.Z = g.base = g.base * 0 + np.where(X > 1.8, h, 0.0); b = Bot(g, 1); mem = {}
    while b.x < .9: b.step(.25); s = eyes.see(b, mem)
    K = s["map_kind"]; X = GX + .1 * GY
    band = (abs(X - 1.8) < .12) & (abs(GY) < .5)
    # is there a way through x at every y?
    ways = [(np.isin(K[(GX[:, 0] > 1.5) & (GX[:, 0] < 2.1), j], (1, 2))).all() for j in range(52, 69)]
    print("edge %+.2f" % h, "kinds in the band", np.bincount(K[band], minlength=6), "columns open %d of %d" % (sum(ways), len(ways)))
class Broken(Bot):
    def look(s): return s.now
b = Broken(Ground(1), 1); mem = {}; b.step(.25); good = Bot.look(b)
nan = dict(good, ground=np.full((65, 53), np.nan)); keep = None
for look in (nan, {}, None, good, dict(good, me=None), dict(good, picture=None, points=None), dict(good, ground="x"), nan, good):
    b.now = look; s = eyes.see(b, mem); assert np.isfinite(s["ground_here"]) and s["map_height"].shape == s["map_rise"].shape == (201, 121)
    assert ((s["map_kind"] == 0) | (s["map_kind"] == 4) | np.isfinite(s["map_height"])).all()
print("broken input fine, own errors:", mem["eyes"]["errors"])
e = mem["eyes"]; w = eyes._surroundings(e["H"])
for name, f in (("_across", lambda: eyes._across(e["H"], *w)), ("_surroundings", lambda: eyes._surroundings(e["H"])), ("_judge", lambda: eyes._judge(e, 1.))):
    T = []
    for _ in range(30): t = time.perf_counter(); f(); T.append(time.perf_counter() - t)
    print(name, "%.1f ms" % (1e3 * np.median(T)))
