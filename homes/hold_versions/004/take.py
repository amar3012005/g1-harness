"""Take a thing I pointed at: walk up, measure, choose hand and grip, close, feel, lift, hold before my chest."""
import math, numpy as np
from seeing import cloud, edge_angle, measure
REST = [1.2, .25, 0, 0, 0, 0, 0]                                      # hand low beside my hip, behind the table edge
UP = [1.2, .6, 0, -1., 0, 0, 0]; OUT = [.1, .7, .2, -1., 0, 0, 0]; OVER = [-1., .55, .25, -.6, 0, 0, 0]     # the way over the edge
MIRROR = np.array([1, -1, -1, 1, -1, 1, -1.])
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

    def put(s, p):
        w = s.bot.where(); c, n = math.cos(w["heading"]), math.sin(w["heading"]); s.xy = (w["x"]+p[0]*c-p[1]*n, w["y"]+p[0]*n+p[1]*c)

    def now(s):
        w = s.bot.where(); c, n = math.cos(w["heading"]), math.sin(w["heading"]); x, y = s.xy[0]-w["x"], s.xy[1]-w["y"]; return [x*c+y*n, -x*n+y*c]


def look(bot, spot, up, table=None, keep=None, reach=.22, tries=3):
    for _ in range(tries):
        d = measure(bot, spot.now(), up, table, keep, reach)
        if d:
            spot.put(d["mid"]); note(bot, "see", r3(d["mid"]), dict((a, round(b, 3)) for a, b in d.items() if isinstance(b, float))); return d
        bot.wait(.15); reach += .06
    note(bot, "I do not see it"); return None


def plan(d, side):
    """f: where fingers point, q: where the palm faces, g: where the middle of my grip goes"""
    s = 1 if side == "left" else -1; t, h = d["table"], d["height"]; mid = np.array(d["mid"])
    if h >= .07:                                                     # from the side, fingers around it
        z = max(.5*h, .048); R = .5*d["narrow"]
        if d["slices"]: sl = min(d["slices"], key=lambda x: abs(x[0]-z)); mid = np.array(sl[2]); R = .5*sl[1]
        y = -s*.15; f = np.array([math.cos(y), math.sin(y), 0]); q = np.array([s*f[1], -s*f[0], 0])
        return dict(kind="side", f=f, q=q, g=np.array([*mid, t+z])-q*max(-.012, R-PALM), R=R)
    a = d["angle"] if d["wide"] > 1.2*d["narrow"] else 0.             # from above, fingers across the narrow side
    a = min(max(a, -1.3), .3) if s > 0 else min(max(a, -.3), 1.3)
    f = np.array([math.cos(a), math.sin(a), -.5]); q = np.array([-.5*math.cos(a), -.5*math.sin(a), -1.])
    return dict(kind="top", f=f/np.linalg.norm(f), q=q/np.linalg.norm(q), g=np.array([*mid, t+max(.022, h-.032)]), R=.5*d["narrow"])


def to(bot, side, p, sec, g, tol=.01, more=2, **kw):
    """hand to p, then correct what my arm hangs behind"""
    p = np.array(p, float); fix = np.zeros(3); how = dict(palm=tuple(map(float, g["q"])), fingers=tuple(map(float, g["f"])), side=side); how.update(kw)
    for k in range(more+1):
        bot.hand_to(*map(float, p+fix), sec if k == 0 else .4, **how); e = p-np.array(bot.hand(side))
        if np.abs(e).max() < tol: break
        fix = np.clip(fix+.6*e, -.04, .04)
    return r3(e)


def grip(bot, side, v): bot.hands(*((v, .3) if side == "left" else (.3, v)))


def shift(bot, x, y, turn):
    """a step; when I stay behind by much I push with walking, for a short while"""
    a = bot.where(); bot.step_to(x, y, turn); b = bot.where(); c, n = math.cos(a["heading"]), math.sin(a["heading"])
    dx, dy = b["x"]-a["x"], b["y"]-a["y"]; gx, gy = x-(dx*c+dy*n), y-(-dx*n+dy*c); far = math.hypot(gx, gy)
    note(bot, "stepped", r3([x, y, turn]), "still to go", r3([gx, gy]))
    if far < .10: return
    h = b["heading"]-a["heading"]; gx, gy = gx*math.cos(h)+gy*math.sin(h), -gx*math.sin(h)+gy*math.cos(h); c, n = math.cos(b["heading"]), math.sin(b["heading"])
    v = .22; ux, uy = gx/far, gy/far; got = 0.
    for k in range(25):
        f = bot.feel(); w = bot.where(); got = (w["x"]-b["x"])*(c*ux-n*uy)+(w["y"]-b["y"])*(n*ux+c*uy)
        if got > far-.06 or abs(f["lean_ahead_deg"]) > 9 or abs(f["lean_left_deg"]) > 9: break
        if got < .02*k: v = min(.6, v+.03)
        bot.walk(v*ux, v*uy, 0); bot.wait(.12)
    bot.stand(); bot.wait(.4); note(bot, "pushed", round(got, 2), "of", round(far, 2))


def come(bot, spot, up, side, square):
    """stand square to the table so that the thing is well within reach of that hand"""
    s = 1 if side == "left" else -1; d = None
    for k in range(5):
        d = look(bot, spot, up)
        if not d: return None
        x, y = d["mid"]; a = square-bot.where()["heading"]
        if .28 < x < .43 and .07 < s*y < .26 and abs(a) < .35: return d
        c, n = math.cos(a), math.sin(a); A, L = .36, s*.16
        shift(bot, x-(A*c-L*n), y-(A*n+L*c), math.degrees(a) if abs(a) > .09 else 0)
    return d


