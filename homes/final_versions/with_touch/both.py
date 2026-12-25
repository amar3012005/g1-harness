"""My two arms as one body.  carry(): a thing too wide for one hand is pressed between both palms and lifted.
support(): one hand holds, the other comes under the thing before it can slip out."""
import math, numpy as np
from body import Arm, WAIST, TICKS, CORR_MAX, MIRROR, blend, orient, unit
from seeing import cloud
from tracking import Track, to_me, to_room, turn

FLAT = np.array([-1.04, 1., .55, -.05, -.05, -.05, -.05]); ROUND = np.array([-1.04, 1., .55, -.35, -.35, -.35, -.35])      # thumb turned up and laid along my palm: straight it pokes 9 cm inwards and carries the thing alone
#     # thumb out of the way; around a round thing the fingers bend with it
UP = np.array([0., .75, 0, -1.03, 0, 0, 0])                         # left arm: forearm upright, hand beside my shoulder; nothing sticks out in front while I walk up
SIDES = ("left", "right"); PALM = .035                               # the middle of my grip lies ahead of my palm: my palm has the force, my fingers give way
r3 = lambda v: [round(float(x), 3) for x in v]


def sign(side): return 1 if side == "left" else -1


def skin(bot, side):
    """what my skin feels: part -> newton (sum of its cells), only the parts that touch"""
    t = bot.touch()[side]; return {c: round(float(np.sum(v)), 1) for c, v in t.items() if c != "history" and float(np.sum(v)) > .1}


