"""Legs of the G1: choose the way, choose the next landing spots, keep the balance, stop.

act(bot, seen, mem) is called about every 0.1 s of robot time. Every call either lets
time pass or returns 'done'. A RuntimeError of bot (fallen / time over) is never caught.

How I think:
  1. route  - on a 10 cm grid, where the ground under BOTH foot tracks (0.12 m left and
              right of the body line) is good and the body has 0.30 m room (every 0.5 s)
  2. steps  - try about 100 small changes of speed / sideways / turn, predict the next
              four landings of each and take the one whose soles land best (every call)
  3. reflex - lean or tipping beyond my usual values: step towards the fall, then calm down
"""
import math
import numpy as np

# ---- numbers I may want to change after the first try ----
LIFT, LIFT_HIGH, PERIOD, CROUCH = 0.12, 0.16, 1.1, 0.0   # crouch >= 0.05 stops me; foot rises half of lift
V_GOOD, V_SLOW, V_MAX = 0.22, 0.15, 0.25   # COMMANDED: really about 0.20, 0.13, 0.24
V_BACK = -0.30                  # the smallest command that really goes back (0.18)
SIDE_ONLY = 0.20                # the smallest pure side step that really moves (0.10)
SIDE_MAX, TURN_MAX = 0.10, 0.30
DELAY = 0.25                    # s until a new speed is felt
HALF_FEET = 0.12                # foot middle beside the body line
BODY_R = 0.30                   # room beside the body
LEAN_ALARM, TIP_ALARM = 15.0, 60.0
LEAN_CALM, TIP_CALM = 8.0, 25.0
T_END = 80.0
STOP_AT = 0.50                  # distance to the pole at which I command the stop
NEAR, FAR, KEEP_OFF = 0.35, 0.60, 0.37

NX, NY, CELL, X0, Y0 = 201, 121, 0.05, -1.0, -3.0
CX, CY = 101, 61                # 10 cm route grid: every second cell
HARD = 100.0                    # a landing with at least this cost is not wanted at all
WALL = 300.0                    # route cost of ground no foot may touch

# cost of one cell under the sole, by kind: unknown good poor loose hole tall blocked
SOLE = np.array([1.2, 0.0, 0.35, 3.0, 5.0, 5.0, 4.0])
# the same for the route (unknown is allowed there, at extra cost)
TRACK = np.array([1.0, 0.0, 1.5, WALL, WALL, WALL, WALL])

_a, _l = np.meshgrid(np.linspace(-0.10, 0.10, 5), np.linspace(-0.03, 0.03, 3), indexing="ij")
_am, _lm = np.meshgrid(np.linspace(-0.14, 0.14, 7), np.linspace(-0.07, 0.07, 4), indexing="ij")
_edge = (np.abs(_am) > 0.101) | (np.abs(_lm) > 0.031)
CORE = np.stack([_a.ravel(), _l.ravel()], 1)
RIM = np.stack([_am[_edge], _lm[_edge]], 1)

TURNS = (-TURN_MAX, -0.15, 0.0, 0.15, TURN_MAX)
_c = [(v, q, w) for v in (V_SLOW, 0.18, V_GOOD, V_MAX)
      for q in (-SIDE_MAX, -0.05, 0.0, 0.05, SIDE_MAX) for w in TURNS if math.hypot(v, q) <= V_MAX + 1e-9]
CAND = np.array([(0.0, 0.0, w) for w in TURNS] + [(0.0, -SIDE_ONLY, 0.0), (0.0, SIDE_ONLY, 0.0)] + _c)
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]


# ---------------------------------------------------------------- small helpers
def _num(v, default=0.0):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return default
    return v if math.isfinite(v) else default


def _get(d, key, default=0.0):
    return _num(d.get(key), default) if isinstance(d, dict) else default


def _wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def _clip(v, lo, hi):
    return max(lo, min(hi, v))


def _cells(px, py):
    i = np.rint((np.nan_to_num(px) - X0) / CELL).astype(int)
    j = np.rint((np.nan_to_num(py) - Y0) / CELL).astype(int)
    ok = (i >= 0) & (i < NX) & (j >= 0) & (j < NY)
    return np.clip(i, 0, NX - 1), np.clip(j, 0, NY - 1), ok


def _shift(a, di, dj, fill):
    """b[i, j] = a[i + di, j + dj], outside = fill"""
    b = np.full_like(a, fill)
    n, m = a.shape
    if abs(di) < n and abs(dj) < m:
        b[max(0, -di):n - max(0, di), max(0, -dj):m - max(0, dj)] = \
            a[max(0, di):n - max(0, -di), max(0, dj):m - max(0, -dj)]
    return b


def _grow(a, radius):
    """largest value within radius (m) of each fine cell"""
    r = int(math.ceil(radius / CELL))
    out = a.copy()
    for di in range(-r, r + 1):
        for dj in range(-r, r + 1):
            if (di or dj) and math.hypot(di, dj) * CELL <= radius + 1e-6:
                np.maximum(out, _shift(a, di, dj, 0), out=out)
    return out


# ---------------------------------------------------------------- my state and my senses
def _new():
    return dict(mode="look", back="cross", t=0.0, t_mode=0.0, t_first=None, me=(0.0, 0.0, 0.0),
                cmd=(0.0, 0.0, 0.0), sent=None, steps=None, height=None, stepping=False,
                blocked=[], route=[], route_t=-9.0, route_cost=0.0, body=None,
                air="none", lift_t={}, land_t={}, swing=0.45 * PERIOD, last_foot=None,
                lean=(0.0, 0.0), tip=(0.0, 0.0), tip_peak=0.0, tip_peaks=0,
                usual_lean=(0.0, 0.0), usual_tip=20.0, samples=[], walked=0.0, last_xy=None,
                gain=1.0, drift=(-0.05, 0.0), ref=None, idle=0, alarm=False, calm_t=None, ok_t=None,
                prog=None, best=None, stuck_n=0, back_until=None, back_from=None,
                scan=None, scans=0, scan_walk=0.0, goal_i=0, offend=None, stand_t=None,
                hold_t=None, stops=0, no_way=0, errors=0,
                stuck_xy=None, bold=-9.0, trust=None, kept=None, ground=None)