def take(bot, ahead, left, up):
    LOG.clear()
    try: habit(bot, ahead, left, up)
    finally:
        for x in LOG: bot.note(x)


def habit(bot, ahead, left, up):
    spot = Spot(bot, (ahead, left)); d = math.hypot(ahead, left); pose(bot, None, REST, .1)
    if d > 1.0: bot.go_to(ahead*(1-.75/d), left*(1-.75/d), near=.1, facing=math.degrees(math.atan2(left, ahead)))
    side = None; ok = False; square = 0.
    for n in range(4):
        if bot.where()["seconds"] > 70: break
        if side is None:
            d = look(bot, spot, up)
            if d is None: shift(bot, -.15, 0, 0); continue
            e = edge_angle(cloud(bot, 3), d["table"], d["mid"]); a = e[0] if e and abs(e[0]) < .9 else 0.; square = bot.where()["heading"]+a; note(bot, "edge", e and r3(e))
            side = "left" if d["mid"][1]*math.cos(a)-d["mid"][0]*math.sin(a) > 0 else "right"
            if d["height"] < .07 and d["wide"] > 1.2*d["narrow"]: side = "left" if d["angle"]-a < 0 else "right"
        d = come(bot, spot, up, side, square)
        if d is None: shift(bot, -.12, 0, 0); continue
        ok = grab(bot, spot, up, side, d)
        if ok: break
        note(bot, "try", n+1, "failed"); retreat(bot, side)
        if n % 2: side = "right" if side == "left" else "left"
    if ok: to_chest(bot, side)
    note(bot, "END", side, ok, bool(side and bot.fingers(side)["holding"]))


def retreat(bot, side):
    s = 1 if side == "left" else -1; grip(bot, side, -.2); h = bot.hand(side); bot.wait(.3)
    bot.hand_to(h[0]-.02, h[1]+s*.08, h[2]+.12, .8, side=side)
    pose(bot, side, OVER, .7); pose(bot, side, OUT, .6); pose(bot, side, UP, .5); pose(bot, side, REST, .5)


def touch(bot, side):
    """how hard anything presses against my fingers and thumb"""
    return np.array(bot.fingers(side)["force"], float)


def grab(bot, spot, up, side, d):
    s = 1 if side == "left" else -1
    pose(bot, side, UP, .6); pose(bot, side, OUT, .6); pose(bot, side, OVER, .9); grip(bot, side, -.2)
    d0 = d; d = look(bot, spot, up, d["table"], lambda P: s*(P[:, 1]-d0["mid"][1]) < .5*d0["wide"]+.03, .13) or d
    g = plan(d, side); G = g["g"]; q = g["q"]; note(bot, "plan", side, g["kind"], "at", r3(G), "R", round(g["R"], 3), "widths", [r3(x[:2]) for x in d["slices"]])
    if g["kind"] == "side": way = [G-q*.11+[0, 0, .10], G-q*.09]
    else: way = [G+[0, 0, .15], G+[0, 0, .08]]
    a = to(bot, side, way[0], 1.4, g, .025, 2, straight=False); b = to(bot, side, way[1], .8, g, .015, 2)
    if max(map(abs, b)) > .05: note(bot, "my hand does not get there", a, b); return False
    d1 = look(bot, spot, up, d["table"], lambda P: s*(P[:, 1]-d["mid"][1]) < .5*d["wide"]+.02, .13, 1)
    if d1 and abs(d1["height"]-d["height"]) < .03:
        G1 = plan(d1, side)["g"]; note(bot, "moved", r3(G1-G))
        if np.abs(G1-G).max() < .05: G = G1
    free = touch(bot, side)
    c = to(bot, side, G-q*.03 if g["kind"] == "side" else G+[0, 0, .03], .7, g, .012, 1); e = to(bot, side, G, .7, g, .008, 3); feels = [r3(touch(bot, side)-free)]
    if g["kind"] == "side":                                          # the palm goes on until it touches
        for k in range(3):
            if np.abs(touch(bot, side)-free).max() > .15: break
            G = G+q*.01; e = to(bot, side, G, .4, g, .01, 1); feels.append(r3(touch(bot, side)-free))
    note(bot, "errors", a, b, c, e, "touch", feels)
    for v in (.2, .45, .7, .9):
        grip(bot, side, v); bot.wait(.3); f = bot.fingers(side); note(bot, "close", v, r3(f["position"]), r3(f["force"]), f["holding"])
    if not f["holding"]: return False
    h = np.array(bot.hand(side)); to(bot, side, h+[0, 0, .05], .8, g, .02, 0); to(bot, side, h+[-.02, 0, .13], .8, g, .02, 0)
    f = bot.fingers(side); note(bot, "lifted", r3(f["position"]), r3(f["force"]), f["holding"]); return bool(f["holding"])


def to_chest(bot, side):
    s = 1 if side == "left" else -1; h = bot.hand(side)
    bot.hand_to(.30, s*.12, max(h[2], 1.05), 1.4, side=side, palm=(0, -s, 0), fingers=(1, 0, 0)); bot.stand(); bot.wait(.5)
