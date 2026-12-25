"""Paper body: rough arm lengths, no physics. Only finds typing errors, wrong signs and wrong shapes. Says nothing about holding."""
import sys, os, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../skill")); sys.dont_write_bytecode = True


def R(ax, a):
    c, s = math.cos(a), math.sin(a)
    if ax == "x": return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if ax == "y": return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def fk1(q):
    T = R("z", q[12])@R("x", q[13])@R("y", q[14]); o = np.array([0, 0, .044]); H = {}
    for side, i, s in (("left", 15, 1), ("right", 22, -1)):
        p = o+T@[.004, .1*s, .248]; M = T@R("x", .279*s)@R("y", q[i]); p = p+M@[0, .038*s, -.0138]; M = M@R("x", -.279*s)@R("x", q[i+1])
        p = p+M@[0, .0062*s, -.1032]; M = M@R("z", q[i+2]); p = p+M@[.0158, 0, -.0805]; M = M@R("y", q[i+3]); p = p+M@[.1, .002*s, -.01]; M = M@R("x", q[i+4])
        p = p+M@[.038, 0, 0]; M = M@R("y", q[i+5]); p = p+M@[.046, 0, 0]; M = M@R("z", q[i+6]); p = p+M@[.13, -.046*s, 0]
        H[side] = dict(center=p.tolist(), fingers=(M@[1, 0, 0]).tolist(), palm=(M@[0, -s, 0]).tolist())
    return H


LO = [-2.5]*12+[-2.62, -.52, -.52]+[-3.09, -1.59, -2.62, -1.05, -1.97, -1.61, -1.61]+[-3.09, -2.25, -2.62, -1.05, -1.97, -1.61, -1.61]
HI = [2.5]*12+[2.62, .52, .52]+[2.67, 2.25, 2.62, 2.09, 1.97, 1.61, 1.61]+[2.67, 1.59, 2.62, 2.09, 1.97, 1.61, 1.61]


