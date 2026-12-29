"""Take a thing I pointed at: walk up, measure, choose hand and grip, close, feel, lift, hold before my chest."""
import math, traceback, numpy as np
from seeing import cloud, edge_angle, measure
from body import Body, Arm, FOLD, MIRROR, orient, unit, WAIST
from tracking import Track, me, walk_to, to_room, to_me, turn
from grips import plan, hand_at
from both import carry, skin, from_here, keep_in_room, let_go, shape, wide, UP
SPREAD = REST = UP; SIZE = [0.]; EDGE = [.13]; SHAPE = [None]; FRONT = [None]; LOW = [False]; KEEP = [None]; OPEN = [None]
RING = [False]; LOG = [];START = [0.]; SLIPPED = [False]                              # it slipped out of one hand and is not slim: next time both
STAND = {"side": (.43, .13), "slanted": (.43, .13)}                      # where the thing should be: ahead of me, to the side of the hand


def clock(bot): return float(bot.where()["seconds"])-START[0]
def note(bot, *x): LOG.append((round(clock(bot), 1), *x))
def r3(v): return [round(float(x), 3) for x in v]


def take(bot, ahead, left, up):
    LOG.clear(); SLIPPED[0] = False; SIZE[0] = 0.; SHAPE[0] = FRONT[0] = KEEP[0] = OPEN[0] = None; EDGE[0] = .13; LOW[0] = False; START[0] = float(bot.where()["seconds"])
    try: habit(bot, ahead, left, up)
    except Exception: note(bot, "ERROR", traceback.format_exc()[-900:])
    finally:
        text = " ## ".join(str(x)[:900] for x in LOG).replace("'", "")
        for i in range(max(0, len(text)-11600), len(text), 290): bot.note(text[i:i+290])      # only my last 40 notes are kept, 300 letters of each


def ready(bot):
    """elbows behind me, hands at my shoulders: from there they come down onto the table from above.  From my hips they hit its edge from below and push me away"""
    LOW[0] = True; bot.hands(0, 0); q = REST if OPEN[0] is None else OPEN[0]; bot.arms(left=[float(x) for x in q], right=[float(x) for x in q*MIRROR])


def open_arms(bot, d):
    """something big and tall: I walk up with my hands wide apart, else they push it away before I arrive"""
    b = Body(bot); a = Arm(b, "left"); a.natural(.95); half = .5*max(d["wide"], d["left"]-d["right"]); best = None
    for y in (half+.20, half+.15):
        for pitch in (-45, 0):
            q, e, room = a.plan(np.array([.20, y, d["table"]+.24]), *orient("left", pitch, 0, 0), np.zeros(3))
            if best is None or e < best[1]: best = (q[a.ids].copy(), e, y)
    note(bot, "I open my arms", "beside %.2f miss %.3f" % (best[2], best[1]), r3(best[0]))
    if best[1] < .04: OPEN[0] = best[0]; ready(bot)


def go_there(bot, go, a):
    """a: direction square to the table edge.  Never closer to the edge than my legs allow"""
    x, y, deg = go; c, n = math.cos(a), math.sin(a)
    if FRONT[0] is not None:
        p = to_me(me(bot), FRONT[0]); room = float(p[0]*c+p[1]*n)-.145; f = x*c+y*n
        if f > room: note(bot, "the table is in my way: forward", round(room, 2), "instead of", round(f, 2)); x, y = x-(f-room)*c, y-(f-room)*n
    if math.hypot(x, y) > .03 or abs(deg) > 8: walk_to(bot, x, y, deg, lambda *x: note(bot, *x))


