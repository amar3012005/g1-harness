"""My arm, joint by joint, as in first_ball/motion.py: waist and arm planned together, then every 0.2 s each
arm joint is measured and its own error added up.  Level frame: ahead, left, up from the floor, origin under my pelvis."""
import math, numpy as np

WAIST = [12, 13, 14]; ARM = {"left": list(range(15, 22)), "right": list(range(22, 29))}
CORR_MAX = .5; TICKS = 10
FOLD = np.array([.5, .2, 0, -1., 0, 0, 0]); MIRROR = np.array([1, -1, -1, 1, -1, 1, -1.])
FLIP = np.array([1, -1, -1, -1, -1, -1, -1.])
STIFF = 40.      # Nm/rad, guess: turns a press force into an offset on the joint orders (Pair)
WRIST_NM = 4.    # wrist joints (arm joints 4, 5, 6) are rated 5 Nm; a press clips their torque to +-this, each entry
CONTACT_F, CONTACT_Q = .045, -.010   # fist contact point = grip center - CONTACT_F*finger dir - CONTACT_Q*palm dir (closed fist, from notes/INTERFACES.md)
OFF_MAX = .3     # rad, no press moves an order further than this
SIDES = ("left", "right")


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


def _flow(b, G, cols, f0, f1, secs):
    """one flowing movement of Body b.  G = [start row (b.cmd), posture 1, ...] as 29-joint rows; cols = the joints that move;
    secs = seconds per leg (rounded to blocks of TICKS rows).  Cubic Hermite per joint: zero velocity at the start and the end
    and wherever a joint reverses direction; end slopes limited (Fritsch-Carlson) so nothing overshoots.
    Fingers go f0 -> f1 by smoothstep over leg 1 only.  50 rows a second along the curve, sent through b.bot.joint_rows in
    chunks of at most 100 rows; b.cmd and b.f are set to the last row at the end."""
    if len(secs) != len(G)-1: raise ValueError("path: one seconds value per posture")
    step = 1/50.; n = [max(1, round(float(x)*50/TICKS)) for x in secs]
    T = np.r_[0., np.cumsum(np.array(n)*TICKS)*step]; X = np.array([np.asarray(g, float)[cols] for g in G]); d = np.diff(X, axis=0)/np.diff(T)[:, None]
    m = np.zeros_like(X)
    if len(d) > 1: mid = .5*(d[:-1]+d[1:]); mid[d[:-1]*d[1:] <= 0] = 0.; m[1:-1] = mid
    for i in range(len(d)):
        dd = np.where(d[i] == 0, 1., d[i]); a, c = m[i]/dd, m[i+1]/dd; r = np.hypot(a, c)
        k = np.where(r > 3, 3/np.maximum(r, 1e-12), 1.); m[i] *= k; m[i+1] *= k
    base = np.asarray(G[0], float).copy(); F0, F1 = np.asarray(f0, float), np.asarray(f1, float); T1 = T[1]
    N = int(round(T[-1]/step)); rows = []; last = base
    for j in range(1, N+1):
        t = j*step; i = min(int(np.searchsorted(T, t, side="right"))-1, len(d)-1); L = T[i+1]-T[i]; h = (t-T[i])/L; h2 = h*h; h3 = h2*h
        x = (2*h3-3*h2+1)*X[i]+(h3-2*h2+h)*L*m[i]+(3*h2-2*h3)*X[i+1]+(h3-h2)*L*m[i+1]
        a = min(t/T1, 1.); a = a*a*(3-2*a); last = base.copy(); last[cols] = x
        rows.append(np.r_[last[12:29], F0+a*(F1-F0)])
    rows = np.array(rows)
    for k in range(0, N, 100): b.bot.joint_rows(rows[k:k+100].tolist(), firm=list(b.firm))
    b.cmd = last; b.f = rows[-1, 17:].copy()


