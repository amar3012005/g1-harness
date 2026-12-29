"""python -m homes.test_motion      timing, closeness and going around, without a robot (about a minute).  Truth for distances: mj_geomDistance, another MuJoCo function than the one the check uses"""
import time, numpy as np, mujoco
from . import motion as M, world as W
from teach.pm_tracker import DEFAULT
MIR = np.array([1, -1, -1, 1, -1, 1, -1.]); F0 = np.zeros(14); LEGS = DEFAULT[:12]; UPRIGHT = np.array([0, .75, 0, -1.03, 0, 0, 0]); HANG = np.array([.2, .35, 0, .9, 0, 0, 0]); PEL = .755


def timing():
    rng = np.random.default_rng(0); print("timing: 20 made-up ways each")
    for n, big, what in ((1, .6, "one long piece"), (1, .05, "one short piece"), (3, .6, "3 pieces"), (12, .25, "12 pieces")):
        S, worst, cpu, miss = [], np.zeros(3), 0, 0
        for _ in range(20):
            P = np.cumsum(np.vstack([np.zeros(17), rng.uniform(-big, big, (n, 17)) if n < 12 else np.tile(rng.uniform(-big, big, 17), (n, 1)) + rng.normal(0, .05, (n, 17))]), 0); t = time.process_time(); r = M.smooth(P, cut=.1); cpu = max(cpu, time.process_time() - t); s = M.smooth(P, cut=0); S.append((r["seconds"], s["seconds"])); miss = max([miss] + r["passes"])
            for x in (r, s): assert np.array_equal(x["rows"][-1], P[-1]); Q = np.vstack([np.tile(P[0], (4, 1)), x["rows"], np.tile(P[-1], (4, 1))]); worst = np.maximum(worst, [float((p / l).max()) for p, l in zip(M.peaks(Q), M.limits(17))])
        assert worst.max() < 1.001, worst; assert miss <= .1 + 1e-6; print("  %-16s %.2f s flowing, %.2f s with stops; peaks %s of the limits; passes within %.3f rad; at most %.0f ms to compute" % (what, *np.mean(S, 0), worst.round(3), miss, 1e3 * cpu))
    P = np.array([[0.] * 17, [.5] * 17]); d = M.smooth(P, cut=0)["seconds"]; v, a, j = [x.min() for x in M.limits(17)]; best = min(.5 / u + u / a + a / j for u in [v]) if .5 / v >= v / a + a / j else None; print("  0.5 rad on every joint: %.2f s; the shortest these limits allow: %s" % (d, "%.2f s" % best if best else "-")); assert best is None or d - best < .021


def truth(c, q, f, w, points=None):
    """closest distance of an arm to the table, and to the points, by the other function"""
    c.at(q, f, w); m, d = c.m, c.d; g = m.geom("table_top").id; z = np.zeros(6); arm = [x for x in c.geoms if c.grp[m.geom_bodyid[x]] < 6]; return min(mujoco.mj_geomDistance(m, d, int(x), g, .2, z) for x in arm)


class Reach:
    """works out arm postures for made-up places, with the robot's own arm solver"""
    def __init__(self):
        from teach.rax_pick.env import PickEnv
        c = M.check(); self.m = c.m; self.s = mujoco.MjData(c.m); self.qa = c.qa; self.va = np.array([c.m.jnt_dofadr[np.flatnonzero(c.m.jnt_qposadr == a)[0]] for a in c.qa]); r = np.array([c.m.jnt_range[np.flatnonzero(c.m.jnt_qposadr == a)[0]] for a in c.qa]); self.lo, self.hi = r[:, 0], r[:, 1]; self.wr = {s: c.m.body(s + "_wrist_yaw_link").id for s in M.SIDES}; self.hand = PickEnv.hand.__get__(self); self.solve = PickEnv.ik.__get__(self)
    def _fk(self, q): s = self.s; s.qpos[:] = 0; s.qpos[3] = 1; s.qpos[self.qa] = q; mujoco.mj_kinematics(self.m, s); mujoco.mj_comPos(self.m, s); return s


def ways(n, seed):
    """made-up reaches to places 3 to 16 cm above a table, from hanging arms or from upright forearms"""
    c = M.check(); rng = np.random.default_rng(seed); out = []; R = Reach()
    while len(out) < n:
        side = M.SIDES[int(rng.integers(2))]; s = 1 if side == "left" else -1; o = 3 if s > 0 else 10; edge, top = rng.uniform(.30, .40), rng.uniform(.78, .88); a = np.r_[0, 0, 0, UPRIGHT, UPRIGHT * MIR]
        if rng.random() < .5: a[o:o + 7] = HANG if s > 0 else HANG * MIR
        seed_ = np.r_[LEGS, a]; seed_[12 + o:19 + o] = [-.3, .42 * s, 0, .15, 0, 0, 0]; e = R.solve(side, [edge + rng.uniform(.02, .14), s * rng.uniform(0, .3), top + rng.uniform(.03, .16) - PEL], [1, 0, -.2], None, False, seed_, tries=2)
        w = c.world((edge, top), up=PEL); g = e["q"][12:]
        if e["pos_err_m"] > .01 or min(c.at(np.r_[LEGS, g], F0, w).values(), default=9) < .01 or min(c.at(np.r_[LEGS, a], F0, w).values(), default=9) < .01: continue
        out.append((a, g, (edge, top), w))
    return out


