"""Invented kinematic walker and invented eyes; numbers are mine, not from any simulator."""
import sys, os, math, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skill"))
import legs
NX, NY = 201, 121
XS, YS = -1+.05*np.arange(NX), -3+.05*np.arange(NY)
GX, GY = np.meshgrid(XS, YS, indexing="ij")

def world(seed, pole=(7., .4), n=(26, 22, 14), wall=False):
    r = np.random.default_rng(seed)
    h = .02*np.sin(GX*1.7+seed)*np.cos(GY*1.3); k = np.ones((NX, NY), np.int8)
    def put(cnt, rad, dh, kind):
        for _ in range(cnt):
            x, y = r.uniform(.7, 8.5), r.uniform(-2.7, 2.7); a = r.uniform(*rad)
            if math.hypot(x-pole[0], y-pole[1]) < .75: continue
            d = np.hypot(GX-x, GY-y); q = d < a
            h[q] += dh(r); k[q & (k < kind)] = kind
            if kind == 1: k[(np.abs(d-a) < .05) & (k == 1)] = 2
    put(n[1], (.12, .3), lambda r: r.uniform(.03, .08), 1)
    put(n[0], (.05, .1), lambda r: .05, 3)
    put(n[2], (.10, .22), lambda r: -.3, 4)
    put(5, (.1, .2), lambda r: .3, 5)
    if wall: k[(GX > 3) & (GX < 3.6)] = 4; h[(GX > 3) & (GX < 3.6)] = -.4
    k[np.hypot(GX-pole[0], GY-pole[1]) < .06] = 5
    return h, k, pole

class Bot:
    def __init__(s, w, seed=0, gain=1., noise=.015, shove=(), fallen_at=None):
        s.h, s.k, s.pole = w; s.r = np.random.default_rng(seed); s.g = gain; s.noise = noise
        s.t = 0.; s.p = np.zeros(3); s.v = np.zeros(3); s.q = []; s.goal = np.zeros(3)
        s.st = False; s.ph = 0.; s.T = 1.1; s.bad = []; s.lands = 0; s.air = "none"; s.shove = shove
        s.notes = []; s.maxv = 0; s.fh = (0, 0); s.lift = .09; s.cr = 0; s.side = s.r.choice([-1, 1]); s.herr = []; s.lean = np.zeros(2); s.rate = np.zeros(2); s.path = []
        s.feet = {"left": (0, .12), "right": (0, -.12)}
    def where(s): return dict(x=s.p[0]+s.r.normal(0, .004), y=s.p[1]+s.r.normal(0, .004), heading=s.p[2], seconds=s.t)
    def feel(s):
        n = s.r.normal(0, 8, 2) if s.st else s.r.normal(0, 1, 2)
        return dict(lean_ahead_deg=s.lean[0]+1, lean_left_deg=s.lean[1], falling_ahead_deg_s=s.rate[0]+n[0], falling_left_deg_s=s.rate[1]+n[1], foot_in_air=s.air)
    def walk(s, a, b, c):
        assert all(map(math.isfinite, (a, b, c))) and (math.hypot(a, b) <= .251 or (a == -.3 and abs(b) <= .1))
        s.st = True; s.q.append((s.t+.25, (a, b, c)))
    def stand(s):
        s.goal[:] = 0; s.q = []; s.wait(.3); s.st = False; s.goal[:] = 0; s.v[:] = 0; s.q = []; s.air = "none"; s.ph = 0
    def steps(s, lift, period, crouch): s.T = period; s.lift = lift; s.cr = crouch
    def foot_height(s, l, r): assert -.12 <= l <= .15 and -.12 <= r <= .15; s.fh = (l, r)
    def note(s, x): s.notes.append((round(s.t, 1), x))
    def here(s): return float(np.mean([s.at(s.h, *f) for f in s.feet.values()]))
    def at(s, a, x, y): return a[int(np.clip(round((x+1)/.05), 0, 200)), int(np.clip(round((y+3)/.05), 0, 120))]
    def wait(s, d):
        assert .02-1e-9 <= d <= 2
        for _ in range(max(1, round(d/.01))): s.tick(.01)
    def tick(s, dt):
        if s.t > 90: raise RuntimeError("time")
        s.t += dt
        while s.q and s.q[0][0] <= s.t: s.goal = np.array(s.q.pop(0)[1], float)
        s.v += np.clip(s.goal-s.v, -dt, dt)
        v = s.v.copy(); a = abs(v[1])
        if s.lift < .1 or s.cr >= .05: v[:] = 0
        else:
            f = np.interp(v[0], [-.4, -.3, -.2, 0, .1, .15, .2, .35], [-.24, -.18, 0, -.06, -.08, .13, .18, .35])
            l = math.copysign(1.2*a if v[0] > .14 else np.interp(a, [0, .1, .2, .3], [0, 0, .1, .23]), v[1])
            if math.hypot(*v[:2]) < .03: l = .035*s.side
            v[:2] = f*s.g, l*s.g
        c, n = math.cos(s.p[2]), math.sin(s.p[2])
        if s.st: s.p += dt*np.array([c*v[0]-n*v[1], n*v[0]+c*v[1], v[2]])
        s.path.append((s.p[0], s.p[1]))
        for (t0, a, b) in s.shove:
            if abs(s.t-t0) < dt/2: s.rate += (a, b)
        s.lean += dt*s.rate; s.rate += dt*(-30*s.lean-7*s.rate)
        old = s.air
        if s.st:
            s.ph = (s.ph+dt/s.T) % 1
            s.air = "left" if .06 < s.ph < .46 else "right" if .56 < s.ph < .96 else "none"
        if old != "none" and s.air == "none" and s.st:
            sd = .12 if old == "left" else -.12
            a, b = v[0]*s.T*.25+s.r.normal(0, s.noise), sd+v[1]*s.T*.25+s.r.normal(0, s.noise)
            x, y = s.p[0]+c*a-n*b, s.p[1]+n*a+c*b
            s.herr.append(abs(s.at(s.h, x, y)-s.here()-s.fh[0 if old == "left" else 1]))
            s.feet[old] = (x, y); s.lands += 1
            u, w = np.meshgrid(np.linspace(-.1, .1, 9), np.linspace(-.03, .03, 5))
            ks = np.array([s.at(s.k, x+c*q-n*z, y+n*q+c*z) for q, z in zip(u.ravel(), w.ravel())])
            fr = float((ks >= 3).mean())
            if fr > .0: s.bad.append((round(s.t, 1), round(x, 2), round(y, 2), int(ks.max()), round(fr, 2)))