def _feel(bot, m):
    f = bot.feel()
    m["lean"] = (_get(f, "lean_ahead_deg"), _get(f, "lean_left_deg"))
    m["tip"] = (_get(f, "falling_ahead_deg_s"), _get(f, "falling_left_deg_s"))
    air = f.get("foot_in_air", "none") if isinstance(f, dict) else "none"
    air = air if air in ("left", "right") else "none"
    old, t = m["air"], m["t"]
    if air != old:
        if old != "none":
            m["land_t"][old] = t
            m["last_foot"] = old
            d = t - m["lift_t"].get(old, -9.0)
            if 0.15 < d < 1.0:
                m["swing"] = 0.7 * m["swing"] + 0.3 * d
        if air != "none":
            m["lift_t"][air] = t
        m["air"] = air
    lean = math.hypot(m["lean"][0] - m["usual_lean"][0], m["lean"][1] - m["usual_lean"][1])
    tip = math.hypot(*m["tip"])
    m["tip_peak"] = max(m["tip_peak"], tip)
    limit = _clip(1.6 * m["usual_tip"], TIP_ALARM, 95.0)
    m["tip_peaks"] = m["tip_peaks"] + 1 if tip > limit else 0
    # a short jerk at touch-down is normal: fast tipping counts when it lasts or adds to a lean
    along = m["lean"][0] * m["tip"][0] + m["lean"][1] * m["tip"][1]
    if lean > LEAN_ALARM or m["tip_peaks"] >= 3 or (tip > limit and lean > 6.0 and along > 0):
        m["alarm"] = True


def _where(bot, m):
    w = bot.where()
    x, y, h = m["me"]
    m["me"] = (_get(w, "x", x), _get(w, "y", y), _get(w, "heading", h))
    m["t"] = max(m["t"], _get(w, "seconds", m["t"]))


def _pass(bot, m, seconds=0.1):
    """let time pass while feeling; on an alarm come back early so the reflex can start"""
    m["alarm"], m["tip_peak"] = False, 0.0
    for k in range(max(1, int(round(seconds / 0.02)))):
        bot.wait(0.02)
        m["t"] += 0.02
        _feel(bot, m)
        if m["alarm"] and m["mode"] != "recover" and k >= 1:
            break


def _walk(bot, m, v, s=0.0, w=0.0):
    v, s, w = _clip(v, V_BACK, V_MAX), _clip(s, -V_MAX, V_MAX), _clip(w, -TURN_MAX, TURN_MAX)
    n = math.hypot(v, s)
    if n > V_MAX and v >= 0:
        v, s = v * V_MAX / n, s * V_MAX / n
    c = (round(v, 3), round(s, 3), round(w, 3))
    m["cmd"] = c
    if c != m["sent"] or not m["stepping"]:
        bot.walk(*c)
        m["sent"], m["stepping"] = c, True


def _stand(bot, m):
    if m["stepping"] or m["sent"] is None:
        bot.stand()
        m["t"] += 0.3
        m["stepping"], m["sent"], m["cmd"] = False, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)


def _steps(bot, m, lift):
    if m["steps"] != lift:
        bot.steps(lift=lift, period=PERIOD, crouch=CROUCH)
        m["steps"] = lift


def _heights(bot, m, left, right):
    def tidy(h):
        h = _num(h)
        return 0.0 if abs(h) < 0.015 else round(_clip(h, -0.10, 0.10), 3)
    new = [tidy(left), tidy(right)]
    if m["height"] is not None:
        for k, foot in enumerate(("left", "right")):
            if m["air"] == foot or abs(new[k] - m["height"][k]) < 0.006:
                new[k] = m["height"][k]          # too late for a foot already in the air
    if new != m["height"]:
        bot.foot_height(new[0], new[1])
        m["height"] = new


def _mode(bot, m, mode, text=None):
    if m["mode"] != mode:
        m["mode"], m["t_mode"] = mode, m["t"]
        m["prog"] = m["best"] = None
        if text:
            bot.note("legs: " + text)


# ---------------------------------------------------------------- the ground
def _ground(seen, m):
    """checked copy of the map with my own blocked spots, or None"""
    try:
        height = np.asarray(seen.get("map_height"), dtype=float)
        kind = np.asarray(seen.get("map_kind"))
        if height.shape != (NX, NY) or kind.shape != (NX, NY):
            return None
        kind = np.clip(np.nan_to_num(kind.astype(float)), 0, 5).astype(np.int8)
    except (TypeError, ValueError):
        return None
    # a kind that flickers from look to look: believe the majority of the last few looks
    now = (kind >= 3).astype(float)
    if m["trust"] is None:
        m["trust"], m["kept"] = now, kind.copy()
    else:
        m["trust"] = 0.7 * m["trust"] + 0.3 * now
        kind = np.where((kind >= 3) & (m["trust"] < 0.45), 2, kind)
        kind = np.where((kind < 3) & (m["trust"] > 0.55), m["kept"], kind).astype(np.int8)
        kind = np.where(kind == 0, m["kept"], kind).astype(np.int8)
        m["kept"] = kind.copy()
    # one single bad cell alone is mostly a wrong pixel: poor, not forbidden
    bad = (kind >= 3).astype(np.int8)
    n = sum(_shift(bad, i, j, 0) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j)
    kind[(bad == 1) & (n == 0)] = 2
    m["blocked"] = [b for b in m["blocked"] if b[3] > m["t"]][-12:]
    for (bx, by, r, _) in m["blocked"]:
        i0, j0 = int(round((bx - X0) / CELL)), int(round((by - Y0) / CELL))
        n = int(math.ceil(r / CELL))
        for i in range(max(0, i0 - n), min(NX, i0 + n + 1)):
            for j in range(max(0, j0 - n), min(NY, j0 + n + 1)):
                if math.hypot(i - i0, j - j0) * CELL <= r + 1e-6:
                    kind[i, j] = 6
    return dict(h=height, k=kind, here=_num(seen.get("ground_here")))


