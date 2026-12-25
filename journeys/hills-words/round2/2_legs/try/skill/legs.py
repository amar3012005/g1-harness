"""Legs of the G1: keep a corridor for both feet clear of holes and rocks, steer smoothly, walk fast.

act(bot, seen, mem) is called about every 0.1 s of robot time. Every call either lets
time pass or returns 'done'. A RuntimeError of bot (fallen / time over) is never caught.

How I think:
  1. danger - from heights and kinds: holes and rocks (hard), loose stones and bumps (soft),
              measured from the level of the ground, which itself may slope and step
  2. field  - cost still to go to the pole from every 5 cm cell; dangers cost much but never
              infinitely much, so there is always a way and never a reason to stand and wait
  3. steer  - try arcs, lay both foot tracks over the ground, take the cheapest
  4. speed  - fast where both tracks ahead are free, a bit slower beside dangers,
              running only where both tracks are free for the whole braking distance;
              where the ground rises: high quick steps, bent forward, straight on and never slow
Where I am = my middle line: bot.where() without the swaying of every step (up to 7 cm to each side).
"""
import math
import numpy as np

LIFT, PERIOD = 0.12, 1.1
V_FAST, V_CARE, V_TIGHT = 0.50, 0.35, 0.28     # under 0.2 I hardly move: never command that
V_BACK = -0.35
TURN_MAX, SIDE_MAX = 0.55, 0.12
DELAY = 0.25
HALF_FEET, FOOT_ON = 0.145, 0.04               # where a foot lands beside / before my middle line (measured)
SWAY, YAW = 0.05, 0.04                         # my swinging to and fro in every step (measured)
SWING_OUT = 0.13                               # m/s sideways, outwards, per rad/s of turning (measured)
V_TOP = 0.60                                   # walking, wide free ground only
V_RUN, RUN_START, RUN_BRAKE = 1.5, 2.9, 1.65   # asked speed; free m to begin; free m to go on
RUN_TURN = 0.25
RUN = True
UP_LIFT, UP_PERIOD, UP_BEND, UP_V = 0.16, 0.9, 0.10, 0.50     # the walk that gets me up (measured)
PUSH_V, PUSH_BEND = 0.68, 0.18                 # when I hang on a slope: ask more, lean into it
UP_START, UP_BRAKE = 1.7, 1.35                 # free m for running uphill, where I roll on much less
UP_MIN = 0.042                                 # m of rise within 30 cm: from here on I need that walk
T_END = 84.0
NEAR, FAR, WANT = 0.35, 0.60, 0.52             # distance to the pole at which I want to stand
ROCK, PIT = 0.05, 0.06                         # m above / below the surroundings: a real danger
NX, NY, CELL, X0, Y0 = 201, 121, 0.05, -1.0, -3.0
XS, YS = X0 + CELL * np.arange(NX), Y0 + CELL * np.arange(NY)
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
# extra cost per metre by distance to the nearest danger: for the body middle and for one foot
BODY_D, BODY_C = [0.0, 0.15, 0.22, 0.30, 0.42], [40.0, 30.0, 12.0, 2.0, 0.0]
FOOT_D, FOOT_C = [0.0, 0.07, 0.11, 0.18], [40.0, 30.0, 8.0, 0.0]
BUMP = 3.0
SLIP_D, SLIP_C = [0.0, 0.30, 0.45, 0.60], [2.5, 2.5, 1.0, 0.0]     # body middle beside a hole on a slope: I slide
SLIF_D, SLIF_C = [0.0, 0.11, 0.17, 0.23], [30.0, 20.0, 6.0, 0.0]     # ... and one foot
ACROSS = 0.8                                   # extra cost per metre for walking along a steep edge
SOFT_D, SOFT_C = [0.0, 0.07, 0.11, 0.16], [30.0, 25.0, 7.0, 0.0]     # loose stones and small rocks: under one foot
LUMP_D, LUMP_C = [0.0, 0.08, 0.15, 0.22, 0.30], [4.0, 6.0, 6.0, 3.0, 0.0]        # and by distance to my middle
TURNS = np.array([-0.55, -0.4, -0.27, -0.16, -0.07, 0.0, 0.07, 0.16, 0.27, 0.4, 0.55])
SIDES = np.array([-SIDE_MAX, 0.0, SIDE_MAX])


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
    return (a + math.pi) % (2 * math.pi) - math.pi


def _clip(v, lo, hi):
    return max(lo, min(hi, v))


def _shift(a, di, dj, fill):
    """b[i, j] = a[i + di, j + dj], outside = fill"""
    b = np.full_like(a, fill)
    n, m = a.shape
    b[max(0, -di):n - max(0, di), max(0, -dj):m - max(0, dj)] = \
        a[max(0, di):n - max(0, -di), max(0, dj):m - max(0, -dj)]
    return b


def _count(b, r):
    """how many true cells in the (2r+1) square"""
    s = np.pad(b.astype(np.int32), ((r + 1, r), (r + 1, r))).cumsum(0).cumsum(1)
    k = 2 * r + 1
    return s[k:, k:] - s[:-k, k:] - s[k:, :-k] + s[:-k, :-k]


def _halo(weight, dist, cost):
    """largest cost thrown by any cell, falling with the distance to it"""
    out = np.zeros((NX, NY))
    if not weight.any():
        return out
    r = int(math.ceil(dist[-1] / CELL))
    for di in range(-r, r + 1):
        for dj in range(-r, r + 1):
            c = float(np.interp(math.hypot(di, dj) * CELL, dist, cost))
            if c > 0:
                np.maximum(out, c * _shift(weight, di, dj, 0.0), out=out)
    return out


