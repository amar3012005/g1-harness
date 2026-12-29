"""How I move from posture to posture: does any part of me come too close on the way, how fast may each joint go, is there a way around, and how did the movement really go.
Everything here is worked out from what I can sense: my own body model, my joints, points my eyes measured, a table edge my code gives.  The simulator's true state is never read.
Origin: checking every row of a path against table and body, and "a pair that is close already may stay close": Unitree RobotSkills, commit d47e565, r1d-microwave-bread/src/motion/self_clearance.py, Apache-2.0; changed: G1 with Dex3, both arms, table, camera points, gap between order and joint, answers.
Smoothing by two moving averages in a row: idea from the same repository, r17a-bathroom-tidy/src/r1task/real/link.py (plan_timing, one average); written anew with limits per joint and a jerk limit.  Going around: RRT-Connect (Kuffner and LaValle 2000), written anew.
Tests: python -m homes.test_motion (no robot), python -m homes.test_motion_robot (one robot)"""
import math, time, numpy as np, mujoco
from scipy.spatial import ConvexHull, cKDTree
from . import world as W, joints as J      # these know where `teach` lies
from teach.pm_tracker import DT
SIDES = ("left", "right"); UP = [s + "_joint" for s in ["waist_yaw", "waist_roll", "waist_pitch"] + [a + "_" + k for a in SIDES for k in ("shoulder_pitch", "shoulder_roll", "shoulder_yaw", "elbow", "wrist_roll", "wrist_pitch", "wrist_yaw")]]
LEVER = np.array([.6, .7, .7] + [.6, .6, .4, .4, .15, .2, .2] * 2)      # metres my fingertips move at most when this joint turns by one radian
# rad/s, rad/s2, rad/s3 for the 17 upper joints, then for a hand closure (0 to 1), then for a finger joint
V = np.array([1.5, 1., 1.] + [3.] * 4 + [4.] * 3 + [3.] * 4 + [4.] * 3); A = np.array([5., 4., 4.] + [12.] * 4 + [16.] * 3 + [12.] * 4 + [16.] * 3); JERK = np.array([40., 30., 30.] + [120.] * 4 + [160.] * 3 + [120.] * 4 + [160.] * 3)
HAND, FINGER = (4., 40., 600.), (6., 60., 900.)
SEE = .06      # metres: farther away I only say "more than"


def limits(width, speed=1., given=None):
    """(speed, change of speed, jerk) for each column.  speed: 2 = everything in half the time"""
    n = width - 17; more = HAND if n == 2 else FINGER; L = [np.r_[a, np.full(n, m)] for a, m in zip((V, A, JERK), more)] if n else [V, A, JERK]
    for i, g in enumerate(given or ()):
        if g is not None: L[i] = np.broadcast_to(np.asarray(g, float), (width,)).copy()
    if any((x <= 0).any() or not np.isfinite(x).all() for x in L): raise ValueError("limits are positive numbers")
    k = float(np.clip(speed, .05, 3)); return [x * k ** (i + 1) for i, x in enumerate(L)]


# ------------------------------------------------------------------------------------------------ timing
def one(d, L):
    """quickest smooth step along a straight joint line: widths of three averages (D >= T1 + T2, T1 >= T2) whose product is the usual 7-part S-curve"""
    with np.errstate(divide="ignore"): v, a, j = (float(np.min(l / np.maximum(np.abs(d), 1e-12))) for l in L)
    def ramp(v): return (v / a, a / j) if v >= a * a / j else (math.sqrt(v / j),) * 2
    if 1 / v < sum(ramp(v)):      # too short to reach full speed
        u = a * (math.sqrt((a / j) ** 2 + 4 / a) - a / j) / 2; v = u if u >= a * a / j else (j / 4) ** (1 / 3)
    return (max(1 / v, sum(ramp(v))), *ramp(v))


def track(P, seg, t, der=0):
    """posture (or its der-th change) at times t.  seg: (start, D, T1, T2) for every piece of the way"""
    out = np.tile(P[0], (len(t), 1)) if der == 0 else np.zeros((len(t), P.shape[1])); p = 3 - der
    for d, (t0, D, a, b) in zip(np.diff(P, axis=0), seg):
        s = np.zeros(len(t))
        for x, sx in ((0, 1), (D, -1)):
            for y, sy in ((0, 1), (a, -1)):
                for z, sz in ((0, 1), (b, -1)): u = t - (t0 + x + y + z); s += sx * sy * sz * (np.where(u > 0, u, 0) ** p if p else (u > 0)) / math.factorial(p)
        out += (s / (D * a * b))[:, None] * d
    return out


def knots(seg): return np.unique(np.concatenate([[t0 + x + y + z for x in (0, D) for y in (0, a) for z in (0, b)] for t0, D, a, b in seg]))


def over(P, seg, L, since=0.):
    """how much the way breaks the limits: 1 = exactly at the limit.  Change of speed is straight between the knots and jerk constant, so looking there is exact"""
    k = knots(seg); k = k[k >= since - 1e-9]; m = (k[1:] + k[:-1]) / 2; f = np.unique(np.r_[k, np.linspace(k[0], k[-1], 80)])
    return max(float((np.abs(track(P, seg, x, i + 1)) / L[i]).max()) for i, x in ((0, f), (1, k), (2, m[np.diff(k) > 1e-7])))