def _block(m, x, y, r=0.10, seconds=25.0):
    if math.isfinite(x) and math.isfinite(y):
        m["blocked"].append((x, y, r, m["t"] + seconds))


def _soles(g, fx, fy, fh):
    """fx, fy, fh any shape -> (cost, height) of a sole put down there"""
    c, s = np.cos(fh)[..., None], np.sin(fh)[..., None]

    def under(p):
        return _cells(fx[..., None] + c * p[:, 0] - s * p[:, 1],
                      fy[..., None] + s * p[:, 0] + c * p[:, 1])
    i, j, ok = under(CORE)
    k = np.where(ok, g["k"][i, j], 0)
    h = np.where(ok, g["h"][i, j], np.nan)
    seen = np.isfinite(h)
    k = np.where(seen, k, np.where(k == 1, 0, k))
    cell = SOLE[k]
    n = seen.sum(-1)
    mean = np.where(seen, h, 0.0).sum(-1) / np.maximum(n, 1)
    top = np.where(n > 0, np.where(seen, h, -9.0).max(-1), 0.0)
    low = np.where(n > 0, np.where(seen, h, 9.0).min(-1), 0.0)
    level = np.where(n > 0, 0.5 * (mean + top), np.nan)   # a sole rests on the high points
    cost = 2.0 * cell.mean(-1) + 25.0 * np.maximum(top - low - 0.02, 0.0)
    cost += HARD * ((k >= 3).any(-1)) + 30.0 * (k == 0).mean(-1) + HARD * ((k == 0).mean(-1) > 0.34)
    i, j, ok = under(RIM)
    k = np.where(ok, g["k"][i, j], 0)
    cost += 2.0 * SOLE[k].mean(-1) + 14.0 * (k >= 3).mean(-1)
    return cost, level


def _goal(seen, m):
    p = seen.get("pole_xy")
    try:
        gx, gy = _num(p[0], 7.0), _num(p[1], 0.0)
    except (TypeError, IndexError, KeyError):
        gx, gy = 7.0, 0.0
    sure = seen.get("pole_sure")
    sure = sure if sure in ("measured", "direction") else "guess"
    if sure != "measured" and m["goal_i"]:
        # I was at the guessed place and found nothing: look farther on, then to the sides
        dx, dy = [(1.2, 0.0), (0.5, 1.3), (0.5, -1.3)][(m["goal_i"] - 1) % 3]
        gx, gy = gx + dx, gy + dy
    return _clip(gx, -0.8, 8.8), _clip(gy, -2.8, 2.8), sure


def _plan(g, m, gx, gy, sure):
    """long way: cost-to-go from the goal ring over the 10 cm grid, then follow it down"""
    kind = g["k"]
    xs, ys = X0 + CELL * np.arange(NX), Y0 + CELL * np.arange(NY)
    dgoal = np.hypot(xs[:, None] - gx, ys[None, :] - gy)
    tall = (kind == 5) & ~((dgoal < 0.25) & (sure == "measured"))
    hard = _grow(tall.astype(np.int8), BODY_R)
    soft = _grow(hard, 0.10)
    body = 60.0 * hard + 1.5 * soft
    m["body"] = body                          # for the next steps; the pole itself has its own stop
    if sure == "measured":
        body = body + 60.0 * (dgoal < KEEP_OFF)

    # what one foot track costs: the worst within the sole width, plus steps in height
    t = TRACK[kind]
    h = g["h"]
    step = np.zeros_like(t)
    for di, dj in ((1, 0), (0, 1), (1, 1), (1, -1)):
        d = np.abs(_shift(h, di, dj, np.nan) - h)
        step = np.maximum(step, np.nan_to_num(d))
    t = np.maximum(t, np.where(step > 0.10, 25.0, np.where(step > 0.06, 5.0, 0.0)))
    t = _grow(t, 0.071)
    near_bad = _grow((kind >= 3).astype(np.int8), 0.15)
    t = t + 0.6 * near_bad

    cb = body[::2, ::2]
    old = np.ones((CX, CY))
    for (x, y) in m["route"]:                 # small habit: do not flip between equal ways
        i, j = int(round((x - X0) / 0.1)), int(round((y - Y0) / 0.1))
        old[max(0, i - 1):i + 2, max(0, j - 1):j + 2] = 0.9
    ci, cj = np.meshgrid(np.arange(CX) * 2, np.arange(CY) * 2, indexing="ij")
    edges = []
    for (di, dj) in DIRS[:4]:
        n = math.hypot(di, dj)
        oi, oj = -dj / n * HALF_FEET / CELL, di / n * HALF_FEET / CELL
        li, lj = np.rint(ci + oi).astype(int), np.rint(cj + oj).astype(int)
        ri, rj = np.rint(ci - oi).astype(int), np.rint(cj - oj).astype(int)

        def at(i, j):
            ok = (i >= 0) & (i < NX) & (j >= 0) & (j < NY)
            return np.where(ok, t[np.clip(i, 0, NX - 1), np.clip(j, 0, NY - 1)], 4.0)
        edges.append((1.0 + 0.5 * (at(li, lj) + at(ri, rj)) + cb) * old * 0.1 * n)
    edges = edges + edges                     # walking back over a cell costs the same

    cd = dgoal[::2, ::2]
    if sure == "measured":
        ring = (cd >= 0.40) & (cd <= 0.52) & (cb < 30)
        if not ring.any():
            ring = (cd >= 0.38) & (cd <= 0.60)
    else:
        ring = cd <= 0.30
    if not ring.any():
        ring = cd <= cd.min() + 0.05
    V = np.where(ring, 0.0, 1e6)
    for it in range(400):
        before = V.copy() if it % 8 == 7 else None
        for (di, dj), e in zip(DIRS, edges):
            np.minimum(V, _shift(V, di, dj, 1e6) + e, out=V)
        if before is not None and np.array_equal(before, V):
            break

    x, y, _ = m["me"]
    i = int(_clip(round((x - X0) / 0.1), 0, CX - 1))
    j = int(_clip(round((y - Y0) / 0.1), 0, CY - 1))
    route, worst = [(X0 + 0.1 * i, Y0 + 0.1 * j)], 0.0
    m["togo"] = float(V[i, j])
    for n in range(260):
        if V[i, j] <= 0:
            break
        opts = []
        for (di, dj), e in zip(DIRS, edges):
            a, b = i + di, j + dj
            if 0 <= a < CX and 0 <= b < CY:
                opts.append((V[a, b] + e[i, j], a, b, e[i, j] / math.hypot(di, dj)))
        _, a, b, c = min(opts)
        if V[a, b] >= V[i, j]:
            break
        if n >= 3:                            # what I stand on now does not close the way
            worst = max(worst, c * 10)
        i, j = a, b
        route.append((X0 + 0.1 * i, Y0 + 0.1 * j))
    m["route"], m["route_t"] = route, m["t"]
    m["route_cost"] = worst                   # > 30: the way leads over forbidden ground


