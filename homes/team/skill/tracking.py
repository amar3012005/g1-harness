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


def turn(v, a): c, n = math.cos(a), math.sin(a); return np.array([v[0]*c-v[1]*n, v[0]*n+v[1]*c, *v[2:]])


def hands_list(hand):
    """one hand (center, f, q) or a list of such hands -> list of hands"""
    if hand is None or len(hand) == 0: return []
    return [hand] if np.ndim(hand[0]) == 1 else list(hand)


def unhand(C, H):
    """drop points of my palms, forearms and thumb roots (behind the palm, or behind the grip along the fingers)"""
    for c, f, q in H:
        X = C-c; a, b = X@f, X@q; C = C[~((b < -.02) | ((a < -.04) & (b < .02)))]
    return C


class Track:
    def __init__(s, bot, points, mid, table):
        """points and mid (ahead, left) in my frame now"""
        s.bot = bot; s.table = table; m = me(bot, 40); s.head = m[2]; P = np.asarray(points)
        s.P = to_room(m, P[np.random.default_rng(0).permutation(len(P))[:700]]); s.home = to_room(m, np.array([*mid, table], float)); s.shift = np.zeros(2); s.fit = 0.; s.seen = 0

    def look(s, hand=None, eye="gaze"):
        """moves the remembered thing onto what I see now; True when it fits"""
        m = me(s.bot); C = cloud(s.bot, 2, (eye,)); C = C[C[:, 2] > s.table+.012]
        C = unhand(C, hands_list(hand))                              # palm, forearm and thumb root are no part of the thing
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


class Carry:
    """a thing held between one or both hands (sides = ["left"], ["right"] or both): its cloud is remembered
    relative to the hands' middle at creation, and found again in each picture"""
    def __init__(s, bot, b, sides, table):
        s.bot, s.b, s.sides, s.table = bot, b, list(sides), float(table); s.R, _ = s._see()

    def _see(s):
        """the thing's points relative to the hands' middle now, and that middle; own hands and forearms hidden"""
        s.b.sense(); H = [s.b.hand(k) for k in s.sides]; ref = np.mean([np.asarray(h[0], float) for h in H], 0)
        s.bot.gaze_at(float(ref[0]), float(ref[1]), float(ref[2])); s.bot.wait(.2)
        C = cloud(s.bot, 2, ("gaze",)); C = C[C[:, 2] > s.table+.012]; C = unhand(C, H)
        k = (np.hypot(C[:, 0]-ref[0], C[:, 1]-ref[1]) < .25) & (C[:, 2] < ref[2]+.25)
        return C[k]-ref, ref

    def slip(s):
        """metres the thing has sunk relative to the hand(s) since I took it (+ = sliding down out of my grip); None = cannot tell"""
        R, _ = s._see()
        if len(R) < 40 or len(s.R) < 40: return None
        return float(np.percentile(s.R[:, 2], 90)-np.percentile(R[:, 2], 90))

    def lifted(s):
        """metres from the table to the lowest seen part of the thing; None = cannot tell"""
        R, ref = s._see()
        if len(R) < 15: return None
        return float(max(0., ref[2]+np.percentile(R[:, 2], 2)-s.table))