def passes(P, seg, last=False):
    """how close the way comes to each posture in between: largest miss of a joint, rad"""
    if len(P) < 3: return []
    e = seg[-1]; T = e[0] + sum(e[1:])
    if last: e = seg[-2]; q = track(P, seg, np.linspace(e[0], T, 50)); return [float(np.abs(q - P[-2]).max(1).min())]
    q = track(P, seg, np.linspace(0, T, max(50, int(T / .01)))); return [float(np.abs(q - p).max(1).min()) for p in P[1:-1]]


def time_way(P, L, cut):
    """starts and widths for every piece so that all limits hold and every posture in between is passed within `cut`"""
    d = np.diff(P, axis=0); S = [one(x, L) for x in d]; seg = [(0., *S[0])]
    for i in range(1, len(S)):      # the next piece starts while the last one still slows down, as early as the limits allow
        t0, D, a, b = seg[-1]; best = None
        for x in np.linspace(0, 1, 13 if len(S) < 9 else 2):
            g = seg + [(t0 + D + x * (a + b), *S[i])]
            if x == 1 or cut > 0 and over(P[:i + 2], g, L, t0) <= 1.0001 and passes(P[:i + 2], g, True)[0] <= cut: best = g; break
        seg = best
    end = lambda g: g[-1][0] + sum(g[-1][1:])
    if len(S) > 2 and cut > 0:      # many short pieces: run through all of them at one pace and smooth the whole
        w = np.maximum((np.abs(d) / L[0]).max(1), 1e-4)
        for f in (1, .85, .7, .55, .4, .3, .2, .12, .07):
            D = w / f; s = np.r_[0, np.cumsum(D)[:-1]]
            for r in (.35, .7, 1.):
                make = lambda T: [(x, y, T, T * r) for x, y in zip(s, D)]; lo, hi = .02, 2.
                if D.sum() + lo * (1 + r) >= end(seg) or over(P, make(hi), L) > 1: continue
                for _ in range(7): m = (lo + hi) / 2; lo, hi = (lo, m) if over(P, make(m), L) <= 1 else (m, hi)
                g = make(hi)
                if end(g) < end(seg) and max(passes(P, g)) <= cut: seg = g
    return seg


def smooth(postures, speed=1., cut=.1, given=None):
    """rows of 20 ms from the first posture to the last, at rest at both ends"""
    P = np.atleast_2d(np.asarray(postures, float))
    if P.ndim != 2 or P.shape[1] not in (17, 19, 31) or not 2 <= len(P) <= 200 or not np.isfinite(P).all(): raise ValueError("2 to 200 postures of 17, 19 or 31 finite numbers, the first is where I start")
    L = limits(P.shape[1], speed, given); K = [P[0]]
    for p in P[1:]:
        if np.abs(p - K[-1]).max() > 1e-6: K.append(p)
    if len(K) < 2: return dict(rows=P[-1:].copy(), seconds=DT, stops=0, passes=[])
    K = np.array(K); seg = time_way(K, L, float(cut)); T = seg[-1][0] + sum(seg[-1][1:]); n = max(1, math.ceil(T / DT - 1e-9)); R = track(K, seg, np.arange(1, n + 1) * T / n); R[-1] = K[-1]; return dict(rows=R, seconds=n * DT, passes=passes(K, seg), first=K[0])


def peaks(Q, dt=DT):
    """largest speed, change of speed and jerk of any joint, from differences between rows"""
    out = []; X = np.asarray(Q, float)
    for _ in range(3): X = np.diff(X, axis=0) / dt; out.append(np.abs(X).max(0) if len(X) else np.zeros(X.shape[1]))
    return out


# ------------------------------------------------------------------------------------------------ closeness
def group(n):
    if n == "table": return 7
    a = n.split("_")[0]; s = 0 if a == "left" else 3
    if "shoulder" in n: return s
    if "elbow" in n or "wrist_roll" in n: return s + 1
    if "wrist" in n or "_hand_" in n: return s + 2
    return 6
SAY = {"hand": "hand", "wrist_yaw": "hand", "wrist_pitch": "wrist", "wrist_roll": "forearm", "elbow": "forearm", "shoulder": "upper arm", "hip": "thigh", "knee": "shin", "ankle": "foot"}


def say(n):
    if n in ("table", "points"): return "the table" if n == "table" else "something I saw"
    if n in ("torso_link", "pelvis") or "waist" in n: return "my chest" if n == "torso_link" else "my hips"
    return "my %s %s" % (n.split("_")[0], next((v for k, v in SAY.items() if k in n), n))