class Pair:
    """both arms in the same rows"""
    def __init__(s, b): s.b = b; s.ik = {k: 0. for k in SIDES}; s.arm = {k: Arm(b, k) for k in SIDES}; s.push = {}; s.last = {}; s.load = False      # with a load a new movement begins at my last order, not where my hands hang: else they sag or jump at every start

    def force(s, k, way, N):
        """my palm presses with N newton along `way` (level frame): what each joint gives to it, added to its order.  No place far inside the thing: that bends my arm into its limits and one hand sinks while the other rises"""
        a = s.arm[k]; Q = np.repeat(s.b.q[None], 8, 0); Q[np.arange(1, 8), a.ids] += 1e-3; c = s.b.fk(k, Q)[0]; J = (c[1:]-c[0])/1e-3; s.push[k] = np.clip(N*(J@(s.b.L.T@way))/40., -.7, .7)

    def fing(s, f):
        """14 finger joints; f: side -> 7 joints with left-hand signs"""
        out = s.b.f.copy()
        for k, g in (f or {}).items(): a = s.arm[k]; out[a.k:a.k+7] = a.hold(g)[a.k:a.k+7]
        return out

    def swing(s, q, fing, sec, waist=None):
        """joint move of the arms named in q, smooth start and end"""
        b = s.b; g = b.cmd.copy(); f0, c0 = b.f.copy(), b.cmd.copy(); f1 = s.fing(fing)
        if waist is not None: b.wc[:] = 0; g[WAIST] = b.waist(waist)
        for k, v in q.items(): a = s.arm[k]; g[a.ids] = np.clip(np.asarray(v)+a.corr, b.lo[a.ids]+.01, b.hi[a.ids]-.01); a.want = np.array(v, float)
        n = max(2, round(sec*50/TICKS))
        for i in range(1, n+1): x = i/n; x = x*x*(3-2*x); b.send(c0+x*(g-c0), f0+x*(f1-f0), TICKS)
        for _ in range(2):
            b.send(b.cmd, b.f, TICKS); b.sense(); g = b.cmd.copy()
            for k in q: a = s.arm[k]; a.corr = np.clip(a.corr+.8*(a.want-b.q[a.ids]), -CORR_MAX, CORR_MAX); g[a.ids] = np.clip(a.want+a.corr, b.lo[a.ids]+.01, b.hi[a.ids]-.01)
            b.send(g, b.f, TICKS)
        b.sense()

    def flow(s, way, fing, waist):
        """way: [(side -> 7 joints, seconds, start)] in one movement, corrected once at its end"""
        b = s.b; f1 = s.fing(fing); W = []; g = b.cmd.copy()
        for i, (q, sec, t) in enumerate(way):
            g = g.copy()
            g[WAIST] = b.waist(waist)
            for k, v in q.items(): a = s.arm[k]; g[a.ids] = np.clip(np.asarray(v, float)+a.corr, b.lo[a.ids]+.01, b.hi[a.ids]-.01); a.want = np.array(v, float)
            W.append((g, f1, sec, t))
        blend(b, W); b.send(b.cmd, b.f, TICKS); b.sense(); b.waist_error(.6); g = b.cmd.copy(); g[WAIST] = b.waist(b.ww)
        for k in way[-1][0]: a = s.arm[k]; a.corr = np.clip(a.corr+.8*(a.want-b.q[a.ids]), -CORR_MAX, CORR_MAX); g[a.ids] = np.clip(a.want+a.corr, b.lo[a.ids]+.01, b.hi[a.ids]-.01)
        b.send(g, b.f, TICKS); b.sense()

    def servo(s, target, sec, fing=None, waist=None, gain=.4, tol=None, extra=1., stop=None):
        """target() -> side: (place, fingers, palm) now, level frame.  gain: a number or one for each side.  -> side: smoothed error"""
        b = s.b; b.sense(); T = target(); on = list(T); start = {k: b.hand(k) for k in on}; start = {k: (s.last[k] if s.load and k in s.last else p, f, m) for k, (p, f, m) in start.items()}; w0 = b.ww.copy(); w1 = w0 if waist is None else np.asarray(waist, float)
        h0 = b.f.copy(); h1 = s.fing(fing); n = max(1, round(sec*50/TICKS)); mean = {}
        for k in on:
            a = s.arm[k]
            if a.want is None: a.want = b.q[a.ids].copy(); a.corr = (b.cmd-b.q)[a.ids]
        for i in range(1, n+int(extra*50/TICKS)+1):
            x = min(1, i/n); x = x*x*(3-2*x); T = target(); goal = b.cmd.copy(); goal[WAIST] = b.waist(w0+x*(w1-w0))
            for k in on:
                a = s.arm[k]; p0, f0, m0 = start[k]; pt, ft, mt = T[k]; f = unit(f0+x*(ft-f0)); m = m0+x*(mt-m0); m = unit(m-f*(m@f)); q0 = b.q.copy(); q0[a.ids] = a.want
                s.last[k] = p0+x*(pt-p0); a.want = a.follow(s.last[k], f, m, q0, .12 if a.nom is None else .25); a.want, s.ik[k] = a.want; goal[a.ids] = np.clip(a.want+a.corr+s.push.get(k, 0.),b.lo[a.ids]+.01, b.hi[a.ids]-.01)
            b.send(goal, h0+x*(h1-h0), TICKS); b.sense(); b.waist_error(.2 if gain else .04); T = target()
            for k in on:
                a = s.arm[k]; g = gain[k] if isinstance(gain, dict) else gain; a.corr = np.clip(a.corr+g*(a.want-b.q[a.ids]), -CORR_MAX, CORR_MAX); d = b.hand(k)[0]-T[k][0]; mean[k] = d if k not in mean else .5*mean[k]+.5*d
            if stop and stop(): break
            if i >= n and (tol is None or max(np.linalg.norm(v) for v in mean.values()) < tol): break
        return mean


def wide(d, W1):
    """is it too wide for one hand?  W1: how wide it is where one hand would take it"""
    ball = d.get("ball"); h = d["height"]
    if h < .055: return False                                        # too low for two upright palms
    if ball: return 2*ball[2] > .10                                  # measured: 9.5 cm holds sometimes, 11 cm never
    if h > .13 and W1 > .073 or h > .09 and W1 > .083 and not ball: return True                           # from the side my thumb root meets it before my palm does and two fingers beat one thumb: it shoots out
    return W1 > .099 or (h > .12 and d["left"]-d["right"] > .125 and d["guess"])