class Body:
    def __init__(s, bot):
        s.bot = bot; s.sense(); s.cmd = s.ordered.copy(); s.f = s.fj.copy(); s.firm = [2, 2]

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
            Q = np.repeat(q[None], n+1, 0); Q[np.arange(1, n+1), free] += 1e-3; R = res(Q); r = R[0]; J = (R[1:]-r).T/1e-3; H = J.T@J; T = []
            for l in (lam/6, lam, lam*6, lam*36, lam*400):
                d = -np.linalg.solve(H+l*np.diag(np.diag(H))+1e-6*np.eye(n), J.T@r); d *= min(1, .4/(np.abs(d).max()+1e-9)); q1 = q.copy(); q1[free] = np.clip(q[free]+d, lo, hi); T.append(q1)
            e = (res(np.array(T))**2).sum(1); i = int(np.argmin(e))
            if e[i] >= r@r: break
            small = np.abs(T[i]-q).max() < 1e-3; q = T[i]; lam = float(np.clip(lam*(1/6, 1, 6, 36, 400)[i], 1e-5, 1e3))
            if small: break
        return q, float(np.linalg.norm(s.b.fk(s.side, q)[0][0]-pos))

    def pel(s, pos, f, p): L = s.b.L.T; return L@(np.asarray(pos, float)-[0, 0, s.b.up]), L@f, L@p

    def plan(s, pos, f, p, waist=None):
        """whole posture for a hand pose: (29 joints, miss in m, smallest room of an arm joint)"""
        q0 = s.b.ordered.copy(); q0[WAIST] = 0 if waist is None else waist; q0[s.ids] = s.nominal()
        if waist is None: free, post, w = [12, 14]+s.ids, np.r_[0, .05, s.nominal()], np.r_[2.5, 1.5, np.full(7, .35)]
        else: free, post, w = s.ids, s.nominal(), np.full(7, .2)
        q, e = s.solve(*s.pel(pos, f, p), q0, free, post, w, 40); a = np.array(s.ids); return q, e, float(np.minimum(q[a]-s.b.lo[a], s.b.hi[a]-q[a]).min())

    def swing(s, q, fing, sec):
        """joint move, smooth start and end"""
        g = s.b.cmd.copy(); g[WAIST] = q[WAIST]; g[s.ids] = np.clip(q[s.ids]+s.corr, s.b.lo[s.ids]+.01, s.b.hi[s.ids]-.01); c0, f0 = s.b.cmd.copy(), s.b.f.copy(); f1 = s.hold(fing); n = max(2, round(sec*50/TICKS))
        for k in range(1, n+1): a = k/n; a = a*a*(3-2*a); s.b.send(c0+a*(g-c0), f0+a*(f1-f0), TICKS)
        s.b.sense(); s.want = np.array(q)[s.ids].copy(); s.settle(2)

    def path(s, qs, fing, secs, settle=0):
        """one flowing movement through postures qs (29 joints each), leg i takes secs[i] s, no stop at the middle ones.
        fing (g7) reached by the end of leg 1.  Moves this arm and the waist only.  settle = rounds of settle at the end
        (0 = none).  Sets want to the last posture."""
        b = s.b; qs = [np.asarray(q, float) for q in qs]; ids = s.ids; G = [b.cmd.copy()]
        for q in qs: g = b.cmd.copy(); g[WAIST] = q[WAIST]; g[ids] = np.clip(q[ids]+s.corr, b.lo[ids]+.01, b.hi[ids]-.01); G.append(g)
        f1 = s.hold(fing) if fing is not None else b.f.copy()
        _flow(b, G, WAIST+ids, b.f.copy(), f1, secs)
        b.sense(); s.want = qs[-1][ids].copy()
        if settle: s.settle(settle)

    def settle(s, n=1):
        """standing still: what each joint still misses goes into its order at once"""
        for _ in range(n):
            s.b.send(s.b.cmd, s.b.f, TICKS); s.b.sense(); s.corr = np.clip(s.corr+.8*(s.want-s.b.q[s.ids]), -CORR_MAX, CORR_MAX)
            g = s.b.cmd.copy(); g[s.ids] = np.clip(s.want+s.corr, s.b.lo[s.ids]+.01, s.b.hi[s.ids]-.01); s.b.send(g, s.b.f, TICKS)
        s.b.sense()

    def servo(s, target, sec, fing=None, waist=None, gain=.4, tol=None, extra=1.5, settle=1, stop=None):
        """target() -> pos, fingers, palm now (level frame).  tol = (m, m across the fingers).  -> smoothed last error"""
        b = s.b; b.sense(); p0, f0, m0 = b.hand(s.side); w0 = b.cmd[WAIST].copy(); w1 = w0 if waist is None else np.asarray(waist, float)
        h0 = b.f.copy(); h1 = h0 if fing is None else s.hold(fing); n = max(1, round(sec*50/TICKS)); good = 0; mean = None; s.trace = []
        if s.want is None: s.want = b.q[s.ids].copy(); s.corr = (b.cmd-b.q)[s.ids]
        for k in range(1, n+int(extra*50/TICKS)+1):
            a = min(1, k/n); a = a*a*(3-2*a); pt, ft, mt = target(); f = unit(f0+a*(ft-f0)); m = m0+a*(mt-m0); m = unit(m-f*(m@f))
            q0 = b.q.copy(); q0[s.ids] = s.want; best, _ = s.solve(*s.pel(p0+a*(pt-p0), f, m), q0, s.ids, s.nominal(), np.full(7, .12 if s.nom is None else .25)); s.want = best[s.ids]
            goal = b.cmd.copy(); goal[WAIST] = w0+a*(w1-w0); goal[s.ids] = np.clip(s.want+s.corr, b.lo[s.ids]+.01, b.hi[s.ids]-.01)
            b.send(goal, h0+a*(h1-h0), TICKS); b.sense(); s.corr = np.clip(s.corr+gain*(s.want-b.q[s.ids]), -CORR_MAX, CORR_MAX)
            pt, ft, mt = target(); d = b.hand(s.side)[0]-pt; mean = d if mean is None else .5*mean+.5*d
            s.trace.append([round(1000*float(x)) for x in d]+[round(1000*_)]+[round(100*float(x)) for x in s.want-b.q[s.ids]])
            lat = unit([-ft[1], ft[0], 0]); e = float(np.linalg.norm(mean))
            good = good+1 if tol and e < tol[0] and abs(mean@lat) < tol[1] else 0
            if stop and stop(): break
            if k >= n and (tol is None or good >= settle): break
        return mean


