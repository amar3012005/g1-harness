"""Take a thing I pointed at: walk up, measure, choose hand and grip, close, feel, lift, hold before my chest."""
import math, numpy as np
from seeing import cloud, edge_angle, measure
FOLD = [.5, .2, 0, -1., 0, 0, 0]; OUT = [.1, .7, .2, -1., 0, 0, 0]; OVER = [-1., .55, .25, -.6, 0, 0, 0]
MIRROR = np.array([1, -1, -1, 1, -1, 1, -1.])


def r3(v): return [round(float(x), 3) for x in v]


def both(bot, pose, sec, side=None, other=None):
    """one pose for both arms, mirrored; or `side` in pose and the other arm in `other`"""
    L = pose if side in (None, "left") else other; R = pose if side in (None, "right") else other
    bot.arms(left=list(L), right=[float(x) for x in np.array(R)*MIRROR]); bot.wait(sec)


class Spot:
    """the thing's place in the room, so that I find it again after walking"""
    def __init__(s, bot, p): s.bot = bot; s.put(p)

    def put(s, p):
        w = s.bot.where(); c, n = math.cos(w["heading"]), math.sin(w["heading"]); s.xy = (w["x"]+p[0]*c-p[1]*n, w["y"]+p[0]*n+p[1]*c)

    def now(s):
        w = s.bot.where(); c, n = math.cos(w["heading"]), math.sin(w["heading"]); x, y = s.xy[0]-w["x"], s.xy[1]-w["y"]; return [x*c+y*n, -x*n+y*c]


def look(bot, spot, up, table=None, keep=None, reach=.22):
    for _ in range(3):
        d = measure(bot, spot.now(), up, table, keep, reach)
        if d:
            spot.put(d["mid"]); n = dict((a, round(b, 3)) for a, b in d.items() if isinstance(b, float)); bot.note(("see", r3(d["mid"]), n)); return d
        bot.wait(.15); reach += .08
    bot.note("I do not see it"); return None


def plan(d, side):
    """f: where fingers point, q: where the palm faces, g: where the middle of my grip goes"""
    s = 1 if side == "left" else -1; t, h = d["table"], d["height"]; mid = np.array(d["mid"])
    if h >= .07:                                                     # from the side, fingers around it
        z = max(.5*h, .048); R = .5*d["narrow"]
        if d["slices"]: sl = min(d["slices"], key=lambda x: abs(x[0]-z)); mid = np.array(sl[2]); R = .5*sl[1]
        y = -s*.15; f = np.array([math.cos(y), math.sin(y), 0]); q = np.array([s*f[1], -s*f[0], 0])
        return dict(kind="side", f=f, q=q, g=np.array([*mid, t+z])-q*max(-.004, R-.036), R=R)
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
        fix = np.clip(fix+.7*e, -.04, .04)
    return r3(e)


def grip(bot, side, v): bot.hands(*((v, .3) if side == "left" else (.3, v)))


def come(bot, spot, up, side, folded):
    """stand so that the thing is well within reach of that hand"""
    s = 1 if side == "left" else -1; d = None
    for k in range(7):
        d = look(bot, spot, up)
        if not d: return None, folded
        x, y = d["mid"]
        if folded and .30 < x < .45 and .06 < s*y < .27: return d, True
        if not folded and x < .85: both(bot, FOLD, .9); folded = True
        e = edge_angle(cloud(bot, 3), d["table"], d["mid"]); a = e[0] if e and abs(e[0]) < .9 and x > .5 else 0.
        c, n = math.cos(a), math.sin(a); A, L = .385, s*.16
        bot.note(("step from", r3([x, y]), "edge", e and r3(e)))
        bot.step_to(x-(A*c-L*n), y-(A*n+L*c), math.degrees(a) if abs(a) > .09 else 0)
    return d, folded


def take(bot, ahead, left, up):
    spot = Spot(bot, (ahead, left)); d = math.hypot(ahead, left)
    if d > 1.0: bot.go_to(ahead*(1-.75/d), left*(1-.75/d), near=.1, facing=math.degrees(math.atan2(left, ahead)))
    side = None; folded = False; ok = False
    for n in range(5):
        if side is None:
            d = look(bot, spot, up)
            if d is None: bot.step_to(-.15, 0, 0); continue
            e = edge_angle(cloud(bot, 3), d["table"], d["mid"]); a = e[0] if e else 0.
            side = "left" if d["mid"][1]*math.cos(a)-d["mid"][0]*math.sin(a) > 0 else "right"
            if d["height"] < .07 and d["wide"] > 1.2*d["narrow"]: side = "left" if d["angle"]-a < 0 else "right"
        d, folded = come(bot, spot, up, side, folded)
        if d is None: folded = True; bot.step_to(-.12, 0, 0); continue
        ok = grab(bot, spot, up, side, d)
        if ok: break
        bot.note(("try", n+1, "failed")); retreat(bot, side)
        if n % 2: side = "right" if side == "left" else "left"
    if ok: to_chest(bot, side)
    bot.note(("END", side, ok, bool(side and bot.fingers(side)["holding"])))


def retreat(bot, side):
    s = 1 if side == "left" else -1; grip(bot, side, -.2); h = bot.hand(side); bot.wait(.3)
    bot.hand_to(h[0]-.02, h[1]+s*.08, h[2]+.12, .8, side=side)
    both(bot, OVER, .8, side, FOLD); both(bot, OUT, .7, side, FOLD); both(bot, FOLD, .7)


def grab(bot, spot, up, side, d):
    s = 1 if side == "left" else -1
    both(bot, OUT, .6, side, FOLD); both(bot, OVER, 1., side, FOLD); grip(bot, side, -.2)
    d0 = d; d = look(bot, spot, up, d["table"], lambda P: s*(P[:, 1]-d0["mid"][1]) < .5*d0["wide"]+.03, .13) or d
    g = plan(d, side); G = g["g"]; q = g["q"]; bot.note(("plan", side, g["kind"], "at", r3(G), "R", round(g["R"], 3)))
    if g["kind"] == "side": way = [G-q*.10+[0, 0, .10], G-q*.085, G-q*.03]
    else: way = [G+[0, 0, .15], G+[0, 0, .08], G+[0, 0, .03]]
    a = to(bot, side, way[0], 1.5, g, .02, 1, straight=False); b = to(bot, side, way[1], .8, g, .012)
    c = to(bot, side, way[2], .7, g, .01); e = to(bot, side, G, .7, g, .008, 3); bot.note(("errors", a, b, c, e))
    for v in (.2, .45, .7, .9): grip(bot, side, v); bot.wait(.3)
    f = bot.fingers(side); bot.note(("closed", r3(f["position"]), r3(f["force"]), f["holding"], "hand", r3(bot.hand(side))))
    if not f["holding"]: return False
    h = np.array(bot.hand(side)); to(bot, side, h+[0, 0, .05], .8, g, .02, 0); to(bot, side, h+[-.02, 0, .13], .8, g, .02, 0)
    f = bot.fingers(side); bot.note(("lifted", r3(f["position"]), r3(f["force"]), f["holding"])); return bool(f["holding"])


def to_chest(bot, side):
    s = 1 if side == "left" else -1; h = bot.hand(side)
    bot.hand_to(.30, s*.12, max(h[2], 1.05), 1.4, side=side, palm=(0, -s, 0), fingers=(1, 0, 0)); bot.stand(); bot.wait(.5)