def low(bot):
    """hands low beside my hips: I step exactly, I knock nothing over and I see the whole thing"""
    if LOW[0]: return
    ready(bot); bot.wait(.6)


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
        if d and max(d["wide"], d["left"]-d["right"]) > .19: d = measure(bot, d["mid"], up, d["table"], not_me(bot), .36) or d      # a big thing: look at all of it
        if d: spot.put(d["mid"]); note(bot, "see", r3(d["mid"]), "t %.3f h %.3f narrow %.3f wide %.3f angle %.2f guess %s n %d" % (d["table"], d["height"], d["narrow"], d["wide"], d["angle"], d["guess"], d["n"]), "ball", d.get("ball") and r3(d["ball"]), "slices", [round(100*x[1], 1) for x in d["slices"]]); return d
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
                c = 100*max(0, e-.004)+4*max(0, .25-room)+25*max(0, .11-high)+abs(q[12])+abs(q[14])+.1*(roll-.42)+.004*max(0, abs(g["yaw"]-10)-15)
                if best is None or c < best[0]: best = (c, g, q, e, room, high)
        _, g, q, e, room, high = best; arm = Arm(b, side); arm.nom = q[arm.ids]
        start = g["g"]-g["into"]*g["far"]+[.045 if g["kind"] == "side" else 0., 0, 0]; _, e2, room2 = arm.plan(start, g["f"], g["q"], q[WAIST])
        if max(e, e2) > .006:                                        # the same waist must serve both places
            own = arm.nom; tries = [q[WAIST]+[-s*.25, 0, .10], q[WAIST]+[-s*.4, 0, .2], q[WAIST]+[0, 0, .12], arm.plan(start, g["f"], g["q"])[0][WAIST], q[WAIST]+[0, 0, .25], q[WAIST]+[s*.25, 0, .15], q[WAIST]+[-s*.25, 0, .15]]
            for w in tries:
                arm.nom = own; q3, e3, r3_ = arm.plan(g["g"], g["f"], g["q"], w); _, e4, r4 = arm.plan(start, g["f"], g["q"], w)
                if max(e3, e4) < max(e, e2): q, e, e2, room, room2, high = q3, e3, e4, r3_, r4, arm.clearance(q3, edge, d["table"])
                if max(e, e2) < .006: break
        e, room = max(e, e2), min(room, room2); g["high"] = high     # I must also reach the place beside it, where I start from
        cost = 25*max(0, (.11 if g["kind"] == "side" else .085)-high)+100*max(0, e-.004)+max(0, .25-room)*4+.4*abs(q[12])+.4*abs(q[14])+8*max(0, .03-s*d["mid"][1])+3*max(0, d["mid"][0]-.50)+8*max(0, s*d["mid"][1]-.18)+16*max(0, .36-d["mid"][0])+20*max(0, g["W"]-.10); out.append((cost, side, g, q, e, room))
    return min(out, key=lambda x: x[0])


