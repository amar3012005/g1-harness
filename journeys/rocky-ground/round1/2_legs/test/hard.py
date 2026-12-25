from sim import *
import legs
def naive(w, s):
    b = Bot(w, seed=s); b.steps(.12, 1.1, 0); b.walk(.2, 0, 0)
    while b.p[0] < 6.4: b.wait(.1)
    return b
print("counter check, straight walk bad landings:", [len(naive(world(s), s).bad) for s in range(8)])
def noisy(s, b):
    q = b.r.random((NX, NY)); k = s["map_kind"].copy(); h = s["map_height"].copy()
    k[(q < .02) & (k > 0)] = 2; k[(q > .985) & (k > 0)] = 3; k[(q > .3) & (q < .33)] = 0
    h += b.r.normal(0, .01, h.shape)
    return {**s, "map_kind": k, "map_height": h, "ground_here": s["ground_here"]+b.r.normal(0, .01)}
def batch(name, n=10, mod=None, wkw={}, **kw):
    R = [run(world(s+50, **wkw), mod, seed=s, **kw) for s in range(n)]
    r = [q[0] for q in R]
    print(name, "reached", sum(x["end"] == "reached" for x in r), "/", n, "bad", sum(len(x["bad"]) for x in r), "of", sum(x["lands"] for x in r),
          "t", [x["t"] for x in r], "stuck", [x["stuck"] for x in r], "err", {x["last"] for x in r}, "ms", max(x["ms"] for x in r), "maxms", max(x["mx"] for x in r))
    for x in r:
        if x["bad"]: print("    ", x["bad"])
    for x, b in R:
        if x["end"] != "reached": print("   FAIL", x["xy"], [(t, n[6:30]) for t, n in b.notes[2:]])
batch("plain"); batch("foot noise 3cm", noise=.03); batch("gain .8", gain=.8); batch("gain 1.15", gain=1.15)
batch("noisy eyes", mod=noisy); batch("dense", wkw=dict(n=(45, 35, 28))); batch("dense noisy", mod=noisy, wkw=dict(n=(45, 35, 28)), noise=.025)
def nan(s, b):
    for q in b.r.choice(list(s), 2, replace=False): s[q] = [None, float("nan"), [float("nan")]*2][b.r.integers(3)]
    return s
for n, f in (("nan", nan), ("allnan", lambda s, b: {**s, "map_height": np.full((NX, NY), np.nan)})):
    r, b = run(world(1), f); print(n, r, b.notes)