class Check:
    """my body once more, only for measuring distances.  One for all robots of this process; keeps nothing between questions"""
    def __init__(self):
        s = mujoco.MjSpec.from_file(W.XML); t = s.worldbody.add_body(name="table", mocap=True, pos=[0, 0, -5]); t.add_geom(name="table_top", type=mujoco.mjtGeom.mjGEOM_BOX, size=[.4, 1.5, .015]); self.m = m = s.compile(); self.d = mujoco.MjData(m); G = mujoco.mjtGeom
        j = lambda n: m.jnt_qposadr[m.joint(n).id]; from journey import body as JB; from teach.rax_pick.env import HANDJ
        self.qa = np.array([j(n + "_joint") for n in JB.JOINTS]); self.hq = np.array([j(n) for n in HANDJ]); self.name = [m.body(b).name for b in range(m.nbody)]; self.grp = np.array([group(n) for n in self.name]); self.ishand = np.isin(self.grp, (2, 5))
        # who is measured against whom: left and right arm, both against trunk, legs and table; my hand and forearm against my own upper arm only where they are no neighbours
        A_, B_ = [1 << 0, 1 << 1, 1 << 2, 1 << 3, 1 << 4, 1 << 5, 1 << 6, 1 << 7], {0: (3, 4, 5, 6, 7), 1: (3, 4, 5, 6, 7), 2: (0, 3, 4, 5, 6, 7), 3: (6, 7), 4: (6, 7), 5: (3, 6, 7), 6: (), 7: ()}; m.body_contype[:] = 0; m.body_conaffinity[:] = 0; self.geoms = []
        for g in range(m.ngeom):
            b = int(m.geom_bodyid[g]); k = self.grp[b]; solid = (m.geom_contype[g] or m.geom_conaffinity[g]) and m.geom_type[g] != G.mjGEOM_PLANE and b > 0
            m.geom_contype[g], m.geom_conaffinity[g] = (A_[k], sum(A_[x] for x in B_[k])) if solid else (0, 0); m.geom_margin[g] = SEE if solid else 0
            if solid: m.body_contype[b] |= m.geom_contype[g]; m.body_conaffinity[b] |= m.geom_conaffinity[g]; m.body_margin[b] = SEE; k != 7 and self.geoms.append(g)
        p = m.body_parentid; self.near = {frozenset((b, int(x))) for b in range(1, m.nbody) for x in (p[b], p[p[b]])}; self.tb = m.body("table").id; self.spots()

    def spots(self):
        """my skin and flesh as small balls (place in the body, radius): distance to a point = distance to the middle minus the radius"""
        m = self.m; C, R, B = [], [], []; h = .010
        for g in self.geoms:
            t = m.geom_type[g]; z = m.geom_size[g]; a = m.geom_dataid[g]
            if t == mujoco.mjtGeom.mjGEOM_MESH: X = m.mesh_vert[m.mesh_vertadr[a]:m.mesh_vertadr[a] + m.mesh_vertnum[a]].astype(float)
            elif t == mujoco.mjtGeom.mjGEOM_BOX: X = np.array(np.meshgrid([-1, 1], [-1, 1], [-1, 1])).T.reshape(-1, 3) * z
            elif t == mujoco.mjtGeom.mjGEOM_CYLINDER: w = np.linspace(0, 2 * np.pi, 24, False); X = np.concatenate([np.c_[z[0] * np.cos(w), z[0] * np.sin(w), np.full(24, s * z[1])] for s in (-1, 1)])
            else: C.append(m.geom_pos[g][None]); R.append([z[0]]); B.append([m.geom_bodyid[g]]); continue
            H = ConvexHull(X); E = H.equations; lo, hi = X.min(0), X.max(0); n = np.maximum(3, np.ceil((hi - lo) / h).astype(int)); Y = np.stack(np.meshgrid(*[np.linspace(a_, b_, k) for a_, b_, k in zip(lo, hi, n)], indexing="ij"), -1).reshape(-1, 3); r = -(Y @ E[:, :3].T + E[:, 3]).max(1); Y, r = Y[r > .001], r[r > .001]
            T = X[H.simplices]; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; rng = np.random.default_rng(0); k = rng.choice(len(T), 6000, p=ar / ar.sum()); u = np.sort(rng.random((6000, 2)), 1); S = T[k, 0] * u[:, :1] + T[k, 1] * (u[:, 1:] - u[:, :1]) + T[k, 2] * (1 - u[:, 1:])      # skin
            keep = []; c = {}
            for i, q in enumerate(map(tuple, np.floor(S / .011).astype(int))): c.setdefault(q, i)
            S = S[list(c.values())]; o = np.argsort(-r); Y, r = Y[o], r[o]
            for i in range(len(Y)):      # a ball that lies almost inside a bigger one adds nothing
                if not keep or (np.linalg.norm(Y[keep] - Y[i], axis=1) + r[i] - r[keep]).min() > .004: keep.append(i)
            X = np.r_[Y[keep], S]; rr = np.r_[r[keep], np.zeros(len(S))]; M = np.zeros(9); mujoco.mju_quat2Mat(M, m.geom_quat[g]); C.append(X @ M.reshape(3, 3).T + m.geom_pos[g]); R.append(rr); B.append(np.full(len(X), m.geom_bodyid[g]))
        self.sc, self.sr, self.sb = np.concatenate(C), np.concatenate(R), np.concatenate(B).astype(int); self.arm = np.isin(self.grp[self.sb], range(6)); o = np.argsort(~self.arm, kind="stable"); self.sc, self.sr, self.sb, self.arm = self.sc[o], self.sr[o], self.sb[o], self.arm[o]; self.na = int(self.arm.sum()); self.part = []
        for b in np.unique(self.sb[:self.na]): i = np.flatnonzero(self.sb[:self.na] == b); X = self.sc[i]; c = (X.min(0) + X.max(0)) / 2; self.part.append((int(b), i, c, float((np.linalg.norm(X - c, axis=1) + self.sr[i]).max())))

    def put(self, q, f):
        """q: 29 joints, f: 14 finger joints; my pelvis is the middle of this little world"""
        d = self.d; d.qpos[:] = 0; d.qpos[3] = 1; d.qpos[self.qa] = q; d.qpos[self.hq] = f; mujoco.mj_kinematics(self.m, d)

    def balls(self, n=None): X = self.d.xmat.reshape(-1, 3, 3); b = self.sb[:n]; return self.d.xpos[b] + np.einsum("nij,nj->ni", X[b], self.sc[:n])

    def world(self, table=None, level=np.eye(3), up=0., points=None, thing=None, now=None):
        """what is around me, in my pelvis frame.  now: [(joints, fingers)] as I stand and as I stood when I looked, to leave my own body out of what I saw"""
        o = dict(table=None, tree=None, tree2=None)
        if table is not None:
            t = [*map(float, table), 0.][:3]; a = math.radians(t[2]); u = np.array([math.cos(a), math.sin(a), 0]); X = np.stack([u, [-u[1], u[0], 0], [0, 0, 1]], 1); p = np.array([t[0], 0, t[1]]) + .4 * u - [0, 0, .015]; q = np.zeros(4); mujoco.mju_mat2Quat(q, (level.T @ X).ravel()); o["table"] = (level.T @ (p - [0, 0, up]), q)
        if points is not None:
            P = np.asarray(points, float).reshape(-1, 3); P = P[np.isfinite(P).all(1)]; P = P[(np.abs(P) < 2.5).all(1)]
            if len(P): k = np.floor(P / .008).astype(np.int64); k = (k[:, 0] + 1000) * 4000000 + (k[:, 1] + 1000) * 2000 + k[:, 2] + 1000; _, i, n = np.unique(k, return_inverse=True, return_counts=True); P = np.stack([np.bincount(i.ravel(), P[:, c]) for c in range(3)], 1) / n[:, None]
            M = np.zeros(len(P), bool) if thing is None else np.linalg.norm(P - np.asarray(thing[:3], float), axis=1) < float(thing[3]); P = (P - [0, 0, up]) @ level
            if now is not None and len(P):
                T = cKDTree(P); drop = np.zeros(len(P), bool)
                for s in now: self.put(*s); L = T.query_ball_point(self.balls(), self.sr + .02); drop[[i for x in L for i in x]] = True
                o["mine"] = int(drop.sum()); P, M = P[~drop], M[~drop]
            o["seen"] = len(P); o["tree"] = cKDTree(P[~M]) if (~M).any() else None; o["tree2"] = cKDTree(P[M]) if M.any() else None
        return o

    def at(self, q, f, w):
        """{(part of me, what): metres} of everything nearer than 6 cm; negative: inside"""
        m, d = self.m, self.d; self.put(q, f)
        if w["table"]: d.mocap_pos[0], d.mocap_quat[0] = w["table"]
        else: d.mocap_pos[0] = [0, 0, -5]
        b = self.tb; d.xpos[b] = d.mocap_pos[0]; X = np.zeros(9); mujoco.mju_quat2Mat(X, d.mocap_quat[0]); d.xmat[b] = X; g = m.body_geomadr[b]; d.geom_xpos[g] = d.xpos[b]; d.geom_xmat[g] = X; mujoco.mj_comPos(m, d); mujoco.mj_collision(m, d); o = {}; n = d.ncon
        if n:
            c = d.contact; G = m.geom_bodyid[c.geom[:n]]; D = c.dist[:n]
            for (x, y), z in zip(G.tolist(), D.tolist()):
                if frozenset((x, y)) in self.near: continue
                if z > SEE: continue
                if self.grp[x] > 5: x, y = y, x
                k = (x, y); o[k] = min(o.get(k, 9.), z)
        if w["tree"] or w["tree2"]:
            R = d.xmat.reshape(-1, 3, 3)
            for t, hands in ((w["tree"], True), (w["tree2"], False)):
                if t is None: continue
                for (b, i, c, r), far in zip(self.part, t.query(np.array([d.xpos[b] + R[b] @ c for b, _, c, _ in self.part]))[0]):
                    if far - r > SEE or not hands and self.ishand[b]: continue
                    z = float((t.query(self.sc[i] @ R[b].T + d.xpos[b], distance_upper_bound=SEE + .06)[0] - self.sr[i]).min())
                    if z < SEE: o[(b, -1)] = min(o.get((b, -1), 9.), z)
        return o

    def words(self, k): return say(self.name[k[0]]), say("points" if k[1] < 0 else self.name[k[1]])


