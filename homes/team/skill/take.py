"""Take a thing I pointed at: walk up, measure, choose hand and grip, close, feel, lift, hold before my chest."""
import math, traceback, numpy as np
from seeing import cloud, edge_angle, measure
from body import Body, Arm, Pair, ARM, FOLD, MIRROR, orient, WAIST
from tracking import Track, me, to_room, to_me, turn
from grips import plan, hand_at, Feel
import both
WIDE = .125                                                              # wider than this no hand of mine goes round
SPREAD = np.array([.4, .45, 1.1, -.5, 0, 0, 0])
REST = np.array([1.2, .25, 0, 0, 0, 0, 0]); SIZE = [0.]; EDGE = [.13]; LOW = [False]; FAR = [None]
LOG = []; START = [0.]
STAND = {"side": (.45, .12), "slanted": (.44, .15)}                      # where the thing should be: ahead of me, to the side of the hand


def clock(bot): return float(bot.where()["seconds"])-START[0]
def note(bot, *x): LOG.append((round(clock(bot), 1), *x))
def r3(v): return [round(float(x), 3) for x in v]


def take(bot, ahead, left, up):
    LOG.clear(); SIZE[0] = 0.; LOW[0] = False; START[0] = float(bot.where()["seconds"])
    try: habit(bot, ahead, left, up)
    except Exception: note(bot, "ERROR", traceback.format_exc()[-900:])
    finally:
        for x in LOG: bot.note(x)


def fold(bot, sec=.8): bot.arms(left=list(FOLD), right=[float(x) for x in FOLD*MIRROR]); bot.hands(0, 0); bot.wait(sec)


def low(bot):
    """hands low beside my hips: I step exactly, I knock nothing over and I see the whole thing"""
    if LOW[0]: return
    LOW[0] = True; p = REST; bot.hands(0, 0); bot.arms(left=list(SPREAD), right=[float(x) for x in SPREAD*MIRROR]); bot.wait(.4)     # around the edge of the table, not through it
    bot.arms(left=list(p), right=[float(x) for x in p*MIRROR]); bot.wait(.1)      # the rest of the way they sink while I step


class Spot:
    """the thing's place in the room, so that I find it again after walking"""
    def __init__(s, bot, p): s.bot = bot; s.put(p)
    def put(s, p): s.xy = to_room(me(s.bot), np.array(p[:2], float))
    def now(s): return to_me(me(s.bot), s.xy)


def not_me(bot):
    H = [np.array(bot.hand(a), float) for a in ("left", "right")]

    def keep(P):
        k = P[:, 0] > .17
        for h in H:
            for back in (0, .08, .16): k &= np.linalg.norm(P-(h-[back, 0, 0]), axis=1) > .12
        return k
    return keep


def look(bot, spot, up, reach=.20):
    for _ in range(4):
        p = spot.now(); bot.gaze_at(float(p[0]), float(p[1]), up-.03); bot.wait(.25); d = measure(bot, p, up, None, not_me(bot), reach)
        if d: spot.put(d["mid"]); note(bot, "see", r3(d["mid"]), dict((a, round(b, 3)) for a, b in d.items() if isinstance(b, float)), "ball", d.get("ball") and r3(d["ball"]), [r3(x[:2]) for x in d["slices"]]); return d
        reach += .08
    note(bot, "I do not see it"); return None


