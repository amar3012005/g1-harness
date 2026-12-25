"""Take a thing I pointed at: walk up, measure, choose hand and grip, close, feel, lift, hold before my chest."""
import math, numpy as np
from seeing import cloud, edge_angle, measure
REST = [1.2, .25, 0, 0, 0, 0, 0]                                      # hand low beside my hip: I step exactly, nothing hangs over the table
PARK = [.3, .3, 1.2, -.3, 0, 0, 0]                                    # forearm out to my side, higher than the table
OUT = [-.2, .6, .8, -.6, 0, 0, 0]; OVER = [-.9, .5, .3, -.6, 0, 0, 0]      # from outside in over the table
MIRROR = np.array([1, -1, -1, 1, -1, 1, -1.])
TRIES = 1
PALM = .040                                                           # from the middle of my grip to the skin of my palm
LOG = []


def note(bot, *x): LOG.append((round(float(bot.where()["seconds"]), 1), *x))


def r3(v): return [round(float(x), 3) for x in v]


def pose(bot, side, one, sec):
    """one arm in a pose, the other at rest"""
    L = one if side == "left" else REST; R = one if side == "right" else REST
    bot.arms(left=list(L), right=[float(x) for x in np.array(R)*MIRROR]); bot.wait(sec)


class Spot:
    """the thing's place in the room, so that I find it again after walking"""
    def __init__(s, bot, p): s.bot = bot; s.put(p)

    def put(s, p): s.xy = room(s.bot, p)[:2]

    def now(s): return body(s.bot, s.xy)


def me(bot):
    """where I am; one reading trembles by 2 cm, the mean of many by a few mm"""
    W = [bot.where() for _ in range(16)]; return [float(np.mean([w[k] for w in W])) for k in ("x", "y", "heading")]


def room(bot, p):
    """a point in my own frame -> a point that stays in the room while I sway and creep"""
    x, y, a = me(bot); c, n = math.cos(a), math.sin(a); return np.array([x+p[0]*c-p[1]*n, y+p[0]*n+p[1]*c, *p[2:]])


def body(bot, P):
    x, y, a = me(bot); c, n = math.cos(a), math.sin(a); X, Y = P[0]-x, P[1]-y; return np.array([X*c+Y*n, -X*n+Y*c, *P[2:]])


def not_me(bot):
    """hides my own hands and wrists"""
    H = [np.array(bot.hand(a), float) for a in ("left", "right")]

    def keep(P):
        k = P[:, 0] > .17                                            # nearer is my own chest
        for h in H:
            for back in (0, .08, .16): k &= np.linalg.norm(P-(h-[back, 0, 0]), axis=1) > .135
        return k
    return keep


def look(bot, spot, up, table=None, keep=None, reach=.22, tries=3, eyes=("gaze",)):
    for _ in range(tries):
        d = measure(bot, spot.now(), up, table, keep or not_me(bot), reach, eyes)
        if d:
            spot.put(d["mid"]); note(bot, "see", r3(d["mid"]), dict((a, round(b, 3)) for a, b in d.items() if isinstance(b, float))); return d
        p = spot.now(); bot.gaze_at(p[0], p[1], up-.05); bot.wait(.3); reach += .06
    note(bot, "I do not see it"); return None


def plan(d, side):
    """f: where fingers point, q: where the palm faces, g: where the middle of my grip goes"""
    s = 1 if side == "left" else -1; t, h = d["table"], d["height"]; mid = np.array(d["mid"]); long = d["wide"] > 1.25*d["narrow"]
    turn = lambda a, inward, out: s*min(max(s*a, -inward), out)       # what my wrist allows
    if h >= .07:                                                     # from the side, fingers around it
        z = min(max(.4*h, .052), h-.02); W = d["narrow"]; y = -s*.15
        if d["slices"]: sl = min(d["slices"], key=lambda x: abs(x[0]-z)); mid = np.array(sl[2]); W = sl[1]
        if long and d["wide"] > .1: y = turn(d["angle"], .8, .2)
        f = np.array([math.cos(y), math.sin(y), 0]); q = np.array([s*f[1], -s*f[0], 0]); R = .5*W
        return dict(kind="side", f=f, q=q, g=np.array([*mid, t+z])-q*max(0, R-PALM+.004)-f*min(.022, max(0, 1.1*(R-.03))), R=R)     # wide things: hand further back, so that my thumb passes in front of them
    a = turn(d["angle"], 1.3, .3) if long else 0.                     # from above, fingers across the narrow side
    f = np.array([math.cos(a), math.sin(a), -.5]); q = np.array([-.5*math.cos(a), -.5*math.sin(a), -1.])
    return dict(kind="top", f=f/np.linalg.norm(f), q=q/np.linalg.norm(q), g=np.array([*mid, t+max(.022, h-.032)]), R=.5*d["narrow"])