def shape(d):
    """where my two palms go: h ahead and v left along the thing, W between the palms, a turn of the thing"""
    P = d["points"]; t, tall = d["table"], d["height"]; pc = lambda x: np.percentile(x, [1.5, 98.5]); mid = np.array(d["mid"], float); u = mid/np.hypot(*mid); side = np.array([-u[1], u[0]])
    ring = lambda z: P[np.abs(P[:, 2]-t-z) < .012][:, :2]; Z = [z for z in np.arange(.02, tall-.015, .015) if len(ring(z)) > 15]; width = {z: float(np.ptp(pc(ring(z)@side))) for z in Z}
    if not Z: Z = [.5*tall]; width = {Z[0]: float(np.ptp(pc(P[:, :2]@side)))}
    most = max(width.values()); ball = d.get("ball"); z = float(np.clip(.42*tall, .058 if ball else .050, .15)); bulge = width[min(Z, key=lambda k: abs(k-.75*tall))] > 1.12*width[min(Z, key=lambda k: abs(k-.25*tall))]
    bulge = bulge and tall > .16 and not ball
    if bulge: z =float(np.clip(min(k for k in Z if width[k] > .93*most), .08, .17))      # just under the widest place: there it rests on my palms
    Q = P[(np.abs(P[:, 2]-t-z) < .02) & (P[:, 2] < t+tall-.015)][:, :2]; Q = Q if len(Q) > 40 else P[:, :2]
    # round?  a circle through its wall
    A = np.c_[2*Q, np.ones(len(Q))]; s = np.linalg.lstsq(A, (Q**2).sum(1), rcond=None)[0]; R = math.sqrt(max(1e-9, s[2]+s[:2]@s[:2])); c0 = s[:2]; round_ = float(np.mean(np.abs(np.linalg.norm(Q-c0, axis=1)-R)))

    # square?  every point of the wall lies on the front or on one of the two sides
    def box(a):
        h = np.array([math.cos(a), math.sin(a)]); v = np.array([-h[1], h[0]]); A, B = Q@h, Q@v; (n, f), (r, l) = pc(A), pc(B); return float(np.mean(np.minimum(np.abs(A-n), np.minimum(np.abs(B-r), np.abs(B-l))))), h, v, n, f, r, l
    a = min(np.radians(np.arange(-45, 45, 3)), key=lambda a: box(a)[0]); edge, h, v, near, far, r, l = box(a); square = edge < .006 and edge < round_ and not ball
    # clearly longer than wide, seen from above: my palms go square onto its ends (or its long sides), else it turns between them and slips out
    W0 = float(np.ptp(pc(Q@side))); circle = round_ < .008 and .4*W0 < R < .7*W0; ratio = d["wide"]/max(d["narrow"], .01)
    if not ball and not d["guess"] and (ratio > 1.7 or ratio > 1.2 and not circle):
        g = d["angle"]; g = g-math.copysign(math.pi/2, g) if abs(g) > math.pi/4 else g; a = g; h, v = np.array([math.cos(g), math.sin(g)]), np.array([-math.sin(g), math.cos(g)])
        (near, f), (r, l) = pc(P[:, :2]@h), pc(P[:, :2]@v); W, deep, square = float(l-r), float(f-near), True; x = near+min(.17, .5*deep+PALM); y = .5*(l+r); c = h*(near+.5*deep)+v*y
    elif ball: a = 0.; h, v = np.array([1., 0]), np.array([0, 1.]); W = deep = 2*ball[2]; c = np.array(ball[:2], float); x, y = c@h-.01, c@v
    elif square: W = float(l-r); deep = float(pc(P[:, :2]@h)[1]-near); deep = W if deep < .6*W else deep; x = near+min(.17, .5*deep+PALM); y = .5*(l+r); c = h*(near+.5*deep)+v*y
    else:
        a = 0.; h, v = np.array([1., 0]), np.array([0, 1.]); W = float(np.ptp(pc(Q@side))); y0 = float(np.mean(pc(Q@side))); deep = W; c = c0 if round_ < .005 and .4*W < R < .7*W else u*(pc(Q@u)[0]+.5*W)+side*y0; W = max(W, 2*R if round_ < .005 and R < .6*W else W); x, y = c@h-.01, c@v
    return dict(a=float(a), h=h, v=v, back=max(0., float(x-near-.075)) if square else 0., W=W, deep=float(deep), square=bool(square), x=float(x), y=float(y), z=z, c=c, tilt=-22. if bulge or ball or not square else -16. if tall < .19 else -6., toe=9. if square else 13., fits="circle %.4f box %.4f" % (round_, edge))


def keep_in_room(m, w):
    """w: where I am.  The shape measured from here, as a place in the room"""
    p = m["h"]*m["x"]+m["v"]*m["y"]; return dict(m, room=to_room(w, p), centre=to_room(w, m["c"]), head=w[2]+m["a"])


