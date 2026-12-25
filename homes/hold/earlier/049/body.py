"""My arm, joint by joint, as in first_ball/motion.py: waist and arm planned together, then every 0.2 s each
arm joint is measured and its own error added up.  Level frame: ahead, left, up from the floor, origin under my pelvis."""
import math, numpy as np

WAIST = [12, 13, 14]; ARM = {"left": list(range(15, 22)), "right": list(range(22, 29))}
CORR_MAX = .5; TICKS = 10
FOLD = np.array([.5, .2, 0, -1., 0, 0, 0]); MIRROR = np.array([1, -1, -1, 1, -1, 1, -1.])
FLIP = np.array([1, -1, -1, -1, -1, -1, -1.])
STARTS = [np.array([-.80, .33, .07, .07, -.36, .92, 0]), np.array([-1.30, .50, -.66, .69, .66, .46, -1.]), np.array([-.60, .60, 0, .30, 0, .30, 0])]      # left arm: from the side, slanted, in between


def unit(v): v = np.asarray(v, float); return v/np.linalg.norm(v)


def orient(side, pitch, yaw=0., roll=0.):
    """fingers and palm, degrees.  pitch: fingers below horizontal; yaw > 0: turned inward; roll 0: palm inward, 90: palm down"""
    s = 1 if side == "left" else -1; p, y, r = np.radians([pitch, yaw, roll])
    ahead, inward, up = np.array([1., 0, 0]), np.array([0, -s, 0.]), np.array([0, 0, 1.])
    h = math.cos(y)*ahead+math.sin(y)*inward; lat = -math.sin(y)*ahead+math.cos(y)*inward
    return math.cos(p)*h-math.sin(p)*up, math.cos(r)*lat+math.sin(r)*(-math.sin(p)*h-math.cos(p)*up)


def fingers(turn, c, u=1., v=1., middle=1.):
    """7 finger joints of the left hand; c < 0 opens the thumb further"""
    if c < 0: return np.array([turn, 1.5*c, 0, 0, 0, 0, 0])
    return np.array([turn, .9*c, 1.4*c, -1.5*c*u, -1.6*c*v, -1.5*c*u*middle, -1.6*c*v*middle])


def blend(body, way):
    """one flowing movement through several places.  way: [(29 joints, 14 fingers, seconds, start)]; a leg may begin before the last one ends"""
    c0, f0 = body.cmd.copy(), body.f.copy(); end = max(t+sec for _, _, sec, t in way); n = max(2, math.ceil(end*50/TICKS))
    for i in range(1, n+1):
        c, f, cp, fp = c0.copy(), f0.copy(), c0, f0
        for g, h, sec, t in way:
            a = min(1., max(0., (i*TICKS/50-t)/sec)); a = a*a*(3-2*a); c = c+a*(g-cp); f = f+a*(h-fp); cp, fp = g, h
        body.send(c, f, TICKS)
    body.sense()


class Body:
    def __init__(s, bot):
        s.bot = bot; s.sense(); s.cmd = s.ordered.copy(); s.f = s.fj.copy(); s.firm = [2, 2]; s.ww = s.cmd[WAIST].copy(); s.wc = np.zeros(3)

    def waist(s, w):
        """the order that really turns my waist to w: alone it stops half way (ordered .42, arrived .18)"""
        s.ww = np.array(w, float); return np.clip(s.ww+s.wc, s.lo[WAIST]+.01, s.hi[WAIST]-.01)

    def waist_error(s, gain): s.wc = np.clip(s.wc+gain*(s.ww-s.q[WAIST]), -.5, .5)

    def sense(s):
        j = s.bot.joint_sense(); A = lambda k: np.array(j[k], float)
        s.q, s.ordered, s.lo, s.hi = A("joints"), A("ordered"), A("lower"), A("upper"); s.L = A("level_from_pelvis"); s.up = float(j["pelvis_up"])
        s.fj, s.ft = A("finger_joints"), A("finger_torques"); s.H = j["hands"]; return s

    def hand(s, side):
        h = s.H[side]; return s.L@np.array(h["center"], float)+[0, 0, s.up], s.L@np.array(h["fingers"], float), s.L@np.array(h["palm"], float)

    def torque(s, side): i = 0 if side == "left" else 7; return s.ft[i:i+7]

    def fk(s, side, Q):
        """rows of 29 joints -> centers, fingers, palms in the pelvis frame"""
        Q = np.atleast_2d(Q); out = s.bot.fk([list(map(float, x)) for x in Q])
        if isinstance(out, dict) and side in out: h = out[side]; return [np.atleast_2d(np.array(h[k], float)) for k in ("center", "fingers", "palm")]
        return [np.array([(o.get("hands", o))[side][k] for o in out], float) for k in ("center", "fingers", "palm")]

    def send(s, goal, fing, ticks):
        a = np.linspace(0, 1, ticks+1)[1:, None]; g0 = np.r_[s.cmd[12:29], s.f]; g1 = np.r_[goal[12:29], fing]
        s.bot.joint_rows((g0+a*(g1-g0)).tolist(), firm=list(s.firm)); s.cmd = np.array(goal, float); s.f = np.array(fing, float)