class Bot:
    def __init__(s, thing, at, yaw, table=.8, slip=False):
        s.kind, s.size = thing; s.T = np.array([*at, table], float); s.ty = yaw; s.table = table; s.edge = at[0]-.2; s.p = np.zeros(3); s.q = np.zeros(29)
        s.f = np.zeros(14); s.t = 0.; s.up = .79; s.rng = np.random.default_rng(0); s.held = None; s.slip = slip; s.maxstep = 0.

    def room(s, P): c, n = math.cos(s.p[2]), math.sin(s.p[2]); return np.c_[s.p[0]+P[:, 0]*c-P[:, 1]*n, s.p[1]+P[:, 0]*n+P[:, 1]*c, P[:, 2]]
    def mine(s, P): c, n = math.cos(s.p[2]), math.sin(s.p[2]); X = P-[s.p[0], s.p[1], 0]; return np.c_[X[:, 0]*c+X[:, 1]*n, -X[:, 0]*n+X[:, 1]*c, X[:, 2]]
    def where(s): e = s.rng.normal(0, .005, 3); return dict(x=s.p[0]+e[0], y=s.p[1]+e[1], heading=s.p[2]+e[2]*.3, seconds=s.t)
    def handpos(s, side): h = fk1(s.q)[side]; return np.array(h["center"])+[0, 0, s.up], np.array(h["palm"])

    def inside(s, X, m=0.):
        c, n = math.cos(s.ty), math.sin(s.ty); D = X-s.T; a, b = D[:, 0]*c+D[:, 1]*n, -D[:, 0]*n+D[:, 1]*c; w, l, h = s.size
        k = (np.abs(a) < l/2+m) & (np.abs(b) < w/2+m) if s.kind == "box" else np.hypot(a, b) < w/2+m
        return k & (D[:, 2] < h) & (D[:, 2] > 0)

    def both(s):
        r = []
        for side in ("left", "right"): c, q = s.handpos(side); r.append(bool(s.inside(s.room((c-.046*q)[None]), .006)[0]))
        return r

    def update(s):
        r = s.both(); g = [abs(s.f[1]) > .4 and abs(s.f[3]) > .6, abs(s.f[8]) > .4 and abs(s.f[10]) > .6]; c = [s.room(s.handpos(a)[0][None])[0] for a in ("left", "right")]
        mode = "both" if all(r) else "left" if g[0] and s.inside(c[0][None], .03)[0] else "right" if g[1] and s.inside(c[1][None], .03)[0] else None
        ref = None if mode is None else (c[0]+c[1])/2 if mode == "both" else c[("left", "right").index(mode)]
        if mode and s.held and s.held[0] == mode: s.T = s.T+(ref-s.held[1]); s.T[2] = max(s.table, s.T[2]-(.001 if s.slip and mode != "both" else 0))
        elif mode is None: s.T[2] = s.table
        s.held = (mode, ref) if mode else None

    def between(s): return all(s.both())

    def camera(s, which="gaze", step=4):
        u = s.rng.random((9000, 3)); w, l, h = s.size; X = []; N = []
        if s.kind == "box":
            U = (u[:4000]-[.5, .5, 0])*[l, w, h]
            for k, (ax, v) in enumerate(((0, -l/2), (0, l/2), (1, -w/2), (1, w/2), (2, h))):
                x = U[k*800:k*800+800].copy(); x[:, ax] = v; n = np.zeros(3); n[ax] = np.sign(v); X.append(x); N.append(np.repeat(n[None], 800, 0))
        else:
            a = 2*math.pi*u[:2000, 0]; X.append(np.c_[np.cos(a)*w/2, np.sin(a)*w/2, u[:2000, 2]*h]); N.append(np.c_[np.cos(a), np.sin(a), 0*a])
            a = 2*math.pi*u[2000:3000, 0]; r = np.sqrt(u[2000:3000, 1])*w/2; X.append(np.c_[np.cos(a)*r, np.sin(a)*r, 0*a+h]); N.append(np.tile([0, 0, 1.], (1000, 1)))
        M = R("z", s.ty); X = np.concatenate(X)@M.T+s.T; N = np.concatenate(N)@M.T; eye = s.room(np.array([[.1, 0, 1.25]]))[0]
        X = X[((eye-X)*N).sum(1) > 0]; tab = np.c_[s.edge+u[4000:, 0]*.6, s.T[1]+(u[4000:, 1]-.5)*1.4, np.full(5000, s.table)]
        P = [s.mine(np.concatenate([X, tab]))]
        for a in ("left", "right"):
            c0, q0 = s.handpos(a); f0 = np.array(fk1(s.q)[a]["fingers"]); P.append(c0-.05*q0+(s.rng.random((300, 1))*.22-.14)*f0+s.rng.normal(0, .012, (300, 3)))
        P = np.concatenate(P); P = P+s.rng.normal(0, .001, P.shape); P = np.r_[P, np.full((7, 3), np.nan)]; m = len(P)//50*50
        P = P[s.rng.permutation(len(P))[:m]]; return dict(picture=np.zeros((50, m//50, 3)), points=P.reshape(50, -1, 3))

    def joint_sense(s):
        return dict(joints=(s.q+s.rng.normal(0, .001, 29)).tolist(), ordered=s.q.tolist(), lower=LO, upper=HI, hands=fk1(s.q), level_from_pelvis=np.eye(3).tolist(), pelvis_up=s.up,
                    finger_joints=s.f.tolist(), finger_torques=((np.abs(s.f) > .5)*(.6 if s.held else 0)+s.rng.normal(0, .02, 14)).tolist(), step=0)

    def fk(s, Q):
        Q = np.array(Q, float); assert Q.ndim == 2 and Q.shape[1] == 29 and len(Q) <= 64 and np.isfinite(Q).all(), Q.shape
        o = [fk1(q) for q in Q]; return dict((a, dict((k, [x[a][k] for x in o]) for k in ("center", "fingers", "palm"))) for a in ("left", "right"))

    def joint_rows(s, rows, firm=None):
        A = np.array(rows, float); assert A.ndim == 2 and A.shape[1] == 31 and 1 <= len(A) <= 100 and np.isfinite(A).all(), A.shape
        j = np.abs(np.diff(np.r_[s.q[None, 12:], A[:, :17]], axis=0)).max()
        if j > .12: print("  !! jump in 20 ms", round(float(j), 3))
        s.maxstep = max(s.maxstep, j)
        for r in A[::3].tolist()+[A[-1].tolist()]: s.q[12:] = r[:17]; s.f = np.array(r[17:], float); s.update()
        s.t += .02*len(A)

    def arms(s, left=None, right=None):
        if left is not None: s.q[15:22] = left
        if right is not None: s.q[22:29] = right
        s.update()

    def hands(s, l, r): s.f = np.zeros(14)
    def wait(s, t): s.t += t
    def gaze_at(s, *a): assert len(a) == 3 and all(math.isfinite(x) for x in a)
    def hand(s, side="left"): return s.handpos(side)[0].tolist()
    def fingers(s, side="left"): return dict(holding=bool(s.held and s.held[0] in (side, "both")), positions=[], forces=[])
    def step_to(s, x, y, a): P = s.room(np.array([[x, y, 0.]]))[0]; s.p = np.array([P[0], P[1], s.p[2]+math.radians(a)])+s.rng.normal(0, .015, 3); s.t += 2
    def go_to(s, x, y, tall=False, near=0, stop=True, facing=None): s.step_to(x, y, facing or 0)
    def stand(s): pass
    def note(s, *x): print(*x)
