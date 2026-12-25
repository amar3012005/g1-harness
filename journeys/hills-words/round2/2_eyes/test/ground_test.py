"""Invented slopes, steps, rocks, holes and stones; an invented noisy depth camera.
usage: ground_test.py path/to/eyes.py [first seed] [number]"""
import sys, math, time, importlib.util
import numpy as np
NX, NY, C = 201, 121, 0.05
GX, GY = np.meshgrid(-1 + C * np.arange(NX), -3 + C * np.arange(NY), indexing="ij")
D = 0.02                                   # fine ground
FX, FY = np.arange(-2, 11, D), np.arange(-5, 5, D)

class Ground:
    def __init__(s, seed, flat=False, hard=False):
        r = s.r = np.random.default_rng(seed)
        s.ang = math.radians(r.uniform(-12, 12))
        X, Y = np.meshgrid(FX, FY, indexing="ij")
        u = X * math.cos(s.ang) + Y * math.sin(s.ang)
        px, pz, zone = [-9, r.uniform(1.0, 1.5)], [0, 0], []
        while px[-1] < 6.0 and not flat:
            x, z = px[-1], pz[-1]
            sign = r.choice([-1, 1], p=[.35, .65]) if z < .3 else -1
            if r.random() < 0.45:
                L = r.uniform(1, 1.8); g = math.tan(math.radians(r.uniform(11 if hard else 5, 13)))
                px.append(x + L); pz.append(z + sign * g * L); zone.append((x, x + L, 1))
            else:
                n = 3 if hard else r.integers(1, 4); h = r.uniform(.07 if hard else .04, .08); d = r.uniform(.32, .42)
                for k in range(n):
                    px += [x + k * d + .004, x + (k + 1) * d]; pz += [z + sign * h * (k + 1)] * 2
                zone.append((x, x + n * d, 2))
            f = r.uniform(.4, 1.0); px.append(px[-1] + f); pz.append(pz[-1])
        px.append(99); pz.append(pz[-1])
        s.px, s.pz, s.zone = px, pz, zone
        base = np.interp(u, px, pz)
        b = sum(np.sin(X * a + Y * c + p) for a, c, p in
                [(r.uniform(-9, 9), r.uniform(-9, 9), r.uniform(0, 6)) for _ in range(6)]) / 6
        base = base + r.uniform(.01, .02) * b * np.clip((np.hypot(X, Y) - .5) * 2, 0, 1)
        s.base, Z = base, base.copy()
        s.pole = (r.uniform(6.6, 7.3), r.uniform(-.8, .8))
        s.things, tries = [], 0
        want = ["rock"] * 13 + ["hole"] * 7 + ["stone"] * 9
        for kind in want:
            for _ in range(60):
                x, y = r.uniform(1.0, 7.5), r.uniform(-2.4, 2.4)
                rad = {"rock": r.uniform(.12, .29), "hole": r.uniform(.17, .28), "stone": r.uniform(.035, .055)}[kind]
                if math.hypot(x - s.pole[0], y - s.pole[1]) < .8: continue
                if any(math.hypot(x - a, y - b) < rad + c + .22 for _, a, b, c, _ in s.things): continue
                break
            else: continue
            h = {"rock": r.uniform(.12, .25), "hole": r.uniform(.25, .5), "stone": r.uniform(.045, .07)}[kind]
            s.things.append((kind, x, y, rad, h))
            q = np.hypot(X - x, Y - y) / rad
            i, j = int((x + 2) / D), int((y + 5) / D)
            if kind == "rock": Z = np.where(q < 1, np.maximum(Z, base + h * np.minimum(1, 3 * (1 - q) + .4)), Z)
            elif kind == "hole": Z = np.where(q < 1, base - h, Z)
            else: Z = np.where(q < 1, base + h * np.sqrt(np.clip(1 - .7 * q * q, 0, 1)), Z)
        s.Z = Z
        s.tb, s.tz = s.at(base, GX, GY), s.at(Z, GX, GY)
        ug = GX * math.cos(s.ang) + GY * math.sin(s.ang)
        s.zmap = np.zeros((NX, NY), int)
        for a, b, k in zone: s.zmap[(ug >= a) & (ug < b)] = k
        s.free = np.ones((NX, NY), bool)
        for _, x, y, rad, _ in s.things: s.free &= np.hypot(GX - x, GY - y) > rad + .10
        s.free &= np.hypot(GX - s.pole[0], GY - s.pole[1]) > .25
    def at(s, Z, x, y):
        i = np.clip(np.rint((x + 2) / D).astype(int), 0, len(FX) - 1)
        j = np.clip(np.rint((y + 5) / D).astype(int), 0, len(FY) - 1)
        return Z[i, j]