def from_here(m, w):
    """the remembered shape in my own frame now"""
    a = math.remainder(m["head"]-w[2], 2*math.pi)
    c = to_me(w, m["centre"])
    if not m["square"]: a = math.atan2(c[1], c[0])                   # a round thing has no sides: I turn to it, so both arms work alike
    h = np.array([math.cos(a), math.sin(a)]); v = np.array([-h[1], h[0]]); p = to_me(w, m["room"]) if m["square"] else c+.015*h; return dict(m, a=a, h=h, v=v, x=float(p@h), y=float(p@v), c=to_me(w, m["centre"]))


def goals(m, table, out, up=0.):
    """both hands beside the thing, palms facing each other, `out` metres of air (minus: pressed in)"""
    T = {}
    for k in SIDES:
        s = sign(k); f, q = orient(k, 12, m["toe"]-s*math.degrees(m["a"]), m["tilt"]); c = m["h"]*m["x"]+m["v"]*(m["y"]+s*(.5*m["W"]+.045+(out[k] if isinstance(out, dict) else out))); T[k] = (np.array([*c, table+m["z"]+up]), f, q)
    return T


def posture(pair, T, waist, edge, table):
    """natural arm postures for both hands that keep my forearms off the table.  -> side: joints, worst miss, lowest forearm"""
    q, miss, low = {}, 0., 1.
    for k in SIDES:
        best = None
        for roll in (.3, .6, .95):
            a = pair.arm[k]; a.natural(roll); j, e, room = a.plan(*T[k], waist); high = a.clearance(j, edge, table); c = 100*max(0, e-.004)+4*max(0, .2-room)+25*max(0, .07-high)+.1*roll
            if best is None or c < best[0]: best = (c, j, e, high)
        q[k] = best[1]; miss = max(miss, best[2]); low = min(low, best[3])
    return q, miss, low