# ---- arms: both hands together.  Arm above is unchanged.  Level frame unless said "pelvis".

def _fk2(b, Q):
    """rows of 29 joints (at most 64 per call) -> {side: (centers, fingers, palms)} for both hands, pelvis frame"""
    Q = np.atleast_2d(np.asarray(Q, float)); acc = {s: [[], [], []] for s in SIDES}
    for i in range(0, len(Q), 64):
        out = b.bot.fk([list(map(float, x)) for x in Q[i:i+64]])
        for side in SIDES:
            if isinstance(out, dict) and side in out:
                h = out[side]; parts = [np.atleast_2d(np.array(h[k], float)) for k in ("center", "fingers", "palm")]
            else: parts = [np.array([(o.get("hands", o))[side][k] for o in out], float) for k in ("center", "fingers", "palm")]
            for j in range(3): acc[side][j].append(parts[j])
    return {side: tuple(np.vstack(v) for v in acc[side]) for side in SIDES}


def _jacs(b, q):
    """{side: (J 3x7, palm contact point, palm direction)} at joints q, pelvis frame.
    J = position Jacobian of the palm contact point (not the grip center) w.r.t. that arm's 7 joints"""
    q = np.asarray(q, float); rows = [q]
    for side in SIDES:
        for k in ARM[side]: r = q.copy(); r[k] += 1e-3; rows.append(r)
    F = _fk2(b, np.array(rows)); out = {}; i = 1
    for side in SIDES:
        cc, ff, pp = F[side]; X = cc-CONTACT_F*ff-CONTACT_Q*pp; J = np.zeros((3, 7))
        for j in range(7): J[:, j] = (X[i+j]-X[0])/1e-3
        out[side] = (J, X[0], pp[0]); i += 7
    return out