def _at(field, x, y, outside):
    """field between the cells"""
    u, v = (np.asarray(x) - X0) / CELL, (np.asarray(y) - Y0) / CELL
    ok = (u >= 0) & (u < NX - 1) & (v >= 0) & (v < NY - 1)
    u, v = np.clip(u, 0, NX - 1.001), np.clip(v, 0, NY - 1.001)
    i, j = u.astype(int), v.astype(int)
    a, b = u - i, v - j
    f = ((1 - a) * ((1 - b) * field[i, j] + b * field[i, j + 1])
         + a * ((1 - b) * field[i + 1, j] + b * field[i + 1, j + 1]))
    return np.where(ok, f, outside)


# ---------------------------------------------------------------- state and senses
def _new():
    return dict(mode="look", t=0.0, t_first=None, me=(0.0, 0.0, 0.0), cmd=(0.0, 0.0, 0.0),
                stepping=False, steps=None, lean=(0.0, 0.0), tip=(0.0, 0.0), alarm=False,
                hard=None, foot=None, field=None, plan_t=-9.0, route=None, ok_t=None, best=None, prog=None,
                back_until=None, blocked=[], stuck=0, fall_t=0.0, since=0.0, stand_t=None, hold_t=None,
                line_t=None, vel=[0.0, 0.0, 0.0], cmds=[], air="none", land=(-9.0, 0), run=False, turning=False, free_n=0, bend=0.0, away=False,
                goal_i=0, errors=0, up=False, push=-9.0, past=[], ease=1.0, hill_t=-9.0, near_n=0, pits=None, off_t=-9.0, gait=None, waist=0.0)


def _feel(bot, m):
    f = bot.feel()
    m["lean"] = (_get(f, "lean_ahead_deg"), _get(f, "lean_left_deg"))
    m["tip"] = (_get(f, "falling_ahead_deg_s"), _get(f, "falling_left_deg_s"))
    air = f.get("foot_in_air") if isinstance(f, dict) else None
    if air != m["air"]:                         # the foot that was in the air has landed
        if m["air"] in ("left", "right"):
            m["land"] = (m["t"], 1 if m["air"] == "left" else -1)
        m["air"] = air
    # where I will lean in a moment; 40 to 50 deg/s alone is normal walking
    fa, fl = m["lean"][0] - 3.0 + 0.12 * m["tip"][0], m["lean"][1] + 0.12 * m["tip"][1]
    m["fall"] = (fa, fl)
    # going up I lean further ahead and every edge gives a jolt: that is no fall yet
    a, b, c = (3.0, 15.0, 23.0) if m["up"] else (0.0, 11.0, 17.0)
    if math.hypot(m["lean"][0] - 3.0 - a, m["lean"][1]) > b and math.hypot(fa - a, fl) > c:
        m["alarm"] = True


def _where(bot, m):
    """my middle line: what my commands should do, corrected by where(), the swaying taken out"""
    w = bot.where()
    x, y, h = m["me"]
    mx, my, mh = _get(w, "x", x), _get(w, "y", y), _get(w, "heading", h)
    t = m["t"] = max(m["t"], _get(w, "seconds", m["t"]))
    dt = 0.0 if m["line_t"] is None else _clip(t - m["line_t"], 0.0, 0.6)
    if m["line_t"] is not None and not m["stepping"] and math.hypot(mx - x, my - y) < 0.35:
        a = min(1.0, dt / 0.3)                  # standing: only the trembling has to go
        m["me"] = (x + a * (mx - x), y + a * (my - y), _wrap(h + a * _wrap(mh - h)))
        m["line_t"], m["vel"] = t, [0.0, 0.0, 0.0]
        return
    if m["line_t"] is None or not m["stepping"] or math.hypot(mx - x, my - y) > 0.35:
        m["me"], m["line_t"], m["vel"] = (mx, my, mh), t, [0.0, 0.0, 0.0]
        return
    m["line_t"] = t
    n = max(1, int(round(dt / 0.05)))
    for k in range(n):
        tk = t - dt + (k + 1) * dt / n - DELAY - 0.05
        while len(m["cmds"]) > 1 and m["cmds"][1][0] <= tk:
            m["cmds"].pop(0)
        c = m["cmds"][0][1] if m["cmds"] and m["cmds"][0][0] <= tk else (0.0, 0.0, 0.0)
        m["vel"] = _speed(m["vel"], c, dt / n, m["ease"])
        vf, vl, vw = m["vel"]
        x += dt / n * (vf * math.cos(h) - vl * math.sin(h))
        y += dt / n * (vf * math.sin(h) + vl * math.cos(h))
        h += vw * dt / n
    since, side = t - m["land"][0], m["land"][1]
    sway = turn = 0.0
    if since < 0.7 and m["vel"][0] < 0.75:
        sway = side * SWAY * math.sin(math.pi * min(since + 0.06, 0.6) / 0.6)
        turn = -side * YAW * math.cos(math.pi * min(since, 0.55) / 0.55)
    h += min(1.0, dt / 0.2) * _wrap(mh - turn - h)
    a = min(1.0, dt / 0.4)
    m["me"] = (x + a * (mx + sway * math.sin(h) - x), y + a * (my - sway * math.cos(h) - y), _wrap(h))


def _real(c, ease=1.0):
    """what I really do when I ask for c (measured); ease: the part of it that is left going up"""
    f, s, w = c
    if f > 0.75:
        return 0.70 * f * ease, 0.0, 0.8 * w
    vf = 0.95 * f * ease if f > 0.13 else 0.5 * (f - 0.12) if f > -0.15 else 0.55 * f
    return vf, 0.6 * s - SWING_OUT * w, w


def _speed(v, c, dt, ease=1.0):
    return [a + _clip(g - a, -r * dt, r * dt) for a, g, r in zip(v, _real(c, ease), (1.0, 1.0, 4.0))]


def _pass(bot, m, seconds=0.1):
    m["alarm"] = False
    for _ in range(max(1, int(round(seconds / 0.02)))):
        bot.wait(0.02)
        m["t"] += 0.02
        _feel(bot, m)


