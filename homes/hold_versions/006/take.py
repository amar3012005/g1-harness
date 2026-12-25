"""Take a thing I pointed at: walk up, measure, choose hand and grip, close, feel, lift, hold before my chest."""
import math, numpy as np
from seeing import cloud, edge_angle, measure
FOLD = [.3, .3, 1.2, -.3, 0, 0, 0]                                    # forearm out to my side: nothing of me over the table, my weight even
OUT = [-.2, .6, .8, -.6, 0, 0, 0]; OVER = [-.9, .5, .3, -.6, 0, 0, 0]      # from outside in over the table
TRIES = 1
MIRROR = np.array([1, -1, -1, 1, -1, 1, -1.])
PALM = .040                                                           # from the middle of my grip to the skin of my palm
LOG = []


def note(bot, *x): LOG.append((round(float(bot.where()["seconds"]), 1), *x))


def r3(v): return [round(float(x), 3) for x in v]


def pose(bot, side, one, sec):
    """one arm in a pose, the other folded"""
    L = one if side == "left" else FOLD; R = one if side == "right" else FOLD
    bot.arms(left=list(L), right=[float(x) for x in np.array(R)*MIRROR]); bot.wait(sec)


class Spot:
    """the thing's place in the room, so that I find it again after walking"""
    def __init__(s, bot, p): s.bot = bot; s.put(p)

    def put(s, p):
        w = s.bot.where(); c, n = math.cos(w["heading"]), math.sin(w["heading"]); s.xy = (w["x"]+p[0]*c-p[1]*n, w["y"]+p[0]*n+p[1]*c)

    def now(s):
        w = s.bot.where(); c, n = math.cos(w["heading"]), math.sin(w["heading"]); x, y = s.xy[0]-w["x"], s.xy[1]-w["y"]; return [x*c+y*n, -x*n+y*c]


def not_me(bot):
    """hides my own hands and wrists"""
    H = [np.array(bot.hand(a), float) for a in ("left", "right")]

    def keep(P):
        k = np.ones(len(P), bool)
        for h in H:
            for back in (0, .08, .16): k &= np.linalg.norm(P-(h-[back, 0, 0]), axis=1) > .135
        return k
    return keep


def look(bot, spot, up, table=None, keep=None, reach=.22, tries=3):
    for _ in range(tries):
        d = measure(bot, spot.now(), up, table, keep or not_me(bot), reach)
        if d:
            spot.put(d["mid"]); note(bot, "see", r3(d["mid"]), dict((a, round(b, 3)) for a, b in d.items() if isinstance(b, float))); return d
        bot.wait(.15); reach += .06
    note(bot, "I do not see it"); return None


def plan(d, side):
    """f: where fingers point, q: where the palm faces, g: where the middle of my grip goes"""
    s = 1 if side == "left" else -1; t, h = d["table"], d["height"]; mid = np.array(d["mid"]); long = d["wide"] > 1.25*d["narrow"]
    turn = lambda a, inward, out: s*min(max(s*a, -inward), out)       # what my wrist allows
    if h >= .07:                                                     # from the side, fingers around it
        z = min(max(.4*h, .056), h-.02); W = d["narrow"]; y = -s*.15
        if d["slices"]: sl = min(d["slices"], key=lambda x: abs(x[0]-z)); mid = np.array(sl[2]); W = sl[1]
        if long and d["wide"] > .075 and h > .1: y = turn(d["angle"], .8, .2)
        f = np.array([math.cos(y), math.sin(y), 0]); q = np.array([s*f[1], -s*f[0], 0]); R = .5*W
        return dict(kind="side", f=f, q=q, g=np.array([*mid, t+z])-q*max(0, R-PALM+.006), R=R)
    a = turn(d["angle"], 1.3, .3) if long else 0.                     # from above, fingers across the narrow side
    f = np.array([math.cos(a), math.sin(a), -.5]); q = np.array([-.5*math.cos(a), -.5*math.sin(a), -1.])
    return dict(kind="top", f=f/np.linalg.norm(f), q=q/np.linalg.norm(q), g=np.array([*mid, t+max(.022, h-.032)]), R=.5*d["narrow"])


class Reach:
    """moves one hand and remembers what the arm hangs behind, so that the last move needs no corrections"""
    def __init__(s, bot, side, g): s.bot, s.side, s.fix = bot, side, np.zeros(3); s.how = dict(palm=tuple(map(float, g["q"])), fingers=tuple(map(float, g["f"])), side=side)

    def to(s, p, sec, tol=.012, more=0, **kw):
        p = np.array(p, float)
        for k in range(more+1):
            s.bot.hand_to(*map(float, p+s.fix), sec if k == 0 else .5, **s.how, **kw); s.bot.wait(.15); e = np.mean([p-np.array(s.bot.hand(s.side)) for _ in range(3)], 0)
            if np.abs(e).max() < tol: break
            if k < more: s.fix = np.clip(s.fix+.5*e, -.03, .03)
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
        x, y = d["mid"]; a = square-bot.where()["heading"]; s = 1 if y > 0 else -1
        if k == 0 and x > .55: s = 1 if y*math.cos(a)-x*math.sin(a) > 0 else -1
        if .29 < x < .41 and .03 < s*y < .24 and abs(a) < .4: return d
        if last and math.dist(last, (x, y)) < .03 and .26 < x < .45 and s*y < .3: return d      # steps do not help here: work from where I stand
        last = (x, y); c, n = math.cos(a), math.sin(a); A, L = .365, s*.14
        shift(bot, x-(A*c-L*n), y-(A*n+L*c), math.degrees(a) if abs(a) > .09 else 0)
    return d


