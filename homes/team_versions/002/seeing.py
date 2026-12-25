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


def measure(bot, p, up, table=None, keep=None, reach=.22, eyes=("gaze",)):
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


# ---- eyes: two opposite sides to press on (palms, one or both hands) ----
def _top_width(T, y):
    """robust width (2..98 percentile) of the top footprint T across yaw y (deg)"""
    r = math.radians(y); lo, hi = np.percentile(T@np.array([-math.sin(r), math.cos(r)]), [2, 98]); return float(hi-lo)


def _fill(T):
    """convex hull area / smallest rectangle around all of T: 1 for a rectangle, pi/4 for an ellipse"""
    P = sorted(set(map(tuple, np.round(T, 4).tolist())))
    if len(P) < 3: return 0.
    def chain(pts):
        h = []
        for p in pts:
            while len(h) >= 2 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1]) - (h[-1][1]-h[-2][1])*(p[0]-h[-2][0]) <= 0: h.pop()
            h.append(p)
        return h
    H = chain(P)[:-1]+chain(P[::-1])[:-1]; x = np.array([p[0] for p in H]); y = np.array([p[1] for p in H])
    area = abs(float(np.dot(x, np.roll(y, -1))-np.dot(np.roll(x, -1), y)))/2; box = None
    for a in np.arange(0, math.pi/2, math.pi/180):
        u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); s = float(np.ptp(T@u)*np.ptp(T@v))
        box = s if box is None or s < box else box
    return min(1., area/box) if box and box > 0 else 0.


def _is_box(T):
    """the top 3 cm is a box top: its width turns by ratio ~1.2 (square; ~1 for round) and it fills its smallest rectangle"""
    if len(T) < 30: return False
    w = np.array([_top_width(T, y) for y in range(-90, 90)])
    if not w.min() >= .05: return False
    return bool(w.max()/w.min() >= 1.1 and _fill(T) >= .9)


def _face_yaws(T):
    """yaws (deg, inside -45..45) whose normal is a face of the box top, refined to 1 deg"""
    a = math.degrees(rect(T)[0]); out = []
    for k in (0., 90.):
        y = min((a+k+dy for dy in range(-3, 4)), key=lambda q: _top_width(T, q))
        y = (y+90) % 180-90
        if abs(y) <= 45: out.append(float(y))
    return out


def _pair_at(Q, t, h, guess, y, z0, z1, box=False):
    """the pair across yaw y (deg) between z0 and z1 above the table -> dict, or None.
    box: W is the widest of the top face and all slices (planar faces); else the greatest slice within 4 cm of z."""
    r = math.radians(y); n = np.array([-math.sin(r), math.cos(r)]); e = np.array([math.cos(r), math.sin(r)])
    R = []
    for z in np.arange(z0, z1+1e-9, .02):
        S = Q[np.abs(Q[:, 2]-(t+z)) < .012, :2]
        if len(S) < 12: continue
        u, A = S@n, S@e; lo, hi = np.percentile(u, [2, 98]); p2, p98 = np.percentile(A, [2, 98])
        R.append((z, lo, hi, p2, p98))
    if not R: return None
    R = np.array(R, float); band = R[R[:, 0] >= max(z0, .25*h)-1e-9]          # low rows are partly hidden: not below a quarter of h
    if len(band) == 0: band = R
    bw = band[:, 2]-band[:, 1]
    sm = np.array([np.median(bw[np.abs(band[:, 0]-zi) < .021]) for zi in band[:, 0]])   # 3-row median: one odd slice does not choose the height
    z = float(band[int(np.argmax(sm)), 0])
    rows = R if box else R[np.abs(R[:, 0]-z) <= .041]                           # rows within 4 cm of z
    _, lo, hi, _, _ = rows[int(np.argmax(rows[:, 2]-rows[:, 1]))]
    # depth along e: the slice shows only the front face, so the front comes from all points and the depth from the top
    Qz = Q[:, 2]; Tp = Q[Qz > Qz.max()-.03, :2]; Un = Tp@n; Ue = Tp@e
    if box and len(Tp) >= 12:
        tl, th = np.percentile(Un, [2, 98])
        if th-tl > hi-lo: lo, hi = tl, th                                       # the top face is never narrower than the faces
    W = float(hi-lo)
    if not W >= .03: return None
    front = float(np.percentile(Q[:, :2]@e, 2)); D = W
    if len(Tp) >= 12 and (box or (not guess and np.ptp(Un) >= .85*W)):         # box or cylinder: the top shows its true depth
        front = min(front, float(np.percentile(Ue, 2))); D = float(np.ptp(np.percentile(Ue, [2, 98])))
    cd = front+D/2                                                            # vase with neck, ball: depth = W
    mid = (lo+hi)/2*n+cd*e                                                    # middle between the two contact sides
    under = 0.; dz = z-band[0, 0]
    if dz > .03: under = math.degrees(math.atan2(max(hi-band[0, 2], 0.)+max(band[0, 1]-lo, 0.), 2*dz))
    spread = max(np.ptp(band[:, 1]), np.ptp(band[:, 2])); flat = bool(under < 3 and spread < .015)
    if box: flat, under = True, 0.
    return dict(yaw=float(y), W=W, mid=[float(mid[0]), float(mid[1])], z=z, flat=flat, under=float(under), box=bool(box))


def pairs(d):
    """two opposite sides to press on, best first: [dict(yaw, W, mid=[ahead, left], z, flat, under)] or [].
    yaw (deg, -45..45): n = (-sin yaw, cos yaw); left contact = mid + n*W/2, right contact = mid - n*W/2.
    Box: the turn of its faces, from the points of its top face (only pairs inside -45..45).
    Round: yaws 0, +-15, +-30. flat = straight sides; under = degrees the sides tilt inwards below z."""
    if not d or d.get("points") is None: return []
    Q = np.asarray(d["points"], float).reshape(-1, 3); Q = Q[np.isfinite(Q).all(1)]
    try: t, h = float(d["table"]), float(d["height"])
    except (KeyError, TypeError, ValueError): return []
    if len(Q) < 30 or not (np.isfinite(t) and np.isfinite(h)) or h < .06: return []
    top = Q[Q[:, 2] > t+h-.03, :2]
    if _is_box(top): cand = [(y, True) for y in _face_yaws(top)]                 # box: only its face pairs inside -45..45
    else: cand = [(y, False) for y in (0., 15., -15., 30., -30.)]
    P = [p for y, b in cand for p in [_pair_at(Q, t, h, bool(d.get("guess")), y, .035, .6*h, b)] if p]
    key = lambda p: (0. if p["flat"] else .3) + abs(p["yaw"])/45*.2 + p["under"]/30*.2 + abs(p["W"]-.22)*.5
    return sorted(P, key=key)