_c = None


def check():
    global _c
    if _c is None: _c = Check()
    return _c


def fingers(R, now):
    """14 finger joints for every row"""
    from teach.rax_pick.env import CLOSED
    if R.shape[1] == 31: return R[:, 17:]
    if R.shape[1] == 19: return np.hstack([R[:, 17:18] * CLOSED["left"], R[:, 18:19] * CLOSED["right"]])
    return np.tile(now, (len(R), 1))


def dense(R, step):
    """rows so that no part of me moves farther than `step` metres from one to the next; which row (with fraction) each one is"""
    if len(R) < 2: return R, np.zeros(1)
    s = np.r_[0, np.cumsum(np.abs(np.diff(R[:, :17], axis=0)) @ LEVER)]; n = max(1, math.ceil(s[-1] / step)); s = s + np.arange(len(s)) * 1e-9; x = np.linspace(0, s[-1], n + 1); i = np.interp(x, s, np.arange(len(R))); a = np.minimum(i.astype(int), len(R) - 2); f = (i - a)[:, None]; return R[a] * (1 - f) + R[a + 1] * f, i


def gaps(R, legs, now, w, near, step=.008):
    """measures the whole way.  R: rows as my joints will really be"""
    c = check(); X, at = dense(R, step); F = fingers(X, now); best = {}; bad = None; start = {}; last = {}; low = None
    for i, (x, f) in enumerate(zip(X, F)):
        o = c.at(np.r_[legs, x[:17]], f, w)
        if i == 0: start = dict(o)
        if i == len(X) - 1: last = o
        for k, z in o.items():
            kind = "seen" if k[1] < 0 else "table" if c.name[k[1]] == "table" else "me"
            if kind not in best or z < best[kind][0]: best[kind] = (z, k, i)
            if z < min(near, start.get(k, 9.) - .005) and (bad is None or z < bad[0]): bad = (z, k, i)
            if bad is not None and low is None: low = i
    cm = lambda z: round(100 * z, 1); n = max(1, len(R) - 1); r = dict(free=bad is None, near_cm=cm(near))
    for k in ("table", "seen", "me"): r[k + "_cm"] = cm(best[k][0]) if k in best else None
    b = bad or (min(best.values()) if best else None)
    if b: z, k, i = b; p, q = c.words(k); r.update(row=int(round(at[i])), at=round(float(at[i] / n), 2), part=p[3:], what=q, cm=cm(z), says="%s comes within %.1f cm of %s after %d %% of the way" % (p, 100 * z, q, 100 * at[i] / n) if z > 0 else "%s goes %.1f cm into %s after %d %% of the way" % (p, -100 * z, q, 100 * at[i] / n))
    else: r.update(row=None, at=None, part=None, what=None, cm=None, says="nothing comes nearer than %d cm" % (100 * SEE))
    r["first_too_near"] = None if low is None else round(float(at[low] / n), 2); r["at_the_end_cm"] = cm(min(last.values())) if last else None; r["at_the_start_cm"] = cm(min(start.values())) if start else None; return r