def judge(bot, d):
    """for each hand: grip and posture here where I stand.  -> best (cost, side, grip, joints, miss, room)"""
    b = Body(bot); out = []
    edge = d["mid"][0]-EDGE[0]
    for side in ("left", "right"):
        s = 1 if side == "left" else -1; best = None
        if s*d["mid"][1] < -.08: continue
        for twist in (None, 30., 55.):
            g = plan(d, side, twist)
            if best and abs(g["yaw"]-best[1]["yaw"]) < 1: continue
            for roll in (.42, .8, 1.15):
                arm = Arm(b, side); arm.natural(roll); q, e, room = arm.plan(g["g"], g["f"], g["q"]); high = arm.clearance(q, edge, d["table"])
                c = 100*max(0, e-.004)+4*max(0, .25-room)+25*max(0, .075-high)+abs(q[12])+abs(q[14])+.1*(roll-.42)+.004*max(0, abs(g["yaw"]-10)-15)
                if best is None or c < best[0]: best = (c, g, q, e, room, high)
        _, g, q, e, room, high = best; arm = Arm(b, side); arm.nom = q[arm.ids]
        _, e2, room2 = arm.plan(g["g"]-g["into"]*g["far"], g["f"], g["q"], q[WAIST]); e, room = max(e, e2), min(room, room2); g["high"] = high      # I must also reach the place beside it, where I start from
        cost = 25*max(0, .06-high)+100*max(0, e-.004)+max(0, .25-room)*4+abs(q[12])+abs(q[14])+8*max(0, .03-s*d["mid"][1])+3*max(0, d["mid"][0]-.50)+8*max(0, s*d["mid"][1]-.18)+16*max(0, .36-d["mid"][0])+20*max(0, g["W"]-.10); out.append((cost, side, g, q, e, room))
    return min(out, key=lambda x: x[0])


def come(bot, spot, up, square):
    """stand so that one hand reaches the thing in a natural posture"""
    d = None; last = None
    for k in range(4):
        d = look(bot, spot, up)
        if not d: return None, None
        size = max(d["wide"], d["height"])
        if size < .6*SIZE[0]: note(bot, "it cannot have shrunk to", round(size, 3), "from", round(SIZE[0], 3)); bot.step_to(-.10, 0, 0); continue
        SIZE[0] = max(SIZE[0], size)
        a = math.remainder(square-me(bot)[2], 2*math.pi); x, y = d["mid"]; c, n = math.cos(a), math.sin(a)
        if x < .62:
            j = judge(bot, d); note(bot, "from here", j[1], j[2]["kind"], "cost %.2f miss %.3f room %.2f forearm over table %.3f waist %s arm %s" % (j[0], j[4], j[5], j[2]["high"], r3(j[3][WAIST]), r3(j[3][Arm(Body(bot), j[1]).ids])))
            if (j[0] < .65 and abs(a) < .45) or (k == 3 and j[4] < .01): return d, j
            side, kind = j[1], j[2]["kind"]
        else: side = "left" if y*c-x*n > 0 else "right"; kind = plan(d, side)["kind"]
        if last and math.dist(last, (x, y)) < .03 and x < .55 and j[4] < .010 and j[5] > .1: return d, j      # steps change nothing here
        last = (x, y); low(bot)
        A, L = STAND[kind]; L *= 1 if side == "left" else -1
        go = (float(x-(A*c-L*n)), float(y-(A*n+L*c)), math.degrees(a) if abs(a) > .09 else 0.); bot.step_to(*go); note(bot, "stepped", r3(go))
    return None, None


def come_both(bot, spot, up, square):
    """stand square to two opposite sides of it, the thing in front of my middle.  -> d, choice of both.choose"""
    last = None
    for k in range(5):
        d = look(bot, spot, up, .26)
        if not d: return None, None
        size = max(d["wide"], d["height"])
        if size < .6*SIZE[0] and k < 3: note(bot, "it cannot have shrunk to", round(size, 3), "from", round(SIZE[0], 3)); bot.step_to(-.10, 0, 0); continue
        SIZE[0] = max(SIZE[0], size); x, y = d["mid"]; ch = None; d["edge"] = x-EDGE[0]      # how far ahead of me the table begins
        if FAR[0] is not None:                                           # near by I do not see its lower half: join what I saw from far
            F = to_me(me(bot, 30), FAR[0]); off = np.median(F[:, :2], 0)-np.median(d["points"][:, :2], 0); note(bot, "far look joined, middles differ", r3(off))
            if np.hypot(*off) < .12: d["points"] = np.r_[d["points"], F]
        if x < .66:
            ch = both.choose(Body(bot), d); note(bot, "both from here: cost %.2f" % ch[0], ch[1] and ch[1]["why"])
        A, L, a = both.stand(d); a = math.radians(a); far = math.remainder(square-me(bot)[2], 2*math.pi); a = min(max(a, far-.75), far+.75); A = max(A, EDGE[0]/math.cos(a-far)+.18)
        if ch and ch[1] is not None and ((ch[0] < .65 and (abs(a) < .12 or k >= 2)) or (k >= 3 and ch[0] < 1.5)): return d, ch      # turned to its sides first: else one arm must reach too far
        if k == 4: break
        low(bot)
        if last and math.dist(last, (x, y)) < .03 and abs(a) < .09 and ch and ch[1] is not None and ch[0] < 3: return d, ch      # steps change nothing here
        last = (x, y); c, n = math.cos(a), math.sin(a)
        go = (float(x-(A*c-L*n)), float(y-(A*n+L*c)), math.degrees(a) if abs(a) > .07 else 0.); bot.step_to(*go); note(bot, "stepped", r3(go))
    return None, None


