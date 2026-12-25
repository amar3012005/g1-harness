"""Eyes of the G1: remember the ground in the room frame, judge it, find the orange pole."""
import math
import numpy as np

NX, NY, CELL, X0, Y0 = 201, 121, 0.05, -1.0, -3.0
UNKNOWN, GOOD, POOR, LOOSE, HOLE, TALL = 0, 1, 2, 3, 4, 5
NEAR = 2.0            # m: only from nearer than this do I trust a change
POLE_CLEAR = 0.40     # m around the pole where very high points belong to the pole
RENEW = 5             # looks in a row, as near as before, after which the new height simply wins
CONFIRM = 3           # looks in a row before I believe a jump, a spike or a dark gap
GAP_CONFIRM = 2       # looks before a dark gap counts as a hole
MOVED_FOR = 1.5       # s a moved thing stays "loose"; if it still lies there its shape says so
MIN_OVERLAP = 60      # cells needed to work out ground_here
W_CAP = 5.0 / 0.0045 ** 2
STEP_DOWN = 0.13      # m: a lower ground behind a gap is a step down up to this, else a hole
LINES = np.radians([0, 7, -7, 14, -14, 22, -22, 32, -32])      # turned from "right across the way"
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
        "off": np.zeros((NX, NY), np.int16),    # looks in a row that differ from this very cell
        "gap": np.zeros((NX, NY), np.int16),    # looks in a row with a dark gap
        "moved": np.full((NX, NY), -99.0),
        "ground_here": 0.0, "bad_since": None, "cam": (0.05, 1.2), "tilt": np.zeros(2),
        "pole": [], "pole_alt": [], "bearing": [], "pole_xy": [7.0, 0.0],
        "pole_sure": "guess", "errors": [], "notes": [], "said": set(), "looks": 0,
    }
    e["ground"] = np.full((NX, NY), np.nan)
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
    # over a rock I look from its top: the ground is what lay before the rock
    before = near_z
    for q in range(1, 9):
        before = np.fmin(before, np.take_along_axis(ray, np.maximum(last - q, 0), axis=1))
    with np.errstate(invalid="ignore"):
        near_z = np.where(near_z - before > 0.11, before + 0.03, near_z)
    level = np.minimum(near_z, np.median(ray[ok]))
    # behind the edge of a step down the ground is only hidden: there the sight line must also
    # pass below the lower ground that follows. Behind a hole the ground comes up again, and a
    # drop of more than one step is no step: neither excuses a gap.
    after = np.stack([np.take_along_axis(ray, np.minimum(nxt + q, n - 1), axis=1) for q in range(6)])
    after = np.where(np.isfinite(after), after, after[0])
    follow = np.maximum(after[0], np.median(after[1:], axis=0))
    with np.errstate(invalid="ignore"):
        step_down = near_z - follow < STEP_DOWN
        # a step can only hide as much ground as my sight line needs to come down by its height
        hides = np.maximum(near_z - follow, 0.0) * r / max(ch, 0.5) + 0.08
        step_down &= (nxt - last - 1) * CELL <= hides
    level = np.where(step_down, np.fmin(level, follow), level)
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
        own |= (A < 0.45) & (np.abs(L) < 0.32) & (hi > 0.04)
        # and the strip right at my toes is seen too steeply and partly: deep points there are wrong
        own |= (A < 0.25) & (np.abs(L) < 0.32) & (lo < -0.08)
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
    off_pole = np.ones(len(zn), bool)
    if e["pole"]:
        # points on the pole are no ground: they must not smear into the cells around it
        dp = np.hypot(_GX[idx] - e["pole_xy"][0], _GY[idx] - e["pole_xy"][1])
        with np.errstate(invalid="ignore"):
            level = np.nanmedian(zn[dp < 0.6]) if np.isfinite(zn[dp < 0.6]).any() else 0.0
            off_pole = (dp > 0.10) & ~((dp < POLE_CLEAR) & (hi[i, j] - level > 0.25))
        zn = np.where(off_pole, zn, np.nan)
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
    # memory gone stale (drift, an earlier wrong look) next to other wrong cells: not a jump by
    # the rule above, but every new look says the same, so the new looks win
    with np.errstate(invalid="ignore"):
        off = got & known & ~jump & (dist < np.maximum(1.3 * best, 1.2)) & (
            (np.abs(zn - h_old) > 0.02 + 2 * sig) | (hn < HI[idx] - 0.04 - 2 * sig) | (ln > LO[idx] + 0.04 + 2 * sig))
    n_off = np.where(off, e["off"][idx] + 1, np.where(got, 0, e["off"][idx]))
    renew = off & (n_off >= RENEW)
    e["off"][idx] = np.where(renew, 0, n_off)

    sure2 = sure & known & (best < NEAR) & (dist < NEAR)
    if sure2.any():                       # what I remembered within 10 cm, before it is overwritten
        top2, bot2 = _max(np.fmax(H, HI), 2)[idx], _min(np.fmin(H, LO), 2)[idx]
        with np.errstate(invalid="ignore"):
            sure2 &= (zn > top2 + 0.03) | (zn < bot2 - 0.03)
            # where it is level again now, nothing dangerous lies any more
            sure2 &= np.abs(zn - _surroundings(H)[0][idx]) > 0.03
        e["moved"][tuple(k[sure & ~sure2] for k in idx)] = -99.0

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
    h_new, lo_new, hi_new, w_new = (np.where(sure | renew, p, q) for p, q in
                                    ((zn, h_new), (ln, lo_new), (hn, hi_new), (w, w_new)))
    put |= sure | renew
    v = tuple(k[put] for k in idx)
    H[v], LO[v], HI[v], W[v] = h_new[put], np.minimum(lo_new, h_new)[put], np.maximum(hi_new, h_new)[put], w_new[put]
    e["best"][v] = np.minimum(best, dist)[put]
    e["jump"][idx] = np.where(sure, 0, count)

    # a real move: known well before, seen well now, more than one cell
    m = np.zeros((NX, NY), bool)
    # drift shifts the edges of rocks and holes by a cell or two: only what lies outside
    # everything remembered within 10 cm has really moved, and a whole look never does
    m[idx] = sure2
    m &= _count(m) >= 2
    if m.sum() > 25:
        m[:] = False
    e["moved"][m] = t

    gp = gap[i, j] & off_pole
    old = e["gap"][idx]
    e["gap"][idx] = np.where(got, np.maximum(old - 1, 0), np.where(gp, np.minimum(old + 1, 30), old))
    return True


