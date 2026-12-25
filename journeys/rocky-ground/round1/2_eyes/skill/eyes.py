"""Eyes of the G1: remember the ground in the room frame, judge it, find the orange pole."""
import math
import numpy as np

NX, NY, CELL, X0, Y0 = 201, 121, 0.05, -1.0, -3.0
UNKNOWN, GOOD, POOR, LOOSE, HOLE, TALL = 0, 1, 2, 3, 4, 5
NEAR = 2.0            # m: only from nearer than this do I trust a change
CONFIRM = 3           # looks in a row before I believe a jump, a spike or a dark gap
MOVED_FOR = 8.0       # s a moved thing stays "loose"
MIN_OVERLAP = 60      # cells needed to work out ground_here
W_CAP = 5.0 / 0.0045 ** 2
FOCAL, MID_COL, MID_ROW = 156.0, 159.5, 119.5

_GX, _GY = np.meshgrid(X0 + CELL * np.arange(NX), Y0 + CELL * np.arange(NY), indexing="ij")
_NB = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]


# ---------- small helpers ----------
def _num(v, default=0.0):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return default
    return v if math.isfinite(v) else default


def _shift(a, di, dj, fill):
    out = np.full_like(a, fill)
    n, m = a.shape
    out[max(0, -di):n - max(0, di), max(0, -dj):m - max(0, dj)] = \
        a[max(0, di):n - max(0, -di), max(0, dj):m - max(0, -dj)]
    return out


def _spread(a, r, op, fill):
    """Running max/min over a (2r+1) square."""
    for ax in (0, 1):
        out = a
        for k in range(1, r + 1):
            d = (k, 0) if ax == 0 else (0, k)
            out = op(out, _shift(a, d[0], d[1], fill))
            out = op(out, _shift(a, -d[0], -d[1], fill))
        a = out
    return a


def _max(a, r=1):
    return _spread(np.where(np.isfinite(a), a, -np.inf), r, np.maximum, -np.inf)


def _min(a, r=1):
    return _spread(np.where(np.isfinite(a), a, np.inf), r, np.minimum, np.inf)


def _count(b):
    b = b.astype(np.int16)
    out = b.copy()
    for d in _NB:
        out += _shift(b, d[0], d[1], 0)
    return out


def _grid(a, shape=None):
    """An array of floats with inf turned into NaN, or None."""
    try:
        a = np.array(a, dtype=float)
    except (TypeError, ValueError):
        return None
    if a.ndim != 2 or a.size == 0 or (shape is not None and a.shape != shape):
        return None
    a[~np.isfinite(a)] = np.nan
    return a


# ---------- memory ----------
def _new_memory():
    e = {
        "H": np.full((NX, NY), np.nan), "LO": np.full((NX, NY), np.nan),
        "HI": np.full((NX, NY), np.nan), "W": np.zeros((NX, NY)),
        "best": np.full((NX, NY), 99.0),        # nearest distance it was seen from
        "jump": np.zeros((NX, NY), np.int16),   # looks in a row that disagree
        "gap": np.zeros((NX, NY), np.int16),    # looks in a row with a dark gap
        "moved": np.full((NX, NY), -99.0),
        "ground_here": 0.0, "bad_since": None, "cam": (0.05, 1.2), "tilt": np.zeros(2),
        "pole": [], "pole_alt": [], "bearing": [], "pole_xy": [7.0, 0.0],
        "pole_sure": "guess", "errors": [], "notes": [], "said": set(), "looks": 0,
    }
    e["patch"] = _GX ** 2 + _GY ** 2 <= 0.40 ** 2
    e["kind"] = np.where(e["patch"], GOOD, UNKNOWN).astype(np.int8)
    return e


def _say(e, key, text):
    if key not in e["said"]:
        e["said"].add(key)
        e["notes"].append(text)