def _press_off(J, palm, P):
    """7 arm order offsets (rad) so that the palm pushes P newton along its palm direction: tau = J^T F, / STIFF.
    Only the three wrist entries are clipped to +-WRIST_NM; shoulder and elbow are not scaled"""
    if P == 0: return np.zeros(7)
    tau = J.T@(P*np.asarray(palm, float)); tau[4:7] = np.clip(tau[4:7], -WRIST_NM, WRIST_NM)
    return np.clip(tau/STIFF, -OFF_MAX, OFF_MAX)


def _solve2(b, want, q0, free, post, weight, rounds=12):
    """Arm.solve for both hands at once.  want = [(side, pos, f, palm)] in the pelvis frame"""
    q = np.array(q0, float); free = np.array(free); lo = b.lo[free]+.03; hi = b.hi[free]-.03; n = len(free)

    def res(Q):
        Q = np.atleast_2d(Q); F = _fk2(b, Q); parts = []
        for side, pos, f, p in want:
            c, a, nn = F[side]; parts += [(c-pos)/.005, (a-f)/.05, (nn-p)/.05]
        return np.hstack(parts+[(Q[:, free]-post)*weight])
    lam = 1e-2
    for _ in range(rounds):
        Q = np.repeat(q[None], n+1, 0); Q[np.arange(1, n+1), free] += 1e-3; R = res(Q); r = R[0]; J = (R[1:]-r).T/1e-3; H = J.T@J; T = []
        for l in (lam/6, lam, lam*6, lam*36, lam*400):
            d = -np.linalg.solve(H+l*np.diag(np.diag(H))+1e-6*np.eye(n), J.T@r); d *= min(1, .4/(np.abs(d).max()+1e-9)); q1 = q.copy(); q1[free] = np.clip(q[free]+d, lo, hi); T.append(q1)
        e = (res(np.array(T))**2).sum(1); i = int(np.argmin(e))
        if e[i] >= r@r: break
        small = np.abs(T[i]-q).max() < 1e-3; q = T[i]; lam = float(np.clip(lam*(1/6, 1, 6, 36, 400)[i], 1e-5, 1e3))
        if small: break
    return q