def with_both(bot, spot, up, square, width):
    """-> (ok, word, width as I see it now)"""
    d, ch = come_both(bot, spot, up, square)
    if ch is None: bot.step_to(-.12, 0, 0); return False, "no place to stand for both hands", width
    low(bot); b = Body(bot); LOW[0] = False
    try: ok, word = both.take_between(bot, b, d, ch[1], note)
    except Exception: ok, word = False, "ERROR "+traceback.format_exc()[-800:]
    if not ok: FAR[0] = None; low(bot)                                            # both.py has let go already
    return ok, word, d["narrow"]


def habit(bot, ahead, left, up):
    spot = Spot(bot, (ahead, left)); d = math.hypot(ahead, left); bot.gaze_at(ahead, left, up-.05); fold(bot, .1)      # my arms fold while I walk
    if d > 1.0: bot.go_to(ahead*(1-.72/d), left*(1-.72/d), near=.1, facing=math.degrees(math.atan2(left, ahead)))
    square = me(bot)[2]; d = look(bot, spot, up); FAR[0] = None
    if d:
        FAR[0] = to_room(me(bot, 30), d["points"])
        e = edge_angle(cloud(bot, 3, ("eyes",)), d["table"], d["mid"]); note(bot, "edge", e and r3(e))
        if e and abs(e[0]) < .9: square += e[0]; EDGE[0] = float(np.clip((d["mid"][0]-e[1])*math.cos(e[0]), .05, .35))      # how far behind the edge it stands
    side, ok = None, False; width = d["narrow"] if d else 0.
    for n in range(4):
        if n and clock(bot) > 42: break
        if width > WIDE or (n >= 2 and width > .09):                 # too wide for one hand, or one hand failed twice
            side = "both"; ok, word, width = with_both(bot, spot, up, square, width); note(bot, "TRY", n+1, "both", "holds" if ok else "failed: "+word)
            if ok: break
            continue
        d, j = come(bot, spot, up, square)
        if d and d["narrow"] > WIDE: width = d["narrow"]; continue   # near by I see it is wider than I thought
        if d: width = d["narrow"]
        if j is None: bot.step_to(-.12, 0, 0); continue
        side = j[1]; b = Body(bot); arm = Arm(b, side)
        try: ok, word = grab(bot, b, arm, d, j)
        except Exception: ok, word = False, "ERROR "+traceback.format_exc()[-700:]
        note(bot, "TRY", n+1, side, "holds" if ok else "failed: "+word)
        if ok: break
        FAR[0] = None; retreat(bot, b, arm)
    note(bot, "END", side, ok)


def retreat(bot, b, arm):
    """open, up and out, fold"""
    b.firm = [2, 2]; p, f, q = b.sense().hand(arm.side); h = np.array([0, 0, .12])-.05*np.array([q[0], q[1], 0])
    arm.servo(lambda: (p+[-.02, 0, .0]+h, f, q), 1., fing=np.array([0, -.3, 0, 0, 0, 0, 0]), extra=0)
    home = b.cmd.copy(); home[WAIST] = 0; home[arm.ids] = SPREAD if arm.sign > 0 else SPREAD*MIRROR; arm.corr = np.zeros(7); arm.swing(home, np.zeros(7), 1.2); low(bot)