def _forget_pole(e):
    """Cells the pole smeared into before I knew it stood there: see them afresh."""
    if e["pole_sure"] != "measured":
        return
    d = np.hypot(_GX - e["pole_xy"][0], _GY - e["pole_xy"][1])
    ring = (d > 0.10) & (d < 0.60) & np.isfinite(e["H"])
    if ring.sum() < 10:
        return
    level = float(np.median(e["H"][ring]))
    with np.errstate(invalid="ignore"):
        wrong = (d < POLE_CLEAR) & (e["HI"] > level + 0.25)
    for k in ("H", "LO", "HI"):
        e[k][wrong] = np.nan
    e["W"][wrong], e["best"][wrong], e["jump"][wrong] = 0.0, 99.0, 0


def _steps(a):
    """Largest difference in height to any of the 8 neighbours."""
    out = np.zeros_like(a)
    for me, nb in (((slice(1, None), slice(None)), (slice(None, -1), slice(None))),
                   ((slice(None), slice(1, None)), (slice(None), slice(None, -1))),
                   ((slice(1, None), slice(1, None)), (slice(None, -1), slice(None, -1))),
                   ((slice(1, None), slice(None, -1)), (slice(None, -1), slice(1, None)))):
        d = np.abs(a[me] - a[nb])
        out[me] = np.fmax(out[me], d)
        out[nb] = np.fmax(out[nb], d)
    return out


def _smooth(full, have):
    """Weighted mean of a cell (4), its sides (2) and its corners (1), over the cells I know."""
    z, w = np.where(have, full, 0.0), have.astype(float)
    for ax in (0, 1):
        d = (1, 0) if ax == 0 else (0, 1)
        z = 2 * z + _shift(z, d[0], d[1], 0.0) + _shift(z, -d[0], -d[1], 0.0)
        w = 2 * w + _shift(w, d[0], d[1], 0.0) + _shift(w, -d[0], -d[1], 0.0)
    return np.where(have, z / np.maximum(w, 1e-9), np.nan)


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


def _across(H, ref, ref_low):
    """Usual height of the ground a cell belongs to. Slopes and steps run right across the way, so
    I compare a cell with the cells beside it on a line along the step, not with those before and
    behind it. Of several directions the most level line counts. A rock or a hole is narrower than
    the line and stands out; a tread or a slope does not. Too little seen: the round surroundings."""
    rows = np.nonzero(np.isfinite(H).any(axis=1))[0]
    if rows.size == 0:
        return ref, ref_low
    ci, cj = np.arange(rows[0], rows[-1] + 1), np.arange(0, NY, 4)
    d = np.arange(-8, 9) * 3
    P = np.full((NX + 40, NY + 48), np.nan, np.float32)
    P[20:-20, 24:-24] = H
    di = np.rint(np.sin(LINES)[:, None] * d).astype(int)
    dj = np.rint(np.cos(LINES)[:, None] * d).astype(int)
    flat = (di * P.shape[1] + dj).ravel()
    at = ((ci + 20)[:, None] * P.shape[1] + cj + 24)[:, :, None] + flat
    s = np.sort(P.ravel()[at].reshape(len(ci), len(cj), len(LINES), len(d)), axis=3)
    n = np.isfinite(s).sum(axis=3)
    a, b, c, m = (np.take_along_axis(s, np.maximum(np.rint(q * (n - 1)), 0).astype(int)[..., None], 3)[..., 0]
                  for q in (0.2, 0.8, 0.4, 0.5))
    score = np.where(n >= 7, b - a + 0.01 * np.abs(LINES) - 0.001 * n, 9.0)
    k = np.argmin(score, axis=2)[:, :, None]
    enough = np.take_along_axis(score, k, 2)[:, :, 0] < 9.0
    out = []
    u = np.arange(NY) / 4.0
    j0 = np.minimum(u.astype(int), len(cj) - 2)
    u = u - j0
    for v, old in ((m, ref), (c, ref_low)):
        v = np.where(enough, np.take_along_axis(v, k, 2)[:, :, 0], old[np.ix_(ci, cj)])
        new = old.copy()
        new[ci] = (1 - u) * v[:, j0] + u * v[:, j0 + 1]
        out.append(new)
    return out