# ---------- ground ----------
def _gaps(z, ahead, left, cam):
    """Places that should be visible from my head but give no echo: a hole without a bottom."""
    out = np.zeros(z.shape, bool)
    cx, ch = cam
    r = np.arange(0.50, 2.25, 0.05)
    b = np.radians(np.arange(-55, 55.1, 1.5))[:, None]
    i = np.rint((cx + r * np.cos(b) - ahead[0]) / CELL).astype(int)
    j = np.rint((r * np.sin(b) - left[0]) / CELL).astype(int)
    inside = (i >= 0) & (i < z.shape[0]) & (j >= 0) & (j < z.shape[1])
    i, j = np.clip(i, 0, z.shape[0] - 1), np.clip(j, 0, z.shape[1] - 1)
    ray = np.where(inside, z[i, j], np.nan)
    ok = np.isfinite(ray)
    if ok.sum() < 100:
        return out
    n = len(r)
    k = np.arange(n)
    last = np.maximum.accumulate(np.where(ok, k, -1), axis=1)
    nxt = np.minimum.accumulate(np.where(ok, k, 999)[:, ::-1], axis=1)[:, ::-1]
    both = (last >= 0) & (nxt < 999)
    near_z = np.take_along_axis(ray, np.maximum(last, 0), axis=1)
    level = np.minimum(near_z, np.median(ray[ok]))
    slope = np.maximum.accumulate(np.where(ok, (ray - ch) / r, -np.inf), axis=1)
    with np.errstate(invalid="ignore"):
        visible = ch + slope * r < level - 0.04
        g = ~ok & both & inside & visible & (nxt - last > 2) & (nxt - last < 20)
    out[i[g], j[g]] = True
    return out & ~np.isfinite(z)


def _read_ground(look, cam):
    """Clean one look in my own frame. Returns None when it is unusable."""
    z = _grid(look.get("ground"))
    if z is None:
        return None
    ahead, left = look.get("ahead"), look.get("left")
    try:
        ahead, left = np.asarray(ahead, float).ravel(), np.asarray(left, float).ravel()
    except (TypeError, ValueError):
        ahead = left = np.zeros(0)
    if len(ahead) != z.shape[0] or not np.isfinite(ahead).all():
        ahead = CELL * np.arange(z.shape[0])
    if len(left) != z.shape[1] or not np.isfinite(left).all():
        left = CELL * (np.arange(z.shape[1]) - (z.shape[1] - 1) / 2)
    lo, hi = _grid(look.get("lowest"), z.shape), _grid(look.get("highest"), z.shape)
    lo = z.copy() if lo is None else np.where(np.isfinite(lo), np.minimum(lo, z), z)
    hi = z.copy() if hi is None else np.where(np.isfinite(hi), np.maximum(hi, z), z)

    A, L = np.meshgrid(ahead, left, indexing="ij")
    seen_raw = np.isfinite(z)
    core = (A >= 0.4) & (A <= 1.8) & (np.abs(L) <= 0.5)
    if core.any() and seen_raw[core].mean() < 0.30:
        return None

    # my own arms and hands: something high, close to me
    with np.errstate(invalid="ignore"):
        own = _count((A < 0.55) & (hi > 0.25)) > 0
        own &= A < 0.60
        # my own feet and knees: near my toes I only believe level or low ground
        own |= (A < 0.40) & (np.abs(L) < 0.32) & (hi > 0.04)
    # one wrong pixel must not make a stone or a hole
    around_hi, around_lo = np.full(z.shape, -np.inf), np.full(z.shape, np.inf)
    zh, zl = np.where(seen_raw, z, -np.inf), np.where(seen_raw, z, np.inf)
    for d in _NB:
        around_hi = np.maximum(around_hi, _shift(zh, d[0], d[1], -np.inf))
        around_lo = np.minimum(around_lo, _shift(zl, d[0], d[1], np.inf))
    with np.errstate(invalid="ignore"):
        spike = seen_raw & (_count(seen_raw) >= 6) & ((z > around_hi + 0.04) | (z < around_lo - 0.04))
        hi = np.minimum(hi, np.maximum(z, around_hi) + 0.03)
        lo = np.maximum(lo, np.minimum(z, around_lo) - 0.03)
    gap = _gaps(z, ahead, left, cam)
    z = np.where(own, np.nan, z)
    return z, lo, hi, spike, gap & ~own, ahead, left