def carry(bot, b, d, m, edge, note, again=0):
    """thing between my palms.  m: its shape, in my frame now.  -> (True, "") or (False, why)"""
    pull = m["square"] and m["x"] > .50 and m["back"] > .03         # its middle is too far away: hold its near part and pull it to me over the table first
    if pull: m = dict(m, x=max(.38, m["x"]-m["back"]))
    elif m["square"] and m["x"] > .43: m = dict(m, x=max(.43, m["x"]-.03))      # at the end of my reach my arms jump: a little nearer is better than the exact middle
    t = d["table"]; pair = Pair(b); T0 = goals(m, t, .05); best = None
    T0 = {k: (p+.03*np.array([*m["h"], 0]), f, q) for k, (p, f, q) in T0.items()}      # 3 cm to spare: with both arms out I sway back
    aside = math.atan2(m["y"], m["x"])
    for yaw, lean in ((m["a"], .06), (m["a"]+aside, .06), (m["a"], .16), (m["a"]+aside, .16), (.6*m["a"], .16), (m["a"]+aside, .28), (m["a"], .28)):      # my waist brings both hands there; the first way that reaches
        w = np.array([float(np.clip(yaw, -.9, .9)), 0, lean]); r = posture(pair, T0, w, edge, t); bad = r[1]+.3*max(0, .04-r[2])
        if best is None or bad < best[0]: best = (bad, w, r)
        if bad < .010: break
    waist = best[1]; q, miss, high = best[2]; note("BOTH", "W %.3f deep %.3f square %s turn %.2f at %.3f %.3f height %.3f" % (m["W"], m["deep"], m["square"], m["a"], m["x"], m["y"], m["z"]), "miss %.3f forearm %.3f" % (miss, high))
    if miss > .03: return False, "both hands do not reach it"
    for k in SIDES: pair.arm[k].nom = q[k][pair.arm[k].ids].copy()
    hand = FLAT if m["square"] else ROUND; open_ = {k: FLAT for k in SIDES}; b.firm = [8, 8]
    track = Track(bot, d["points"], m["h"]*m["x"]+m["v"]*m["y"], t); foot0 = np.array([*(m["h"]*m["x"]+m["v"]*m["y"]), t]); air = {k: .06 for k in SIDES}; n = [0]

    def beside(up=0.):
        def f():
            n[0] += 1
            if n[0] % 2 == 0 and min(air.values()) > .015: track.look()      # from the touch on I do not chase it: both hands close around one place
            foot, a = track.now(); G = goals(m, t, air, up); return {k: (foot+turn(G[k][0]-foot0, a), turn(G[k][1], a), turn(G[k][2], a)) for k in SIDES}
        return f
    at_ = lambda out, up: {k: pair.arm[k].plan(*goals(m, t, out, up)[k], waist)[0][pair.arm[k].ids] for k in SIDES}
    way = [(at_(.10, .16), .9, 0.), (at_(.07, .04), .7, .7)]         # from my shoulders over the table and down beside it
    if m["W"] > .15 and d["height"] > .16:                           # big: first open my arms wide in front of it, else my hands run into its front
        G = goals(m, t, .15, max(.05, .20-m["z"])); w2 = {k: pair.arm[k].plan(p-.17*np.array([*m["h"], 0]), f, q, waist)[0][pair.arm[k].ids] for k, (p, f, q) in G.items()}
        way = [(w2, .8, 0.), (at_(.12, .12), .7, .75), (at_(.07, .02), .6, 1.4)]
    pair.flow(way, open_, waist)
    e = pair.servo(beside(), .4, tol=.025, extra=.6); h3 = np.array([*m["h"], 0])
    for _ in range(3):                                               # my arms are at their end: my waist leans me the rest of the way
        short = -min(float(v@h3) for v in e.values()); note("both beside, errors", {k: r3(v) for k, v in e.items()}, "ik miss", r3(pair.ik.values()), "waist", r3(waist), "really", r3(b.q[WAIST]), "thing moved", r3(track.shift), "fit %.2f" % track.fit)
        if max(np.linalg.norm(v) for v in e.values()) < .03 or short < .015 and max(np.linalg.norm(v) for v in e.values()) < .045: break
        waist = waist+[0, 0, float(np.clip(short/.3, 0., .2))]; waist[2] = min(waist[2], .30); e = pair.servo(beside(), .5, waist=waist, tol=.025, extra=.7)
    if max(np.linalg.norm(v) for v in e.values()) > .05: return False, "my arms did not arrive"
    lag = lambda: {k: float((b.hand(k)[0]-beside_now[k][0])@-beside_now[k][2]) for k in SIDES}      # how far a hand stays outside of where it should be: something resists
    b.firm = [15, 15]
    felt = {}
    for i in range(14):                                              # both come in together, slowly; the one that feels it first waits for the other
        for k in SIDES:
            if k not in felt: air[k] -= .03 if air[k] > .01 else .013
        for a in pair.arm.values(): a.calm = min(air.values()) < .02
        pair.servo(beside(), .2, extra=0, gain=.25); beside_now = beside()(); L = lag()
        S = bot.touch()
        for k in SIDES:
            if k not in felt and (air[k] < -.01 and L[k] > .016 or float(np.sum(S[k]["total"])) > 2.): felt[k] = (round(air[k], 3), round(L[k], 3), skin(bot, k))
        if len(felt) == 2 or min(air.values()) < -.115: break
    note("both touch", "air", {k: round(v, 3) for k, v in air.items()}, "felt at", felt, "hands", r3(b.hand("left")[0]), r3(b.hand("right")[0]), "resist", {k: round(v, 3) for k, v in L.items()}, "thing moved", r3(track.shift))
    # from here on the thing is part of me: places in my own frame, my palms ordered `press` further in than they are
    b.sense(); at = {k: b.hand(k) for k in SIDES}; add = {k: np.zeros(3) for k in SIDES}; goal = {k: at[k][0].copy() for k in SIDES}; press = [0.]; line = unit([*(at["left"][0]-at["right"][0])[:2], 0]); line = line if line@np.array([*m["v"], 0]) > .96 else unit(line+2*np.array([*m["v"], 0])); inward = {k: -sign(k)*line for k in SIDES}      # straight against each other, not along my palms

    def held():
        T = {}; E = {k: goal[k]-b.hand(k)[0] for k in SIDES}; common = .5*(E["left"]+E["right"])
        for k in SIDES:                                              # height, depth and the middle between my hands are corrected; how hard they press is left alone: it is a spring
            own = E[k]-common; own = own-inward[k]*(own@inward[k]); add[k] = np.clip(add[k]+.13*common+.16*own, -.20, .20); pair.load = True; pair.force(k, inward[k], press[0]); T[k] = (goal[k]+add[k], at[k][1], at[k][2])
        return T
    tall = d["height"]

    def rises(up):
        """do I see it above the place where it stood, between my hands?  between() says no too often"""
        L, R = b.hand("left")[0], b.hand("right")[0]; c = .5*(L+R); w = float(np.linalg.norm(L-R)); r = float(np.clip(.32*m["W"], .03, .10)); bot.gaze_at(float(c[0]), float(c[1]), float(c[2]))
        bot.wait(.1); P = np.concatenate([cloud(bot, 2, ("gaze",)), cloud(bot, 2, ("chest",))]); P = P[(np.hypot(P[:, 0]-c[0], P[:, 1]-c[1]) < r) & (P[:, 2] > t+.015)]
        top = float(np.percentile(P[:, 2], 97))-t if len(P) > 25 else 0.; touch = bool(bot.between()); note("seen", len(P), "top %.3f stood %.3f lifted %.3f" % (top, tall, up), "between", touch, "palms %.3f" % w)
        return touch or top > tall+.6*up and w > .7*m["W"]
    full = (32. if m["square"] else 20.)+3*again if m["W"] < .135 else ((46. if m["W"]*m["deep"]*tall > .006 else 34.) if m["square"] else 48.)+(9 if m["square"] else 4)*again       # a small round thing pressed harder squirts out, a long one pressed hard at its ends turns away sideways
    for p in np.linspace(.25, 1, 4)*full: press[0] = float(p); pair.servo(held, .2, {k: hand for k in SIDES}, gain=0, extra=0)
    pair.servo(held, .4, gain=0, extra=0); gap0 = np.linalg.norm(b.hand("left")[0]-b.hand("right")[0]); note("both press", "%.0f N" % full, "hands", r3(b.hand("left")[0]), r3(b.hand("right")[0]), "between palms %.3f" % gap0)
    base = {k: goal[k].copy() for k in SIDES}
    if pull:
        for k in SIDES: goal[k] = base[k]-min(.13, m["x"]-.27)*np.array([*m["h"], 0])+[0, 0, .006]
        pair.servo(held, 1.4, gain=0, extra=0); base = {k: goal[k].copy() for k in SIDES}; note("pulled closer, hands", r3(b.hand("left")[0]), r3(b.hand("right")[0]))      # and up from here without letting go
    for up, sec in ((.04, .8), (.13, 1.2)):
        for k in SIDES: goal[k] = base[k]+[0, 0, up]
        pair.servo(held, sec, gain=0, extra=0); gap = np.linalg.norm(b.hand("left")[0]-b.hand("right")[0]); ok = rises(up); note("both lift", up, "between palms %.3f" % gap, "hands", r3(b.hand("left")[0]), r3(b.hand("right")[0]), ok)
        if not ok: return False, "slipped between my palms at %.2f" % up
    # it is before my chest already; pulled closer than .40 my folded arms sink and let it go
    mid = .5*(goal["left"]+goal["right"]); r = float(np.hypot(*mid[:2])); shift = np.array([*(mid[:2]/r*(min(r, .48)-r)), 0])
    for k in SIDES: goal[k] = goal[k]+shift
    pair.servo(held, 1.4 if r > .49 else .4, gain=0, extra=.2); gap = lambda: float(np.linalg.norm(b.hand("left")[0]-b.hand("right")[0])); G = [gap()]
    if not rises(.13): return False, "lost on the way to my chest"
    # nobody corrects my last order for me: I end only when nothing moves any more under it
    for i in range(9):                                               # a heavy thing pulls my arms down slowly: bring them back to their height before I freeze
        pair.servo(held, .2, gain=0, extra=0); low_ = float(np.mean([goal[k][2]-b.hand(k)[0][2] for k in SIDES]))
        if i > 1 and abs(low_) < .015: break
    note("height missing before I freeze", round(low_, 3), "added", r3(add["left"]), r3(add["right"]))
    for i in range(8):
        b.send(b.cmd, b.f, TICKS); b.sense()                         # pressing more now only squeezed it out
        G.append(gap())
        if i > 3 and max(G[-4:])-min(G[-4:]) < .004: break
    for i in range(6):                                               # frozen, and does it stay?  If it goes now I still have time to take it again
        b.send(b.cmd, b.f, TICKS); b.sense()
        if i in (0, 5): note("watch", i, {k: skin(bot, k) for k in SIDES}, "gap %.3f" % gap(), r3(b.hand("left")[0]), r3(b.hand("right")[0]), "between", bool(bot.between()))
    ok = rises(.13); note("both at my chest", "between palms", r3(G), "press %.3f" % press[0], "hands", r3(b.hand("left")[0]), r3(b.hand("right")[0]), ok); return ok, "lost while I stood still"