RR = np.arange(.05, 4.5, .02)
def cast(g, x, y, h, cz, az, tan):
    """tan: up per metre for each row (falling); returns r, z per az,row (nan = none)"""
    X = x + RR * np.cos(h + az)[:, None]; Y = y + RR * np.sin(h + az)[:, None]
    s = np.maximum.accumulate((g.at(g.Z, X, Y) - cz) / RR, axis=1)
    out = np.empty((len(az), len(tan))); r = out.copy()
    for k in range(len(az)):
        n = out[k] = np.searchsorted(s[k], tan)
        n = np.clip(n, 1, len(RR) - 1).astype(int); a, b = s[k][n - 1], s[k][n]
        r[k] = RR[n - 1] + (RR[n] - RR[n - 1]) * np.clip((tan - a) / np.maximum(b - a, 1e-9), 0, 1)
    none = out >= len(RR)
    return np.where(none, np.nan, r)

class Bot:
    def __init__(s, g, seed):
        s.g, s.r, s.t = g, np.random.default_rng(seed + 999), 0.0
        s.x = s.y = s.h = 0.0; s.drift = s.r.uniform(-.015, .015, 2)
        s.tilt = np.zeros(2)
    def step(s, dt):
        s.t += dt
        v = 0 if s.t < .5 else .4
        s.h = .25 * math.sin(s.t * .7) - .25 * s.y
        s.x += v * dt * math.cos(s.h); s.y += v * dt * math.sin(s.h)
        s.tilt = np.radians([.7 * math.sin(s.t * 5.7), .7 * math.sin(s.t * 2.9 + 1)]) + s.r.normal(0, .003, 2)
        s.z = float(np.median(s.g.at(s.g.base, s.x + np.array([-.08, 0, .08]), s.y + np.zeros(3))))
    def look(s):
        g, r = s.g, s.r
        cz = s.z + 1.2
        az = np.radians(np.arange(-52, 52, .36)); el = np.radians(np.arange(-80, 0, .36))
        R = cast(g, s.x, s.y, s.h, cz, az, np.tan(el))
        up = 1.2 + R * np.tan(el)
        A, L = R * np.cos(az)[:, None], R * np.sin(az)[:, None]
        dep = np.hypot(R, 1.2)
        A, L = A + r.normal(0, .002, A.shape), L + r.normal(0, .002, A.shape)
        up = up + r.normal(0, 1, A.shape) * .0022 * dep ** 2
        up = up + s.tilt[0] * A + s.tilt[1] * L
        bad = r.random(A.shape) < .002; up = np.where(bad, up + r.normal(0, .15, A.shape), up)
        no = ~np.isfinite(R) | (dep > 4) | (r.random(A.shape) < .03)
        # deep in a hole: often no echo
        no |= (g.at(g.Z, s.x + np.nan_to_num(R) * np.cos(s.h + az)[:, None], s.y + np.nan_to_num(R) * np.sin(s.h + az)[:, None])
               < s.z - .9)
        i, j = np.rint(np.nan_to_num(A) / C).astype(int), np.rint((np.nan_to_num(L) + 1.3) / C).astype(int)
        ok = ~no & (i >= 0) & (i < 65) & (j >= 0) & (j < 53)
        n, m = np.zeros(65 * 53), np.zeros(65 * 53); f = i[ok] * 53 + j[ok]; u = up[ok]
        np.add.at(n, f, 1); np.add.at(m, f, u)
        lo, hi = np.full(65 * 53, np.inf), np.full(65 * 53, -np.inf)
        np.minimum.at(lo, f, u); np.maximum.at(hi, f, u)
        with np.errstate(all="ignore"): m = np.where(n > 0, m / n, np.nan)
        lo[n == 0] = np.nan; hi[n == 0] = np.nan
        # level picture
        pic = np.full((240, 320, 3), 120, np.uint8); pts = np.full((240, 320, 3), np.nan)
        uu = -(np.arange(320) - 159.5) / 156; vv = -(np.arange(240) - 119.5) / 156
        cols = np.arange(0, 320, 2); a2 = np.arctan(uu[cols]); el2 = vv[::-1][:119] / 1.0
        for q, c in enumerate(cols[::3]):
            t = vv[120:] * math.cos(math.atan(uu[c]))
            rr = cast(g, s.x, s.y, s.h, cz, np.array([math.atan(uu[c])]), t[::-1])[0][::-1]
            f = rr * math.cos(math.atan(uu[c]))
            f[np.hypot(rr, 1.2) > 5] = np.nan
            pts[120:, c] = np.stack([f, f * uu[c], 1.2 + rr * t], 1)
        # camera points for the calibration sit on columns 6, 18, ...
        dx, dy = g.pole[0] - s.x, g.pole[1] - s.y
        f, l = math.cos(s.h) * dx + math.sin(s.h) * dy, -math.sin(s.h) * dx + math.cos(s.h) * dy
        if f > .3:
            c0 = 159.5 - 156 * l / f; w = max(.04 / f * 156, .6)
            top, bot = [119.5 - 156 * (q - 1.2) / f for q in (g.at(g.Z, *g.pole) - s.z + 1.3, g.at(g.Z, *g.pole) - s.z)]
            c = np.arange(max(0, round(c0 - w)), min(320, round(c0 + w) + 1)); rw = np.arange(max(0, int(top)), min(240, int(bot)))
            if len(c) and len(rw):
                pic[np.ix_(rw, c)] = (240, 110, 10)
                ff = f - .035 + r.normal(0, .002 * f * f, (len(rw), len(c)))
                P = np.stack([ff, ff * uu[c], 1.2 + ff * vv[rw][:, None]], 2)
                pts[np.ix_(rw, c)] = P if f < 5 else np.nan
        me = [s.x * (1 + s.drift[0]) + r.normal(0, .01), s.y + s.drift[1] * s.x + r.normal(0, .01), s.h + r.normal(0, .005)]
        return dict(ground=m.reshape(65, 53), lowest=lo.reshape(65, 53), highest=hi.reshape(65, 53),
                    ahead=C * np.arange(65), left=C * np.arange(53) - 1.3, picture=pic, points=pts, me=me, seconds=s.t)
    def feel(s): return {}
    def where(s): return dict(x=s.x, y=s.y, heading=s.h, seconds=s.t)
    def note(s, t): s.notes = getattr(s, "notes", []) + [t]