def come(bot, spot, up, square, again=0):
    """stand so that one hand reaches the thing in a natural posture"""
    d = None; last = None
    for k in range(4):
        d = look(bot, spot, up)
        if not d: return None, None
        size = max(d["wide"], d["height"])
        if size < .6*SIZE[0]: note(bot, "it cannot have shrunk to", round(size, 3), "from", round(SIZE[0], 3)); SIZE[0] *= .8; bot.small_step(-.06, 0, 0); continue
        SIZE[0] = max(SIZE[0], size)
        a = math.remainder(square-me(bot)[2], 2*math.pi); x, y = d["mid"]; c, n = math.cos(a), math.sin(a)
        if again and FRONT[0] is not None: p = to_me(me(bot, 40), FRONT[0]); EDGE[0] = float(np.clip((x-p[0])*c+(y-p[1])*n, .05, .45))      # it may stand elsewhere on the table now
        if SHAPE[0] or (SLIPPED[0] and d["height"] > .055) or wide(d, min(plan(d, s)["W"] for s, i in (("left", 1), ("right", -1)) if i*y > -.08)):     # for both my hands: straight before me
            w = me(bot, 40)
            if x > .6 or not SHAPE[0]: SHAPE[0] = keep_in_room(shape(d), w)      # from afar I see its walls; close by I look down past its widest place
            m = from_here(SHAPE[0], w); o = KEEP[0]
            if o and x < .6 and m["W"] < .7*min(o["W"], o["deep"]):  # close by I see only a piece of it: its measures from before are better
                note(bot, "I see only a piece, W", round(m["W"], 3), "it was", round(o["W"], 3)); c1 = to_room(w, np.array([x, y])); SHAPE[0] = dict(o, centre=c1, room=np.asarray(o["room"])+c1-np.asarray(o["centre"])); m = from_here(SHAPE[0], w)
            off = math.dist(m["c"], (x, y))
            if off > (.07 if m["square"] else .04):                  # it stands elsewhere now
                note(bot, "it moved", round(off, 3)); SHAPE[0] = keep_in_room(shape(d), w) if m["square"] else dict(SHAPE[0], centre=to_room(w, np.array([x, y]))); m = from_here(SHAPE[0], w)
            if m["square"] and x < .6:                               # I may have turned it a little while walking up
                new = shape(d); old = (m["W"], m["deep"])
                if new["square"] and abs(new["a"]-m["a"]) > .06 and min(abs(new["W"]-old[0]), abs(new["W"]-old[1])) < .03 and (abs(new["W"]-old[0]) < .03 or abs(new["a"]-m["a"]) > .7 or abs(old[0]-old[1]) < .04):
                    note(bot, "it stands turned", round(new["a"], 2), "not", round(m["a"], 2)); SHAPE[0] = keep_in_room(new, w); m = from_here(SHAPE[0], w)
            p = m["h"]*m["x"]+m["v"]*m["y"]; note(bot, "for both hands", "W %.3f square %s" % (m["W"], m["square"]), m["fits"], "place", r3(p), "middle", r3(m["c"]), "turn %.2f" % m["a"])
            more = .05 if k > 1 else 0.; X, Y = m["x"], m["y"]
            if m["square"] and abs(m["a"]) < .40+3*more and .28-more < X < (.45, .47, .55, .62)[k] and abs(Y) < (.11, .115, .14, .18)[k]: return d, "both"      # before its front face, my waist turned to it
            if not m["square"] and abs(a) < .35 and .28-more < p[0] < (.43, .46, .55, .62)[k] and abs(p[1]) < .15+more: return d, "both"      # a round thing I face by turning my waist
            if m["square"] and x < .6 and abs(m["a"]) < .45 and abs(Y) > .11:      # beside its middle one arm is stretched and one folded: every such grip slipped.  walk_to thinks 10 cm aside are good enough and my shortest side step is 17 cm
                low(bot); r = bot.small_step(float(np.clip(X-.42, 0., .05)), float(math.copysign(np.clip(abs(Y), .17, .30), Y)), 0.); note(bot, "a real step along its face, it was beside by", round(Y, 3), str(r)[:110]); continue
            low(bot); th = m["a"]-a if m["square"] else 0.; h, v = (m["h"], m["v"]) if m["square"] else (np.array([c, n]), np.array([-n, c]))      # th: how far it stands turned on the table
            need = 0. if FRONT[0] is None else float((p-to_me(w, FRONT[0]))@np.array([c, n]))+.15    # so far from it, square to the edge, the table lets me stand
            near = float(np.clip(.5*m["deep"]+.30, .38, .43)) if d["height"] > .16 else .38      # a tall thing: my raised hands must not push its front
            A = float(np.clip(need/max(.3, math.cos(th)), near, .43)); lack = need-A*math.cos(th)
            dy = float(np.clip(-lack/math.sin(th), 0., 0.)) if lack > .01 and abs(th) > .2 else 0.      # its side nearer to the edge: I stand a little beside its middle
            to = p-A*h-dy*v; face = a+th-float(np.clip(th, -.15, .15)); note(bot, "I go to", r3(to), "turn %.2f" % face, "distance %.2f beside %.2f" % (A, dy))      # my waist turns the first 26 degrees, my feet the rest
            go_there(bot, (float(to[0]), float(to[1]), math.degrees(face) if abs(face) > .09 else 0.), a); continue
        if x < .62:
            j = judge(bot, d); note(bot, "from here", j[1], j[2]["kind"], "cost %.2f miss %.3f room %.2f forearm over table %.3f waist %s arm %s" % (j[0], j[4], j[5], j[2]["high"], r3(j[3][WAIST]), r3(j[3][Arm(Body(bot), j[1]).ids])))
            if (j[0] < (.65 if k == 0 else .85) and abs(a) < .45) or (k == 3 and j[4] < .01): return d, j
            side, kind = j[1], j[2]["kind"]
        else: side = "left" if y*c-x*n > 0 else "right"; kind = plan(d, side)["kind"]
        if last and math.dist(last, (x, y)) < .03 and x < .55 and j[4] < .010 and j[5] > .1: return d, j      # steps change nothing here
        last = (x, y); low(bot)
        A, L = STAND[kind]; L *= 1 if side == "left" else -1
        go = (float(x-(A*c-L*n)), float(y-(A*n+L*c)), math.degrees(a) if abs(a) > .09 else 0.); go_there(bot, go, a)
    return None, None