# ---------------------------------------------------------------- the next steps
def _landings(m, n=4):
    """[(seconds from now, 'left'/'right')] of the next n landings"""
    half, t = PERIOD / 2, m["t"]
    if m["air"] != "none":
        foot = m["air"]
        first = _clip(m["lift_t"].get(foot, t) + m["swing"] - t, 0.03, 0.6)
    elif m["last_foot"] and t - m["land_t"].get(m["last_foot"], -9) < half:
        foot = "right" if m["last_foot"] == "left" else "left"
        first = _clip(m["land_t"][m["last_foot"]] + half - t, 0.10, half)
    else:
        foot, first = "left", DELAY + m["swing"]
    other = "right" if foot == "left" else "left"
    return [(first + k * half, foot if k % 2 == 0 else other) for k in range(n)]


def _real(m, cand):
    """what a command really does with lift 0.12 (measured on a flat floor), times what I learn"""
    v, s = cand[:, 0], cand[:, 1]
    rv = np.interp(v, [-0.4, -0.3, -0.2, 0.0, 0.10, 0.15, 0.20, 0.35], [-0.24, -0.18, 0.0, 0.0, -0.08, 0.13, 0.18, 0.35])
    a = np.abs(s)
    rs = np.sign(s) * np.where(v >= 0.14, 1.2 * a, np.interp(a, [0, 0.1, 0.2, 0.3], [0, 0, 0.10, 0.23]))
    spot = np.abs(v) < 0.01                    # stepping on the spot is not on the spot
    rv = np.where(spot, m["drift"][0], rv * m["gain"])
    rs = np.where(spot & (a < 0.01), m["drift"][1], rs * m["gain"])
    return rv, rs


def _predict(m, cand, times):
    """body x, y, heading for each candidate at each time; the old speed lasts DELAY more"""
    x, y, h = m["me"]
    old = np.array(m["cmd"], dtype=float)
    if m["stepping"]:
        ov, os = _real(m, old[None, :])
        old[:2] = ov[0], os[0]
    else:
        old[:] = 0.0
    rv, rs = _real(m, cand)
    t = np.asarray(times)[None, :]
    a, b = np.minimum(t, DELAY), np.maximum(t - DELAY, 0.0)
    h1 = h + old[2] * a
    hm = h + 0.5 * old[2] * a
    X = x + a * (old[0] * np.cos(hm) - old[1] * np.sin(hm))
    Y = y + a * (old[0] * np.sin(hm) + old[1] * np.cos(hm))
    v, s, w = rv[:, None], rs[:, None], cand[:, 2:3]
    hm = h1 + 0.5 * w * b
    X = X + b * (v * np.cos(hm) - s * np.sin(hm))
    Y = Y + b * (v * np.sin(hm) + s * np.cos(hm))
    late = t > DELAY
    return X, Y, h1 + w * b, np.where(late, v, old[0]), np.where(late, s, old[1])


def _feet(m, cand, land):
    times = [q[0] for q in land]
    side = np.array([HALF_FEET if q[1] == "left" else -HALF_FEET for q in land])[None, :]
    X, Y, H, vx, vy = _predict(m, cand, times)
    a = vx * PERIOD * 0.27                    # a foot lands ahead of the body by half its stance
    l = side + vy * PERIOD * 0.27
    c, s = np.cos(H), np.sin(H)
    # half way of the swing before this landing: a loose stone there would be kicked
    ma, ml = a - 0.5 * vx * PERIOD, l - 0.5 * vy * PERIOD
    m["mid"] = (X + ma * c - ml * s, Y + ma * s + ml * c)
    return X, Y, H, X + a * c - l * s, Y + a * s + l * c


def _judge(g, m, cand, land):
    X, Y, H, fx, fy = _feet(m, cand, land)
    cost, level = _soles(g, fx, fy, H)
    i, j, ok = _cells(*m["mid"])
    k = np.where(ok, g["k"][i, j], 0)
    cost = cost + 8.0 * ((k == 3) | (k == 5))
    prev = np.concatenate([np.full((len(cand), 1), g["here"]), level[:, :-1]], 1)
    prev = np.where(np.isfinite(prev), prev, g["here"])
    dh = np.abs(np.where(np.isfinite(level), level, prev) - prev)
    cost = cost + 12.0 * np.maximum(dh - 0.02, 0) + 60.0 * np.maximum(dh - 0.06, 0) + HARD * (dh > 0.10)
    return X, Y, H, fx, fy, cost, level, dh