def _judge(e, t):
    """Kind of every cell from the remembered heights."""
    H, LO = e["H"], e["LO"]
    known = np.isfinite(H)
    full = np.where(~known & e["patch"], 0.0, H)
    have = np.isfinite(full)
    sig = np.where(known, 1.0 / np.sqrt(np.maximum(e["W"], 1.0)), 0.0)
    wide, wide_low = _surroundings(full)
    ref, ref_low = _across(full, wide, wide_low)

    # grain and leftover noise of a few mm must not make firm ground poor: compare heights
    # smoothed over the nearest cells, and keep the raw step for real edges
    soft = _smooth(full, have)
    step, raw = _steps(soft), _steps(full)
    sx = np.abs(_shift(soft, 2, 0, np.nan) - _shift(soft, -2, 0, np.nan)) / (4 * CELL)
    sy = np.abs(_shift(soft, 0, 2, np.nan) - _shift(soft, 0, -2, np.nan)) / (4 * CELL)
    steep = np.hypot(np.nan_to_num(sx), np.nan_to_num(sy)) > 0.21 + np.minimum(3 * sig, 0.1)

    good = (step < 0.02 + np.minimum(1.5 * sig, 0.01)) & (raw < 0.033 + np.minimum(1.5 * sig, 0.015))
    good &= ~steep & (_count(have) >= 6)
    # separate lump: what disappears when everything narrower than 0.25 m is shaved off
    filled = np.where(have, full, ref)
    shaved = _max(_min(filled, 2), 2)
    extra = np.minimum(1.5 * sig, 0.025)
    lump = filled - shaved > 0.035 + extra
    # a small stone fills only part of its cells: its highest point tells more than the mean
    peak = np.where(np.isfinite(e["HI"]), e["HI"], filled) - shaved
    lump |= (peak > 0.045 + extra) & (filled - shaved > 0.022 + extra)
    # the front of a tread half seen is no lump: a lump also stands above the ground beside it
    lump &= np.fmax(full, e["HI"] - 0.015) - ref > 0.02
    kind = np.where(good & ~(peak > 0.034 + extra), GOOD, POOR)
    kind[lump | (t - e["moved"] < MOVED_FOR)] = LOOSE
    extra = np.minimum(1.5 * sig, 0.04)
    with np.errstate(invalid="ignore"):
        kind[(ref - full > 0.10 + extra) | (ref - LO > 0.13 + extra)] = HOLE
        kind[full - wide < -0.30] = HOLE
        # a wall right across the way is no step: too high within 10 cm, measured from firm ground
        firm = np.where(kind == HOLE, np.nan, full)
        kind[(kind != HOLE) & (firm - _min(firm, 2) > 0.16 + extra)] = TALL
        # both ways of comparing count: beside a big rock at the rim of the map the line is one-sided
        kind[full - np.minimum(ref_low, wide_low) > 0.15 + extra] = TALL
    kind[~have] = UNKNOWN
    kind[~known & (e["gap"] >= GAP_CONFIRM)] = HOLE
    kind[known & (e["gap"] >= 2 * CONFIRM)] = HOLE        # rim cell: mostly dark, a little ground
    kind[~known & e["patch"] & (e["gap"] < GAP_CONFIRM)] = GOOD
    if e["pole_sure"] == "measured":
        px, py = e["pole_xy"]
        disc = (_GX - px) ** 2 + (_GY - py) ** 2 <= 0.08 ** 2
        # a stray point beside the pole must not make it thicker
        kind[(kind == TALL) & ((_GX - px) ** 2 + (_GY - py) ** 2 < 0.20 ** 2)] = POOR
        kind[disc] = TALL
        full[disc] = ref[disc]
    e["kind"] = kind.astype(np.int8)
    e["ground"] = np.where(have, ref, np.nan)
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
        _forget_pole(e)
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
        # new: usual height of the slope or tread a cell belongs to, and how far the cell stands above
        # (rock, stone) or below (hole) it; steps and slopes themselves come out near zero
        "map_ground": e["ground"].copy(), "map_rise": height - e["ground"],
        "pole_xy": [float(v) for v in e["pole_xy"]], "pole_sure": e["pole_sure"],
        "lean": lean, "tipping": tipping,
    }
