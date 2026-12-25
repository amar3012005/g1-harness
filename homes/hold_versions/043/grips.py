"""From what I measured (width, height, footprint) and what my hand can do (ability.json) to one grip."""
import json, math, os, numpy as np
from body import orient, fingers

ABILITY = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ability.json")))
CURL = {"even": (1, 1), "flat": (1, .35), "curled": (.55, 1)}


def across(P, a):
    """how wide the footprint is along direction a, and the middle of that"""
    x = P[:, 0]*math.cos(a)+P[:, 1]*math.sin(a); l, h = np.percentile(x, [1.5, 98.5]); return float(h-l), float(h+l)/2


def known(kind, shapes, w, h):
    """the measured grip nearest to this width and height that forgives most"""
    best = None
    for t in ABILITY["grips"]:
        if t["shape"] not in shapes: continue
        for g in t["grips"]:
            if g["approach"] != kind or g["fingers"] != "all": continue
            v = g["survives_1cm_error"]+g["pull_n"]/60-.30*abs(t["across_cm"]-100*w)-.02*abs(t["tall_cm"]-100*h)-.5*abs(g["thumb"])
            if best is None or v > best[0]: best = (v, t, g)
    return best


def plan(d, side, twist=None):
    """f, q: fingers and palm; g: middle of my grip (my frame, up from the floor); into: the way of the last centimetres"""
    s = 1 if side == "left" else -1; t, h, P = d["table"], d["height"], d["points"]; mid = np.array(d["mid"], float)
    at = lambda x: min(d["slices"], key=lambda k: abs(k[0]-x*h))[1] if d["slices"] else 1.
    # wider towards the top: hold it nearly at half height, there it wedges into my hand and does not tip over
    z = min(max((.47 if at(.75) > 1.12*at(.25) else .42)*h, .056), h-.025); W = d["narrow"]; c = mid
    if d["slices"]: k = min(d["slices"], key=lambda x: abs(x[0]-z)); W, c = k[1], np.array(k[2], float)
    if d["slices"] and W < .5*np.median([x[1] for x in d["slices"]]): W, c = d["narrow"], mid      # this height was half hidden
    if h >= .085 and W <= (.092 if h > .15 else .088) and not d.get("ball") and not (h < .11 and W > .08):                                      # tall: from the side, thumb on the near side, fingers behind it
        yaw = 8. if twist is None else twist
        top = P[P[:, 2] > t+h-.03]
        if h < .15 and d["wide"] > 1.35*d["narrow"] and not d["guess"]:      # a flat box: fingers across its narrow side
            yaw = min(np.arange(-15, 61, 5), key=lambda y: across(P, math.radians(-s*y))[0]+.0002*abs(y-8)); W = across(P, math.radians(-s*yaw))[0]; c = mid
        v, _, a = known("side", ("round", "box"), W, h); f, q = orient(side, 12, yaw, 0)      # fingers a little down, so that my forearm stays above the table edge
        deep = float(np.clip(.5*W-.022, -.005, .025));   # a wide thing further out along my fingers: the thumb must pass in front of it
        gap = max(0., .5*W-.046); wide = W > .085                    # a very wide thing lies in the middle, fingertips curled behind it: further out it pops off my palm
        if wide: deep = 0.; a = dict(a, close="curled")
        g = np.array([*c, t+z])-deep*f-gap*q; u, w = CURL[a["close"]]; into = q
        return dict(kind="side", f=f, q=q, g=g, into=into, far=.085+.5*max(W, min(d["wide"], .12)), W=W, yaw=float(yaw), turn=0., u=u, v=w, pre=-.2 if W > .06 else 0., tight=1., why="width %.3f height %.3f: from the side, as %s" % (W, h, a))
    # low or too wide: straddle it from above, thumb on the near side, fingers behind it
    tall = min(h, .09); Q = P if h < .10 else P[P[:, 2] > t+h-.06]
    ways = [(across(Q, math.radians(-s*y))[0]+.0002*abs(y-(8 if abs(mid[1]) > .12 else 20)), y) for y in range(-15, 81, 5)]; yaw = min(ways)[1]
    if twist is not None and across(Q, math.radians(-s*twist))[0] < across(Q, math.radians(-s*yaw))[0]+.006: yaw = twist      # equally narrow that way: my arm may choose
    a0 = math.radians(-s*yaw); W, m0 = across(Q, a0); L, m1 = across(Q, a0+math.pi/2); c = np.array([m0*math.cos(a0)-m1*math.sin(a0), m0*math.sin(a0)+m1*math.cos(a0)])
    ball = d.get("ball")
    if ball: W, c = 2*ball[2], np.array(ball[:2])
    big = W > .078; f, q = orient(side, 45, yaw, 90); head = np.array([math.cos(a0), math.sin(a0), 0])
    up = max(h-.5*tall+(.016 if big and not ball else .010), .034)
    g = np.array([*c, t+up])+(-.010 if W > .09 else 0. if big else .006)*head
    u, w = CURL["curled" if big else "even"]; tight = .78 if big else float(np.clip(.74+(.066-W)*10, .74, 1.))
    return dict(kind="slanted", f=f, q=q, g=g, into=np.array([0, 0, -1.]), far=.10, W=W, yaw=float(yaw), turn=0., u=u, v=w, pre=-.25 if W > .09 and not ball else float(np.clip(.30-(W-.066)*12, -.2, .35)), tight=tight,
                why="width %.3f (long %.3f) height %.3f: from above, thumb near, fingers behind" % (W, L, h))


def hand_at(g, c): return fingers(g["turn"], c, g["u"], g["v"])