def _carrot(m, ahead=0.6):
    x, y, _ = m["me"]
    r = np.array(m["route"], dtype=float).reshape(-1, 2)
    if not len(r):
        return None, r
    k = int(np.argmin(np.hypot(r[:, 0] - x, r[:, 1] - y)))
    r = r[k:]
    d = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(r, axis=0).T))]) if len(r) > 1 else np.zeros(1)
    return r[min(int(np.searchsorted(d, ahead)), len(r) - 1)], r


def _choose(bot, g, m, vmax, face=None, pole=None):
    """pick speed, sideways and turn for the next steps, command them and the foot heights"""
    x, y, h = m["me"]
    cand = CAND[CAND[:, 0] <= vmax + 1e-9]
    if m["gain"] > 0.85:
        cand = cand[cand[:, 0] <= V_GOOD + 1e-9]
    land = _landings(m)
    X, Y, H, fx, fy, cost, level, dh = _judge(g, m, cand, land)
    moving = np.hypot(cand[:, 0], cand[:, 1]) > 0.09
    step = cost.copy()
    step[~moving & (cand[:, 2] == 0)] = 0.7    # this one means standing: the feet stay where they are
    weight = np.array([1.0, 1.0, 0.7, 0.4])
    J = (step * weight).sum(1)
    hard_ahead = (cost[:, :3] >= HARD).any(1) & moving
    target, line = _carrot(m)
    if target is not None and pole is not None:
        # the look-ahead reaches past my stop: aim on towards the pole, STOP_AT stops me
        gap = 0.6 - math.hypot(target[0] - x, target[1] - y)
        dx, dy = pole[0] - target[0], pole[1] - target[1]
        if gap > 0:
            q = min(gap / max(math.hypot(dx, dy), 1e-6), 1.0)
            target = np.array([target[0] + q * dx, target[1] + q * dy])
            line = np.concatenate([line[:10], target[None, :]])
    if target is not None:
        ex, ey = X[:, -1], Y[:, -1]
        J = J + (25.0 if m["t"] < m["bold"] else 9.0) * np.hypot(ex - target[0], ey - target[1])
        J = J + 4.0 * np.hypot(ex[:, None] - line[None, :12, 0], ey[:, None] - line[None, :12, 1]).min(1)
        if face is None and math.hypot(target[0] - x, target[1] - y) > 0.12:
            face = math.atan2(target[1] - y, target[0] - x)
    if face is not None:
        J = J + 2.5 * np.abs(_wrap(H[:, -1] - face))
        if abs(_wrap(h - face)) > 1.0:        # far off: first turn, then walk
            J = J + 20.0 * np.abs(cand[:, 0])
    if m["body"] is not None:
        i, j, _ = _cells(X, Y)
        J = J + 0.5 * m["body"][i, j].sum(1)
    # slower where a landing is poor, raised, lowered or close to something bad
    care = np.clip((np.maximum(cost, 60.0 * dh)[:, :3].max(1) - 0.8) / 1.5, 0, 1)
    J = J + 60.0 * care * np.maximum(cand[:, 0] - V_SLOW, 0)
    J = J + 4.0 * np.abs(cand[:, 1]) + 0.4 * np.abs(cand[:, 2])
    J = J + 1.5 * np.abs(cand - np.array(m["cmd"])).sum(1)
    J = np.nan_to_num(J, nan=1e9, posinf=1e9)
    b = int(np.argmin(J))
    # remember what is in the way of the straight steps, in case I get stuck
    m["offend"] = None
    if not moving[b] and hard_ahead.any() and target is not None:
        free = np.where(moving, np.hypot(X[:, -1] - target[0], Y[:, -1] - target[1]), 9.0)
        q = int(np.argmin(free))
        w = int(np.argmax(cost[q]))
        if cost[q, w] >= HARD:
            m["offend"] = (float(fx[q, w]), float(fy[q, w]))
    m["foot_xy"] = {land[k][1]: (float(fx[b, k]), float(fy[b, k])) for k in (1, 0)}
    if not moving[b] and cand[b, 2] == 0:      # nothing good to step to: stand, stepping would drift
        m["idle"] += 1
        if m["idle"] >= 2 and (m["air"] == "none" or m["idle"] >= 5):
            _stand(bot, m)
            return
    else:
        m["idle"] = 0
    _land(bot, g, m, land, level[b])
    _walk(bot, m, *cand[b])


def _land(bot, g, m, land, level):
    want = {}
    for k in (1, 0):
        z = level[k] - g["here"]
        want[land[k][1]] = float(z) if np.isfinite(z) else 0.0
    _heights(bot, m, want.get("left", 0.0), want.get("right", 0.0))
    # a new lift only between steps, not under a foot in the air
    if m["air"] == "none" or m["steps"] is None:
        _steps(bot, m, LIFT_HIGH if max(want.values()) > 0.03 else LIFT)


def _on_spot(bot, g, m, turn=0.0):
    """step on the ground that carries me, foot heights from the map if I have one"""
    cand = np.array([[0.0, 0.0, turn]])
    if g is not None:
        land = _landings(m)
        _, _, _, _, _, _, level, _ = _judge(g, m, cand, land)
        _land(bot, g, m, land, level[0])
    _walk(bot, m, 0.0, 0.0, turn)