# ------------------------------------------------------------------------------------------------ going around
class Tree:
    """a quick search in the joints that move.  Counts distance questions, not seconds, so the same question always gets the same answer"""
    def __init__(self, a, b, legs, now, w, near, lo, hi, most=2500, seed=0):
        self.c = check(); self.a, self.b, self.legs, self.now, self.w, self.lim, self.lo, self.hi = a, b, legs, now, w, near, lo, hi; self.on = np.flatnonzero(np.abs(b[:17] - a[:17]) > 1e-3); arms = [i for s in (3, 10) if np.any((self.on >= s) & (self.on < s + 7)) for i in range(s, s + 7)]; self.on = np.array(sorted({*self.on, *arms})); self.n = 0; self.most = most; self.rng = np.random.default_rng(seed); self.start = None; self.start = self.ask(a)
        self.end = self.ask(b); self.why = [(z, k) for k, z in self.end.items() if z < min(near, self.start.get(k, 9.) - .005)]

    def full(self, x, f): q = self.a[:17].copy(); q[self.on] = x; return q

    def ask(self, q):
        self.n += 1; return self.c.at(np.r_[self.legs, q[:17]], self.now, self.w)
    def ok(self, x): return all(z >= min(self.lim + .004, self.start.get(k, 9.) - .005, self.end.get(k, 9.) - .001) for k, z in self.ask(self.full(x, 0)).items())

    def edge(self, p, q, step=.022):
        """is the straight piece free?  the middle first: that finds trouble soonest"""
        n = max(1, math.ceil(float(np.abs(q - p) @ LEVER[self.on]) / step)); I = [n]; H = [(0, n)]
        while H:
            a, b = H.pop(0)
            if b - a > 1: m = (a + b) // 2; I.append(m); H += [(a, m), (m, b)]
        for i in I:
            if self.n > self.most: return False
            if not self.ok(p + (q - p) * i / n): return False
        return True

    def find(self):
        x0, x1 = self.a[self.on], self.b[self.on]; lo, hi = self.lo[self.on] + .05, self.hi[self.on] - .05; L = LEVER[self.on]
        if self.why: return None
        if self.edge(x0, x1): return [x0, x1]
        best = None; size = lambda P: sum(float(np.abs(np.subtract(q, p)) @ L) for p, q in zip(P, P[1:])); arm = (self.on >= 3) & (np.abs(L) > .3)      # one posture in between: shoulder and elbow change it most
        for i in range(60):
            if self.n > .3 * self.most: break
            m = x0 + self.rng.uniform(.2, .8) * (x1 - x0) + self.rng.normal(0, .25 + .012 * i, len(x0)) * np.where(arm, 1., .3); m = np.clip(m, lo, hi)
            if not self.ok(m) or best is not None and size([x0, m, x1]) >= size(best): continue
            if self.edge(x0, m) and self.edge(m, x1): best = [x0, m, x1]; self.most = min(self.most, self.n + 250)
        if best is None: best = self.grow(x0, x1, lo, hi, L)
        if best is None: return None
        self.most = self.n + 300      # shorter
        for _ in range(25):
            if self.n > self.most: break
            if len(best) > 3:
                i = int(self.rng.integers(0, len(best) - 2)); k = int(self.rng.integers(i + 2, len(best)))
                if self.edge(best[i], best[k]): best = best[:i + 1] + best[k:]
            else:
                i = int(self.rng.integers(1, len(best) - 1)); m = best[i] + self.rng.uniform(.15, .6) * (best[i - 1] + self.rng.uniform(.3, .7) * (best[i + 1] - best[i - 1]) - best[i])
                if self.edge(best[i - 1], m) and self.edge(m, best[i + 1]): best = best[:i] + [m] + best[i + 1:]
        return best

    def grow(self, x0, x1, lo, hi, L, step=.12):
        T = [([x0], [-1]), ([x1], [-1])]; k = 0
        def toward(t, x, far):
            N, P = t; i = int(np.argmin(np.abs(np.array(N) - x) @ L)); got = False
            while self.n < self.most:
                d = x - N[i]; s = float(np.abs(d) @ L); y = x if s <= step else N[i] + d * step / s
                if not self.edge(N[i], y): return i, False
                N.append(y); P.append(i); i = len(N) - 1
                if s <= step: return i, True
                if not far: return i, False
            return i, False
        while self.n < self.most:
            i, _ = toward(T[k], self.rng.uniform(lo, hi) if self.rng.random() > .3 else np.clip((x0 + x1) / 2 + self.rng.normal(0, .5, len(x0)), lo, hi), False); j, met = toward(T[1 - k], T[k][0][i], True)
            if met:
                back = lambda t, i: [t[0][i]] + (back(t, t[1][i]) if t[1][i] >= 0 else []); a, b = back(T[k], i)[::-1], back(T[1 - k], j); W_ = a + b[1:]; return W_ if k == 0 else W_[::-1]
            k = 1 - k
        return None