def _walk(bot, m, v, s=0.0, w=0.0):
    c = (round(_clip(v, -0.4, V_RUN if m["run"] else PUSH_V if m["up"] else V_TOP), 3), round(_clip(s, -0.3, 0.3), 3),
         round(_clip(w, -TURN_MAX, TURN_MAX), 3))
    if c != m["cmd"] or not m["stepping"]:
        bot.walk(*c)
        if not m["stepping"]:
            m["since"] = m["t"]
        m["cmd"], m["stepping"] = c, True
        m["cmds"] = (m["cmds"] + [(m["t"], c)])[-12:]


def _run(bot, m, on):
    if m["run"] != on:
        bot.steps(run=1 if on else 0)
        m["run"] = on
        _bend(bot, m)


def _bend(bot, m):
    b = 0.12 if m["run"] else PUSH_BEND if m["up"] and m["t"] < m["push"] else UP_BEND if m["up"] else 0.0
    if b != m["waist"]:
        bot.waist(0.0, 0.0, b)
        m["waist"] = b


def _gait(bot, m, up):
    """my usual walk, or the high quick one with a forward bend for going up"""
    if up != m["up"]:
        bot.note("legs: it goes up, high quick steps straight on" if up else "legs: up, usual walk again")
    m["up"] = up
    g = (UP_LIFT, UP_PERIOD) if up else (LIFT, PERIOD)
    if g != m["gait"]:
        bot.steps(lift=g[0], period=g[1], crouch=0.0)
        m["gait"] = g
    _bend(bot, m)


def _stand(bot, m):
    if m["stepping"]:
        _run(bot, m, False)
        _gait(bot, m, False)
        bot.stand()
        m["t"] += 0.3
        m["cmds"] = []
        m["stepping"], m["cmd"] = False, (0.0, 0.0, 0.0)


def _mode(bot, m, mode, text=None):
    if m["mode"] != mode:
        m["mode"] = mode
        if text:
            bot.note("legs: " + text)


