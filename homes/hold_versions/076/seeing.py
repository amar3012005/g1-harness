"""Measure an unknown thing on a table with both cameras: no names, only width, height, shape."""
import math, numpy as np


def cloud(bot, step=2, eyes=("gaze",)):
    P = np.concatenate([np.asarray(bot.camera(c, step=step)["points"], float).reshape(-1, 3) for c in eyes]); return P[np.isfinite(P).all(1)]


def table_of(P, p, up):
    """height of the table: the level with most points around the thing, below where I was pointed"""
    k = (np.hypot(P[:, 0]-p[0], P[:, 1]-p[1]) < .35) & (P[:, 2] < up+.03) & (P[:, 2] > up-.35)
    z = P[k][:, 2]
    if len(z) < 50: return None
    h, e = np.histogram(z, np.arange(up-.36, up+.05, .005)); i = int(np.argmax(np.convolve(h, [1, 1, 1], "same")))
    return float(np.median(z[np.abs(z-e[i]-.0025) < .008]))


def rect(q):
    """smallest box around the footprint: angle of its narrow side, narrow, wide, middle"""
    best = None
    for a in np.arange(0, math.pi, math.pi/36):
        u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); A, B = q@u, q@v
        l, h = np.percentile(A, [1.5, 98.5]); m, n = np.percentile(B, [1.5, 98.5])
        if best is None or (h-l)*(n-m) < best[0]: best = ((h-l)*(n-m), a, h-l, n-m, u*(l+h)/2+v*(m+n)/2)
    _, a, s, w, c = best
    if s > w: a, s, w = a+math.pi/2, w, s
    return (a+math.pi/2) % math.pi - math.pi/2, float(s), float(w), c


def edge_angle(P, table, p):
    """(direction square to the front edge of the table, how far ahead that edge is)"""
    k = (np.abs(P[:, 2]-table) < .012) & (np.abs(P[:, 1]-p[1]) < .5) & (P[:, 0] < p[0]+.1); Q = P[k]; X = []
    for y in np.arange(p[1]-.45, p[1]+.45, .04):
        q = Q[np.abs(Q[:, 1]-y) < .02]
        if len(q) > 5: X.append((y, np.percentile(q[:, 0], 2)))
    if len(X) < 6: return None
    X = np.array(X)
    for _ in range(3):
        a, b = np.polyfit(X[:, 0], X[:, 1], 1); r = np.abs(X[:, 1]-a*X[:, 0]-b)
        if r.max() < .01 or len(X) < 6: break
        X = X[r <= max(.008, np.percentile(r, 80))]
    return -math.atan(a), float(b+a*p[1])


def shape(Q, tall):
    a, s, w, c = rect(Q[:, :2])
    # of a tall thing I see only the front: guess it is as deep as it is wide
    v = c/np.hypot(*c); side = np.array([-v[1], v[0]]); A = Q[:, :2]@v; B = Q[:, :2]@side
    l, h = np.percentile(A, [2, 98]); m, n = np.percentile(B, [2, 98]); guess = bool(tall > max(.1, 1.2*(n-m)) and h-l < .7*(n-m))
    if guess: a, s, w, c = math.atan2(v[1], v[0]), float(n-m), float(n-m), v*(l+(n-m)/2)+side*(m+n)/2
    return dict(angle=float(a), narrow=s, wide=w, mid=[float(c[0]), float(c[1])], front=float(l), right=float(m), left=float(n), guess=guess)


def sphere(Q, tall):
    """round and low: the middle and radius of the ball it could be, else None"""
    A = np.c_[2*Q, np.ones(len(Q))]; x, *_ = np.linalg.lstsq(A, (Q**2).sum(1), rcond=None); r = math.sqrt(max(1e-9, x[3]+x[:3]@x[:3]))
    e = np.abs(np.linalg.norm(Q-x[:3], axis=1)-r)
    return [float(x[0]), float(x[1]), r] if np.median(e) < .003 and .35*tall < r < .75*tall else None


def measure(bot, p, up, table=None, keep=None, reach=.22, eyes=("gaze", "chest", "head")):      # three eyes: my own raised hand hides a part from each of them, seldom the same
    """-> dict in my own frame now, or None.  keep(points) hides my own hand"""
    P = cloud(bot, 2, eyes)
    t = table_of(P, p, up) if table is None else table
    if t is None: return None
    k = (np.hypot(P[:, 0]-p[0], P[:, 1]-p[1]) < reach) & (P[:, 2] > t+.012) & (P[:, 2] < t+.45)
    if keep is not None: k &= keep(P)
    Q = P[k]
    if len(Q) < 25: return None
    # cells of 2 cm that touch each other belong to one thing: take the thing nearest the point
    cells = {}
    for i, c in enumerate(map(tuple, np.floor(Q[:, :2]/.02).astype(int))): cells.setdefault(c, []).append(i)
    cells = {c: v for c, v in cells.items() if len(v) > 1}; groups = []; free = set(cells)
    while free:
        st = [free.pop()]; g = []
        while st:
            c = st.pop(); g += cells[c]
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (c[0]+dx, c[1]+dy)
                    if n in free: free.remove(n); st.append(n)
        if len(g) >= 20: groups.append(g)
    if not groups: return None
    g = min(groups, key=lambda g: math.hypot(*(np.median(Q[g][:, :2], 0)-p[:2]))-.00002*len(g)); Q = Q[g]
    top = float(np.percentile(Q[:, 2], 99)); d = dict(table=t, height=top-t, n=len(Q)); d.update(shape(Q, top-t)); d["points"] = Q; d["ball"] = sphere(Q, top-t) if top-t < .115 else None; d["slices"] = []; v = np.array(d["mid"])/np.hypot(*d["mid"])
    for z in np.arange(t+.02, top, .02):
        q = Q[np.abs(Q[:, 2]-z) < .012]
        if len(q) <= 12: continue
        # low down I see only the front: a tall thing is as deep there as it is wide, a low one shows me its depth from above
        A = q[:, :2]@v; B = q[:, :2]@np.array([-v[1], v[0]]); m, n = np.percentile(B, [2, 98]); mid = d["mid"]
        if top-t > .15: c = np.percentile(A, 3)+min((n-m)/2, .05); mid = [float(c*v[0]-(m+n)/2*v[1]), float(c*v[1]+(m+n)/2*v[0])]
        d["slices"].append((float(z-t), float(n-m), mid))
    return d