# ---------------------------------------------------------------- behaviours
def _recover(bot, g, m):
    age = m["t"] - m["t_mode"]
    la, ll = m["lean"][0] - m["usual_lean"][0], m["lean"][1] - m["usual_lean"][1]
    ta, tl = m["tip"]
    fa, fl = la + 0.15 * ta, ll + 0.15 * tl          # where the fall goes
    n = math.hypot(fa, fl)
    _steps(bot, m, LIFT)
    if n > 14.0 and (age < 0.3 or math.hypot(la, ll) > 12.0) and age < 2.0:
        if fa < -0.6 * n:                      # backwards only this command does anything
            _walk(bot, m, V_BACK, 0.10 * fl / n, 0.0)
        else:
            v = V_MAX * max(fa, 0.0) / n
            _walk(bot, m, v if v >= V_SLOW else 0.0, V_MAX * fl / n, 0.0)
        m["calm_t"] = None
    else:
        _on_spot(bot, g, m)
    calm = math.hypot(la, ll) < LEAN_CALM and m["tip_peak"] < max(TIP_CALM, 1.2 * m["usual_tip"])
    if not calm:
        m["calm_t"] = None
    elif m["calm_t"] is None:
        m["calm_t"] = m["t"]
    _pass(bot, m)
    if m["calm_t"] is not None and m["t"] - m["calm_t"] >= 0.5:
        _mode(bot, m, m["back"], "calm again, going on")
    elif age > 4.0 and math.hypot(la, ll) < 25.0:
        # it stays crooked: probably I stand crooked, leaving the spot helps more than waiting
        m["usual_lean"] = (0.5 * (m["usual_lean"][0] + m["lean"][0]),
                           0.5 * (m["usual_lean"][1] + m["lean"][1]))
        _mode(bot, m, m["back"], "still crooked, walking off this spot")
    return "go on"


def _stuck(bot, g, m):
    """watch my progress; returns True while I step back"""
    x, y, h = m["me"]
    t = m["t"]
    if m["back_until"] is not None:
        bx, by = m["back_from"]
        gone = math.hypot(x - bx, y - by)
        back = np.array([[V_BACK, 0.0, 0.0]])
        land = _landings(m)
        _, _, _, _, _, cost, level, _ = _judge(g, m, back, land)
        if t > m["back_until"] or gone > 0.10 or cost[0, :3].max() > 25.0:
            m["back_until"], m["prog"], m["best"], m["route_t"] = None, None, None, -9.0
            return False
        _land(bot, g, m, land, level[0])
        _walk(bot, m, V_BACK)
        _pass(bot, m)
        return True
    if m["prog"] is None:
        m["prog"] = (x, y, h, t)
    px, py, ph, pt = m["prog"]
    if math.hypot(x - px, y - py) > 0.10 or abs(_wrap(h - ph)) > 0.35:
        m["prog"] = (x, y, h, t)
    togo = m.get("togo", 0.0)
    if m["best"] is None or togo < m["best"][0] - 0.15:
        m["best"] = (togo, t)
    still, circling = t - m["prog"][3] > 3.0, t - m["best"][1] > 10.0
    if not (still or circling):
        return False
    m["stuck_n"] += 1
    again = m["stuck_xy"] is not None and math.hypot(x - m["stuck_xy"][0], y - m["stuck_xy"][1]) < 0.20
    m["stuck_xy"] = (x, y)
    if again:
        # stepping back did not help here: forget my own blocks, look round, then accept poor
        # (never bad) spots for a while
        m["blocked"], m["bold"], m["stuck_xy"] = [], t + 18.0, None
        _start_scan(bot, m, "stuck here again, looking for another way")
        m["scan"]["way"] = True
        m["prog"] = m["best"] = None
        return False
    if m["offend"] is not None:
        bx, by = m["offend"]
    else:
        target, _ = _carrot(m, 0.3)
        a = h if target is None else math.atan2(target[1] - y, target[0] - x)
        bx, by = x + 0.28 * math.cos(a), y + 0.28 * math.sin(a)
    _block(m, bx, by)
    m["back_until"], m["back_from"] = t + 2.2, (x, y)
    m["route_t"] = -9.0
    bot.note("legs: stuck, a little back and another way")
    return False


def _scan(bot, g, m):
    """turn on the spot to look around: +0.55, -0.55, back"""
    sc = m["scan"]
    h = m["me"][2]
    goal = sc["h0"] + (0.55, -0.55, 0.0)[sc["i"]]
    e = float(_wrap(goal - h))
    if abs(e) < 0.10 or m["t"] - sc["t"] > 5.5:
        sc["i"], sc["t"] = sc["i"] + 1, m["t"]
        if sc["i"] > 2:
            m["scan"] = None
            m["prog"] = m["best"] = None
            m["route_t"] = -9.0
            _stand(bot, m)
    else:
        _turn(bot, g, m, _clip(1.5 * e, -TURN_MAX, TURN_MAX), sc)
    _pass(bot, m)
    return "go on"


def _turn(bot, g, m, w, home):
    """turn on the spot; it carries me back and sideways, so step forward again in between"""
    x, y, h = m["me"]
    if "xy" not in home:
        home["xy"] = (x, y)
    off = math.cos(h) * (x - home["xy"][0]) + math.sin(h) * (y - home["xy"][1])
    home["fwd"] = off < (0.0 if home.get("fwd") else -0.08)
    w = w if abs(w) > 0.1 else math.copysign(0.1, w)
    cand = np.array([[0.0, 0.0, w], [V_SLOW, 0.0, w]])
    land = _landings(m)
    _, _, _, _, _, cost, level, _ = _judge(g, m, cand, land)
    c = cost[:, :3].max(1)
    k = 1 if home["fwd"] else 0
    if c[k] >= HARD:
        k = 1 - k
    if c[k] >= HARD and m["stepping"]:
        _stand(bot, m)                         # neither is safe: stay
        return
    if c[k] >= HARD:
        return
    _land(bot, g, m, land, level[k])
    _walk(bot, m, *cand[k])


def _start_scan(bot, m, text):
    m["scan"] = dict(h0=m["me"][2], i=0, t=m["t"])
    m["scans"] += 1
    m["scan_walk"] = m["walked"]
    bot.note("legs: " + text)


def _finish(bot, g, m, text):
    """stop, calm down, stand; then 'done'"""
    age = m["t"] - m["t_mode"]
    if m["stepping"] and age < 2.0:
        ok = True
        if g is not None:
            _, _, _, _, _, c, _, _ = _judge(g, m, np.zeros((1, 3)), _landings(m))
            ok = c[0, :2].max() < 25.0
        lean = math.hypot(*m["lean"])
        if not ok or lean > LEAN_ALARM:
            _on_spot(bot, g, m)
            _pass(bot, m)
            return "go on"
    _stand(bot, m)
    m["result"] = "not_reached"
    bot.note("legs: " + text)
    return "done"