# ------------------------------------------------------------------------------------------------ in my body
GAIN, TREMBLE, LATE, HANG, MOST = 8., .5, 2, .9, 1500      # what a joint misses (against where it should have been 2 rows ago) is added to its order at 8 per second, smoothed; most of it, rad; rows in one call (30 s)


# My joints hang together: when one goes a radian farther, the orders of all have to stand this much farther off.  One row for each of the 17 upper joints that moves, 17 columns for the orders.
# Measured on this simulated body, standing, empty hands: a straight line through 147 random postures and their mirror images.  Only the correction uses it; as a forecast of where I arrive it was no help
PULLS = np.array("""
    1.49 0.36 0.00 -0.86 -0.59 -0.86 1.05 -0.05 0.24 -0.11 0.86 -0.59 -0.86 -1.05 -0.05 -0.24 -0.11
    -0.08 -0.06 -0.00 0.07 -0.10 0.22 0.01 0.06 -0.09 -0.06 -0.07 -0.10 0.22 -0.01 0.06 0.09 -0.06
    -0.00 -0.00 0.18 -0.08 0.02 -0.18 0.05 -0.08 0.07 -0.01 -0.08 -0.02 0.18 0.05 0.08 0.07 0.01
    -0.10 -0.05 -0.01 0.09 0.06 0.02 -0.08 -0.03 -0.03 0.06 -0.06 0.07 0.05 0.10 0.01 0.04 0.03
    -0.09 -0.05 -0.00 0.08 0.11 -0.19 -0.08 -0.05 -0.07 0.11 -0.04 0.09 -0.06 0.05 -0.03 0.00 0.08
    -0.08 -0.00 -0.00 -0.00 -0.08 0.20 -0.03 0.12 0.01 -0.11 -0.05 -0.02 0.13 0.06 0.05 -0.03 -0.04
    0.03 0.01 0.00 -0.05 -0.03 0.02 0.13 0.04 0.00 -0.01 0.02 -0.02 0.00 -0.05 -0.00 -0.01 -0.01
    0.01 0.01 -0.01 -0.01 -0.02 0.04 0.02 0.06 -0.05 -0.04 0.02 -0.03 -0.00 -0.01 0.02 0.02 0.00
    -0.02 -0.05 -0.01 0.04 0.01 -0.01 -0.06 0.03 0.44 0.01 -0.01 0.01 0.02 0.07 0.02 -0.19 -0.01
    -0.05 -0.02 0.00 0.04 0.08 -0.05 -0.01 -0.06 0.04 0.18 -0.02 0.07 -0.04 0.06 -0.01 0.01 0.06
    0.10 0.05 -0.01 -0.06 -0.07 -0.05 0.10 -0.01 0.04 -0.03 0.09 -0.06 -0.02 -0.08 0.03 -0.03 -0.06
    -0.09 -0.05 0.00 0.04 0.09 -0.06 -0.05 -0.03 -0.00 0.08 -0.08 0.11 -0.19 0.08 -0.05 0.07 0.11
    -0.08 -0.00 0.00 0.05 -0.02 0.13 -0.06 0.05 0.03 -0.04 0.00 -0.08 0.20 0.03 0.12 -0.01 -0.11
    -0.03 -0.01 0.00 0.02 0.02 -0.00 -0.05 0.00 -0.01 0.01 -0.05 0.03 -0.02 0.13 -0.04 0.00 0.01
    0.01 0.01 0.01 -0.02 -0.03 -0.00 0.01 0.02 -0.02 0.00 0.01 -0.02 0.04 -0.02 0.06 0.05 -0.04
    0.02 0.05 -0.01 -0.01 -0.01 -0.02 0.07 -0.02 -0.19 0.01 0.04 -0.01 0.01 -0.06 -0.03 0.44 -0.01
    -0.05 -0.02 -0.00 0.02 0.07 -0.04 -0.06 -0.01 -0.01 0.06 -0.04 0.08 -0.05 0.01 -0.06 -0.04 0.18""".split(), float).reshape(17, 17)