def grab(bot, b, arm, d, j):
    _, side, g, posture, _, _ = j; s = arm.sign; t = d["table"]; mid = np.array([*d["mid"], t]); T = Track(bot, d["points"], d["mid"], t); o = g["g"]-mid; waist = posture[WAIST]; arm.nom = posture[arm.ids].copy()
    note(bot, "PLAN", side, g["kind"], g["why"], "grip at", r3(g["g"]), "yaw", g["yaw"], "pre %.2f tight %.2f" % (g["pre"], g["tight"])); count = [0]; watch = [True]

    def at(back):
        def f():
            count[0] += 1
            if watch[0] and count[0] % 2 == 0: watch.append(T.look(b.hand(side)))
            foot, a = T.now(); return foot+turn(o-g["into"]*back, a), turn(g["f"], a), turn(g["q"], a)
        return f
    pre = hand_at(g, g["pre"]); f20, p20 = orient(side, 15, 0, 60 if g["kind"] == "slanted" else 0)
    way, secs = [], []
    if LOW[0]: out = b.cmd.copy(); out[arm.ids] = SPREAD if s > 0 else SPREAD*MIRROR; way.append(out); secs.append(.5); LOW[0] = False      # from my hip outside round the table edge
    way.append(arm.plan(np.array([.20, s*(max(.29, s*mid[1]+g["far"]+.03) if g["kind"] == "side" else .29), t+(.20 if g["kind"] == "side" else max(.20, d["height"]+.15))]), f20, p20, waist)[0]); secs.append(.8)
    if g["kind"] == "side": over = g["g"]-g["into"]*(g["far"]+.02)+[0, 0, .04]
    else: over = g["g"]+[0, 0, .14]
    way.append(arm.plan(over, g["f"], g["q"], waist)[0]); secs.append(.7)
    other = "right" if side == "left" else "left"
    for x in way: x[ARM[other]] = SPREAD if s < 0 else SPREAD*MIRROR      # my other hand waits outside, above the table's edge, ready to help
    Pair(b, arm).path(way, {side: pre}, secs); note(bot, "hand over there")      # one flowing movement
    e = arm.servo(at(g["far"]), .6, tol=(.010, .008), extra=1.6, settle=2); note(bot, "beside, error", r3(e), "thing moved", r3(T.shift), "fit %.2f" % T.fit, T.seen, "seen %d of %d" % (sum(watch[1:]), len(watch)-1))
    if np.linalg.norm(e) > .035: note(bot, "trace mm + joints", arm.trace[-3:]); return False, "arm did not arrive"
    if T.seen < 40 and not any(watch[1:]): return False, "it is not where I saw it"      # never close my hand on something I do not see
    if np.hypot(*T.shift) > .06: return False, "it moved before I touched it"
    was = T.shift.copy(); pushed = lambda: bool(np.hypot(*(T.shift-was)) > .05)      # I push it before me: the hand is as deep as it gets, close
    arm.servo(at(.025), .9, extra=0, gain=.3, stop=pushed)
    e = arm.servo(at(.012 if g["kind"] == "slanted" else .015), .2, tol=(.009, .006), extra=1., gain=.25, stop=pushed); e1 = arm.servo(at(0), .5, tol=(.008, .006), extra=.6, gain=.25, stop=pushed)
    note(bot, "trace mm + joints", arm.trace)
    note(bot, "arrived", r3(e), r3(e1), "thing moved", r3(T.shift), "fit %.2f" % T.fit, T.seen, "torque", r3(b.torque(side)))
    where(bot, b, side, g, "before closing", t)
    i = 0 if side == "left" else 1; n = 7
    for k in range(1, n+1):                                          # half way softly, then firmly
        c = g["pre"]+(g["tight"]-g["pre"])*k/n; b.firm[i] = 2 if k <= 3 else 20; b.send(b.cmd, arm.hold(hand_at(g, c)), 10); b.sense()
        if k in (3, 5): note(bot, "close %.2f" % c, "angles", r3(b.fj[arm.k:arm.k+7]), "torque", r3(b.torque(side)))
    b.send(b.cmd, b.f, 25); b.sense(); note(bot, "closed", "angles", r3(b.fj[arm.k:arm.k+7]), "torque", r3(b.torque(side)), bot.fingers(side)["holding"]); where(bot, b, side, g, "closed", t)
    if g["risk"] >= .5 and feels(bot, b, side):                       # one hand is not enough: the other supports before I lift
        note(bot, "risk %.2f: other hand supports" % g["risk"]); arm.want = None
        if both.ready(bot, b, arm, g, d, note) and both.support(bot, b, arm, g, d, note):
            ok = both.carry(bot, b, g, note, up=.15); h = feels(bot, b, side); note(bot, "carried by both", ok, "grip", h)
            return bool(ok or h), "both lost it"
        Arm(b, other).swing(both.spread_q(b, (other,)), np.zeros(7), .8)       # it did not get there: out of the way, one hand alone
    P = to_room(me(bot, 30), b.hand(side)[0]); ft, q = g["f"], g["q"]; up = lambda z: (lambda: (to_me(me(bot), P)+[0, 0, z], ft, q))
    arm.want = None                                                  # from the posture I really have, no jerk
    arm.servo(up(.03), .4, extra=.1, gain=.25); h = feels(bot, b, side); note(bot, "lift .03 torque", r3(b.torque(side)), h, "risk %.2f" % g["risk"])
    if not h: where(bot, b, side, g, "lost", t); return False, "slipped at .03"
    F = Feel(b, side); say = [""]

    def slips():
        x, say[0] = F.slipping(); return x
    arm.servo(up(.15), .9, extra=.1, gain=.25, stop=slips); bad = F.n >= 2; h = feels(bot, b, side); note(bot, "lift .15", "slips" if bad else "steady", say[0], "torque", r3(b.torque(side)), h)
    if not h: where(bot, b, side, g, "lost", t); return False, "slipped at .15"
    if not bad:
        arm.nom = None; p = b.hand(side)[0]; chest = np.array([.30, s*.13, p[2]]); arm.servo(lambda: (chest, ft, q), 1.4, waist=np.zeros(3), extra=.6, gain=.25, stop=slips); bad = F.n >= 2
        h = feels(bot, b, side); note(bot, "chest", r3(b.hand(side)[0]), "slips" if bad else "steady", say[0], "torque", r3(b.torque(side)), h)
        if not bad: return h, "lost on the way to my chest"
    return help_me(bot, b, arm, g, d, bad)