def _hold(bot, g, m, dist):
    """I am at the pole: let the body roll out, stand, hold one second"""
    t = m["t"]
    if m["stand_t"] is None:
        m["stand_t"], m["hold_t"] = t, None
    age = t - m["stand_t"]
    if m["stepping"]:
        if age < 2.0 and math.hypot(*m["lean"]) > 10.0:
            _on_spot(bot, g, m)                # not while I lean
            _pass(bot, m)
            return "go on"
        _stand(bot, m)                         # measured: rolls on about 0.05 m
        _where(bot, m)
        _pass(bot, m)
        return "go on"
    if age > 1.2 and not (NEAR < dist < FAR):  # rolled too little or too far: correct it
        m["stand_t"] = None
        return None
    _pass(bot, m)
    good = (NEAR < dist < FAR and math.hypot(*m["lean"]) < 10.0 and m["tip_peak"] < 15.0)
    if not good:
        m["hold_t"] = None
    elif m["hold_t"] is None:
        m["hold_t"] = t
    elif m["t"] - m["hold_t"] >= 1.0:
        m["result"] = "reached"
        bot.note("legs: standing at the pole, %.2f m from its middle" % dist)
        return "done"
    if m["hold_t"] is None and age > 5.0:      # not calm or not in place: new footing
        m["stand_t"] = None
        m["stops"] += 1
        _on_spot(bot, g, m)
        _pass(bot, m, 0.6)
    return "go on"


def _learn(m):
    """usual lean and tremble, and how far a commanded speed really carries me"""
    if m["mode"] == "first_steps" and m["t"] - m["t_mode"] > 0.8 and len(m["samples"]) < 200:
        m["samples"].append((m["lean"][0], m["lean"][1], m["tip_peak"]))
    x, y, _ = m["me"]
    if m["last_xy"] is not None:
        m["walked"] += min(0.1, math.hypot(x - m["last_xy"][0], y - m["last_xy"][1]))
    m["last_xy"] = (x, y)
    v, q, _ = m["cmd"]
    what = "none"
    if m["stepping"] and m["mode"] != "recover":
        what = "go" if v >= 0.14 else "spot" if abs(v) + abs(q) < 0.01 else "none"
    r = m["ref"]
    if r is None or r["what"] != what:
        m["ref"] = dict(what=what, t=m["t"], t0=None, xy=None, a=0.0, want=0.0, last=m["t"])
        return
    t = m["t"]
    if what == "none" or t - r["t"] < 0.5:     # the old speed still rolls out
        r["last"] = t
        return
    if r["t0"] is None:
        r.update(t0=t, xy=(x, y), h=m["me"][2], want=0.0, last=t)
        return
    rv, rs = _real(m, np.array([m["cmd"]], dtype=float))
    r["want"] += math.hypot(rv[0], rs[0]) / m["gain"] * (t - r["last"])
    r["last"] = t
    if t - r["t0"] >= PERIOD:                  # one whole left-right step
        dx, dy, h = x - r["xy"][0], y - r["xy"][1], 0.5 * (r["h"] + m["me"][2])
        if what == "go" and r["want"] > 0.05:
            m["gain"] = _clip(0.7 * m["gain"] + 0.3 * math.hypot(dx, dy) / r["want"], 0.5, 1.3)
        elif what == "spot":
            n = 1.0 / (t - r["t0"])
            a = n * (math.cos(h) * dx + math.sin(h) * dy), n * (math.cos(h) * dy - math.sin(h) * dx)
            m["drift"] = tuple(_clip(0.5 * m["drift"][k] + 0.5 * a[k], -0.12, 0.12) for k in (0, 1))
        r["t0"] = None


def _go(bot, g, m, seen, vmax):
    """look, first_steps, cross and arrive"""
    x, y, h = m["me"]
    gx, gy, sure = _goal(seen, m)
    dist = math.hypot(gx - x, gy - y)
    if m["scan"] is not None:
        if sure == "guess" or m["scan"].get("way"):
            return _scan(bot, g, m)
        m["scan"], m["route_t"] = None, -9.0

    if sure == "measured":
        face = math.atan2(gy - y, gx - x)
        if m["stand_t"] is not None and dist < FAR + 0.10:
            r = _hold(bot, g, m, dist)
            if r is not None:
                return r
        else:
            m["stand_t"] = None
        if dist < 1.2 and m["mode"] != "arrive":
            _mode(bot, m, "arrive", "pole is near, slowly to it")
        elif dist > 1.5 and m["mode"] == "arrive":
            _mode(bot, m, "cross")
        if dist < NEAR + 0.01:                 # too near: a little back, facing the pole
            _on_spot(bot, g, m) if abs(_wrap(face - h)) > 1.2 else _walk(bot, m, V_BACK)
            _pass(bot, m)
            return "go on"
        if dist <= STOP_AT:
            e = float(_wrap(face - h))
            if abs(e) > 0.4 and m["t"] - m["t_mode"] < 30.0:
                _turn(bot, g, m, _clip(1.5 * e, -TURN_MAX, TURN_MAX), m.setdefault("home", {}))
                _pass(bot, m)
                return "go on"
            _, _, _, _, _, c, _, _ = _judge(g, m, np.zeros((1, 3)), _landings(m))
            if dist > 0.45 and m["stepping"] and c[0, :2].max() >= HARD:
                _choose(bot, g, m, V_SLOW, face, (gx, gy))   # bad footing here: a few cm more
                _pass(bot, m)
                return "go on"
            m["stand_t"] = m["t"]
            return _hold(bot, g, m, dist)
    else:
        if m["mode"] == "arrive":
            _mode(bot, m, "cross")
        lost = sure == "guess" and m["walked"] - m["scan_walk"] > 2.5 and m["walked"] > 3.0 and m["scans"] < 2
        if dist < 0.7:                         # at the guessed place without a measured pole
            m["goal_i"] += 1
            _start_scan(bot, m, "pole not where I guessed, looking around")
            m["scan"]["way"] = True
            return _scan(bot, g, m)
        if lost:
            _start_scan(bot, m, "have not seen the pole yet, looking around")
            return _scan(bot, g, m)

    if m["t"] - m["route_t"] >= 0.5 or not m["route"]:
        _plan(g, m, gx, gy, sure)
        m["no_way"] = m["no_way"] + 1 if m["route_cost"] > 30.0 else 0
    if m["no_way"] >= 3 and m["mode"] != "arrive" or m["no_way"] >= 8:
        # every way crosses forbidden ground: look to both sides, forget old blocked spots
        m["no_way"] = 0
        m["blocked"] = []
        _start_scan(bot, m, "no safe way in sight, looking to both sides")
        m["scan"]["way"] = True
        return _scan(bot, g, m)
    if sure == "measured":                    # my stop keeps the feet off the pole, not its cells
        i, j = np.ogrid[0:NX, 0:NY]
        near = np.hypot(X0 + CELL * i - gx, Y0 + CELL * j - gy) < 0.13
        g["k"][near & (g["k"] == 5)] = 1
    if _stuck(bot, g, m):
        return "go on"
    if m["scan"] is not None:
        return _scan(bot, g, m)
    face = None
    if sure == "measured" and dist < 0.9:
        face = math.atan2(gy - y, gx - x)
    _choose(bot, g, m, V_SLOW if m["mode"] in ("arrive", "first_steps") else vmax, face,
            (gx, gy) if sure == "measured" else None)
    _pass(bot, m)
    return "go on"