def let_go(b):
    """both hands out, up, and down to my hips again"""
    pair = Pair(b); b.firm = [2, 2]; b.sense(); at = {k: b.hand(k) for k in SIDES}
    pair.servo(lambda: {k: (at[k][0]-.10*at[k][2]*[1, 1, 0]+[0, 0, .02], at[k][1], at[k][2]) for k in SIDES}, .8, {k: FLAT for k in SIDES}, extra=0)
    for a in pair.arm.values(): a.corr = np.zeros(7)
    pair.swing({k: UP*(1 if k == "left" else MIRROR) for k in SIDES}, {k: np.zeros(7) for k in SIDES}, 1.2, np.zeros(3))


def support(bot, b, arm, d, rel, edge, note):
    """one hand (arm) has lifted the thing: the other palm comes under it, then both carry it to my chest.  -> still held"""
    k0 = arm.side; k1 = "right" if k0 == "left" else "left"; s1 = sign(k1); pair = Pair(b); pair.arm[k0] = arm; b.sense(); p0, f0, q0 = b.hand(k0); firm = [0, 0]; firm[0 if k0 == "left" else 1] = 20; firm[0 if k1 == "left" else 1] = 8; b.firm = firm
    # the thing hangs in my hand as it stood on the table; rel: from its foot to my hand when I closed
    foot = p0-rel; f1, q1 = orient(k1, 0, 25, -90); under = foot+[0, 0, -.045]+f1*.01; t = d["table"]
    a1 = pair.arm[k1]; best = None
    for roll in (.3, .6, .95):
        a1.natural(roll); j, e, room = a1.plan(under, f1, q1, b.cmd[WAIST]); c = 100*max(0, e-.005)+4*max(0, .15-room)+25*max(0, .06-a1.clearance(j, edge, t))+.1*roll
        if best is None or c < best[0]: best = (c, j, e, room)
    a1.nom = best[1][a1.ids].copy(); note("SUPPORT", k1, "foot", r3(foot), "above table %.3f" % (foot[2]-t), "cost %.2f miss %.3f room %.2f" % (best[0], best[2], best[3]))
    if best[2] > .02 or foot[2]-t < .09: return None                 # I do not reach under it: carry on with one hand
    a0 = 1 if k1 == "left" else MIRROR; still = lambda: (p0, f0, q0); low = {"out": .17}

    def T(): return {k0: still(), k1: (under+np.array([0, s1*low["out"], -.02]), f1, q1)}
    pair.swing({k1: np.array([.4, .45, 1.1, -.5, 0, 0, 0])*a0}, {k1: FLAT}, .7)
    j = a1.plan(under+[0, s1*.19, -.01], f1, q1, b.cmd[WAIST])[0]; pair.swing({k1: j[a1.ids]}, {k1: FLAT}, 1.1)
    e = pair.servo(T, .6, gain={k0: .15, k1: .4}, tol=.03, extra=.8); low["out"] = 0.; e = pair.servo(T, 1., gain={k0: .15, k1: .4}, extra=.5); note("under it, error", r3(e[k1]), "finger torque", r3(b.torque(k0)))
    up = [0.]; press = lambda: {k0: still(), k1: (under+[0, 0, -.02+up[0]], f1, q1)}
    for u in (.01, .02, .03, .04): up[0] = u; pair.servo(press, .2, {k1: ROUND*.6}, gain={k0: .15, k1: .15}, extra=0)
    b.sense(); r0, r1 = p0, under+[0, 0, .02]; goal = np.array([.33, sign(k0)*.06, p0[2]]); way = goal-p0
    pair.servo(lambda: {k0: (r0+way, f0, q0), k1: (r1+way, f1, q1)}, 2., gain={k0: .2, k1: .1}, waist=np.zeros(3), extra=.6)
    F = bot.fingers(k0)["holding"]; B = bool(bot.between()); note("carried by both", "one hand holds", F, "between", B, "hands", r3(b.hand(k0)[0]), r3(b.hand(k1)[0])); return bool(F or B)