class Eyes:
    def __init__(s): s.H = np.full((NX, NY), np.nan); s.K = np.zeros((NX, NY), np.int8); q = np.hypot(GX, GY) < .4; s.H[q] = 0; s.K[q] = 1; s.sure = "guess"; s.xy = [7., 0.]
    def see(s, b):
        x, y, h = b.p; dx, dy = GX-x, GY-y; a = math.cos(h)*dx+math.sin(h)*dy; l = -math.sin(h)*dx+math.cos(h)*dy
        q = (a > .3) & (a < 3) & (np.abs(l) < np.minimum(1.3, a*.9+.1)) & (b.r.random((NX, NY)) < .7)
        s.H[q] = b.h[q]+b.r.normal(0, .004, q.sum()); s.K[q] = b.k[q]
        d = np.array(b.pole)-b.p[:2]; D = math.hypot(*d); br = abs((math.atan2(d[1], d[0])-h+math.pi) % (2*math.pi)-math.pi)
        if br < .7 and D < 4.5: s.sure = "measured"; s.xy = [b.pole[0], b.pole[1]]
        elif br < .7 and s.sure != "measured" and D < 8: s.sure = "direction"; s.xy = [x+d[0]/D*(7-x), y+d[1]/D*(7-x)]
        return dict(seconds=b.t, me=list(b.p), map_height=s.H, map_kind=s.K, ground_here=b.here(), map_ok=True, pole_xy=list(s.xy), pole_sure=s.sure, lean=[0, 0], tipping=[0, 0])

def run(w, mod=None, **kw):
    b = Bot(w, **kw); e = Eyes(); mem = {}; T = []; end = "?"
    for n in range(5000):
        s = e.see(b); s = mod(s, b) if mod else s
        t0 = b.t; c = time.perf_counter()
        try: o = legs.act(b, s, mem)
        except RuntimeError as x: end = "RuntimeError "+str(x); break
        T.append(time.perf_counter()-c)
        assert o == "done" or b.t > t0; assert b.t-t0 < .75
        if o == "done": end = mem["legs"]["result"]; break
    m = mem["legs"]; d = math.hypot(b.p[0]-b.pole[0], b.p[1]-b.pole[1])
    return dict(end=end, t=round(b.t, 1), d=round(d, 2), xy=b.p[:2].round(2).tolist(), lands=b.lands, bad=b.bad, err=m["errors"], last=m.get("last_error"), ms=round(1e3*np.mean(T), 1), mx=round(1e3*max(T), 1), stuck=m["stuck_n"], herr=round(float(np.mean(b.herr or [0])), 3)), b