def habit(bot, ahead, left, up):
    spot = Spot(bot, (ahead, left)); d = math.hypot(ahead, left); bot.gaze_at(ahead, left, up-.05); ready(bot)
    if d > 1.3: bot.go_to(ahead*(1-.8/d), left*(1-.8/d), near=.1, facing=math.degrees(math.atan2(left, ahead)))
    square = me(bot)[2]; d = look(bot, spot, up)
    if d:
        if d["height"] > .18 and d["narrow"] > .13: open_arms(bot, d)
        e = edge_angle(cloud(bot, 3, ("eyes",)), d["table"], d["mid"]); note(bot, "edge", e and r3(e))
        if e and abs(e[0]) < .9: square += e[0]; FRONT[0] = to_room(me(bot, 40), np.array([e[1], d["mid"][1]])); EDGE[0] = float(np.clip((d["mid"][0]-e[1])*math.cos(e[0]), .05, .35))      # how far behind the edge it stands
    side, ok = None, False
    for n in range(4):
        if n and clock(bot) > 44: break                              # after 60 s it is over
        d, j = come(bot, spot, up, square, n)
        if j is None: bot.small_step(-.08, 0, 0); continue
        if j == "both":
            side = "both"; b = Body(bot); LOW[0] = False
            try: ok, word = carry(bot, b, d, from_here(SHAPE[0], me(bot, 40)), d["mid"][0]-EDGE[0], lambda *x: note(bot, *x), n)
            except Exception: ok, word = False, "ERROR "+traceback.format_exc()[-700:]
            note(bot, "TRY", n+1, "both hands", "holds" if ok else "failed: "+word)
            if ok: break
            let_go(b); low(bot)
            if "not reach" in word:                                  # the same place would give the same answer
                m = from_here(SHAPE[0], me(bot, 40)); c = m["c"]
                if abs(c[1]) > .07: note(bot, "a real step to the side", str(bot.small_step(float(np.clip(c[0]-.42, 0., .05)), float(math.copysign(np.clip(abs(c[1]), .18, .3), c[1])), 0.))[:120]); continue      # walk_to thinks 10 cm aside are good enough
                go =m["h"]*(m["x"]-.42)+m["v"]*m["y"]; go_there(bot, (float(go[0]), float(go[1]), 0.), math.remainder(square-me(bot)[2], 2*math.pi))
            KEEP[0] = KEEP[0] or SHAPE[0]; SHAPE[0] = None; continue                               # measure it anew
        side = j[1]; b = Body(bot); arm = Arm(b, side)
        try: ok, word = grab(bot, b, arm, d, j)
        except Exception: ok, word = False, "ERROR "+traceback.format_exc()[-700:]
        note(bot, "TRY", n+1, side, "holds" if ok else "failed: "+word)
        if ok: break
        retreat(bot, b, arm)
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
    way = []
    LOW[0] = False
    high = arm.plan(np.array([.20, s*(max(.29, s*mid[1]+g["far"]+.03) if g["kind"] == "side" else .29), t+(.20 if g["kind"] == "side" else max(.20, d["height"]+.15))]), f20, p20, waist)[0]; t1 = .42 if way else 0.; way.append((high, pre, .9, t1))
    if g["kind"] == "side": over = g["g"]-g["into"]*(g["far"]+.02)+[0, 0, .04]
    else: over = g["g"]+[0, 0, .14]
    arm.flow(way+[(arm.plan(over, g["f"], g["q"], waist)[0], pre, .9, t1+.7)])
    e = arm.servo(at(g["far"]), .5, tol=(.012, .010), extra=1., settle=1)
    for _ in range(2):                                               # my arm is at its end: my waist leans me the rest of the way
        short = -float(e@unit([g["f"][0], g["f"][1], 0]))
        if np.linalg.norm(e) < .02: break
        note(bot, "short by %.3f" % short, "trace", arm.trace[-1]); lean = b.ww+[0, 0, float(np.clip(short/.3, 0., .2))]; lean[2] = min(lean[2], .30)
        e = arm.servo(at(g["far"]), .4, waist=lean, tol=(.012, .010), extra=.8, settle=1)
    note(bot, "beside, error", r3(e), "thing moved", r3(T.shift), "fit %.2f" % T.fit, T.seen, "seen %d of %d" % (sum(watch[1:]), len(watch)-1))
    if np.linalg.norm(e) > .035: note(bot, "trace mm + joints", arm.trace[-3:]); return False, "arm did not arrive"
    if T.seen < 40 and not any(watch[1:]): return False, "it is not where I saw it"      # never close my hand on something I do not see
    if np.hypot(*T.shift) > .06: return False, "it moved before I touched it"
    was = T.shift.copy(); pushed = lambda: bool(np.hypot(*(T.shift-was)) > .03)      # I push it before me: the hand is as deep as it gets, close
    arm.servo(at(.025), .9, extra=0, gain=.3, stop=pushed); watch[0] = False; arm.calm = True      # the last centimetres I go to one place: a hand that follows what it pushes pushes it over
    e = arm.servo(at(.012 if g["kind"] == "slanted" else .015), .2, tol=(.009, .006), extra=1., gain=.25, stop=pushed); e1 = arm.servo(at(0 if g["kind"] == "slanted" else -.008), .5, tol=(.008, .006), extra=.6, gain=.25, stop=pushed)
    note(bot, "trace mm + joints", arm.trace)
    note(bot, "arrived", r3(e), r3(e1), "thing moved", r3(T.shift), "fit %.2f" % T.fit, T.seen, "torque", r3(b.torque(side)))
    where(bot, b, side, g, "before closing", t)
    i = 0 if side == "left" else 1; n = 7
    if RING[0] and g["kind"] == "side" and g["W"] > .06:                      # a wide thing from the side: closing all at once, two fingers bend my one thumb back and the thing shoots out
        for k in range(7):                                           # first my palm really touches it
            palm = sum(v for p, v in skin(bot, side).items() if p.startswith("palm"))
            if palm > 1.5: break
            arm.servo(at(-.014-.006*k), .2, extra=0, gain=.25)
        note(bot, "palm at it", k, palm); b.firm[i] = 6
        for c in (.2, .4, .6, .8, 1.):                               # then both fingers go round behind it and pull it into my palm
            h = hand_at(g, c); h[:3] = pre[:3]; b.send(b.cmd, arm.hold(h), 10); b.sense()
        note(bot, "fingers round it", r3(b.fj[arm.k:arm.k+7]), skin(bot, side)); behind = h
        for c in (.2, .5, .8, 1.):                                   # and my thumb closes the ring
            b.firm[i] = 6 if c < .6 else 20; h = behind.copy(); h[:3] = hand_at(g, c)[:3]; b.send(b.cmd, arm.hold(h), 10); b.sense()
        note(bot, "ring closed", r3(b.fj[arm.k:arm.k+7]), skin(bot, side))
    else:
        for k in range(1, n+1):                                      # half way softly, then firmly
            c = g["pre"]+(g["tight"]-g["pre"])*k/n; b.firm[i] = 2 if k <= 3 else 20; b.send(b.cmd, arm.hold(hand_at(g, c)), 10); b.sense()
            if k in (3, 5): note(bot, "close %.2f" % c, "angles", r3(b.fj[arm.k:arm.k+7]), "torque", r3(b.torque(side)), skin(bot, side))
    b.send(b.cmd, b.f, 25); b.sense(); note(bot, "closed", "angles", r3(b.fj[arm.k:arm.k+7]), "torque", r3(b.torque(side)), bot.fingers(side)["holding"]); where(bot, b, side, g, "closed", t)
    force = float(np.abs(b.torque(side)).sum()); T.look(b.hand(side)); rel = b.hand(side)[0]-T.now()[0]
    if np.linalg.norm(rel-o) > .06: rel = o
    P = to_room(me(bot, 30), b.hand(side)[0]); ft, q = g["f"], g["q"]; up = lambda z: (lambda: (to_me(me(bot), P)+[0, 0, z], ft, q))
    arm.want = None                                                  # from the posture I really have, no jerk
    for z, sec in ((.03, .5), (.15, 1.)):
        arm.servo(up(z), sec, extra=.1, gain=.25); h = feels(bot, b, side); note(bot, "lift", z, "torque", r3(b.torque(side)), h)
        if not h: SLIPPED[0] = g["W"] > .088; where(bot, b, side, g, "lost", t); return False,"slipped at %.2f" % z
    where(bot, b, side, g, "lifted", t)
    # what one hand holds firmly it keeps: no second hand that comes to help and knocks it out
    note(bot, "finger force %.1f, was %.1f" % (float(np.abs(b.torque(side)).sum()), force))
    p =b.hand(side)[0]; chest =np.array([.30, s*.13, p[2]]); arm.servo(lambda: (chest, ft, q), 1.8 if g["W"] > .08 else 1.3, waist=np.zeros(3), extra=.2, gain=.25)
    b.send(b.cmd, b.f, 20); h = feels(bot, b, side); note(bot, "chest", r3(b.hand(side)[0]), "torque", r3(b.torque(side)), h); return h, "lost on the way to my chest"


def feels(bot, b, side): return bool(np.abs(b.sense().torque(side)).max() > .15 and bot.fingers(side)["holding"])


def where(bot, b, side, g, word, table):
    """where the thing is, seen from the middle of my grip: along the fingers, into the palm, up"""
    c, f, q = b.sense().hand(side); P = cloud(bot, 2, ("gaze", "chest")); X = P-c; n = np.cross(f, q); X = np.c_[X@f, X@q, X@n]; k = (np.linalg.norm(X, axis=1) < .12) & (P[:, 2] > table+.012) & (X[:, 1] > -.02); X = X[k]
    note(bot, word, len(X), "hand", r3(c), *([r3(np.percentile(X[:, i], [5, 50, 95])) for i in range(3)] if len(X) > 20 else []))
