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
        return dict(kind="side", f=f, q=q, g=g, into=into, far=.085+.5*max(W, min(d["wide"], .12)), W=W, yaw=float(yaw), turn=0., u=u, v=w, pre=-.2 if W > .06 else 0., tight=1., risk=risk_of(W, h, "side"), why="width %.3f height %.3f: from the side, as %s" % (W, h, a))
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
    return dict(kind="slanted", f=f, q=q, g=g, into=np.array([0, 0, -1.]), far=.10, W=W, yaw=float(yaw), turn=0., u=u, v=w, pre=-.25 if W > .09 and not ball else float(np.clip(.30-(W-.066)*12, -.2, .35)), tight=tight, risk=risk_of(W, h, "slanted"),
                why="width %.3f (long %.3f) height %.3f: from above, thumb near, fingers behind" % (W, L, h))


def hand_at(g, c): return fingers(g["turn"], c, g["u"], g["v"])


# ---- fingers -----------------------------------------------------------------
# Orders are left-hand signs (Arm.hold flips the right hand). PALM: the palm surface lies this far behind the grip
# center. The thumb (thumb 0 = turn, then two links) is folded back: its first link at -.70 rad (the open limit is
# -.72) swings the tip off the palm normal, the turn stays 0 so it stays in the sagittal plane. Sideways turns
# (+-1.05) are not used: their sign is not checked on this hand yet. Thumb 0 keeps its sign on the right hand.
PALM = .046
THUMB_BACK = -.70
FIST_F = .045   # fist: contact point lies this far back along the finger direction from the grip center (toward the wrist)
FIST_Q = .010   # fist: contact point lies this far out along the palm direction from the grip center


def _g7(curl=0., thumb=THUMB_BACK, turn=0.):
    """7 finger joints, left-hand signs: thumb turn, two thumb links, index 2, middle 2"""
    c = float(curl)
    return np.array([turn, thumb, 0., -1.5*c, -1.6*c, -1.5*c, -1.6*c], float)


def palm_hand():
    """flat hand for a palm pressed on a face: fingers straight, a little curled so that the pads touch; thumb folded back"""
    return _g7(.10)


def fist_hand():
    """left-hand signs: fully closed fist, thumb lying between the two curled fingers; three contacts in one plane"""
    return np.array([0., .95, 1.5, -1.5, -1.6, -1.5, -1.6], float)


def cup_hand(under):
    """round side: fingers wrap a little more the more the side tilts in below the grip (degrees)"""
    try: u = float(under)
    except (TypeError, ValueError): u = 0.
    if not np.isfinite(u): u = 0.
    return _g7(float(np.clip(.10+.010*max(u, 0.), .10, .30)))


def risk_of(W, h, kind):
    """0..1: how likely one hand is not enough. Width first (up to 8.5 cm: low), then the measured grip that forgives most"""
    try:
        W, h = float(W), float(h)
        if not (np.isfinite(W) and np.isfinite(h)): return 1.
        small = W <= .085; r = 0. if small else float(np.clip((W-.085)/.035, 0., 1.))
        if h > .25: r = min(1., r+.1*(h-.25)/.1)
        g = known(kind, ("ball", "box", "round", "lying"), W, h)
        if g is None: r = max(r, .3 if small else .6)
        else:
            miss = 1.-float(g[2]["survives_1cm_error"]); r = max(r, .3*miss if small else miss)
        return float(np.clip(r, 0., 1.))
    except Exception: return 1.


class Feel:
    """made right after closing or lifting one hand. slipping() -> (bool, why); True only when two looks in a row say so"""

    def __init__(s, b, side):
        s.b, s.side = b, side; s.k = 0 if side == "left" else 7; s.sg = -1. if side == "left" else 1.; s.n = 0
        s.b.sense(); s.fj0 = np.array(s.b.fj[s.k:s.k+7], float); s.t0 = np.array(s.b.torque(side), float)

    def slipping(s):
        try:
            s.b.sense(); fj = np.array(s.b.fj[s.k:s.k+7], float); t = np.array(s.b.torque(s.side), float)
        except Exception as e: return False, "no reading (%s)" % e
        if fj.shape != (7,) or t.shape != (7,) or not (np.all(np.isfinite(fj)) and np.all(np.isfinite(t))): return False, "no reading"
        why = []
        close = s.sg*float(np.mean(fj[3:]-s.fj0[3:]))                       # fingers curling further than at the start
        if close > .08: why.append("fingers closed %.2f rad further" % close)
        tf0, tf = float(np.abs(s.t0[3:]).sum()), float(np.abs(t[3:]).sum())
        if tf0 > .3 and tf < .35*tf0: why.append("finger torque %.2f to %.2f Nm" % (tf0, tf))
        tt0, tt = float(np.abs(s.t0[:3]).sum()), float(np.abs(t[:3]).sum())
        if tt0 > .2 and tt < .2*tt0: why.append("thumb lost contact")
        s.n = s.n+1 if why else 0
        return s.n >= 2, "; ".join(why) or "steady"