def upper(P):
    """postures of 17, 19, 31 numbers (waist 3, arms 14, then hands or fingers) or of all 29 joints -> rows of 17, 19 or 31"""
    P = np.atleast_2d(np.asarray(P, float))
    if P.ndim != 2 or P.shape[1] not in (17, 19, 29, 31) or not 1 <= len(P) <= MOST or not np.isfinite(P).all(): raise ValueError("1 to %d postures of 17, 19, 29 or 31 finite numbers" % MOST)
    return P[:, 12:] if P.shape[1] == 29 else P


def here(w): return w.q_cmd[12:29].copy(), np.mean([w.encoders() for _ in range(8)], 0)


def grip(w):
    """14 finger joints as ordered now"""
    from teach.rax_pick.env import CLOSED
    return np.asarray(w.fing, float).copy() if w.fing is not None else np.r_[w.Q[1][29] * CLOSED["left"], w.Q[1][30] * CLOSED["right"]]


def full(w, P, first):
    """my posture now in front, and hands in every row the way my body takes them.  Hands that are not named stay as they are"""
    from teach.rax_pick.env import CLOSED
    n = P.shape[1]
    if n == 31 or w.fing is not None:
        f0 = grip(w); F = P[:, 17:] if n == 31 else np.hstack([P[:, 17:18] * CLOSED["left"], P[:, 18:19] * CLOSED["right"]]) if n == 19 else np.tile(f0, (len(P), 1))
    else: f0 = w.Q[1][29:31].copy(); F = P[:, 17:] if n == 19 else np.tile(f0, (len(P), 1))
    return np.vstack([np.r_[first, f0], np.hstack([P[:, :17], F])])


def around_me(w, table, points, thing, q, f):
    if isinstance(points, str) or points is not None and len(points) and isinstance(points[0], str): points = np.concatenate([w.see(c)[1][::3, ::3].reshape(-1, 3) for c in ([points] if isinstance(points, str) else points)])
    B, up = J.level(w); return check().world(table, B, up, points, thing, [(q, f)] + [(a, b) for t, a, b in getattr(w, "shots", []) if w.steps - t < 1000 and np.abs(a[12:] - q[12:]).max() > .02])


def path_gap(w, rows, near=.02, table=None, points=None, thing=None, orders=False):
    """orders: the rows are orders as for joint_rows; what my joints hang behind their orders now is taken off them"""
    R = upper(rows); legs = np.asarray(rows, float)[0][:12] if np.asarray(rows).shape[-1] == 29 else None; o, q = here(w); f = w.fingers()[0]; hang = o - q[12:]; X = R.copy()
    if orders: X[:, :17] -= hang
    W_ = around_me(w, table, points, thing, q, f); r = gaps(X, q[:12] if legs is None else legs, f, W_, float(near)) if X.shape[1] == 17 else gaps(X, q[:12], f, W_, float(near)); return r | dict(points_used=W_.get("seen"), points_on_me=W_.get("mine"), orders_ahead_of_joints=round(float(np.abs(hang).max()), 3))


def smooth_rows(w, postures, speed=1., cut=.1, limits=None, start=None):
    P = upper(postures); P = full(w, P, w.q_cmd[12:29]) if start is None else np.vstack([full(w, P[:1], upper(start)[0][:17])[:1], full(w, P, P[0][:17])[1:]]); r = smooth(P, speed, cut, limits); p = peaks(np.vstack([P[:1], r["rows"]])); return dict(rows=r["rows"].round(6).tolist(), seconds=round(r["seconds"], 2), passes=[round(x, 3) for x in r["passes"]], speed=round(float(p[0][:17].max()), 2), change=round(float(p[1][:17].max()), 1), jerk=round(float(p[2][:17].max())))


def plan(w, P, legs, f, W_, near, go_around, speed, cut, given):
    """-> rows or None, closeness of them, postures in between that I put in, distance questions"""
    r = smooth(P, speed, cut, given); g = gaps(r["rows"] if len(r["rows"]) > 1 else P, legs, f, W_, near); put = []; asked = 0
    if g["free"] or not go_around and cut == 0: return (r if g["free"] else None), g, put, asked
    if cut > 0:
        r0 = smooth(P, speed, 0, given); g0 = gaps(r0["rows"], legs, f, W_, near)
        if g0["free"]:
            for c in (cut / 2, cut / 4):
                r = smooth(P, speed, c, given); g = gaps(r["rows"], legs, f, W_, near)
                if g["free"]: return r, g, put, asked
            return r0, g0, put, asked
    if not go_around: return None, g, put, asked
    K = [P[0]]; lo, hi = check().m.jnt_range[[check().m.joint(n).id for n in UP]].T
    for a, b in zip(P, P[1:]):
        t = Tree(a, b, legs, fingers(b[None], f)[0], W_, near, lo, hi); x = t.find(); asked += t.n
        if x is None:
            if t.why: z, k = min(t.why); g = g | dict(says="a posture I was asked to go to is itself too near: %s %.1f cm from %s" % (check().words(k)[0], 100 * z, check().words(k)[1]))
            else: g = g | dict(says=g["says"] + "; I found no way around with %d questions" % asked)
            return None, g, put, asked
        for y in x[1:-1]: k = b.copy(); k[:17] = t.full(y, f); K.append(k); put.append(k[:17])
        K.append(b)
    for c in (cut, cut / 2, cut / 4, 0):
        r = smooth(np.array(K), speed, c, given); h = gaps(r["rows"], legs, f, W_, near)
        if h["free"]: return r, h, put, asked
    return None, g, put, asked