def _remember(e, ground, me, t):
    """Put one look into the room map. Returns False when it does not fit the memory."""
    z, lo, hi, spike, gap, ahead, left = ground
    c, s = math.cos(me[2]), math.sin(me[2])
    dx, dy = _GX - me[0], _GY - me[1]
    fa, fl = c * dx + s * dy, -s * dx + c * dy
    i = np.rint((fa - ahead[0]) / CELL).astype(int)
    j = np.rint((fl - left[0]) / CELL).astype(int)
    idx = np.nonzero((i >= 0) & (i < z.shape[0]) & (j >= 0) & (j < z.shape[1]))
    if idx[0].size == 0:
        return True
    i, j = i[idx], j[idx]
    dist = np.hypot(fa[idx], fl[idx])
    zn = z[i, j]
    got = np.isfinite(zn)
    if not got.any():
        return True

    H, LO, HI, W = e["H"], e["LO"], e["HI"], e["W"]
    h_old = H[idx]
    known = np.isfinite(h_old)

    # how high do I stand now?
    kind = e["kind"][idx]
    common = got & known & (dist < 2.2) & ((kind == GOOD) | (kind == POOR))
    fits, tip = True, np.zeros(len(zn))
    if common.sum() >= MIN_OVERLAP:
        diff = h_old[common] - zn[common]
        # While I sway, a whole look can come out tilted by a degree. Take out the quick part
        # of that tilt; a lasting one stays, else the remembered ground would slowly bend.
        use = np.abs(diff - np.median(diff)) < 0.08
        if use.sum() >= 150:
            f, l = fa[idx], fl[idx]
            M = np.stack([np.ones(use.sum()), f[common][use], l[common][use]], axis=1)
            try:
                q = np.linalg.lstsq(M, diff[use], rcond=None)[0]
            except np.linalg.LinAlgError:
                q = np.zeros(3)
            quick = np.clip(q[1:], -0.07, 0.07) - e["tilt"]
            e["tilt"] = e["tilt"] + 0.03 * quick
            tip = quick[0] * f + quick[1] * l
            zn = zn + tip
            diff = h_old[common] - zn[common]
        g = float(np.median(diff))
        spread = float(np.median(np.abs(diff - g)))
        e["misfit"] = spread
        fits = spread < 0.035 and abs(g - e["ground_here"]) < 0.30
        rebuild = not fits and e["bad_since"] is not None and t - e["bad_since"] > 1.0
        if not fits and not rebuild:
            return False
        e["ground_here"] = g
        if rebuild:
            _say(e, "rebuild%d" % int(t), "eyes: memory does not fit, I map the ground in view again")
            v = tuple(k[got] for k in idx)
            H[v] = np.nan
            W[v] = 0.0
            e["best"][v] = 99.0
            h_old, known = H[idx], np.zeros_like(known)
    g = e["ground_here"]
    zn, ln, hn = zn + g, lo[i, j] + tip + g, hi[i, j] + tip + g

    sig = 0.003 + 0.0022 * (dist ** 2 + 0.5)
    w = 1.0 / sig ** 2
    w_old, best = W[idx], e["best"][idx]
    s_old = 1.0 / np.sqrt(np.maximum(w_old, 1.0))
    top = _max(np.fmax(H, HI))[idx]
    bot = _min(np.fmin(H, LO))[idx]
    tol = np.maximum(0.03, 2.5 * (sig + np.minimum(s_old, 0.02)))
    with np.errstate(invalid="ignore"):
        jump = got & known & ((zn > top + tol) | (zn < bot - tol))
    jump |= got & spike[i, j] & ~(known & (np.abs(np.nan_to_num(h_old - zn, nan=9.0)) < 0.03))
    count = e["jump"][idx]
    count = np.where(jump & (dist < 2.5), count + 1, np.where(got, 0, count))
    sure = jump & (count >= CONFIRM)

    # plain update: weighted mean, near looks count more
    put = got & ~jump
    a = np.where(known, w / (w + w_old), 1.0)
    base = np.where(known, h_old, zn)
    h_new = base + a * (zn - base)
    lo_old, hi_old = np.where(known, LO[idx], ln), np.where(known, HI[idx], hn)
    lo_new = lo_old + a * np.clip(ln - lo_old, -0.05, 0.05)
    hi_new = hi_old + a * np.clip(hn - hi_old, -0.05, 0.05)
    w_new = np.minimum(w + np.where(known, w_old, 0.0), W_CAP)
    # believed jump: take the new value
    h_new, lo_new, hi_new, w_new = (np.where(sure, p, q) for p, q in
                                    ((zn, h_new), (ln, lo_new), (hn, hi_new), (w, w_new)))
    put |= sure
    v = tuple(k[put] for k in idx)
    H[v], LO[v], HI[v], W[v] = h_new[put], np.minimum(lo_new, h_new)[put], np.maximum(hi_new, h_new)[put], w_new[put]
    e["best"][v] = np.minimum(best, dist)[put]
    e["jump"][idx] = np.where(sure, 0, count)

    # a real move: known well before, seen well now, more than one cell
    m = np.zeros((NX, NY), bool)
    m[idx] = sure & known & (best < NEAR) & (dist < NEAR)
    m &= _count(m) >= 2
    e["moved"][m] = t

    gp = gap[i, j]
    old = e["gap"][idx]
    e["gap"][idx] = np.where(got, np.maximum(old - 1, 0), np.where(gp, np.minimum(old + 1, 30), old))
    return True