class Pair:
    """both arms on one Body: one waist, two hands.  Pair(b, arm) reuses an Arm that already exists (its want, corr, nom).
    Every order is built from b.cmd and b.f, so both arms always go out in the same row."""
    def __init__(s, b, arm=None):
        s.b = b; s.arm = {side: Arm(b, side) for side in SIDES}
        if arm is not None: s.arm[arm.side] = arm
        s.press = {side: 0. for side in SIDES}; s.off = {side: np.zeros(7) for side in SIDES}; s.base = {side: np.zeros(7) for side in SIDES}

    def _err(s, side): ids = ARM[side]; return STIFF*(s.b.ordered[ids]-s.b.q[ids])

    def zero(s):
        """call with nothing pressed and nothing held: load() counts from here"""
        s.b.sense(); s.base = {side: s._err(side) for side in SIDES}; return s

    def load(s, side):
        """Newton the palm is pushed back along -q, from the joint errors since zero(); 0 = nothing"""
        s.b.sense(); J, _, p = _jacs(s.b, s.b.q)[side]; tau = s._err(side)-s.base[side]
        F = np.linalg.lstsq(J.T, tau, rcond=None)[0]; return float(np.asarray(p, float)@F)

    def _fing(s, fing):
        """14 finger joints: current ones, with each side given (g7, left-hand signs) replaced"""
        f = s.b.f.copy()
        for side in SIDES:
            if fing and side in fing: k = s.arm[side].k; f[k:k+7] = s.arm[side].hold(fing[side])[k:k+7]
        return f

    def _settle(s, n=1):
        """both arms standing still: what each still misses goes into its order (no press)"""
        b = s.b
        for _ in range(n):
            b.send(b.cmd, b.f, TICKS); b.sense()
            for arm in s.arm.values(): arm.corr = np.clip(arm.corr+.8*(arm.want-b.q[arm.ids]), -CORR_MAX, CORR_MAX)
            g = b.cmd.copy()
            for arm in s.arm.values(): g[arm.ids] = np.clip(arm.want+arm.corr, b.lo[arm.ids]+.01, b.hi[arm.ids]-.01)
            b.send(g, b.f, TICKS)
        b.sense()

    def plan(s, goals, waist=None):
        """goals = {"left": (pos, f, q), "right": ...} -> (29 joints, miss in m, smallest room of an arm joint); both arms, one waist.
        waist None: yaw and pitch free, near 0.  Sets nothing."""
        b = s.b; ids = ARM["left"]+ARM["right"]; q0 = b.ordered.copy(); q0[WAIST] = 0 if waist is None else np.asarray(waist, float)
        want, pel = [], {}
        for side in SIDES:
            arm = s.arm[side]; pos, f, p = goals[side]; pp = arm.pel(pos, f, p); pel[side] = pp[0]; want.append((side,)+tuple(pp)); q0[ARM[side]] = arm.nominal()
        nom = np.r_[s.arm["left"].nominal(), s.arm["right"].nominal()]
        if waist is None: free, post, w = [12, 14]+ids, np.r_[0., .05, nom], np.r_[2.5, 1.5, np.full(14, .35)]
        else: free, post, w = ids, nom, np.full(14, .2)
        q = _solve2(b, want, q0, free, post, w, 40)
        F = _fk2(b, q[None]); miss = max(float(np.linalg.norm(F[side][0][0]-pel[side])) for side in SIDES)
        a = np.array(ids); room = float(np.minimum(q[a]-b.lo[a], b.hi[a]-q[a]).min())
        return q, miss, room

    def swing(s, q, fing, sec):
        """both arms and the waist together, smooth start and end, like Arm.swing.  Lets go of any press."""
        b = s.b; q = np.asarray(q, float); g = b.cmd.copy(); g[WAIST] = q[WAIST]
        for side in SIDES:
            arm = s.arm[side]; g[ARM[side]] = np.clip(q[ARM[side]]+arm.corr, b.lo[ARM[side]]+.01, b.hi[ARM[side]]-.01)
        c0, f0 = b.cmd.copy(), b.f.copy(); f1 = s._fing(fing); n = max(2, round(sec*50/TICKS))
        for k in range(1, n+1):
            a = k/n; a = a*a*(3-2*a); b.send(c0+a*(g-c0), f0+a*(f1-f0), TICKS)
        b.sense()
        for side in SIDES:
            arm = s.arm[side]; arm.want = q[ARM[side]].copy(); s.press[side] = 0.; s.off[side] = np.zeros(7)
        s._settle(2)

    def path(s, qs, fing, secs, settle=0):
        """one flowing movement through postures qs (29 joints each), leg i takes secs[i] s, no stop at the middle ones.
        Both arms and the waist in the same rows; fing = {"left": g7, "right": g7} reached by the end of leg 1.  Lets go of
        any press, like swing.  settle = rounds of _settle at the end (0 = none).  Sets want of both arms to the last posture."""
        b = s.b; qs = [np.asarray(q, float) for q in qs]; cols = WAIST+ARM["left"]+ARM["right"]; G = [b.cmd.copy()]
        for q in qs:
            g = b.cmd.copy(); g[WAIST] = q[WAIST]
            for side in SIDES: ids = ARM[side]; g[ids] = np.clip(q[ids]+s.arm[side].corr, b.lo[ids]+.01, b.hi[ids]-.01)
            G.append(g)
        _flow(b, G, cols, b.f.copy(), s._fing(fing), secs)
        b.sense()
        for side in SIDES:
            arm = s.arm[side]; arm.want = qs[-1][ARM[side]].copy(); s.press[side] = 0.; s.off[side] = np.zeros(7)
        if settle: s._settle(settle)

    def servo(s, targets, sec, fing=None, waist=None, gain=.4, tol=None, extra=1.5, settle=1, stop=None, press=0.):
        """targets() -> {"left": (pos, f, q), "right": ...} now (level frame).  Like Arm.servo, both arms in the same rows.
        press: newton each palm pushes along its palm direction (float, or {"left":, "right":}); ramped from the last press
        over sec, added on top of the position loop (the integrator sees position error only, so it does not eat the press).
        The press stays in the last orders.  -> {"left": err3, "right": err3} (smoothed, level frame)"""
        b = s.b; b.sense(); w0 = b.cmd[WAIST].copy(); w1 = w0 if waist is None else np.asarray(waist, float)
        h0 = b.f.copy(); h1 = s._fing(fing); n = max(1, round(sec*50/TICKS)); good = 0
        P0 = dict(s.press); P1 = {side: float(press[side] if isinstance(press, dict) else press) for side in SIDES}
        p0, f0, m0, mean = {}, {}, {}, {}; wmove = bool(np.any(w1 != w0)); stuck = {side: 0 for side in SIDES}; prev = {side: None for side in SIDES}
        for side in SIDES:
            arm = s.arm[side]
            if arm.want is None: arm.want = b.q[ARM[side]].copy(); arm.corr = (b.cmd-b.q)[ARM[side]]
            p0[side], f0[side], m0[side] = b.hand(side); mean[side] = None
        for k in range(1, n+int(extra*50/TICKS)+1):
            a = min(1, k/n); a = a*a*(3-2*a); tg = targets(); wk = w0+a*(w1-w0); qp = b.q.copy()
            if wmove and a < 1: qp[WAIST] = wk     # the waist is being moved: plan with where it is ordered to be
            # else the measured waist, as Arm.servo: a sagging waist is then corrected by the arms (orders still get wk)
            for side in SIDES:
                arm = s.arm[side]; pt, ft, mt = tg[side]; f = unit(f0[side]+a*(np.asarray(ft, float)-f0[side]))
                m = m0[side]+a*(np.asarray(mt, float)-m0[side]); m = unit(m-f*(m@f))
                pos, fp, mp = arm.pel(p0[side]+a*(np.asarray(pt, float)-p0[side]), f, m)
                q0 = qp.copy(); q0[ARM[side]] = arm.want
                best, _ = arm.solve(pos, fp, mp, q0, ARM[side], arm.nominal(), np.full(7, .12 if arm.nom is None else .25))
                arm.want = best[ARM[side]].copy(); qp[ARM[side]] = arm.want
            Ps = {side: P0[side]+a*(P1[side]-P0[side]) for side in SIDES}
            J = _jacs(b, qp) if any(Ps[x] != 0 for x in SIDES) else None
            goal = b.cmd.copy(); goal[WAIST] = wk
            for side in SIDES:
                arm = s.arm[side]; off = np.zeros(7)
                if Ps[side] != 0: Jc, _, pal = J[side]; off = _press_off(Jc, pal, Ps[side])
                s.off[side] = off; goal[ARM[side]] = np.clip(arm.want+arm.corr+off, b.lo[ARM[side]]+.01, b.hi[ARM[side]]-.01)
            b.send(goal, h0+a*(h1-h0), TICKS); b.sense()
            for side in SIDES:
                arm = s.arm[side]
                # integrator frozen (corr kept in the orders) when gain is 0, while the waist is still moving (a lagging waist
                # would be absorbed into corr), or when the hand is blocked: over 25 mm and not shrinking for 3 ticks after the ramp
                if gain and not (wmove and a < 1) and stuck[side] < 3:
                    arm.corr = np.clip(arm.corr+gain*(arm.want-b.q[ARM[side]]), -CORR_MAX, CORR_MAX)
            tg = targets(); ok = []
            for side in SIDES:
                pt, ft, mt = tg[side]; d = b.hand(side)[0]-np.asarray(pt, float)
                e1 = float(np.linalg.norm(d))
                stuck[side] = stuck[side]+1 if (a >= 1 and e1 > .025 and prev[side] is not None and e1 >= prev[side]) else 0; prev[side] = e1
                mean[side] = d if mean[side] is None else .5*mean[side]+.5*d
                lat = unit([-ft[1], ft[0], 0.])
                ok.append(bool(tol) and float(np.linalg.norm(mean[side])) < tol[0] and abs(mean[side]@lat) < tol[1])
            good = good+1 if all(ok) else 0
            if stop and stop(): break
            if k >= n and (tol is None or good >= settle): break
        s.press = dict(Ps)               # what the last orders carry (equals the new press unless stop() cut the ramp)
        return {side: mean[side] for side in SIDES}

