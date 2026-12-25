"""One thing on a table: remembered as a cloud in the room, found again in every picture, also half hidden by my hand."""
import math, numpy as np
from seeing import cloud


def me(bot, n=16):
    """where I am; one reading trembles by 2 cm, the mean of many by a few mm"""
    W = [bot.where() for _ in range(n)]; h = [w["heading"] for w in W]
    return [float(np.mean([w["x"] for w in W])), float(np.mean([w["y"] for w in W])), math.atan2(np.mean(np.sin(h)), np.mean(np.cos(h)))]


def to_room(m, P):
    P = np.array(P, float); x, y, a = m; c, n = math.cos(a), math.sin(a); Q = P.copy()
    Q[..., 0] = x+P[..., 0]*c-P[..., 1]*n; Q[..., 1] = y+P[..., 0]*n+P[..., 1]*c; return Q


def to_me(m, P):
    P = np.array(P, float); x, y, a = m; c, n = math.cos(a), math.sin(a); X, Y = P[..., 0]-x, P[..., 1]-y; Q = P.copy()
    Q[..., 0] = X*c+Y*n; Q[..., 1] = -X*n+Y*c; return Q


def stride(bot, ahead, left, turn_deg, note):
    """walk there in one go, steering all the time; slower near the end.  step_to takes 3 to 5 times as long"""
    w = me(bot); goal = to_room(w, np.array([ahead, left], float)); head = w[2]+math.radians(turn_deg); far = math.hypot(ahead, left); best = far; t0 = tb = float(bot.where()["seconds"]); trace = []
    while True:
        w = me(bot, 8); e = to_me(w, goal); d = math.hypot(*e); a = math.remainder(head-w[2], 2*math.pi); t = float(bot.where()["seconds"]); trace.append([round(t-t0, 1), round(100*float(e[0])), round(100*float(e[1])), round(math.degrees(a))])
        if d < best-.02: best, tb = d, t
        if e[0] < .05 or t-t0 > 6: break                             # sideways I do not get by walking: small_step does the rest
        if t-tb > 1.6: break                                         # I do not come nearer: something is in my way
        v = min(.55, max(.18, 1.3*d)) if d > .03 else 0.; u = e/max(d, 1e-6); bot.walk(float(v*u[0]), float(v*u[1]), float(np.clip(1.5*a, -.6, .6))); bot.wait(.1)
    bot.stand(); bot.wait(.4); w = me(bot); e = to_me(w, goal); note("walked", "seconds %.1f" % (float(bot.where()["seconds"])-t0), "left over", [round(float(x), 3) for x in e], "turn", round(math.degrees(head-w[2])), "s, cm, cm, deg", trace[::4])


def walk_to(bot, ahead, left, turn_deg, note):
    """far: in one go.  What is left, and every short or sideways way: small_step, measured, twice at most"""
    w = me(bot); goal = to_room(w, np.array([ahead, left], float)); head = w[2]+math.radians(turn_deg)
    if ahead > .25: stride(bot, ahead, left, turn_deg, note)
    for i in range(2):
        w = me(bot); e = to_me(w, goal); a = math.degrees(math.remainder(head-w[2], 2*math.pi)); x, y = float(e[0]), float(e[1])
        if abs(x) < (.055 if i else .03) and (i or abs(y) < .10) and abs(a) < 10: return
        x, y = x/1.5, math.copysign(max(.02, abs(y)-.10), y) if abs(y) > .10 and not i else 0.                 # my shortest side step is 17 cm: for less I turn my waist
        #                                        # so much too far it goes: measured in 15 steps
        k = min(1., .4/max(1e-6, math.hypot(x, y))); r = bot.small_step(float(k*x), float(k*y), float(np.clip(a, -40, 40)) if abs(a) > 5 else 0.)
        bot.wait(.2); note("small step", "ordered", [round(k*x, 3), round(k*y, 3), round(a)], "left over", [round(float(v), 3) for v in to_me(me(bot), goal)], str(r)[:160])


def turn(v, a): c, n = math.cos(a), math.sin(a); return np.array([v[0]*c-v[1]*n, v[0]*n+v[1]*c, *v[2:]])


class Track:
    def __init__(s, bot, points, mid, table):
        """points and mid (ahead, left) in my frame now"""
        s.bot = bot; s.table = table; m = me(bot, 40); s.head = m[2]; P = np.asarray(points)
        s.P = to_room(m, P[np.random.default_rng(0).permutation(len(P))[:700]]); s.home = to_room(m, np.array([*mid, table], float)); s.shift = np.zeros(2); s.fit = 0.; s.seen = 0

    def look(s, hand=None, eye="gaze"):
        """moves the remembered thing onto what I see now; True when it fits"""
        m = me(s.bot); C = cloud(s.bot, 2, (eye,)); C = C[C[:, 2] > s.table+.012]
        if hand is not None:                                         # palm, forearm and thumb root are no part of the thing
            c, f, q = hand; X = C-c; a, b = X@f, X@q; C = C[~((b < -.02) | ((a < -.04) & (b < .02)))]
        T = s.P.copy(); T[:, :2] += s.shift; C = to_room(m, C); lo, hi = T.min(0)-.04, T.max(0)+.04; C = C[((C > lo) & (C < hi)).all(1)]; s.seen = len(C)
        if len(C) < 40: return False
        C = C[np.random.default_rng(1).permutation(len(C))[:450]]; d = np.zeros(2)
        for lim in (.04, .03, .02, .015, .012, .01, .01):
            Y = C.copy(); Y[:, :2] -= d; D = ((Y[:, None]-T[None])**2).sum(2); i = D.argmin(1); r = np.sqrt(D[np.arange(len(C)), i]); k = r < lim
            if k.sum() < 40: return False
            d = d+(Y[k]-T[i[k]])[:, :2].mean(0)
        s.fit = float(np.mean(r < .008))
        if np.hypot(*d) > .05: return False
        s.shift = s.shift+(.6 if np.hypot(*d) < .02 else 1.)*d; return True

    def now(s):
        """the foot of the thing in my frame, and how far the room turned under me since I saw it first"""
        m = me(s.bot); p = s.home.copy(); p[:2] += s.shift; return to_me(m, p), s.head-m[2]
