"""Legs of the G1: keep a corridor for both feet clear of holes and rocks, steer smoothly, walk fast.

act(bot, seen, mem) is called about every 0.1 s of robot time. Every call either lets
time pass or returns 'done'. A RuntimeError of bot (fallen / time over) is never caught.

How I think:
  1. danger - from heights and kinds: holes and rocks (hard), loose stones and bumps (soft)
  2. field  - cost still to go to the pole from every 5 cm cell; dangers cost much but never
              infinitely much, so there is always a way and never a reason to stand and wait
  3. steer  - try arcs, lay both foot tracks over the ground, take the cheapest
  4. speed  - fast where both tracks ahead are free, a bit slower beside dangers,
              running only where both tracks are free for the whole braking distance
  5. relief - slopes and steps right across the way are ground, not rocks: the height of a cell is
              compared with the cells beside it along the contour, not with those before and behind it.
              Up: higher quicker steps, a slight bend, momentum, straight at the edge, no stop on a tread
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
T_END = 84.0
NEAR, FAR, WANT = 0.35, 0.60, 0.52             # distance to the pole at which I want to stand
ROCK, PIT = 0.05, 0.06                         # m above / below the surroundings: a real danger
UP_LIFT, UP_PERIOD, UP_BEND = 0.16, 0.9, 0.10  # the walk that was measured to get up slopes and steps
EDGE_LIFT, EDGE_PERIOD = 0.18, 0.9              # over step edges: the same rhythm, only higher
V_UP, V_UP2 = 0.60, 0.68                       # uphill I really do a half to a quarter of it
EDGE_UP = 0.03                                 # m that 15 cm rise more than the slope around them: a step edge
UP_START, UP_BRAKE = 1.2, 0.6                  # running up a slope: gravity brakes me in about 0.4 m
RISE_AHEAD = 0.035                             # m up within the next 0.9 m: change to that walk
NX, NY, CELL, X0, Y0 = 201, 121, 0.05, -1.0, -3.0
XS, YS = X0 + CELL * np.arange(NX), Y0 + CELL * np.arange(NY)
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
# extra cost per metre by distance to the nearest danger: for the body middle and for one foot
BODY_D, BODY_C = [0.0, 0.15, 0.22, 0.30, 0.42], [40.0, 30.0, 12.0, 2.0, 0.0]
FOOT_D, FOOT_C = [0.0, 0.07, 0.11, 0.18], [40.0, 30.0, 8.0, 0.0]
BUMP = 3.0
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
                hard=None, field=None, plan_t=-9.0, route=None, ok_t=None, best=None, prog=None,
                back_until=None, blocked=[], stuck=0, fall_t=0.0, since=0.0, stand_t=None, hold_t=None,
                line_t=None, vel=[0.0, 0.0, 0.0], cmds=[], air="none", land=(-9.0, 0), run=False, turning=False, free_n=0, bend=0.0, away=False,
                goal_i=0, errors=0,
                gait=None, climb=False, climb_t=-9.0, tries=0, try_at=None, cross=0.0, looks=0,
                relief=None, level=None, edge=None, zone=False, slope=False, step=False, eff=1.0, trail=[], short=False)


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
    # on slopes and steps I lean more in every good step: there the rhythm saves me, not a side step
    a, b = (15.0, 24.0) if m["zone"] else (11.0, 17.0)
    if math.hypot(m["lean"][0] - (6.0 if m["climb"] else 3.0), m["lean"][1]) > a and math.hypot(fa, fl) > b:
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
        m["vel"] = _speed(m["vel"], c, dt / n, m["eff"])
        vf, vl, vw = m["vel"]
        x += dt / n * (vf * math.cos(h) - vl * math.sin(h))
        y += dt / n * (vf * math.sin(h) + vl * math.cos(h))
        h += vw * dt / n
    since, side = t - m["land"][0], m["land"][1]
    sway = turn = 0.0
    q = m["gait"][1] / PERIOD if m["gait"] else 1.0
    if since < 0.7 * q and m["vel"][0] < 0.75:
        sway = side * SWAY * math.sin(math.pi * min(since / q + 0.06, 0.6) / 0.6)
        turn = -side * YAW * math.cos(math.pi * min(since / q, 0.55) / 0.55)
    h += min(1.0, dt / 0.2) * _wrap(mh - turn - h)
    a = min(1.0, dt / 0.4)
    m["me"] = (x + a * (mx + sway * math.sin(h) - x), y + a * (my - sway * math.cos(h) - y), _wrap(h))


def _real(c):
    """what I really do when I ask for c (measured)"""
    f, s, w = c
    if f > 0.75:
        return 0.70 * f, 0.0, 0.8 * w
    vf = 0.95 * f if f > 0.13 else 0.5 * (f - 0.12) if f > -0.15 else 0.55 * f
    return vf, 0.6 * s - SWING_OUT * w, w


def _speed(v, c, dt, eff=1.0):
    f, l, w = _real(c)
    if 0.0 < c[0] < 0.75:
        f *= eff
    return [a + _clip(g - a, -r * dt, r * dt) for a, g, r in zip(v, (f, l, w), (1.0, 1.0, 4.0))]


def _progress(m):
    """how much of the asked speed the slope or step leaves me; on the level always all of it"""
    if not m["zone"] or not m["stepping"] or m["run"] or m["cmd"][0] < 0.3 or m["vel"][0] > 0.75:
        m["trail"] = []
        if not m["zone"]:
            m["eff"] = 1.0
        return
    x, y, h = m["me"]
    m["trail"] = [q for q in m["trail"] if m["t"] - q[0] < 1.3] + [(m["t"], x, y, _real(m["cmd"])[0])]
    t0, x0, y0, _ = m["trail"][0]
    if m["t"] - t0 > 0.9:
        want = sum(q[3] for q in m["trail"]) / len(m["trail"]) * (m["t"] - t0)
        got = (x - x0) * math.cos(h) + (y - y0) * math.sin(h)
        m["eff"] += 0.3 * (_clip(got / max(want, 0.1), 0.25, 1.1) - m["eff"])


def _pass(bot, m, seconds=0.1):
    m["alarm"] = False
    for _ in range(max(1, int(round(seconds / 0.02)))):
        bot.wait(0.02)
        m["t"] += 0.02
        _feel(bot, m)


def _walk(bot, m, v, s=0.0, w=0.0):
    c = (round(_clip(v, -0.4, V_RUN if m["run"] else V_TOP), 3), round(_clip(s, -0.3, 0.3), 3),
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
        bot.waist(0.0, 0.0, 0.12 if on else UP_BEND if m["climb"] else 0.0)
        m["run"] = on


def _gait(bot, m):
    """height, rhythm and bend of my steps; running has its own"""
    g = (LIFT, PERIOD) if not m["climb"] else (EDGE_LIFT, EDGE_PERIOD) if m["step"] or m["tries"] else (UP_LIFT, UP_PERIOD)
    if g != m["gait"] and not m["run"]:
        bot.steps(lift=g[0], period=g[1], crouch=0.0)
        if m["gait"] is not None:
            bot.waist(0.0, 0.0, UP_BEND if m["climb"] else 0.0)
        m["gait"] = g


def _stand(bot, m):
    if m["stepping"]:
        _run(bot, m, False)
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


def _contour(h, angle, si, sj):
    """median height along the contour through every (si, sj)-th cell, up to 1.5 m to both sides,
    and how many cells it rests on. angle = direction straight up or down the relief"""
    n = np.arange(-15, 16) * 2
    a, b = np.rint(-n * math.sin(angle)).astype(int), np.rint(n * math.cos(angle)).astype(int)
    i = np.arange(0, NX, si)[:, None, None] + a
    j = np.arange(0, NY, sj)[None, :, None] + b
    ok = (i >= 0) & (i < NX) & (j >= 0) & (j < NY)
    s = np.where(ok, h[np.clip(i, 0, NX - 1), np.clip(j, 0, NY - 1)], np.nan)
    s = np.sort(s, axis=2)
    k = np.isfinite(s).sum(2)
    lo = np.take_along_axis(s, np.maximum((k - 1) // 2, 0)[:, :, None], 2)[:, :, 0]
    hi = np.take_along_axis(s, np.maximum(k // 2, 0)[:, :, None], 2)[:, :, 0]
    return np.where(k >= 6, 0.5 * (lo + hi), np.nan), k


def _spread(a, r):
    """lowest and highest value within r cells along x (NaN ignored)"""
    lo, hi = a.copy(), a.copy()
    for d in range(1, r + 1):
        for e in (d, -d):
            b = _shift(a, e, 0, np.nan)
            np.fmin(lo, b, out=lo)
            np.fmax(hi, b, out=hi)
    return lo, hi


def _rise(seen, h, m):
    """height of every cell above the ground it belongs to; slopes and treads give about 0"""
    m["looks"] += 1
    if m["looks"] % 5 == 1:                     # which way does the relief run? straight across, if in doubt
        best = None
        for a in (0.0, 0.17, -0.17, 0.35, -0.35, 0.52, -0.52):
            g, k = _contour(h, a, 2, 4)
            d = np.abs(h[::2, ::4] - g)
            d = np.minimum(d[np.isfinite(d) & (k >= 10)], 0.10)
            if d.size > 60:
                c = float(d.mean()) + 0.0006 * abs(a) / 0.17
                if best is None or c < best[0] - 1e-9:
                    best = (c, a)
        if best is not None:
            m["cross"] += 0.4 * (best[1] - m["cross"])
    usual = _usual(h)
    g, k = _contour(h, m["cross"], 1, 2)
    g, k = np.repeat(g, 2, 1)[:, :NY], np.repeat(k, 2, 1)[:, :NY]
    told = seen.get("map_ground")               # what the eyes say fills in where I know too little
    try:
        told = np.array(told, dtype=float) if told is not None else None
        if told is not None and told.shape != (NX, NY):
            told = None
    except (TypeError, ValueError):
        told = None
    if told is not None:
        told[~np.isfinite(told)] = np.nan
        g = np.where((k >= 12) & np.isfinite(g) | ~np.isfinite(told), g, told)
    lo, hi = _spread(g, 7)
    relief = _count(np.nan_to_num(hi - lo) > 0.045, 2) > 0
    # an edge is never quite straight: within 10 cm of it both levels are right
    lo, hi = _spread(g, 2)
    along = np.where(np.isfinite(g), h - np.clip(h, lo, hi), h - usual)
    m["relief"], m["level"] = relief, np.where(np.isfinite(g), g, usual)
    # what 15 cm rise more than their share of the 65 cm around them: a slope gives 0, a step its height
    full = np.where(np.isfinite(g), g, usual)
    jump = (_shift(full, 1, 0, np.nan) + _shift(full, 2, 0, np.nan) - _shift(full, -1, 0, np.nan)
            - _shift(full, -2, 0, np.nan)) / 2
    wide = _shift(full, 7, 0, np.nan) - _shift(full, -6, 0, np.nan)
    more = np.where(np.sign(wide) == np.sign(jump), jump - 0.15 / 0.65 * wide, jump)
    m["jump"] = np.where(relief & (np.nan_to_num(np.abs(jump)) > 0.035), np.nan_to_num(more), 0.0)
    m["edge"] = np.where(_count(m["jump"] > EDGE_UP, 2) > 2, 1.0,       # down is easy for me, up is not
                         np.where(_count(m["jump"] < -EDGE_UP, 2) > 2, 0.25, 0.0))
    return np.nan_to_num(np.where(relief, along, h - usual))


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
    rise = _rise(seen, h, m)
    # kinds are judged against the ground before and behind too: on a relief a tread may be called
    # rock or hole. There the kind counts only if my own comparison agrees (a dark hole has no height)
    here = m["relief"] & np.isfinite(h)
    k = np.where(here & ((k == 4) & (rise > -0.035) | (k == 5) & (rise < 0.035) | (k == 3) & (rise < 0.012)), 2, k)
    hole = (k == 4) | (rise < -PIT)
    rock = (k == 5) | (rise > ROCK)
    hole &= _count(hole, 1) >= 3                # one or two cells alone are mostly wrong pixels
    big = _count(rock, 2) >= 5                  # a small lump is a loose stone, not a rock
    loose = ((k == 3) | rock) & ~(rock & big)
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
    gx, gy, sure = pole
    if sure == "measured":                      # the pole is my goal; my stop keeps me off it
        near = np.hypot(XS[:, None] - gx, YS[None, :] - gy) < 0.20
        hard[near] = soft[near] = 0.0
    m["blocked"] = [b for b in m["blocked"] if b[2] > m["t"]]
    for bx, by, _ in m["blocked"]:
        hard[np.hypot(XS[:, None] - bx, YS[None, :] - by) < 0.08] = 1.0
    unknown = (k == 0)
    foul = (hard > 0) | (soft > 0) | unknown | (np.abs(rise) > 0.045)     # no place to run
    m["foul"], m["wide"] = _count(foul, 2) > 0, _count(foul, 4) > 0
    m["foot"] = (_halo(hard, FOOT_D, FOOT_C) + _halo(soft, SOFT_D, SOFT_C)
                 + BUMP * bump + 1.0 * unknown)
    m["body"] = (_halo(hard, BODY_D, BODY_C) + _halo(soft, LUMP_D, LUMP_C)
                 + 0.7 * bump + 0.5 * unknown) * (1.0 + m["edge"])      # over edges I want a wide lane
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
        # once I turn round for it I stay with it: changing my mind left me swaying between rock and hole
        c = c * (m["route"] ** 3 if m["turning"] else m["route"])
    if not m["turning"]:                        # turning round costs time, like 0.7 m of way
        bx, by = XS[:, None] - m["me"][0], YS[None, :] - m["me"][1]
        r = np.hypot(bx, by)
        away = bx * math.cos(m["me"][2]) + by * math.sin(m["me"][2]) < 0.45 * r
        c = c + 1.5 * ((r < 0.55) & (r > 0.08) & away)
    # the way ends in the pole itself, so I come to it face on; my stop is by distance
    V = np.where(d <= (0.08 if sure == "measured" else 0.30), 0.0, 1e6)
    edges = [(di, dj, 0.5 * CELL * math.hypot(di, dj) * (c + _shift(c, di, dj, 50.0))) for di, dj in DIRS]
    if m["relief"] is not None:                 # along an edge or slope is dear, straight over it is not
        edges = [(di, dj, e * (1.0 + (0.4 * m["relief"] + 1.5 * m["edge"]) * abs(math.sin(math.atan2(dj, di) - m["cross"]))))
                 for di, dj, e in edges]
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
        v = _speed(v, m["cmd"], DELAY / 5, m["eff"])
        x += DELAY / 5 * (v[0] * math.cos(h) - v[1] * math.sin(h))
        y += DELAY / 5 * (v[0] * math.sin(h) + v[1] * math.cos(h))
        h += v[2] * DELAY / 5
    return x, y, h, v


def _steer(m, v, limit=TURN_MAX):
    """best (side, turn) at this speed -> (side, turn, worst foot cost on the arc)"""
    x, y, h, _ = _start(m)
    ov, os, ow = m["cmd"]
    if v < 0.75:
        v = v * m["eff"]                        # a slow climb turns in a much narrower curve
    S, W = [a.ravel() for a in np.meshgrid(SIDES if v < 0.75 else SIDES[1:2], np.clip(TURNS, -limit, limit))]
    S, W = S[:, None], W[:, None]
    span = max(0.60 if m["eff"] > 0.7 else 0.40, 1.3 * v)                   # m looked at
    t = np.linspace(0.05, 1.0, 14)[None, :] * span / v
    H = h + W * t
    hm = h + 0.5 * W * t
    L = 0.6 * S - SWING_OUT * W                 # turning carries me outwards
    X = x + t * (v * np.cos(hm) - L * np.sin(hm))
    Y = y + t * (v * np.sin(hm) + L * np.cos(hm))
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
    if m["zone"]:                               # crooked or turning over an edge is how I fell
        on = _at(m["edge"], X, Y, 0.0)
        J += (on * (8.0 * np.abs(np.sin(H - m["cross"])) + 5.0 * np.abs(W) + 5.0 * np.abs(S))).sum(1) * ds
    J += 0.6 * _at(m["field"], ex, ey, 1e3)
    J += 0.4 * _at(m["field"], ex + 0.3 * np.cos(eh), ey + 0.3 * np.sin(eh), 1e3)
    J += 0.10 * np.abs(W[:, 0]) + 0.5 * np.abs(S[:, 0])
    J += 0.10 * np.abs(W[:, 0] - ow) + 0.3 * np.abs(S[:, 0] - os)
    if m["zone"]:                               # straight over edges, no turning on a tread
        J += 0.25 * np.abs(W[:, 0]) + 0.5 * np.abs(S[:, 0])
        J += (0.5 if m["climb"] else 0.3) * np.abs(np.sin(eh - m["cross"]))
    b = int(np.argmin(np.nan_to_num(J, nan=1e9)))
    return float(S[b, 0]), float(W[b, 0]), float(worst[b].max())


def _turn_round(bot, m, e):
    """the way is behind me: turn, but look where the feet go while I turn"""
    x0, y0, h0, v0 = _start(m)
    best = None
    for w in (TURN_MAX, -TURN_MAX):
        angle = e if e * w > 0 else e - math.copysign(2 * math.pi, e)
        T = max(0.3, (abs(angle) - 0.4) / TURN_MAX)
        t = np.arange(0.1, T + 0.1, 0.15)
        for v in (0.0, 0.2, 0.35):
            vf, vl, _ = _real((v, 0.0, w))
            vf = vf * m["eff"] if v > 0 else vf
            H = h0 + w * t
            vf = vf + max(0.0, v0[0] - vf) * np.exp(-t / 0.35)      # I still roll on while I begin to turn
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
        i = np.clip(np.rint((X - X0) / CELL).astype(int), 0, NX - 1)
        j = np.clip(np.rint((Y - Y0) / CELL).astype(int), 0, NY - 1)
        up = m["edge"][i, j] > 0.5              # running at a step up ends in a fall:
        if up.any():                            # I want to walk again 0.4 m before it
            bad[max(0, int(np.argmax(up)) - 8):] = True
        free = float(d[int(np.argmax(bad))]) if bad.any() else float(d[-1])
        # a long free line that leads away from the pole is worth nothing
        k = min(len(d) - 1, int(1.5 / 0.05))
        gain = float(_at(m["field"], x, y, 1e3) - _at(m["field"], X[k], Y[k], 1e3))
        n = min(len(d) - 1, int(2.4 / 0.05))    # ... and a run broken off after 1 m gains nothing
        far = float(_at(m["field"], x, y, 1e3) - _at(m["field"], X[n], Y[n], 1e3))
        if gain > (0.8 if m["run"] else 1.1) and (m["run"] or far > 1.8 or m["slope"]) and free > 0.0:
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


def _relief_ahead(m):
    """is a slope or step under or before my feet, and does it go up?"""
    x, y, h = m["me"]
    d = np.arange(-0.25, 0.95, 0.05)
    i = np.clip(np.rint((x + d * math.cos(h) - X0) / CELL).astype(int), 0, NX - 1)
    j = np.clip(np.rint((y + d * math.sin(h) - Y0) / CELL).astype(int), 0, NY - 1)
    g = m["level"][i, j]
    m["zone"] = bool(m["relief"][i, j][:17].any())
    if (m["edge"][i, j][3:] > 0.5).any():
        m["step"], m["step_t"] = True, m["t"]
    elif m["step"] and m["t"] - m["step_t"] > 0.6:
        m["step"] = False
    # an even slope up under me and for the next 0.9 m: here running is my best gait
    m["slope"] = bool(m["zone"] and not m["step"] and np.isfinite(g).all() and g[-1] - g[5] > 0.09)
    low = np.minimum.accumulate(np.where(np.isfinite(g), g, 9.0))
    up = float(np.max(np.where(np.isfinite(g), g, -9.0) - low))
    if m["zone"] and up > RISE_AHEAD:
        m["climb_t"] = m["t"]
        if not m["climb"]:
            m["climb"] = True
            return "legs: it goes up %.0f cm, high quick steps" % (100 * up)
    elif m["climb"] and m["t"] - m["climb_t"] > 0.6:
        m["climb"], m["tries"] = False, 0
    return None


def _go(bot, m, pole, dist):
    said = _relief_ahead(m)
    if said and not m["run"]:
        bot.note(said)
    _gait(bot, m)
    _progress(m)
    a, worst = _ahead(m, 1.5)
    x, y, h = m["me"]
    e = _wrap(a - h)
    fast = m["vel"][0]
    free, bend = _clear(m) if pole[2] == "measured" or dist > 3.0 else (0.0, 0.0)
    free = min(free, dist - WANT)               # the pole too needs its braking distance
    if m["run"]:
        if free > (UP_BRAKE if m["slope"] else RUN_BRAKE) and m["blind"] < 0.3:
            _walk(bot, m, V_RUN, 0.0, _clip(bend * 1.05 / 0.8, -RUN_TURN, RUN_TURN))
            return
        _run(bot, m, False)
        bot.note("legs: braking, %.1f m free" % free if free > 0 else "legs: braking, my way turns off here")
    if fast > 0.75:                             # still running out: brake, steer gently
        s, w, hit = _steer(m, max(0.5, 0.8 * fast), RUN_TURN)
        _walk(bot, m, V_FAST, 0.0, w)
        return
    m["free_n"] = m["free_n"] + 1 if free > (UP_START if m["slope"] else RUN_START) and abs(e) < 0.35 and m["blind"] < 0.3 else 0
    if RUN and m["free_n"] >= 3 and (fast > 0.35 or m["slope"] and fast > 0.1):     # seen free three times in a row
        _run(bot, m, True)
        bot.note("legs: %.1f m free, I run" % free)
        _walk(bot, m, V_RUN, 0.0, _clip(bend * 1.05 / 0.8, -RUN_TURN, RUN_TURN))
        return
    if abs(e) > (0.7 if m["turning"] else 1.6 if m["climb"] else 1.1):
        m["turning"] = True
        _turn_round(bot, m, e)
        return
    m["turning"] = False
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
    if m["climb"] and dist > 0.9:               # up needs momentum: slower means stuck on the edge
        v = V_UP2 if m["tries"] or m["eff"] < 0.6 else V_UP
        i, j = int(round((x - X0) / CELL)), int(round((y - Y0) / CELL))
        on = 0 <= i < NX and 0 <= j < NY and m["edge"][i, j] > 0.5
        crooked = m["step"] and not on and abs(math.sin(h - m["cross"])) > 0.35
        if crooked:                             # still before the edge: slow enough to get straight first
            v = V_CARE
        s, w, hit = _steer(m, v, 0.27 if on or m["eff"] < 0.6 and not crooked else TURN_MAX)
        if hit > 20.0 and not on:
            s, w, hit = _steer(m, v)            # tight: turn as much as needed, but keep the push
    elif hit > 20.0:
        v = V_TIGHT
        s, w, hit = _steer(m, v)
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
    if m["climb"]:                              # an edge held me: a little back, then higher and faster
        near = m["try_at"] and math.hypot(x - m["try_at"][0], y - m["try_at"][1]) < 0.5
        m["tries"], m["try_at"] = m["tries"] + 1 if near else 1, (x, y)
    if m["stuck"] % 2 and not (m["climb"] and m["tries"] < 3):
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
    if m["zone"] and fa > -12.0:                # on a step: the next step at once, onwards, not backwards
        v = max(v, 0.40)
    _run(bot, m, False)
    _walk(bot, m, v if v > -0.15 else min(v, -0.3), 0.3 * fl / n, 0.0)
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
        m["stand_t"], m["short"] = None, dist >= FAR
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
    if m["gait"] is None:
        _gait(bot, m)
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
        # after a stop that was too early I must really come nearer, not only believe it
        roll = 0.03 if m["short"] else 0.16 * (_clip(m["vel"][0], 0.0, 0.7) / 0.35) ** 1.6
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
    if (3.0 if m["zone"] else 1.3) < m["blind"] < 4.0:      # never stop on a tread for a short blindness                  # the eyes need a quiet moment to map again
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