def load(p):
    sp = importlib.util.spec_from_file_location("eyes_x", p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m

if __name__ == "__main__":
    eyes = load(sys.argv[1]); a = int(sys.argv[2]) if len(sys.argv) > 2 else 0; n = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    mode = sys.argv[4] if len(sys.argv) > 4 else ""; far = np.zeros((3, 6)); fb = np.zeros(3); legs = load("/".join(__file__.split("/")[:-2] or ["."]) + "/before/legs.py"); lr = np.zeros((3, 4)); sg = []
    cnt = np.zeros((3, 6)); miss = {k: [0, 0] for k in ("rock", "hole", "stone")}; T = []; poles = []; gh = []; mz = []; notok = 0; dark = 0; per = []; climb = []
    for seed in range(a, a + n):
        g = Ground(seed, mode == "flat", mode == "hard"); b = Bot(g, seed); mem = {}; one = np.zeros(6); near = {}
        while b.x < 6.0 and b.t < 25:
            b.step(.25); look = b.look(); b.look_ = b.look; b.look = lambda: look
            t = time.perf_counter(); seen = eyes.see(b, mem); T.append(time.perf_counter() - t); b.look = b.look_
            notok += not seen["map_ok"]
            K, H = seen["map_kind"], seen["map_height"]
            f = math.cos(b.h) * (GX - b.x) + math.sin(b.h) * (GY - b.y); l = -math.sin(b.h) * (GX - b.x) + math.cos(b.h) * (GY - b.y)
            view = (f > .2) & (f < 2.0) & (abs(l) < 1.0) & g.free
            for z in range(3): cnt[z] += np.bincount(K[view & (g.zmap == z)], minlength=6)
            vf = (f > .2) & (f < 3.1) & (abs(l) < 1.3) & g.free
            for z in range(3): far[z] += np.bincount(K[vf & (g.zmap == z)], minlength=6)
            fb[0] += 1; bad_far = vf & (K >= 3); fb[1] += bad_far.sum() ; fb[2] += bad_far.sum() >= 6
            rise = np.nan_to_num(H - legs._usual(H)); mr = seen.get("map_rise"); mr = rise if mr is None else np.nan_to_num(mr)
            for z in range(3):
                q = vf & (g.zmap == z); lr[z] += [q.sum(), (q & ((rise > .05) | (rise < -.06))).sum(), (q & ((mr > .05) | (mr < -.06))).sum(), 0]
            one += np.bincount(K[view & (g.zmap > 0)], minlength=6)
            dark += (view & (K == 4) & ~np.isfinite(H)).sum()
            sg.append(seen["ground_here"] - b.z)
            gh.append(abs(seen["ground_here"] - b.z))
            for q, (kind, x, y, rad, high) in enumerate(g.things):
                dd = math.hypot(x - b.x, y - b.y); ff = math.cos(b.h) * (x - b.x) + math.sin(b.h) * (y - b.y)
                if .7 < dd < 1.6 and ff > .8 * dd and not (kind == "rock" and high < .18):
                    c = np.hypot(GX - x, GY - y) < max(rad * .7, .05); kk = K[c]
                    bad = {"rock": (5, 3), "hole": (4,), "stone": (3, 5)}[kind]
                    miss[kind][1] += 1; miss[kind][0] += not (np.isin(kk, bad).mean() > (.5 if kind != "stone" else .01))
        ok = np.isfinite(H) & g.free; e = (H - g.tb)[ok & (GX > 4.5) & (GX < 6.5)]
        mz.append(np.median(e)); climb.append(b.z)
        poles.append(math.hypot(seen["pole_xy"][0] - g.pole[0], seen["pole_xy"][1] - g.pole[1]) if seen["pole_sure"] == "measured" else 9)
        per.append(1 - one[3:].sum() / max(one[1:].sum(), 1)); err = mem["eyes"]["errors"]
        if err: print("ERR", len(err), err[-1])
    print("share % unknown good poor loose hole tall")
    for z, w in enumerate(("level", "slope", "steps")): print(w, np.round(100 * cnt[z] / max(cnt[z].sum(), 1), 2))
    for z, w in enumerate(("level", "slope", "steps")): print("to 3 m", w, np.round(100 * far[z] / max(far[z].sum(), 1), 2), "legs' own rise forbids %.1f %%, map_rise %.1f %%" % tuple(100 * lr[z][1:3] / max(lr[z][0], 1)))
    print("wrongly forbidden cells per look %.1f, looks with 6 or more %.0f %%" % (fb[1] / fb[0], 100 * fb[2] / fb[0]), "ground_here signed mean %.3f" % np.mean(sg))
    print("dark false hole cells", dark, " not ok looks", notok, "of", len(T))
    print("missed", miss)
    print("ground_here err median %.3f p95 %.3f max %.3f" % (np.median(gh), np.percentile(gh, 95), np.max(gh)))
    print("map height err at the end", np.round(mz, 3), "climb", np.round(climb, 2))
    print("walkable per ground", np.round(per, 2)); print("pole err", np.round(poles, 2)); print("ms median %.1f p95 %.1f" % (1e3 * np.median(T), 1e3 * np.percentile(T, 95)))