def take(bot, ahead, left, up):
    LOG.clear()
    try: habit(bot, ahead, left, up)
    finally:
        for x in LOG: bot.note(x)


def habit(bot, ahead, left, up):
    spot = Spot(bot, (ahead, left)); d = math.hypot(ahead, left); ok = False; side = None
    if d > 1.0: bot.go_to(ahead*(1-.8/d), left*(1-.8/d), near=.1, facing=math.degrees(math.atan2(left, ahead)))
    d = look(bot, spot, up); square = bot.where()["heading"]
    if d:
        e = edge_angle(cloud(bot, 3), d["table"], d["mid"]); note(bot, "edge", e and r3(e))
        if e and abs(e[0]) < .9: square += e[0]
    pose(bot, None, FOLD, .8)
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
    bot.hand_to(h[0]-.02, h[1]+s*.08, h[2]+.12, .8, side=side)
    pose(bot, side, OVER, .7); pose(bot, side, OUT, .6); pose(bot, side, FOLD, .6)


def grab(bot, spot, up, side, d):
    s = 1 if side == "left" else -1
    pose(bot, side, OUT, .6); pose(bot, side, OVER, 1.); grip(bot, side, -.2)
    d = look(bot, spot, up, d["table"], None, .15) or d
    g = plan(d, side); G = g["g"]; q = g["q"]; note(bot, "plan", side, g["kind"], "at", r3(G), "R", round(g["R"], 3), "f", r3(g["f"]), "widths", [r3(x[:2]) for x in d["slices"]])
    r = Reach(bot, side, g); a = r.to(G-q*.12+[0, 0, .08] if g["kind"] == "side" else G+[0, 0, .15], 1.4, .03, 1, straight=False)
    if g["kind"] == "side":
        h = np.array(bot.hand(side)); d1 = look(bot, spot, up, d["table"], lambda P: ((P-h)@q > .05) & (((P-h)@g["f"] > -.01) | ((P-h)@q > .11)), .13, 1)
        if d1 and abs(d1["height"]-d["height"]) < .03:
            G1 = plan(d1, side)["g"]; note(bot, "moved", r3(G1-G))
            if np.abs(G1-G).max() < .05: G = G1
    b = r.to(G-q*.10 if g["kind"] == "side" else G+[0, 0, .08], .8, .01, 3)
    if max(map(abs, b)) > .035: note(bot, "my hand does not get there", a, b); return False
    free = np.array(bot.fingers(side)["force"]); e = r.to(G, 1.1); push = r3(np.array(bot.fingers(side)["force"])-free); p1 = bot.hand(side)
    note(bot, "errors", a, b, e, "touch", push, "hand", r3(p1))
    f = close(bot, side, r, g, G)
    if not f["holding"]: return False
    h = np.array(bot.hand(side)); r.to(h+[0, 0, .04], 1.); r.to(h+[-.01, 0, .13], 1.2)
    f = bot.fingers(side); note(bot, "lifted", r3(f["position"]), r3(f["force"]), f["holding"]); return bool(f["holding"])


def close(bot, side, r, g, G):
    """slowly; the side that touches first tells me where the thing is not in the middle, and my hand goes there, not the thing"""
    G = np.array(G, float); flat = np.array([g["f"][0], g["f"][1], 0]); shifts = 0
    for v in (.2, .35, .45, .55, .65, .8, 1., 1.1):
        grip(bot, side, v); bot.wait(.25); f = bot.fingers(side); F = np.abs(f["force"]); thumb, fingers = F[:3].max(), F[3:].max(); say = ""
        if v < .7 and shifts < 3 and max(thumb, fingers) > .75 and min(thumb, fingers) < .6:
            way = -1 if thumb > fingers else 1; G = G+flat*way*.01; shifts += 1; say = "shift %+d" % way; r.to(G, .4)
        elif v >= .65 and g["kind"] == "side": G = G+g["q"]*.005; r.to(G, .3); say = "palm follows"
        note(bot, "close", v, "thumb", r3(f["position"][:3]), r3(f["force"][:3]), "fingers", r3(f["position"][3:]), r3(f["force"][3:]), f["holding"], say)
    bot.wait(.2); return bot.fingers(side)


def to_chest(bot, side):
    s = 1 if side == "left" else -1; h = bot.hand(side)
    bot.hand_to(.30, s*.12, max(h[2], 1.05), 1.4, side=side, palm=(0, -s, 0), fingers=(1, 0, 0)); bot.stand(); bot.wait(.5)