def closeness():
    c = M.check(); T = []; L = ways(150, 1); ms = []; end = 0
    for a, g, t, w in L:
        X = M.smooth(np.array([a, g]))["rows"]; s = time.process_time(); r = M.gaps(X, LEGS, F0, w, .01); ms.append(time.process_time() - s); Y = M.dense(X, .002)[0]; z = min(truth(c, np.r_[LEGS, x], F0, w) for x in Y); T.append((r["table_cm"] / 100 if r["table_cm"] is not None else .06, z)); end += z < 0
    A = np.array(T); hit = A[:, 1] < 0; said = A[:, 0] < 0; near = A[:, 1] < .05; e = np.abs(A[near] - np.maximum(A[near][:, 1:], -.03))[:, 0]; print("table: %d ways, %d go into the table though their end is clear; found %d, false alarms %d; most that a distance was off (5 cm and nearer): %.1f mm; %.0f ms for a whole way (middle), %.0f at most" % (len(L), hit.sum(), (hit & said).sum(), (said & ~hit).sum(), 1e3 * (np.abs(A[:, 0] - A[:, 1])[near & ~hit]).max(), 1e3 * np.median(ms), 1e3 * max(ms))); assert ((hit & (A[:, 1] < -.003)) & ~(A[:, 0] < .003)).sum() == 0 and ((A[:, 1] > .005) & said).sum() == 0
    # points: the top of the same table as 2 mm trembling dots, and a post
    rng = np.random.default_rng(3); E = []
    for a, g, t, w in L[:40]:
        P = np.c_[rng.uniform(t[0], t[0] + .5, 20000), rng.uniform(-.7, .7, 20000), np.full(20000, t[1])] + rng.normal(0, .002, (20000, 3)); p = c.world(points=P, up=PEL, now=[(np.r_[LEGS, a], F0)]); q = np.r_[LEGS, g]; o = c.at(q, F0, p); z = truth(c, q, F0, w)
        if 0 < z < .05: E.append(min(o.values(), default=.06) - z if (o := {k: v for k, v in o.items() if k[1] < 0}) else .06 - z)
    print("points: distance to 20000 dots of a table against its true distance, %d postures: %.1f mm off on average, %.1f at most" % (len(E), 1e3 * np.mean(E), 1e3 * np.abs(E).max())); assert np.abs(E).max() < .012
    P = np.array([[.3, .2, 1.0], [.3, .2, 1.01]]); q = np.r_[LEGS, np.zeros(3), UPRIGHT, UPRIGHT * MIR]; w = c.world(points=P, up=PEL, thing=[.3, .2, 1., .05]); assert w["tree"] is None and w["tree2"] is not None
    c.put(q, F0); own = c.balls()[::7] + [0, 0, PEL]; w = c.world(points=own, up=PEL, now=[(q, F0)]); assert w["seen"] == 0, w["seen"]; print("my own skin among the points is left out")


def around():
    c = M.check(); rng = np.random.default_rng(4)
    for seen in (False, True):
        got = tried = bad = 0; S, N, add = [], [], []
        for a, g, t, w in ways(80 if not seen else 50, 9):
            if seen: P = np.c_[rng.uniform(t[0], t[0] + .5, 20000), rng.uniform(-.7, .7, 20000), np.full(20000, t[1])] + rng.normal(0, .002, (20000, 3)); wp = c.world(points=P, up=PEL, now=[(np.r_[LEGS, a], F0)])
            else: wp = w
            X = M.smooth(np.array([a, g])); r = M.gaps(X["rows"], LEGS, F0, wp, .02)
            if r["free"] or min(c.at(np.r_[LEGS, g], F0, wp).values(), default=9) < .025: continue
            tried += 1; s = time.process_time(); y, h, put, n = M.plan(None, np.array([a, g]), LEGS, F0, wp, .02, True, 1., .1, None); S.append(time.process_time() - s); N.append(n)
            if y is None: continue
            got += 1; add.append(y["seconds"] - X["seconds"]); bad += min(truth(c, np.r_[LEGS, x], F0, w) for x in M.dense(y["rows"], .004)[0]) < .015
        print("around, table %s: %d blocked ways, %d ways around found, %d of them closer than 1.5 cm by the other function; computing %.2f s (middle), %.2f (9 of 10), %.2f (worst); the way takes %.2f s longer" % ("as 20000 dots" if seen else "as edge and height", tried, got, bad, *np.percentile(S, [50, 90, 100]), np.median(add)), flush=True); assert bad == 0 and got >= .85 * tried


if __name__ == "__main__":
    t = time.time(); timing(); closeness(); around(); print("ok (%.0f s)" % (time.time() - t))