class Arm:
    def __init__(s, body, side):
        s.b, s.side = body, side; s.ids = ARM[side]; s.sign = 1 if side == "left" else -1; s.want = None; s.corr = np.zeros(7); s.k = 0 if side == "left" else 7

    nom = None

    def nominal(s): return np.array([-.3, .42*s.sign, 0, .15, 0, 0, 0]) if s.nom is None else s.nom

    def natural(s, roll, pitch=-.3): s.nom = np.array([pitch, roll*s.sign, 0, .15, 0, 0, 0])

    def clearance(s, q, edge, table):
        """how high my forearm passes over the table (m).  My elbow is the middle of the circle my hand makes when only the elbow turns"""
        Q = np.repeat(np.asarray(q, float)[None], 3, 0); Q[0, s.ids[3]] -= .5; Q[2, s.ids[3]] += .5; c, f, _ = s.b.fk(s.side, Q); u, v = c[0]-c[1], c[2]-c[1]; w = np.cross(u, v)
        E = c[1]+(np.cross(w, u)*float(v@v)+np.cross(v, w)*float(u@u))/(2*float(w@w)+1e-15)
        a, h = s.b.L@E+[0, 0, s.b.up], s.b.L@(c[1]-.10*f[1])+[0, 0, s.b.up]; P = a+np.linspace(0, 1, 21)[:, None]*(h-a); k = P[:, 0] > edge-.04
        return float(P[k, 2].min()-table) if k.any() else .3

    def hold(s, g7):
        """all 14 finger joints with this hand at g7 (left-hand signs)"""
        f = s.b.f.copy(); f[s.k:s.k+7] = np.asarray(g7)*(1 if s.sign > 0 else FLIP); return f

    def solve(s, pos, f, p, q0, free, post, weight, rounds=12):
        q = np.array(q0, float); free = np.array(free); lo = s.b.lo[free]+.03; hi = s.b.hi[free]-.03; n = len(free)

        def res(Q):
            Q = np.atleast_2d(Q); c, a, b = s.b.fk(s.side, Q); return np.hstack([(c-pos)/.005, (a-f)/.05, (b-p)/.05, (Q[:, free]-post)*weight])
        lam = 1e-2
        for _ in range(rounds):
            Q = np.repeat(q[None], n+1, 0); Q[np.arange(1, n+1), free] += 1e-3; R = res(Q); r = R[0]; J = (R[1:]-r).T/1e-3; g = J.T@r; T = []
            J[:, ((q[free] <= lo+1e-6) & (g > 0)) | ((q[free] >= hi-1e-6) & (g < 0))] = 0; H = J.T@J      # a joint at its limit stays there, the others do the work
            for l in (lam/6, lam, lam*6, lam*36, lam*400):
                d = -np.linalg.solve(H+l*np.diag(np.diag(H))+1e-6*np.eye(n), J.T@r); d *= min(1, .4/(np.abs(d).max()+1e-9)); q1 = q.copy(); q1[free] = np.clip(q[free]+d, lo, hi); T.append(q1)
            e = (res(np.array(T))**2).sum(1); i = int(np.argmin(e))
            if e[i] >= r@r:                                          # steps too bold, not yet the end: smaller ones once more
                if lam >= 5: break
                lam = min(1e3, lam*1000); continue
            small = np.abs(T[i]-q).max() < 1e-3; q = T[i]; lam = float(np.clip(lam*(1/6, 1, 6, 36, 400)[i], 1e-5, 1e3))
            if small: break
        return q, float(np.linalg.norm(s.b.fk(s.side, q)[0][0]-pos))

    def pel(s, pos, f, p): L = s.b.L.T; return L@(np.asarray(pos, float)-[0, 0, s.b.up]), L@f, L@p

    def plan(s, pos, f, p, waist=None):
        """whole posture for a hand pose: (29 joints, miss in m, smallest room of an arm joint)"""
        q0 = s.b.ordered.copy(); q0[WAIST] = 0 if waist is None else waist; q0[s.ids] = s.nominal()
        if waist is None: free, post, w = [12, 14]+s.ids, np.r_[0, .05, s.nominal()], np.r_[2.5, 1.5, np.full(7, .35)]
        else: free, post, w = s.ids, s.nominal(), np.full(7, .2)
        q, e = s.solve(*s.pel(pos, f, p), q0, free, post, w, 40)
        for start in STARTS:                                         # stuck in a bad posture (elbow at its limit): begin again from postures that worked
            if e < .006: break
            q0[s.ids] = start*(1 if s.sign > 0 else MIRROR); q1, e1 = s.solve(*s.pel(pos, f, p), q0, free, post, w, 40)
            if e1 < e: q, e = q1, e1
        a = np.array(s.ids); return q, e, float(np.minimum(q[a]-s.b.lo[a], s.b.hi[a]-q[a]).min())

    calm = False                                                     # True while I hold something: no change of posture

    def follow(s, pos, f, p, q0, weight, calm=False):
        """the next 7 joints on the way to a hand pose, and what they miss (m)"""
        goal = s.pel(pos, f, p); q, e = s.solve(*goal, q0, s.ids, s.nominal(), np.full(7, weight)); new = q[s.ids]
        if e > .012 and not (calm or s.calm):
            q1, e1, _ = s.plan(pos, f, p, np.asarray(q0, float)[WAIST])
            if e1 < .006: old = np.asarray(q0, float)[s.ids]; new, e = old+np.clip(q1[s.ids]-old, -.3, .3), e1
        return np.array(new, float), e

    def swing(s, q, fing, sec):
        """joint move, smooth start and end"""
        s.b.wc[:] = 0; g = s.b.cmd.copy(); g[WAIST] = s.b.waist(q[WAIST]); g[s.ids] = np.clip(q[s.ids]+s.corr, s.b.lo[s.ids]+.01, s.b.hi[s.ids]-.01); c0, f0 = s.b.cmd.copy(), s.b.f.copy(); f1 = s.hold(fing); n = max(2, round(sec*50/TICKS))
        for k in range(1, n+1): a = k/n; a = a*a*(3-2*a); s.b.send(c0+a*(g-c0), f0+a*(f1-f0), TICKS)
        s.b.sense(); s.want = np.array(q)[s.ids].copy(); s.settle(2)

    def flow(s, way):
        """way: [(joints, fingers, seconds, start)] in one movement; only at its end I correct"""
        W = []
        for q, fing, sec, t in way:
            g = s.b.cmd.copy(); g[WAIST] = s.b.waist(q[WAIST]); g[s.ids] = np.clip(q[s.ids]+s.corr, s.b.lo[s.ids]+.01, s.b.hi[s.ids]-.01); W.append((g, s.hold(fing), sec, t))
        blend(s.b, W); s.want = np.array(way[-1][0])[s.ids].copy(); s.settle(1)

    def settle(s, n=1):
        """standing still: what each joint still misses goes into its order at once"""
        for _ in range(n):
            s.b.send(s.b.cmd, s.b.f, TICKS); s.b.sense(); s.corr = np.clip(s.corr+.8*(s.want-s.b.q[s.ids]), -CORR_MAX, CORR_MAX)
            s.b.waist_error(.6); g = s.b.cmd.copy(); g[WAIST] = s.b.waist(s.b.ww); g[s.ids] = np.clip(s.want+s.corr, s.b.lo[s.ids]+.01, s.b.hi[s.ids]-.01); s.b.send(g, s.b.f, TICKS)
        s.b.sense()

    def servo(s, target, sec, fing=None, waist=None, gain=.4, tol=None, extra=1.5, settle=1, stop=None):
        """target() -> pos, fingers, palm now (level frame).  tol = (m, m across the fingers).  -> smoothed last error"""
        b = s.b; b.sense(); p0, f0, m0 = b.hand(s.side); w0 = b.ww.copy(); w1 = w0 if waist is None else np.asarray(waist, float)
        h0 = b.f.copy(); h1 = h0 if fing is None else s.hold(fing); n = max(1, round(sec*50/TICKS)); good = 0; mean = None; s.trace = []
        if s.want is None: s.want = b.q[s.ids].copy(); s.corr = (b.cmd-b.q)[s.ids]
        for k in range(1, n+int(extra*50/TICKS)+1):
            a = min(1, k/n); a = a*a*(3-2*a); pt, ft, mt = target(); f = unit(f0+a*(ft-f0)); m = m0+a*(mt-m0); m = unit(m-f*(m@f))
            q0 = b.q.copy(); q0[s.ids] = s.want; s.want, _ = s.follow(p0+a*(pt-p0), f, m, q0, .12 if s.nom is None else .25)
            goal = b.cmd.copy(); goal[WAIST] = b.waist(w0+a*(w1-w0)); goal[s.ids] = np.clip(s.want+s.corr, b.lo[s.ids]+.01, b.hi[s.ids]-.01)
            b.send(goal, h0+a*(h1-h0), TICKS); b.sense(); b.waist_error(.2); s.corr = np.clip(s.corr+gain*(s.want-b.q[s.ids]), -CORR_MAX, CORR_MAX)
            pt, ft, mt = target(); d = b.hand(s.side)[0]-pt; mean = d if mean is None else .5*mean+.5*d
            s.trace.append([round(1000*float(x)) for x in d]+[round(1000*_)]+[round(100*float(x)) for x in s.want-b.q[s.ids]])
            lat = unit([-ft[1], ft[0], 0]); e = float(np.linalg.norm(mean))
            good = good+1 if tol and e < tol[0] and abs(mean@lat) < tol[1] else 0
            if stop and stop(): break
            if k >= n and (tol is None or good >= settle): break
        return mean