class Reach:
    """moves one hand; hand_to corrects by itself, I only add what is left when it stands still"""
    def __init__(s, bot, side, g): s.bot, s.side = bot, side; s.how = dict(palm=tuple(map(float, g["q"])), fingers=tuple(map(float, g["f"])), side=side)

    def to(s, p, sec, tol=.012, more=0, **kw):
        """p: a point in the room"""
        add = np.zeros(3)
        for k in range(more+1):
            s.bot.hand_to(*map(float, body(s.bot, p)+add), sec if k == 0 else .4, **s.how, **kw); e = body(s.bot, p)-np.array(s.bot.hand(s.side))
            if np.abs(e).max() < tol: break
            add = np.clip(.4*e, -.02, .02)
        return r3(e)


def grip(bot, side, v): bot.hands(*((v, .3) if side == "left" else (.3, v)))


def shift(bot, x, y, turn):
    bot.step_to(x, y, turn); note(bot, "stepped", r3([x, y, turn]))


def choose(d): return "left" if d["mid"][1] > 0 else "right"


def come(bot, spot, up, square):
    """stand square to the table so that the thing is within reach of the hand on its side"""
    d = None; last = None
    for k in range(4):
        d = look(bot, spot, up)
        if not d: return None
        x, y = d["mid"]; a = square-me(bot)[2]; s = 1 if y > 0 else -1
        if k == 0 and x > .55: s = 1 if y*math.cos(a)-x*math.sin(a) > 0 else -1
        if .27 < x < .40 and .02 < s*y < .175 and abs(a) < .4: return d
        if last and math.dist(last, (x, y)) < .03 and .25 < x < .45 and s*y < .3: return d      # steps do not help here: work from where I stand
        last = (x, y); c, n = math.cos(a), math.sin(a); A, L = .375, s*.11
        shift(bot, x-(A*c-L*n), y-(A*n+L*c), math.degrees(a) if abs(a) > .09 else 0)
    return d


def take(bot, ahead, left, up):
    LOG.clear()
    try: habit(bot, ahead, left, up)
    finally:
        for x in LOG: bot.note(x)


def habit(bot, ahead, left, up):
    spot = Spot(bot, (ahead, left)); d = math.hypot(ahead, left); ok = False; side = None; bot.gaze_at(ahead, left, up-.05); pose(bot, None, REST, 1.2)
    if d > 1.0: bot.go_to(ahead*(1-.8/d), left*(1-.8/d), near=.1, facing=math.degrees(math.atan2(left, ahead)))
    d = look(bot, spot, up); square = me(bot)[2]
    if d:
        e = edge_angle(cloud(bot, 3, ("eyes",)), d["table"], d["mid"]); note(bot, "edge", e and r3(e))
        if e and abs(e[0]) < .9: square += e[0]
    for n in range(TRIES):
        if bot.where()["seconds"] > 72: break
        d = come(bot, spot, up, square)
        if d is None: shift(bot, -.15, 0, 0); continue
        side = choose(d); ok = grab(bot, spot, up, side, d)
        if ok: break
        note(bot, "try", n+1, "failed"); retreat(bot, side)
    if ok: to_chest(bot, side)
    note(bot, "END", side, ok, bool(side and bot.fingers(side)["holding"]))


def retreat(bot, side):
    s = 1 if side == "left" else -1; grip(bot, side, -.2); h = bot.hand(side); bot.wait(.3)
    bot.hand_to(h[0], h[1]+s*.10, h[2]+.03, .8, side=side)
    pose(bot, side, OVER, .7); pose(bot, side, OUT, .5); pose(bot, side, PARK, .5); pose(bot, side, REST, .5)