def _think(bot, seen, m):
    t = m["t"]
    g = _ground(seen, m)
    fresh = g is not None
    if fresh:
        m["ground"] = g
    else:
        g = m["ground"]                        # one missing look: the last one still holds
    if m["mode"] == "out_of_time" or t - m["t_first"] > T_END or t > T_END:
        if m["stand_t"] is not None and not m["stepping"] and m["hold_t"] is not None and t < T_END + 1.5:
            gx, gy, _ = _goal(seen, m)
            return _hold(bot, g, m, math.hypot(gx - m["me"][0], gy - m["me"][1])) or "go on"
        _mode(bot, m, "out_of_time", "time is over, stopping on good ground")
        return _finish(bot, g, m, "not reached, standing safely")

    if m["mode"] == "recover":
        return _recover(bot, g, m)
    if m["alarm"]:
        m["back"] = m["mode"]
        foot = m["last_foot"]
        spot = m.get("foot_xy", {}).get(foot)
        if spot and m["mode"] in ("cross", "first_steps"):
            _block(m, spot[0], spot[1], 0.07, 15.0)
        m["calm_t"], m["stand_t"], m["back_until"], m["scan"] = None, None, None, None
        _mode(bot, m, "recover", "tipping, catching myself")
        m["route_t"] = -9.0
        return _recover(bot, g, m)

    good = bool(seen.get("map_ok") is not None and seen.get("map_ok")) and fresh
    if good:
        m["ok_t"] = t
    if m["mode"] == "look":
        if m["steps"] is None:
            _steps(bot, m, LIFT)
        if t - m["t_first"] >= 1.0 and good:
            _mode(bot, m, "first_steps", "first careful steps")
        elif t - m["t_first"] < 1.0 or not good:
            _pass(bot, m)
            return "go on"
    blind = t - (m["ok_t"] if m["ok_t"] is not None else -9.0)
    if g is None or blind > 1.0:
        m["prog"] = m["best"] = None
        if math.hypot(*m["lean"]) < 10.0 or blind > 4.0:
            _stand(bot, m)                     # stepping on the spot would drift back, unseeing
        elif m["stepping"]:
            _on_spot(bot, g, m)
        _pass(bot, m)
        return "go on"

    if m["mode"] == "first_steps":
        if m["walked"] >= 0.4 or t - m["t_mode"] > 8.0:
            if len(m["samples"]) >= 5:
                a = np.array(m["samples"])
                m["usual_lean"] = (_clip(float(np.median(a[:, 0])), -5, 5),
                                   _clip(float(np.median(a[:, 1])), -5, 5))
                m["usual_tip"] = _clip(float(np.percentile(a[:, 2], 90)), 5, 60)
            _mode(bot, m, "cross", "usual lean %.0f/%.0f deg, tremble %.0f deg/s, now crossing"
                  % (m["usual_lean"][0], m["usual_lean"][1], m["usual_tip"]))
    return _go(bot, g, m, seen, V_MAX)


def act(bot, seen, mem):
    m = mem.get("legs") if isinstance(mem, dict) else None
    if not isinstance(m, dict) or "t_first" not in m:
        m = _new()
        if isinstance(mem, dict):
            mem["legs"] = m
    seen = seen if isinstance(seen, dict) else {}
    _where(bot, m)
    if m["t_first"] is None:
        m["t_first"] = m["t"]
    if m.get("result"):
        _stand(bot, m)
        return "done"
    _learn(m)
    began = m["t"]
    try:
        out = _think(bot, seen, m)
    except RuntimeError:
        raise                                  # fallen or time over
    except Exception as err:                   # my own mistake must not leave me mid-step
        m["errors"] += 1
        m["last_error"] = repr(err)
        if m["errors"] in (1, 10, 100):
            bot.note("legs: own error, stepping on the spot: " + repr(err)[:80])
        m["scan"], m["back_until"], m["route"], m["route_t"] = None, None, [], -9.0
        if m["t"] > T_END + 2.0:
            _stand(bot, m)
            m["result"] = "not_reached"
            return "done"
        _walk(bot, m, 0.0)
        out = "go on"
    if out == "done":
        return "done"
    if m["t"] <= began + 1e-9:                 # never return without time having passed
        _pass(bot, m)
    return "go on"