# ---------------------------------------------------------------- the ground
def _usual(h):
    """height of the surroundings: median within 0.6 m, worked out every 20 cm"""
    P = np.pad(h, 12, constant_values=np.nan)
    ci, cj, off = np.arange(0, NX, 4), np.arange(0, NY, 4), np.arange(-12, 13, 3) + 12
    s = P[(ci[:, None] + off)[:, None, :, None], (cj[:, None] + off)[None, :, None, :]]
    s = np.sort(s.reshape(len(ci), len(cj), -1), axis=2)
    n = np.isfinite(s).sum(2)
    mid = np.take_along_axis(s, np.maximum((n - 1) // 2, 0)[:, :, None], 2)[:, :, 0]
    some = h[np.isfinite(h)]
    mid = np.where(n >= 6, mid, float(np.median(some)) if some.size else 0.0)
    i, j = np.minimum((np.arange(NX) + 2) // 4, len(ci) - 1), np.minimum((np.arange(NY) + 2) // 4, len(cj) - 1)
    return mid[np.ix_(i, j)]


def _median(P, skew):
    """median along lines of 1.8 m across my way, how many cells it rests on, how many agree"""
    q = np.arange(-18, 19, 2)
    di = np.rint(skew * q).astype(int)
    i, j = np.arange(NX)[:, None, None] + 12, np.arange(NY)[None, :, None] + 18
    s = P[i + di, j + q]
    o = np.sort(s, axis=2)
    n = np.isfinite(o).sum(2)
    mid = np.take_along_axis(o, np.maximum((n - 1) // 2, 0)[:, :, None], 2)[:, :, 0]
    with np.errstate(invalid="ignore"):
        agree = (np.abs(s - mid[:, :, None]) < 0.03).sum(2)
    return mid, n, agree


def _level(h):
    """Height of the ground itself, without rocks and holes. A slope or a step runs right across the
    way, a rock or hole does not: along a line across the way most cells are ground of one height."""
    usual = _usual(h)
    P = np.pad(h, ((12, 12), (18, 18)), constant_values=np.nan)
    best = None
    for skew in (0.0, 0.3, -0.3):
        mid, n, _ = _median(P, skew)
        with np.errstate(invalid="ignore"):
            Q = np.where(np.abs(P[12:-12, 18:-18] - mid) < 0.05, h, np.nan)     # without what sticks out
        mid2, _, agree = _median(np.pad(Q, ((12, 12), (18, 18)), constant_values=np.nan), skew)
        ok = (n >= 10) & (agree >= 7) & (agree >= 0.5 * n)
        off = np.where(ok & np.isfinite(h), np.minimum(np.abs(h - mid2), 0.05), 0.05)
        have = np.isfinite(h)
        miss = _count(np.rint(1000 * np.where(have, off, 0.0)).astype(np.int32), 9) / np.maximum(_count(have, 9), 1)
        if best is None:
            best, base = miss, np.where(ok, mid2, np.nan)
        else:
            take = miss < best - 1.0             # another direction only if it fits clearly better
            best = np.where(take, miss, best)
            base = np.where(take, np.where(ok, mid2, np.nan), base)
    # where too little is seen for that: the level of the nearest row that has one, up to 60 cm away
    ok = np.isfinite(base)
    k = np.arange(NX)[:, None] * np.ones((1, NY), int)
    lo = np.maximum.accumulate(np.where(ok, k, -999), axis=0)
    hi = np.minimum.accumulate(np.where(ok, k, 999)[::-1], axis=0)[::-1]
    near = np.where(k - lo <= hi - k, lo, hi)
    got = np.abs(near - k) <= 12
    return np.where(got, base[np.clip(near, 0, NX - 1), np.arange(NY)[None, :]], usual), ok


def _field(seen, name):
    """a height field of the eyes that may be missing"""
    try:
        a = np.array(seen.get(name), dtype=float)
    except (TypeError, ValueError):
        return None
    return a if a.shape == (NX, NY) and np.isfinite(a).any() else None


def _look_at_ground(seen, m, pole):
    """dangers from this look, smoothed over the last looks"""
    try:
        h = np.array(seen.get("map_height"), dtype=float)
        k = np.nan_to_num(np.array(seen.get("map_kind"), dtype=float)).astype(int)
        if h.shape != (NX, NY) or k.shape != (NX, NY):
            return False
    except (TypeError, ValueError):
        return False
    h[~np.isfinite(h)] = np.nan
    base, sure = _level(h)
    ground = _field(seen, "map_ground")         # where I see too little across, the eyes' level is better
    if ground is not None:
        base = np.where(~sure & np.isfinite(ground), ground, base)
    m["base"] = base
    top, low = base, base                       # at an edge both levels are right, one cell to each side
    for a, b in DIRS:
        nb = _shift(base, a, b, np.nan)
        top, low = np.fmax(top, nb), np.fmin(low, nb)
    rise = np.nan_to_num(np.maximum(h - top, 0.0) + np.minimum(h - low, 0.0))
    stands = _field(seen, "map_rise")
    if stands is not None:
        rise = np.where(~sure & np.isfinite(stands), stands, rise)
    dark = (k == 4) & ~np.isfinite(h)
    across = np.pad(dark, ((0, 0), (12, 12)))    # a dark strip right across is the shadow of a step down
    wide = sum(across[:, 12 + q:12 + q + NY].astype(int) for q in range(-12, 13, 2)) >= 10
    # the eyes compare with everything around, so a step looks tall or deep to them: ask the level too
    hole = (dark & ~wide) | ((k == 4) & (rise < -0.035)) | (rise < -PIT)
    rock = ((k == 5) & (rise > 0.035)) | (rise > ROCK)
    hole &= _count(hole, 1) >= 3                # one or two cells alone are mostly wrong pixels
    big = _count(rock, 2) >= 5                  # a small lump is a loose stone, not a rock
    loose = (((k == 3) & (rise > 0.012)) | rock) & ~(rock & big)
    loose &= _count(loose, 1) >= 2
    rock &= big
    now = np.where(hole, 1.0, np.where(rock, 0.8, 0.0))
    bump = np.clip((np.abs(rise) - 0.025) / 0.035, 0, 1)
    if m["hard"] is None:
        m["hard"], m["loose"] = now, loose.astype(float)
    else:                                       # what flickers does not turn me round
        m["hard"] = 0.65 * m["hard"] + 0.35 * now
        m["loose"] = 0.65 * m["loose"] + 0.35 * loose
    hard = np.where(m["hard"] > 0.4, np.maximum(m["hard"], 0.7), 0.0)
    soft = np.where(m["loose"] > 0.4, 1.0, 0.0)
    gx, gy, how = pole
    if how == "measured":                       # the pole is my goal; my stop keeps me off it
        near = np.hypot(XS[:, None] - gx, YS[None, :] - gy) < 0.20
        hard[near] = soft[near] = 0.0
    m["blocked"] = [b for b in m["blocked"] if b[2] > m["t"]]
    for bx, by, _ in m["blocked"]:
        hard[np.hypot(XS[:, None] - bx, YS[None, :] - by) < 0.08] = 1.0
    unknown = m["unknown"] = (k == 0)
    foul = (hard > 0) | (soft > 0) | unknown | (np.abs(rise) > 0.045)     # no place to run
    # which way and how steeply the ground rises (over 30 cm, mean of the cells around)
    g = [np.nan_to_num(_shift(base, a, b, np.nan) - _shift(base, -a, -b, np.nan)) for a, b in ((3, 0), (0, 3))]
    g = [_count(np.rint(1e4 * np.clip(d, -0.3, 0.3)).astype(np.int32), 2) / 25e4 for d in g]
    size = np.hypot(*g)
    m["steep"] = np.clip((size - 0.03) / 0.03, 0.0, 1.0)
    m["gdir"] = (g[0] / np.maximum(size, 1e-6), g[1] / np.maximum(size, 1e-6))
    m["foul"], m["wide"] = _count(foul, 2) > 0, _count(foul, 4) > 0
    m["foot"] = (_halo(hard, FOOT_D, FOOT_C) + _halo(soft, SOFT_D, SOFT_C)
                 + BUMP * bump + 1.0 * unknown)
    # how sharply it rises over 10 cm, to tell the edge of a step from a slope
    m["edge"] = np.nan_to_num(np.hypot(_shift(base, 1, 0, np.nan) - _shift(base, -1, 0, np.nan),
                                       _shift(base, 0, 1, np.nan) - _shift(base, 0, -1, np.nan))) > 0.045
    m["edges"] = np.minimum(_count(m["edge"], 2) / 5.0, 1.0)     # the edge of a step within 10 cm
    m["body"] = (_halo(hard, BODY_D, BODY_C) + _halo(soft, LUMP_D, LUMP_C)
                 + 0.7 * bump + 0.5 * unknown)
    pits = np.where((hard > 0) & (hole | (m["pits"] > 0) if m["pits"] is not None else hole), 1.0, 0.0)
    m["pits"] = pits
    if (pits * (_count(m["steep"] > 0.5, 6) > 0)).any():
        m["body"] += m["steep"] * _halo(pits, SLIP_D, SLIP_C)
        slip = m["steep"] * _halo(pits, SLIF_D, SLIF_C)
        m["foot"] += slip
        m["foul"] |= slip > 5.0                 # running past it needs that room too
    return True


def _goal(seen, m):
    p = seen.get("pole_xy")
    try:
        gx, gy = _num(p[0], 7.0), _num(p[1], 0.0)
    except (TypeError, IndexError, KeyError):
        gx, gy = 7.0, 0.0
    sure = seen.get("pole_sure")
    if sure != "measured" and m["goal_i"]:
        dx, dy = [(1.2, 0.0), (0.5, 1.3), (0.5, -1.3)][(m["goal_i"] - 1) % 3]
        gx, gy = gx + dx, gy + dy
    return _clip(gx, -0.8, 8.8), _clip(gy, -2.8, 2.8), sure


def _plan(m, pole):
    """cost still to go, from the pole outwards"""
    gx, gy, sure = pole
    d = np.hypot(XS[:, None] - gx, YS[None, :] - gy)
    c = 1.0 + m["body"]
    if m["route"] is not None:                  # stay with the way I chose
        c = c * m["route"]
    if m["t"] - m["hill_t"] < 2.0:              # turning round on a hill takes time and often my balance
        x, y, h = m["me"]
        dx, dy = XS[:, None] - x, YS[None, :] - y
        c = c + 1.0 * m["unknown"]              # what I have not seen is no flatter than what I see
        c = c + 3.0 * ((dx * math.cos(h) + dy * math.sin(h) < -0.15) & (np.hypot(dx, dy) < 1.5))
    # the way ends in the pole itself, so I come to it face on; my stop is by distance
    V = np.where(d <= (0.08 if sure == "measured" else 0.30), 0.0, 1e6)
    # slopes and steps are crossed straight: along the edge costs extra
    ux, uy = m["gdir"]
    edges = [(di, dj, 0.5 * CELL * math.hypot(di, dj) * (c + _shift(c, di, dj, 50.0) + 2 * ACROSS * m["steep"] * (1.0 + m["edges"])
              * ((di * uy - dj * ux) / math.hypot(di, dj)) ** 2)) for di, dj in DIRS]
    for it in range(600):
        before = V.copy() if it % 10 == 9 else None
        for di, dj, e in edges:
            np.minimum(V, _shift(V, di, dj, 1e6) + e, out=V)
        if before is not None and np.abs(before - V).max() < 1e-6:
            break
    m["field"], m["plan_t"] = V, m["t"]
    # the way down the field, for the habit above and for looking ahead
    i = int(_clip(round((m["me"][0] - X0) / CELL), 0, NX - 1))
    j = int(_clip(round((m["me"][1] - Y0) / CELL), 0, NY - 1))
    way = [(i, j)]
    for _ in range(400):
        opts = [(V[i + a, j + b] + e[i, j], i + a, j + b) for a, b, e in edges
                if 0 <= i + a < NX and 0 <= j + b < NY]
        _, a, b = min(opts)
        if V[a, b] >= V[i, j]:
            break
        i, j = a, b
        way.append((i, j))
    m["way"] = np.array([(X0 + CELL * a, Y0 + CELL * b) for a, b in way])
    habit = np.ones((NX, NY))
    for a, b in way:
        habit[max(0, a - 2):a + 3, max(0, b - 2):b + 3] = 0.85
    m["route"] = habit


# ---------------------------------------------------------------- steering
def _start(m):
    """where my middle line will be when a new command begins to work"""
    x, y, h = m["me"]
    v = list(m["vel"])
    for _ in range(5):
        v = _speed(v, m["cmd"], DELAY / 5, m["ease"])
        x += DELAY / 5 * (v[0] * math.cos(h) - v[1] * math.sin(h))
        y += DELAY / 5 * (v[0] * math.sin(h) + v[1] * math.cos(h))
        h += v[2] * DELAY / 5
    return x, y, h, v


def _steer(m, v, limit=TURN_MAX):
    """best (side, turn) at this speed -> (side, turn, worst foot cost on the arc)"""
    x, y, h, _ = _start(m)
    ov, os, ow = m["cmd"]
    S, W = [a.ravel() for a in np.meshgrid(SIDES if v < 0.75 else SIDES[1:2], np.clip(TURNS, -limit, limit))]
    S, W = S[:, None], W[:, None]
    slow = m["ease"] if m["up"] else 1.0
    span = max(0.60, 1.3 * v * slow)            # m looked at
    t = np.linspace(0.05, 1.0, 14)[None, :] * span / (v * slow)
    H = h + W * t
    hm = h + 0.5 * W * t
    # turning carries me outwards on the level; going up it does not: there I get left by turning left
    L = 0.6 * S - (0.0 if m["up"] else SWING_OUT) * W
    VX, VY = v * np.cos(hm) - L * np.sin(hm), v * np.sin(hm) + L * np.cos(hm)
    if slow < 0.97:                             # the slope takes the uphill part only: across it I slide on
        gx, gy = float(_at(m["gdir"][0], x, y, 0.0)), float(_at(m["gdir"][1], x, y, 0.0))
        n = math.hypot(gx, gy)
        if n > 0.3:
            lost = (1.0 - slow) * np.maximum(VX * gx + VY * gy, 0.0) / (n * n)
            VX, VY = VX - lost * gx, VY - lost * gy
        else:
            VX, VY = VX * slow, VY * slow
    X, Y = x + t * VX, y + t * VY
    ds = span / t.shape[1]
    cost = np.zeros(X.shape)
    FX, FY = X + FOOT_ON * np.cos(H), Y + FOOT_ON * np.sin(H)
    worst = np.zeros(X.shape)
    for side in (HALF_FEET, -HALF_FEET):
        c = _at(m["foot"], FX - side * np.sin(H), FY + side * np.cos(H), 20.0)
        cost += 0.5 * c
        worst = np.maximum(worst, c)
    J = (cost + 0.3 * _at(m["body"], X, Y, 20.0)).sum(1) * ds
    ex, ey, eh = X[:, -1], Y[:, -1], H[:, -1]
    J += 0.6 * _at(m["field"], ex, ey, 1e3)
    J += 0.4 * _at(m["field"], ex + 0.3 * np.cos(eh), ey + 0.3 * np.sin(eh), 1e3)
    if m["up"]:                                 # square to the edge, whichever way I cross it
        st = _at(m["steep"], X, Y, 0.0)
        off = np.cos(H) * _at(m["gdir"][1], X, Y, 0.0) - np.sin(H) * _at(m["gdir"][0], X, Y, 0.0)
        st = st * (1.0 + 3.0 * _at(m["edges"], X, Y, 0.0))     # above all at the edge of a step
        J += 1.0 * (st * off ** 2).sum(1) * ds + 0.5 * np.abs(S[:, 0]) + 0.15 * np.abs(W[:, 0])
    J += 0.10 * np.abs(W[:, 0]) + 0.5 * np.abs(S[:, 0])
    J += 0.10 * np.abs(W[:, 0] - ow) + 0.3 * np.abs(S[:, 0] - os)
    b = int(np.argmin(np.nan_to_num(J, nan=1e9)))
    return float(S[b, 0]), float(W[b, 0]), float(worst[b].max())


def _turn_round(bot, m, e):
    """the way is behind me: turn, but look where the feet go while I turn"""
    x0, y0, h0, _ = _start(m)
    best = None
    for w in (TURN_MAX, -TURN_MAX):
        angle = e if e * w > 0 else e - math.copysign(2 * math.pi, e)
        T = max(0.3, (abs(angle) - 0.4) / TURN_MAX)
        t = np.arange(0.1, T + 0.1, 0.15)
        for v in (0.0, 0.2, 0.35):
            vf, vl, _ = _real((v, 0.0, w))
            H = h0 + w * t
            X = x0 + np.cumsum(vf * np.cos(H) - vl * np.sin(H)) * 0.15
            Y = y0 + np.cumsum(vf * np.sin(H) + vl * np.cos(H)) * 0.15
            c = 0.0
            for side in (HALF_FEET, -HALF_FEET):
                for on in (-0.04, 0.04, 0.12):
                    f = _at(m["foot"], X + on * np.cos(H) - side * np.sin(H),
                            Y + on * np.sin(H) + side * np.cos(H), 20.0)
                    c += float((f * np.exp(-t / 3.0)).sum()) * 0.15 / 3
            c += 0.8 * T + 0.5 * float(_at(m["field"], X[-1], Y[-1], 1e3))
            if m["cmd"][2] * w < 0:
                c += 1.0
            if best is None or c < best[0]:
                best = (c, v, w)
    _walk(bot, m, best[1], 0.0, best[2])


def _clear(m):
    """(free metres for both feet, turn) on the best nearly straight line"""
    x, y, h, _ = _start(m)
    d = np.arange(0.05, 3.6, 0.05)
    best = (-9.0, 0.0, 0.0)
    for bend in (0.0, 0.06, -0.06, 0.12, -0.12, 0.2, -0.2):      # rad per metre
        H = h + bend * d
        X = x + np.cumsum(np.cos(H)) * 0.05
        Y = y + np.cumsum(np.sin(H)) * 0.05
        bad, tight = np.zeros(len(d), bool), np.zeros(len(d), bool)
        for side in (HALF_FEET, 0.07, -0.07, -HALF_FEET):
            i = np.rint((X - side * np.sin(H) - X0) / CELL).astype(int)
            j = np.rint((Y + side * np.cos(H) - Y0) / CELL).astype(int)
            out = (i < 0) | (i >= NX) | (j < 0) | (j >= NY)
            i, j = np.clip(i, 0, NX - 1), np.clip(j, 0, NY - 1)
            bad |= out | m["foul"][i, j]
            tight |= m["wide"][i, j]
        free = float(d[int(np.argmax(bad))]) if bad.any() else float(d[-1])
        # a long free line that leads away from the pole is worth nothing
        k = min(len(d) - 1, int(1.5 / 0.05))
        gain = float(_at(m["field"], x, y, 1e3) - _at(m["field"], X[k], Y[k], 1e3))
        n = min(len(d) - 1, int(2.4 / 0.05))    # ... and a run broken off after 1 m gains nothing
        far = float(_at(m["field"], x, y, 1e3) - _at(m["field"], X[n], Y[n], 1e3))
        if gain > (0.8 if m["run"] else 1.1) and (m["run"] or far > 1.8) and free > 0.0:
            # beyond what braking needs, keeping clear of dangers is worth more than length
            wide = float(d[int(np.argmax(tight))]) if tight.any() else float(d[-1])
            worth = min(free, 3.0) + 0.5 * min(wide, 2.5) - 1.5 * abs(bend - m["bend"]) - 0.5 * abs(bend)
            if worth > best[0]:
                best = (worth, free, bend)
    m["bend"] = best[2]
    return best[1], best[2]


def _ahead(m, dist):
    """(direction of the way, worst body cost on it) over the next dist metres"""
    x, y, h = m["me"]
    way = m["way"]
    way = way[int(np.argmin(np.hypot(way[:20, 0] - x, way[:20, 1] - y))):]     # I walked on since I planned
    part = way[:max(1, int(dist / CELL)) + 1]
    k = min(8, len(way) - 1)
    dx, dy = way[k][0] - x, way[k][1] - y
    a = math.atan2(dy, dx) if math.hypot(dx, dy) > 0.10 else h
    return a, float(np.max(_at(m["body"], part[:, 0], part[:, 1], 0.0)))


def _rising(m):
    """does the ground go up under me or in the next steps?"""
    x, y, h = m["me"]
    d = np.arange(-0.35 if m["up"] else 0.0, 0.76, 0.05)
    up = np.zeros(len(d))
    for side in (-0.12, 0.0, 0.12):
        X, Y = x + d * math.cos(h) - side * math.sin(h), y + d * math.sin(h) + side * math.cos(h)
        a = _at(m["base"], X, Y, 0.0)
        b = _at(m["base"], X + 0.3 * math.cos(h), Y + 0.3 * math.sin(h), 0.0)
        up += np.nan_to_num(b - a) / 3
    return float(up.max()) > (0.7 * UP_MIN if m["up"] else UP_MIN)


def _off(bot, m, hit):
    """on a hill, whichever arc I take a foot comes onto a rock or a hole: step back first, then past it"""
    m["near_n"] = m["near_n"] + 1 if hit > 25.0 else 0
    if m["near_n"] < 3 or m["t"] - m["off_t"] < 4.0 or m["vel"][0] > 0.75:
        return False
    m["near_n"], m["off_t"], m["back_until"] = 0, m["t"], m["t"] + 0.9
    bot.note("legs: too near to it, a step back")
    _walk(bot, m, V_BACK)
    return True


def _go(bot, m, pole, dist):
    a, worst = _ahead(m, 1.5)
    x, y, h = m["me"]
    e = _wrap(a - h)
    fast = m["vel"][0]
    up = _rising(m) and abs(e) < 1.1
    # do I really get on? going up I can hang on the slope while my legs walk
    m["past"] = [p for p in m["past"] if m["t"] - p[0] < 1.2] + [(m["t"], x, y)] if up else []
    if up and m["t"] - m["past"][0][0] > 0.95:
        dx, dy = x - m["past"][0][1], y - m["past"][0][2]
        got = dx * math.cos(a) + dy * math.sin(a)
        if got < 0.22 * (m["t"] - m["past"][0][0]):
            m["push"] = m["t"] + 1.5
        # a turn at the speed I ask and a turn at the speed I reach are different arcs
        if m["cmd"][0] >= 0.3:
            gx, gy = float(_at(m["gdir"][0], x, y, 0.0)), float(_at(m["gdir"][1], x, y, 0.0))
            n = math.hypot(gx, gy)
            along = max(0.4, (gx * math.cos(h) + gy * math.sin(h)) / n) if n > 0.3 else 1.0
            climbed = (dx * gx + dy * gy) / n if n > 0.3 else got
            part = climbed / (m["t"] - m["past"][0][0]) / (_real(m["cmd"])[0] * along)
            m["ease"] += 0.15 * (_clip(part, 0.35, 1.0) - m["ease"])
    if up:
        m["hill_t"] = m["t"]
    else:
        m["ease"] += 0.2 * (1.0 - m["ease"])
    push = up and m["t"] < m["push"]
    _gait(bot, m, up)
    free, bend = _clear(m) if pole[2] == "measured" or dist > 3.0 else (0.0, 0.0)
    free = min(free, dist - WANT)               # the pole too needs its braking distance
    if m["run"]:
        need = UP_BRAKE if up else RUN_BRAKE
        if up:                                  # never brake on a flight of steps: over it first
            d = np.arange(0.05, 0.91, 0.05)     # slowing down takes me that far
            i = np.clip(np.rint((x + d * math.cos(h) - X0) / CELL).astype(int), 0, NX - 1)
            j = np.clip(np.rint((y + d * math.sin(h) - Y0) / CELL).astype(int), 0, NY - 1)
            if m["edge"][i, j].any():
                need = 1.0
        if free > need and m["blind"] < 0.3:
            _walk(bot, m, V_RUN, 0.0, _clip(bend * 1.05 / 0.8, -RUN_TURN, RUN_TURN))
            return
        _run(bot, m, False)
        bot.note("legs: braking, %.1f m free" % free if free > 0 else "legs: braking, my way turns off here")
    if fast > 0.75:                             # still running out: brake, steer gently
        s, w, hit = _steer(m, max(0.5, 0.8 * fast), RUN_TURN)
        _walk(bot, m, V_FAST, 0.0, w)
        return
    m["free_n"] = m["free_n"] + 1 if free > (UP_START if push else RUN_START) and abs(e) < 0.35 and m["blind"] < 0.3 else 0
    if RUN and m["free_n"] >= 3 and (push or fast > 0.35):     # seen free three times in a row
        _run(bot, m, True)
        bot.note("legs: %.1f m free, I run" % free)
        _walk(bot, m, V_RUN, 0.0, _clip(bend * 1.05 / 0.8, -RUN_TURN, RUN_TURN))
        return
    if abs(e) > (0.7 if m["turning"] else 1.1):
        m["turning"] = True
        _turn_round(bot, m, e)
        return
    m["turning"] = False
    if up:                                      # slow or turning I get caught on the edge
        v = PUSH_V if push else UP_V
        s, w, hit = _steer(m, v, 0.4)
        if hit > 20.0 and _off(bot, m, hit):
            return
        if hit > 20.0:
            s, w, hit = _steer(m, V_CARE)
            _walk(bot, m, V_CARE, s, w)
        else:
            _walk(bot, m, v, s, w)
        return
    v = V_FAST if worst < 4.0 else V_CARE
    if pole[2] == "measured" and dist < 1.1:
        v = min(v, V_CARE)
    if abs(e) > 0.6 or m["blind"] > 0.8:
        v = min(v, V_CARE)
    s, w, hit = _steer(m, v)
    if v == V_FAST and dist > 1.8 and worst < 1.5 and hit < 1.5 and abs(w) < 0.2:
        v = V_TOP
    if v > V_CARE and hit > 8.0:
        v = V_CARE
        s, w, hit = _steer(m, v)
    if hit > 20.0:
        v = V_TIGHT
        s, w, hit = _steer(m, v)
        if m["t"] - m["hill_t"] < 4.0 and _off(bot, m, hit):
            return
    _walk(bot, m, v, s, w)


def _stuck(bot, m):
    """walking but not getting on: a short step back, then a way beside this spot"""
    if m["turning"]:
        m["prog"] = None
        if m["back_until"] is None:
            return False
    x, y, h = m["me"]
    t = m["t"]
    if m["back_until"] is not None:
        if t < m["back_until"]:
            _walk(bot, m, V_BACK)
            return True
        m["back_until"], m["prog"] = None, None
        return False
    if m["prog"] is None or math.hypot(x - m["prog"][0], y - m["prog"][1]) > 0.15:
        m["prog"] = (x, y, t)
    if t - m["prog"][2] < 2.5:
        return False
    m["stuck"] += 1
    if m["stuck"] % 2 and not m["up"]:          # an edge right across is no spot to go around
        m["blocked"].append((x + 0.25 * math.cos(h), y + 0.25 * math.sin(h), t + 12.0))
    m["back_until"], m["plan_t"] = t + 1.0, -9.0
    bot.note("legs: something holds me, a step back and past it")
    return True


# ---------------------------------------------------------------- balance and arriving
def _catch(bot, m):
    """walk the way I fall; as soon as it eases, go on"""
    fa, fl = m["fall"]
    n = max(math.hypot(fa, fl), 1e-6)
    v = 0.45 * fa / n
    if m["up"] and fa > -10.0:
        v = max(v, 0.35)                        # on an edge the next foot has to come forward
    side = 0.3 * fl / n
    if m["foot"] is not None and abs(side) > 0.1:
        x, y, h = m["me"]
        k = math.copysign(HALF_FEET + 0.12, side)
        if float(_at(m["foot"], x - k * math.sin(h), y + k * math.cos(h), 0.0)) > 25.0:
            side = 0.0                          # not into the hole or against the rock beside me
    _run(bot, m, False)
    _walk(bot, m, v if v > -0.15 else min(v, -0.3), side, 0.0)
    _pass(bot, m)
    if not m["alarm"] or m["t"] - m["fall_t"] > 1.5:    # staying crooked: leaving the spot helps more
        _mode(bot, m, "cross", "caught, going on")


def _hold(bot, m, dist):
    """stop, stand one calm second at the pole; None = I have to walk again"""
    if m["stepping"]:
        _stand(bot, m)
        m["stand_t"], m["hold_t"], m["prog"] = m["t"], None, None
        return "go on"
    _pass(bot, m)
    fine = NEAR < dist < FAR
    if m["t"] - m["stand_t"] > 1.0 and not fine:
        m["stand_t"] = None
        return None
    calm = fine and math.hypot(*m["lean"]) < 10 and math.hypot(*m["tip"]) < 15
    if not calm:
        m["hold_t"] = None
    elif m["hold_t"] is None:
        m["hold_t"] = m["t"]
    elif m["t"] - m["hold_t"] >= 1.1:
        m["result"] = "reached"
        bot.note("legs: standing at the pole, %.2f m from its middle" % dist)
        return "done"
    return "go on"


def _think(bot, seen, m):
    t = m["t"]
    pole = _goal(seen, m)
    x, y, h = m["me"]
    dist = math.hypot(pole[0] - x, pole[1] - y)
    if m["steps"] is None:
        _gait(bot, m, False)
        m["steps"] = LIFT
    if m["alarm"] and m["stepping"] and m["mode"] != "recover":
        _mode(bot, m, "recover", "tipping, stepping under myself")
        m["fall_t"] = t
    if m["mode"] == "recover":
        _catch(bot, m)
        return "go on"
    fresh = _look_at_ground(seen, m, pole)
    if fresh and seen.get("map_ok"):
        m["ok_t"] = t
    if m["stand_t"] is None and t > T_END:
        _stand(bot, m)
        m["result"] = "not_reached"
        bot.note("legs: time is over, standing")
        return "done"
    if m["mode"] == "look":
        if t - m["t_first"] < 0.5 or m["ok_t"] is None and t - m["t_first"] < 3.0:
            _pass(bot, m)
            return "go on"
        _mode(bot, m, "cross", "I go")
    if m["hard"] is None:                       # never had a map: nothing to walk on
        _pass(bot, m)
        return "go on"

    if pole[2] == "measured":
        if m["stand_t"] is not None:
            r = _hold(bot, m, dist)
            if r is not None:
                return r
        if dist < 1.2:
            _mode(bot, m, "arrive", "the pole is near")
        if dist < NEAR + 0.02 or m["away"] and dist < NEAR + 0.08:
            m["away"] = True                    # a short order backwards does nothing: go on until it is enough
            _walk(bot, m, V_BACK)
            _pass(bot, m)
            return "go on"
        # what I roll on after the stop grows with my real speed (0.06 m from 0.2 m/s, 0.16 from 0.35)
        roll = 0.16 * (_clip(m["vel"][0], 0.0, 0.7) / 0.35) ** 1.6
        back, m["away"] = m["away"], False
        if back or dist <= WANT + roll:
            m["stand_t"], m["hold_t"] = t, None
            r = _hold(bot, m, dist)
            return r or "go on"
    else:
        m["stand_t"] = None
        if dist < 0.6:                          # nothing here: look for it farther on
            m["goal_i"] += 1
            m["plan_t"] = -9.0
            bot.note("legs: pole not where I guessed, searching on")
            pole = _goal(seen, m)
    m["blind"] = t - (m["ok_t"] if m["ok_t"] is not None else m["t_first"])
    if 1.3 < m["blind"] < 4.0:                  # the eyes need a quiet moment to map again
        _stand(bot, m)
        m["prog"] = None
        _pass(bot, m)
        return "go on"
    if m["field"] is None or t - m["plan_t"] >= 0.3:
        _plan(m, pole)
    if not _stuck(bot, m):
        _go(bot, m, pole, dist)
    _pass(bot, m)
    return "go on"


def act(bot, seen, mem):
    m = mem.get("legs")
    if not isinstance(m, dict) or "t_first" not in m:
        m = mem["legs"] = _new()
    seen = seen if isinstance(seen, dict) else {}
    _where(bot, m)
    if m["t_first"] is None:
        m["t_first"] = m["t"]
    if m.get("result"):
        _stand(bot, m)
        return "done"
    began = m["t"]
    try:
        out = _think(bot, seen, m)
    except RuntimeError:
        raise                                   # fallen or time over
    except Exception as err:                    # my own mistake must not leave me mid-step
        m["errors"] += 1
        if m["errors"] in (1, 10, 100):
            bot.note("legs: own error: " + repr(err)[:90])
        m["route"], m["plan_t"], m["back_until"] = None, -9.0, None
        if m["t"] > T_END:
            _stand(bot, m)
            m["result"] = "not_reached"
            return "done"
        out = "go on"
        if m["errors"] % 20 == 19:
            _stand(bot, m)
    if out != "done" and m["t"] <= began + 1e-9:
        _pass(bot, m)
    return out