def free_rows(w, postures, near=.02, table=None, points=None, thing=None, speed=1., cut=.1, limits=None, go_around=True):
    """rows (as my joints shall really be) that keep `near` metres of air, or the plain reason why not"""
    t = time.process_time(); o, q = here(w); P = full(w, upper(postures), q[12:]); f = w.fingers()[0]; W_ = around_me(w, table, points, thing, q, f); r, g, put, n = plan(w, P, q[:12], f, W_, float(near), go_around, speed, float(cut), limits)
    return dict(found=r is not None, rows=None if r is None else r["rows"].round(6).tolist(), seconds=None if r is None else round(r["seconds"], 2), put_in=[x.round(4).tolist() for x in put], questions=n, thought_s=round(time.process_time() - t, 2)) | g


def smooth_move(w, postures, speed=1., cut=.1, near=None, table=None, points=None, thing=None, go_around=True, firm=None, stop_at=None, correct=True, settle=.8, limits=None):
    """one movement in one call.  The postures are where my joints shall really be; what they hang behind is added to their orders, smoothly, all the way"""
    if w.walk: raise ValueError("I stand still for joint rows")
    o, q = here(w); hang = np.clip(o - q[12:], -HANG, HANG); P = full(w, upper(postures), o - hang); f = w.fingers()[0]; seen = {}
    if near is None: r = smooth(P, speed, float(cut), limits)
    else:
        r, seen, put, n = plan(w, P, q[:12], f, around_me(w, table, points, thing, q, f), float(near), go_around, speed, float(cut), limits); seen = seen | dict(put_in=len(put))
        if r is None: return dict(moved=False) | seen
    R = r["rows"]; n = len(R); X = np.vstack([R, np.tile(R[-1], (max(0, int(round(float(settle) / DT))) if correct else 0, 1))])
    if len(X) > MOST: raise ValueError("this movement would take %.0f s, the most is %.0f s" % (len(X) * DT, MOST * DT))
    base = X.copy(); base[:, :17] += hang; e1 = np.zeros(17); e2 = np.zeros(17); c = np.zeros(17); Q = []; O = []; quiet = [0]

    def each(i):
        q = w.encoders()[12:]; Q.append(q); O.append(w.q_cmd[12:29].copy())
        if not correct: return None
        e1[:] += TREMBLE * (X[max(0, i - LATE), :17] - q - e1); e2[:] += TREMBLE * (e1 - e2); c[:] = np.clip(c + GAIN * DT * (e2 + e2 @ PULLS), -HANG - hang, HANG - hang)
        if i >= n: quiet[0] = quiet[0] + 1 if np.abs(e2).max() < CLOSE else 0
        return False if quiet[0] >= 5 else c
    a = J.rows(w, base, firm, stop_at, most=MOST, each=each); w.moved = dict(real=np.array(Q), ordered=np.array(O), first=o)      # w.moved: for movement() afterwards
    q = np.mean([w.encoders() for _ in range(8)], 0); H = [J.hands(w, np.r_[q[:12], x]) for x in (q[12:], X[-1, :17])]; miss = {s + "_misses_mm": round(1000 * float(np.linalg.norm(np.subtract(H[0][s]["center"], H[1][s]["center"]))), 1) for s in SIDES}
    return dict(moved=True, planned_s=round(r["seconds"], 2), seconds=round(len(Q) * DT, 2)) | a | miss | dict(joint_misses=round(float(np.abs(q[12:] - X[-1, :17]).max()), 3), passes=[round(x, 3) for x in r["passes"]]) | seen


CLOSE = .008


def fit(Q, half=5):
    """speed, change of speed and jerk of trembling measurements: a cubic through 11 rows around each (0.2 s)"""
    t = np.arange(-half, half + 1) * DT; M = np.linalg.pinv(np.stack([t ** k for k in range(4)], 1)); Q = np.asarray(Q, float)
    if len(Q) <= 2 * half: return [np.zeros((1, Q.shape[1]))] * 3
    S = np.lib.stride_tricks.sliding_window_view(Q, 2 * half + 1, axis=0); return [S @ M[1], 2 * S @ M[2], 6 * S @ M[3]]


def movement(w):
    """how my last smooth_move went: what I ordered and what my joints felt"""
    m = getattr(w, "moved", None)
    if not m: return None
    o = peaks(np.vstack([m["first"], m["ordered"]])); r = fit(m["real"]); names = [x[:-6] for x in UP]; top = lambda X: round(float(np.max(np.abs(X))), 2); return dict(rows=len(m["real"]), ordered=dict(speed=top(o[0]), change=top(o[1]), jerk=top(o[2])), ordered_smoothed=dict(zip(("speed", "change", "jerk"), map(top, fit(m["ordered"])))), felt_smoothed=dict(zip(("speed", "change", "jerk"), map(top, r))), most_behind={n: round(float(x), 3) for n, x in zip(names, np.abs(m["ordered"] - m["real"]).max(0)) if x > .05})