def _surroundings(H):
    """Usual height (median, and 40 % value) within 0.6 m around each cell."""
    ci, cj = np.arange(0, NX, 4), np.arange(0, NY, 4)
    off = np.arange(-12, 13, 3)
    P = np.pad(H, 12, constant_values=np.nan)
    s = P[(ci[:, None] + off + 12)[:, None, :, None], (cj[:, None] + off + 12)[None, :, None, :]]
    s = np.sort(s.reshape(len(ci), len(cj), -1), axis=2)      # NaN goes last
    n = np.isfinite(s).sum(axis=2)
    known = H[np.isfinite(H)]
    everywhere = float(np.median(known)) if known.size else 0.0
    out = []
    for q in (0.5, 0.4):
        k = np.maximum((q * (n - 1)).astype(int), 0)
        v = np.take_along_axis(s, k[:, :, None], axis=2)[:, :, 0]
        v = np.where(n >= 6, v, everywhere)
        a, b = np.arange(NX) / 4.0, np.arange(NY) / 4.0
        i0, j0 = np.minimum(a.astype(int), len(ci) - 2), np.minimum(b.astype(int), len(cj) - 2)
        u, w = (a - i0)[:, None], (b - j0)[None, :]
        out.append((1 - u) * ((1 - w) * v[np.ix_(i0, j0)] + w * v[np.ix_(i0, j0 + 1)])
                   + u * ((1 - w) * v[np.ix_(i0 + 1, j0)] + w * v[np.ix_(i0 + 1, j0 + 1)]))
    return out


def _judge(e, t):
    """Kind of every cell from the remembered heights."""
    H, LO = e["H"], e["LO"]
    known = np.isfinite(H)
    full = np.where(~known & e["patch"], 0.0, H)
    have = np.isfinite(full)
    sig = np.where(known, 1.0 / np.sqrt(np.maximum(e["W"], 1.0)), 0.0)
    ref, ref_low = _surroundings(full)

    step = np.zeros((NX, NY))
    for d in _NB:
        diff = np.abs(_shift(full, d[0], d[1], np.nan) - full)
        step = np.fmax(step, diff)
    sx = np.abs(_shift(full, 2, 0, np.nan) - _shift(full, -2, 0, np.nan)) / (4 * CELL)
    sy = np.abs(_shift(full, 0, 2, np.nan) - _shift(full, 0, -2, np.nan)) / (4 * CELL)
    steep = np.hypot(np.nan_to_num(sx), np.nan_to_num(sy)) > 0.21 + np.minimum(3 * sig, 0.1)

    good = (step < 0.02 + np.minimum(1.5 * sig, 0.015)) & ~steep & (_count(have) >= 6)
    kind = np.where(good, GOOD, POOR)
    # separate lump: what disappears when everything narrower than 0.25 m is shaved off
    filled = np.where(have, full, ref)
    shaved = _max(_min(filled, 2), 2)
    lump = filled - shaved > 0.035 + np.minimum(1.5 * sig, 0.025)
    kind[lump | (t - e["moved"] < MOVED_FOR)] = LOOSE
    extra = np.minimum(1.5 * sig, 0.04)
    with np.errstate(invalid="ignore"):
        kind[(ref - full > 0.10 + extra) | (ref - LO > 0.13 + extra)] = HOLE
        kind[full - ref_low > 0.15 + extra] = TALL
    kind[~have] = UNKNOWN
    kind[~known & (e["gap"] >= CONFIRM)] = HOLE
    kind[known & (e["gap"] >= 2 * CONFIRM)] = HOLE        # rim cell: mostly dark, a little ground
    kind[~known & e["patch"] & (e["gap"] < CONFIRM)] = GOOD
    if e["pole_sure"] == "measured":
        px, py = e["pole_xy"]
        kind[(_GX - px) ** 2 + (_GY - py) ** 2 <= 0.08 ** 2] = TALL
    e["kind"] = kind.astype(np.int8)
    return full