def help_me(bot, b, arm, g, d, urgent):
    """my other hand comes to the thing that this one holds.  When it cannot, the first carries on alone"""
    side = arm.side; note(bot, "other hand, come", "at once" if urgent else "to support")
    try:
        if both.support(bot, b, arm, g, d, note, urgent=urgent):
            ok = bool(both.carry(bot, b, g, note)); note(bot, "carried by both", ok, "between", bot.between())
            if ok or bot.between() or feels(bot, b, side): return True, "both"
    except Exception: note(bot, "ERROR", traceback.format_exc()[-700:])
    h = feels(bot, b, side); note(bot, "other hand did not get it, alone:", h)
    if h and abs(b.cmd[WAIST[0]])+abs(b.cmd[WAIST[2]]) > .05:
        p, f, q = b.hand(side); arm.nom = None; arm.want = None; chest = np.array([.30, arm.sign*.13, p[2]]); arm.servo(lambda: (chest, f, q), 1.6, waist=np.zeros(3), extra=.4, gain=.25); h = feels(bot, b, side)
    return h, "it slipped and the other hand came too late"


def feels(bot, b, side): return bool(np.abs(b.sense().torque(side)).max() > .15 and bot.fingers(side)["holding"])


def where(bot, b, side, g, word, table):
    """where the thing is, seen from the middle of my grip: along the fingers, into the palm, up"""
    c, f, q = b.sense().hand(side); P = cloud(bot, 2, ("gaze", "chest")); X = P-c; n = np.cross(f, q); X = np.c_[X@f, X@q, X@n]; k = (np.linalg.norm(X, axis=1) < .12) & (P[:, 2] > table+.012) & (X[:, 1] > -.02); X = X[k]
    note(bot, word, len(X), "hand", r3(c), *([r3(np.percentile(X[:, i], [5, 50, 95])) for i in range(3)] if len(X) > 20 else []))