def grab(bot, spot, up, side, d):
    pose(bot, side, PARK, .6); pose(bot, side, OUT, .5); pose(bot, side, OVER, .9); grip(bot, side, -.2)
    d = look(bot, spot, up, d["table"], None, .15) or d
    g = plan(d, side); G = g["g"]; q = g["q"]; f = g["f"]; side_grip = g["kind"] == "side"
    a0 = me(bot)[2]; turn = lambda v: np.array([v[0]*math.cos(a0)-v[1]*math.sin(a0), v[0]*math.sin(a0)+v[1]*math.cos(a0), v[2]])
    T = room(bot, G); into = turn(q if side_grip else [0, 0, -1.]); far = lambda x: T-into*x                          # from here on everything is a place in the room
    note(bot, "plan", side, g["kind"], "at", r3(G), "R", round(g["R"], 3), "f", r3(f), "widths", [r3(x[:2]) for x in d["slices"]])
    r = Reach(bot, side, g); a = r.to(far(.12)+[0, 0, .03], 1.4, .03, 2, straight=False)
    for k in range(2):                                               # beside it: measure once more, my hand and arm hidden, then come nearer
        if side_grip:
            h = np.array(bot.hand(side)); d1 = look(bot, spot, up, d["table"], lambda P: ((P-h)@q > .05) & (((P-h)@f > -.01) | ((P-h)@q > .11)) & (P[:, 0] > .17), .13, 1)
            if d1 and abs(d1["height"]-d["height"]) < .015 and d1["left"]-d1["right"] > .87*(d["left"]-d["right"]):      # half hidden by my hand it would seem to stand elsewhere
                T1 = room(bot, plan(d1, side)["g"]); note(bot, "moved", r3(T1-T))
                if np.abs(T1-T).max() < .05: T = T1
        if k == 0: b = r.to(far(.095), .6, .012, 3)
    if max(map(abs, b)) > .035: note(bot, "my hand does not get there", a, b); return False
    way = [r.to(far(x), .5, .012, m) for x, m in ((.065, 0), (.04, 1), (.02, 0), (0, 2))]       # small steps: no swing at the thing
    note(bot, "errors", a, b, way, "touch", r3(bot.fingers(side)["force"]), "hand", r3(bot.hand(side)))
    where(bot, side, g, d, "before closing")
    F = close(bot, side, r, turn(f), T, .8 if g["R"] > .036 else 1.1); where(bot, side, g, d, "closed")
    if not F["holding"]: return False
    h = room(bot, bot.hand(side))
    for up_ in (.015, .04, .08, .13):
        r.to(h+[0, 0, up_], .7); F = bot.fingers(side); note(bot, "lift", up_, r3(F["force"]), F["holding"])
    where(bot, side, g, d, "lifted"); return bool(F["holding"])


def where(bot, side, g, d, word):
    """through my chest camera: where the thing is, seen from the middle of my grip (along the fingers, into the palm, up)"""
    h = np.array(bot.hand(side)); P = cloud(bot, 2, ("chest", "gaze")); s = 1 if side == "left" else -1
    k = (np.linalg.norm(P-h, axis=1) < .16) & (P[:, 2] > d["table"]+.012); Q = P[k]-h; n = np.cross(g["q"], g["f"]); X = np.c_[Q@g["f"], Q@g["q"], Q[:, 2]]
    beyond = X[(X[:, 1] > .0) & (X[:, 0] > -.05)]
    note(bot, word, "in my grip: points", len(beyond), "along", r3(np.percentile(beyond[:, 0], [5, 50, 95])) if len(beyond) > 9 else None, "from palm", r3(np.percentile(beyond[:, 1], [5, 50, 95])) if len(beyond) > 9 else None)


def close(bot, side, r, f, G, tight):
    """slowly; the side that touches first tells me where the thing is not in the middle, and my hand goes there, not the thing"""
    G = np.array(G, float); flat = np.array([f[0], f[1], 0]); shifts = 0
    for v in (.2, .35, .45, .55, .65, .8, 1., 1.1):
        if v > tight: break                                          # a wide thing pops out of a hand that curls on
        grip(bot, side, v); bot.wait(.25); f = bot.fingers(side); F = np.abs(f["force"]); thumb, fingers = F[:3].max(), F[3:].max(); say = ""
        if v < .7 and shifts < 3 and max(thumb, fingers) > .75 and min(thumb, fingers) < .6:
            way = -1 if thumb > fingers else 1; G = G+flat*way*.01; shifts += 1; say = "shift %+d" % way; r.to(G, .3)
        note(bot, "close", v, "thumb", r3(f["position"][:3]), r3(f["force"][:3]), "fingers", r3(f["position"][3:]), r3(f["force"][3:]), f["holding"], say)
    bot.wait(.4); return bot.fingers(side)


def to_chest(bot, side):
    s = 1 if side == "left" else -1; h = bot.hand(side)
    bot.hand_to(.30, s*.12, max(h[2], 1.05), 1.4, side=side, palm=(0, -s, 0), fingers=(1, 0, 0)); bot.stand(); bot.wait(.5)