# ---------- pole ----------
def _camera(e, points):
    """Where is my eye? Each pixel's point lies on its own straight line from it."""
    p = points[20::12, 6::12]
    rows = np.arange(20, points.shape[0], 12)[:, None] * np.ones((1, p.shape[1]))
    v = (rows - MID_ROW) / FOCAL
    ok = np.isfinite(p).all(axis=2)
    if ok.sum() < 60:
        return
    v, y = v[ok], p[..., 2][ok] + p[..., 0][ok] * v[ok]
    vv = v - v.mean()
    if (vv ** 2).mean() < 0.005:
        return
    cx = float((vv * y).sum() / (vv ** 2).sum())
    ch = float(y.mean() - cx * v.mean())
    if abs(cx) < 0.35 and 0.8 < ch < 1.5 and np.median(np.abs(y - ch - cx * v)) < 0.03:
        e["cam"] = (cx, ch)


def _orange_things(pic):
    """Narrow upright orange things: list of (score, column, width, mask, cut at the top)."""
    if pic is None:
        return []
    r, g, b = (pic[..., k].astype(np.int32) for k in range(3))
    m = (r > 80) & (r - b > 50) & (10 * b < 45 * r // 10) & (4 * g > r) & (100 * g < 74 * r)
    per_col = m.sum(axis=0)
    cols = np.nonzero(per_col >= 7)[0]
    found = []
    if cols.size == 0:
        return found
    for grp in np.split(cols, np.nonzero(np.diff(cols) > 2)[0] + 1):
        tall = per_col[grp].max()
        core = grp[per_col[grp] >= 0.5 * tall]
        width = core[-1] - core[0] + 1
        sub = np.zeros_like(m)
        sub[:, core[0]:core[-1] + 1] = m[:, core[0]:core[-1] + 1]
        rows = np.nonzero(sub.any(axis=1))[0]
        height = rows[-1] - rows[0] + 1
        if height < 2.2 * width or tall < 0.6 * height:
            continue
        col = float(np.average(core, weights=per_col[core]))
        found.append((float(tall), col, float(width), sub, rows[0] <= 1))
    found.sort(key=lambda f: -f[0])
    return found[:4]


def _find_pole(e, look, me, t):
    pic, pts = look.get("picture"), look.get("points")
    pic = np.asarray(pic) if pic is not None else None
    if pic is not None and (pic.ndim != 3 or pic.shape[2] < 3):
        pic = None
    pts = np.asarray(pts, float) if pts is not None else None
    if pts is not None and (pts.ndim != 3 or pts.shape[2] != 3):
        pts = None
    if pts is not None:
        _camera(e, pts)
    cam_x = e["cam"][0]
    c, s = math.cos(me[2]), math.sin(me[2])
    measured, only_dir = [], []
    for tall, col, width, mask, cut_top in _orange_things(pic):
        p = pts[mask] if pts is not None and pts.shape[:2] == mask.shape else np.zeros((0, 3))
        p = p[np.isfinite(p).all(axis=1)]
        n_seen = len(p)
        if n_seen >= 6:
            mid = np.median(p, axis=0)
            p = p[np.hypot(p[:, 0] - mid[0], p[:, 1] - mid[1]) < 0.25]
        if len(p) >= 6 and len(p) > 0.5 * n_seen:
            a, l = float(np.median(p[:, 0])), float(np.median(p[:, 1]))
            up_lo, up_hi = np.percentile(p[:, 2], [3, 97])
            d = math.hypot(a - cam_x, l)
            broad = width * max(a - cam_x, 0.1) / FOCAL
            if (up_hi - up_lo < 0.35 and not cut_top) or broad > 0.35 or d < 0.1:
                continue                                    # an orange stone, not the pole
            back = 0.85 * min(max(broad / 2, 0.01), 0.10)   # from its skin to its middle
            a, l = a + back * (a - cam_x) / d, l + back * l / d
            measured.append((me[0] + c * a - s * l, me[1] + s * a + c * l, d))
        elif n_seen < 6:
            only_dir.append(me[2] + math.atan((MID_COL - col) / FOCAL))

    if measured:
        px, py = e["pole_xy"]
        if e["pole"]:
            measured.sort(key=lambda q: math.hypot(q[0] - px, q[1] - py))
        x, y, d = measured[0]
        ref = np.median(np.array(e["pole"])[:, :2], axis=0) if e["pole"] else (x, y)
        if math.hypot(x - ref[0], y - ref[1]) < 0.40:
            e["pole"] = (e["pole"] + [(x, y, d)])[-9:]
            e["pole_alt"] = []
        else:                                               # somewhere else: believe it only when it stays
            alt = [q for q in e["pole_alt"] if math.hypot(q[0] - x, q[1] - y) < 0.40]
            e["pole_alt"] = (alt + [(x, y, d)])[-9:]
            if len(e["pole_alt"]) >= (8 if len(e["pole"]) >= 3 else 3):
                e["pole"], e["pole_alt"] = e["pole_alt"], []
        if len(e["pole"]) >= 3:
            e["pole_sure"] = "measured"
            _say(e, "measured", "eyes: orange pole measured, %.1f m away" % d)
        elif e["pole_sure"] == "guess":
            e["pole_sure"] = "direction"
        if len(e["pole"]) >= 1:
            q = np.array(e["pole"])
            e["pole_xy"] = [float(np.median(q[:, 0])), float(np.median(q[:, 1]))]
    elif only_dir and not e["pole"]:
        h = only_dir[0]
        ux, uy = math.cos(h), math.sin(h)
        along = me[0] * ux + me[1] * uy
        root = along ** 2 - (me[0] ** 2 + me[1] ** 2 - 49.0)
        d = -along + math.sqrt(root) if root > 0 else 0.0
        d = min(max(d, 5.1), 8.0)                           # nearer than 5 m I would have a depth
        e["bearing"] = (e["bearing"] + [(me[0] + d * ux, me[1] + d * uy)])[-5:]
        q = np.array(e["bearing"])
        e["pole_xy"] = [float(np.median(q[:, 0])), float(np.median(q[:, 1]))]
        e["pole_sure"] = "direction"
        _say(e, "direction", "eyes: I see the orange pole, too far to measure")


# ---------- the one function the others call ----------
def see(bot, mem):
    e = mem.get("eyes")
    if not isinstance(e, dict) or "H" not in e:
        e = mem["eyes"] = _new_memory()
    look = bot.look()                     # a RuntimeError here means the run is over: let it through
    feel = bot.feel()
    look = look if isinstance(look, dict) else {}
    feel = feel if isinstance(feel, dict) else {}
    me, t = look.get("me"), look.get("seconds")
    bad_me = me is None or np.size(me) < 3 or not np.isfinite(np.asarray(me, float)).all()
    if bad_me or t is None:
        at = bot.where()
        if not isinstance(at, dict):      # x, y, heading, seconds as fields or in a row
            at = {k: getattr(at, k, at[n] if isinstance(at, (tuple, list)) and len(at) > n else None)
                  for n, k in enumerate(("x", "y", "heading", "seconds"))}
        if bad_me:
            old = e.get("me", [0.0, 0.0, 0.0])
            me = [_num(at.get(k), old[n]) for n, k in enumerate(("x", "y", "heading"))]
        t = at.get("seconds") if t is None else t
    me = [float(v) for v in np.asarray(me, float).ravel()[:3]]
    t = _num(t, e.get("t", 0.0))
    e["me"], e["t"] = me, t
    e["looks"] += 1
    lean = [_num(feel.get("lean_ahead_deg")), _num(feel.get("lean_left_deg"))]
    tipping = [_num(feel.get("falling_ahead_deg_s")), _num(feel.get("falling_left_deg_s"))]

    ok = False
    height = e.get("last_height")
    try:
        calm = math.hypot(*lean) < 20 and math.hypot(*tipping) < 100
        if calm:
            _find_pole(e, look, me, t)
            ground = _read_ground(look, e["cam"])
            ok = ground is not None and _remember(e, ground, me, t)
        if ok:
            e["bad_since"] = None
        elif e["bad_since"] is None:
            e["bad_since"] = t
        height = _judge(e, t)
    except Exception as err:              # my own mistake must not stop the robot; bot is not called in here
        ok = False
        e["errors"] = (e["errors"] + [repr(err)])[-20:]
        _say(e, "error", "eyes: my own code failed: %r" % (err,))
    if height is None:
        height = np.where(e["patch"], 0.0, np.nan)
    e["last_height"] = height

    notes, e["notes"] = e["notes"], []
    if callable(getattr(bot, "note", None)):
        for text in notes:
            bot.note(text)
    return {
        "seconds": t, "me": me,
        "map_height": height.copy(), "map_kind": e["kind"].copy(),
        "ground_here": float(e["ground_here"]), "map_ok": bool(ok),
        "pole_xy": [float(v) for v in e["pole_xy"]], "pole_sure": e["pole_sure"],
        "lean": lean, "tipping": tipping,
    }
