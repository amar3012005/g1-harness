"""Both hands: a thing too wide or slippery for one hand is held between both palms; one hand grips and the other palm
supports it; when one hand feels it slip, the other takes hold at once.  Level frame: ahead, left, up from the floor.
Hands are fists (grips.fist_hand): a pressing hand has q pointing INTO the thing, and its grip centre is
C + FIST_F*f - (FIST_Q + gap)*q for a contact point C on the face (gap outward).  Once palms touch, their measured poses are pinned in the room: force comes from
`press` only, never from a target inside the thing (no integrator windup)."""
import math, traceback, numpy as np
from body import Arm, Pair, ARM, WAIST, MIRROR, FLIP
from tracking import Carry, me, to_room, to_me, turn
from seeing import pairs
from grips import fist_hand, FIST_F, FIST_Q
PALM = .046                                                  # palm surface behind the grip centre (only the gripping hand's far face uses it)

SPREAD = np.array([.4, .45, 1.1, -.5, 0, 0, 0])      # out round the table edge, as take.py
OPEN = np.array([0., -.3, 0, 0, 0, 0, 0])
PRESS, PRESS_MAX, PRESS_OTHER, CARRY_PRESS, TOUCH, LIFT = 25., 45., 10., 25., 5., .15   # N per palm; load that counts; m
SIDES = ("left", "right")
F15 = np.array([math.cos(math.radians(15)), 0., -math.sin(math.radians(15))])     # fingers forward, 15 deg down
F12 = np.array([math.cos(math.radians(12)), 0., -math.sin(math.radians(12))])     # fingers forward, 12 deg down
_NOTE = [None]
_SLIP = [None]


def _set_note(note): _NOTE[0] = note
def _note_(bot, *x):
    if _NOTE[0]: _NOTE[0](bot, *x)
def mm(v): return round(1000*float(np.linalg.norm(v)), 1)
def vec(v): return [round(1000*float(x)) for x in v]          # an error vector in mm: ahead, left, up
def fm(x): return None if x is None else round(float(x), 3)
def hand_g7(): return np.asarray(fist_hand(), float)            # every pressing hand is a fist
def hands_fing(): h = hand_g7(); return {"left": h, "right": h}
def open_fing(): return {"left": OPEN, "right": OPEN}
def opp(side): return "right" if side == "left" else "left"
def sgn(side): return 1. if side == "left" else -1.


def hands_now(b):
    """both hands now, level frame: {side: (pos, f, q)}"""
    b.sense(); return {s: tuple(np.array(x, float) for x in b.hand(s)) for s in SIDES}


def spread_q(b, sides=SIDES):
    """joints of SPREAD for the given arms (waist as it is now when only one arm moves; upright otherwise)"""
    q = b.cmd.copy()
    if len(sides) == 2: q[WAIST] = 0.
    for s in sides: q[ARM[s]] = SPREAD*(1. if s == "left" else MIRROR)
    return q


def poses(mid, yaw, W, zc, pitch=0., k=0.):
    """the two palms of a pair in my frame: {"left": (grip centre, f, q), "right": ...}.
    mid = (ahead, left) of the middle, yaw degrees (n = (-sin, cos) points to the left contact), W width, zc height of the
    grip centres, pitch fingers degrees above level (negative = down), k how far the palm stands off the face (m, minus = into)."""
    a = math.radians(float(yaw)); n = np.array([-math.sin(a), math.cos(a), 0.]); M = np.array([float(mid[0]), float(mid[1]), float(zc)])
    p = math.radians(float(pitch)); out = {}
    for side, s in (("left", 1.), ("right", -1.)):
        q = -s*n; C = M+s*n*W/2                                   # contact on the face; left palm looks along -n, right along +n
        T = np.array([-q[1], q[0], 0.]); T = T if T[0] >= 0 else -T     # level, across the palm, forward
        f = math.cos(p)*T+math.sin(p)*np.array([0., 0., 1.])
        out[side] = (C+FIST_F*f-(FIST_Q+k)*q, f, q)               # fist: grip centre = C + FIST_F*f - (FIST_Q + gap)*q
    return out


def room_goals(bot, P):
    """pins poses P = {side: (pos, f, q)} (my frame now) in the room; returns tg(dz) -> the same poses now, lifted by dz"""
    m = me(bot, 8); R = {s: (to_room(m, np.asarray(p, float)), turn(np.asarray(f, float), m[2]), turn(np.asarray(q, float), m[2])) for s, (p, f, q) in P.items()}

    def tg(dz=0.):
        pm = me(bot, 4); out = {}
        for s, (p, f, q) in R.items(): out[s] = (to_me(pm, p)+np.array([0., 0., dz]), turn(f, -pm[2]), turn(q, -pm[2]))
        return out
    return tg


def bring(bot, b, pr, ahead, press, sec, z=None):
    """both hands move rigidly so that the middle of the grip is at (ahead, 0) before me, upright waist, press on"""
    H = hands_now(b); mid = (H["left"][0]+H["right"][0])/2; tz = float(mid[2]) if z is None else float(z)
    sh = np.array([float(ahead), 0., tz])-mid; tg = {s: (H[s][0]+sh, H[s][1], H[s][2]) for s in SIDES}
    for s in SIDES: pr.arm[s].nom = None                                        # the waist goes upright: no old posture to keep
    pr.servo(lambda: tg, sec, press=press, waist=np.zeros(3), extra=.6, gain=.25, settle=1)
    return tg


def half_depth(d, mid):
    """half of the thing's depth along my view (m), from its points; else half of its larger side"""
    try:
        P = np.asarray(d["points"], float).reshape(-1, 3); P = P[np.isfinite(P).all(1)]; v = np.asarray(mid, float); v = v/np.linalg.norm(v)
        A = P[:, :2]@v; h = float((np.percentile(A, 98)-np.percentile(A, 2))/2)
        return h if np.isfinite(h) and h > 0 else .1
    except Exception: return float(max(d.get("narrow", .2), d.get("wide", .2)))/2


def choose(b, d):
    """best two-palm grip from where I stand -> (cost, g, posture).  cost < .65 = good"""
    T = float(d["table"]); H = float(d["height"]); pr = Pair(b); best = (9., None, None)
    for p in pairs(d)[:2]:
        W, yaw = float(p["W"]), float(p["yaw"]); mid = np.array(p["mid"], float)
        if not np.isfinite([W, yaw, mid[0], mid[1]]).all() or W <= 0.: continue
        edge = float(d["edge"]) if d.get("edge") is not None and np.isfinite(float(d["edge"])) else float(mid[0])-.13
        half = half_depth(d, mid)
        zs = []                                                                    # contact heights: the pair's, and the middle or just above
        for z0 in (float(p["z"]), .5*H, .58*H):
            z = float(np.clip(z0, .06, max(.06, H-.025)))
            if all(abs(z-y) > 1e-6 for y in zs): zs.append(z)
        for z in zs:
            for pitch in (0., -12., -20.):
                G = poses(mid, yaw, W, T+z, pitch); q, miss, room = pr.plan(G)
                high = min(Arm(b, s).clearance(q, edge, T) for s in SIDES)
                c = (100*max(0., miss-.004)+4*max(0., .25-room)+25*max(0., .075-high)+abs(q[12])+abs(q[14])
                     +.004*max(0., abs(yaw)-20.)+3*max(0., mid[0]-.5)+3*max(0., .34-mid[0])+3*max(0., abs(mid[1])-.10)+20*max(0., W-.30)+5*max(0., .48*H-z)+6*max(0., q[14]-.20)+3*max(0., max(q[ARM["left"][3]], q[ARM["right"][3]])-1.15))
                if np.isfinite(c) and c < best[0]:
                    best = (float(c), dict(kind="both", W=W, yaw=float(yaw), z=z, table=T, mid=[float(mid[0]), float(mid[1])], pitch=float(pitch),
                                           half=half, left=G["left"], right=G["right"], hand=hand_g7(), miss=float(miss), room=float(room), high=float(high),
                                           posture=q,
                                           why="both palms: width %.3f yaw %.1f height %.3f pitch %.0f, miss %.1f mm room %.2f forearm %.3f over the edge"
                                           % (W, yaw, z, pitch, 1000*miss, room, high)), q)
    return best


def stand(d):
    """(ahead, left, turn_deg): where the middle of the thing should be from me after I turn, and how far to turn first (CCW +).
    My feet take all the yaw beyond 5 degrees, at most 30."""
    P = pairs(d); yaw = float(P[0]["yaw"]) if P and np.isfinite(float(P[0]["yaw"])) else 0.
    turn_deg = float(np.clip(math.copysign(max(0., abs(yaw)-5.), yaw), -30., 30.))
    return .42, 0., turn_deg


def check(bot, pr, cy, word, P):
    """after a lift or the chest: ok when both hands carry it (bot.between()); the slip is only noted (the caller presses more)"""
    s = cy.slip() if cy is not None else None; lf = cy.lifted() if cy is not None else None
    bt = bool(bot.between()); _SLIP[0] = s
    _note_(bot, word, "press", P, "between", bt, "slip", fm(s), "lifted", fm(lf), "loads", round(pr.load("left"), 1), round(pr.load("right"), 1))
    return bt


def take_between(bot, b, d, choice, note):
    """arms up and out round the table edge (SPREAD, high), palms beside the thing 4 cm higher, close in until both feel load,
    pin the measured palms, press, lift 3 cm then 15 cm, bring to my chest.  -> (ok, word).  Calls let_go itself when False.
    choice = (cost, g, posture) from choose, or just g."""
    _set_note(note)
    if isinstance(choice, tuple): _, c, posture = choice
    else: c = choice; posture = c.get("posture")
    T = float(c["table"]); W = float(c["W"]); pitch = float(c["pitch"]); z0 = float(c["z"])
    half = float(c.get("half", .1)); pr = Pair(b); cy = None; hand = hands_fing()
    b.firm = [20, 20]                                                          # two fists: full grip
    if posture is not None:
        for s in SIDES: pr.arm[s].nom = np.asarray(posture, float)[ARM[s]].copy()
    m0 = me(bot, 8); mid_r = to_room(m0, np.array(c["mid"], float)); yaw_r = float(c["yaw"])+math.degrees(m0[2])

    def goals(k=0., dz=0.):
        m = me(bot, 4); return poses(to_me(m, mid_r), yaw_r-math.degrees(m[2]), W, T+z0+dz, pitch, k)

    def both(): return bool(bot.between()) or min(pr.load("left"), pr.load("right")) > TOUCH
    try:
        note(bot, "BOTH go: width", round(W, 3), "yaw", round(float(c["yaw"]), 1), "height", round(z0, 3), "table", round(T, 3), "pitch", pitch, "half", round(half, 3))
        hy = max(.29, W/2+.14)
        hi = {"left": (np.array([.20, hy, T+.22]), F15, np.array([0., -1., 0.])), "right": (np.array([.20, -hy, T+.22]), F15, np.array([0., 1., 0.]))}
        q_hi, miss, room = pr.plan(hi); note(bot, "high posture miss mm", round(1000*miss, 1), "room", round(room, 2))
        q_bes, miss, room = pr.plan(goals(.08, .03), waist=None if posture is None else np.asarray(posture, float)[WAIST]); note(bot, "beside plan miss mm", round(1000*miss, 1), "room", round(room, 2))
        pr.path([spread_q(b), q_hi, q_bes], hand, [.5, .6, .7])                     # one flowing movement: SPREAD, high, beside
        e = pr.servo(lambda: goals(.045), .6, fing=hand, press=0., tol=(.012, .010), extra=1.0, settle=1, gain=.4)     # free air
        note(bot, "beside 4.5 cm error mm [ahead, left, up]: left", vec(e["left"]), "right", vec(e["right"]))
        if max(float(np.linalg.norm(e[s])) for s in SIDES) > .03:
            let_go(bot, b); return False, "beside: an arm missed by %d mm" % (1000*max(float(np.linalg.norm(e[s])) for s in SIDES))
        pr.zero()                                                                  # loads count from here: nothing held or pressed
        pr.servo(lambda: goals(-.03), 1.6, fing=hand, press=0., extra=.4, settle=1, gain=0., stop=both)     # integrator frozen
        L, R = pr.load("left"), pr.load("right"); note(bot, "touch loads N", round(L, 1), round(R, 1), "between", bot.between())
        if not bot.between() and min(L, R) < TOUCH:
            pr.servo(lambda: goals(-.06), .8, fing=hand, press=0., extra=.2, settle=1, gain=0., stop=both)
            L, R = pr.load("left"), pr.load("right"); note(bot, "touch again loads N", round(L, 1), round(R, 1), "between", bot.between())
            if not bot.between() and min(L, R) < TOUCH: let_go(bot, b); return False, "one palm did not touch: %.1f and %.1f N" % (L, R)
        tg = room_goals(bot, hands_now(b))                                         # the palms as they touch are the targets now
        P = PRESS
        pr.servo(lambda: tg(0.), .6, fing=hand, press=P, extra=.5, settle=1, gain=.1)     # pin: press is the only force
        cy = Carry(bot, b, ["left", "right"], T); note(bot, "pressed", P, "N loads", round(pr.load("left"), 1), round(pr.load("right"), 1))
        for dz in (.03, LIFT):
            pr.servo(lambda: tg(dz), 1., fing=hand, press=P, extra=.4, settle=1, gain=.25)
            if check(bot, pr, cy, "lift %.2f" % dz, P):
                if _SLIP[0] is None or _SLIP[0] <= .015: continue
                P = PRESS_MAX; pr.servo(lambda: tg(dz), .6, fing=hand, press=P, extra=.4, settle=1, gain=.25); continue     # held, but sliding: press more once
            P = PRESS_MAX; pr.servo(lambda: tg(dz), .6, fing=hand, press=P, extra=.4, settle=1, gain=.25)
            if check(bot, pr, cy, "lift %.2f, press more" % dz, P): continue
            pr.servo(lambda: tg(0.), 1., fing=hand, press=P, extra=.4, settle=1)
            let_go(bot, b); return False, "slipped at %.2f m" % dz
        bring(bot, b, pr, float(np.clip(.18+FIST_F+half, .34, .46)), P, 1.8)
        if not check(bot, pr, cy, "chest", P):
            bring(bot, b, pr, float(np.clip(.18+FIST_F+half, .34, .46)), PRESS_MAX, .8)
            if not check(bot, pr, cy, "chest, press more", PRESS_MAX): let_go(bot, b); return False, "lost on the way to my chest"
        hold = room_goals(bot, hands_now(b))                                       # at my chest: hold .6 s, then ask once more
        pr.servo(lambda: hold(0.), .6, fing=hand, press=P, extra=.2, settle=1, gain=.1)
        if not check(bot, pr, cy, "chest hold", P): let_go(bot, b); return False, "lost at my chest"
        if _SLIP[0] is not None and _SLIP[0] > .015:
            pr.servo(lambda: hold(0.), .4, fing=hand, press=PRESS_MAX, extra=.2, settle=1, gain=.1)
            if not check(bot, pr, cy, "chest slid, press more", PRESS_MAX): let_go(bot, b); return False, "slid out at my chest"
        return True, "between my palms at my chest, press %.0f N" % P
    except Exception:
        note(bot, "ERROR", traceback.format_exc()[-600:])
        try: let_go(bot, b)
        except Exception: pass
        return False, "ERROR in take_between"


def other_target(b, side, g, d):
    """where the other palm's grip centre goes to press the thing from the far side: (centre, f, q) in my frame now.
    The middle of the thing is where the gripping hand is now, offset as it was when the grip was planned.
    side kind: the far face opposite my grip (palm looks along u, the grip's inward direction).
    slanted (palm down on it): the far side is the free hand's own side; u is horizontal, across the fingers, and the free
    palm looks at the gripping side; contact at the middle, a bit below the grip, never lower than table + .05."""
    o = opp(side); s = sgn(o); H = hands_now(b); p0, f0, q0 = H[side]; dm = np.array(d["mid"], float)
    mid = p0[:2]+(dm-np.asarray(g["g"], float)[:2]) if g.get("g") is not None else dm
    if g.get("kind") == "slanted":
        fh = np.array([f0[0], f0[1]]); nf = float(np.linalg.norm(fh))
        fh = fh/nf if nf > .2 else np.array([1., 0.])
        u = np.array([-fh[1], fh[0], 0.])
        if u[1]*(-s) < 0: u = -u                                                    # points from the free side to the grip side
        W = float(g["W"]); Cf = np.array([mid[0], mid[1], 0.])-u*W/2; Cf[2] = max(p0[2]-.03, float(d["table"])+.05)     # free face, mid
        fo = np.array([1., 0., 0.])-u[0]*u; fo = fo/np.linalg.norm(fo)
        return Cf+FIST_F*fo-FIST_Q*u, fo, u
    u = np.array([-q0[0], -q0[1], 0.])
    if np.linalg.norm(u) < .2: u = np.array([p0[0]-mid[0], p0[1]-mid[1], 0.])
    u = u/np.linalg.norm(u); Cf = np.array([p0[0], p0[1], p0[2]])-u*(float(g["W"])-PALM)     # far face (PALM: the gripping hand's)
    fo = np.array([-u[1], u[0], 0.]); fo = fo if fo[0] >= 0 else -fo
    return Cf+FIST_F*fo-FIST_Q*u, fo, u


def _wait(bot, b, arm, g, d, note, high):
    """the other arm (only it moves; the holder's orders stay) goes to a waiting place 10 cm off its far face; high = via SPREAD and high"""
    side = arm.side; o = opp(side); A = Arm(b, o); wst = b.cmd[WAIST].copy(); hand = hand_g7(); T = float(d["table"])
    W = float(g["W"]); s = sgn(o)
    F, fo, qo = other_target(b, side, g, d); qw, e, room = A.plan(F-qo*.10, fo, qo, wst)
    if high:
        qh, _, _ = A.plan(np.array([.20, s*max(.29, W/2+.14), T+.22]), F15, np.array([0., -s, 0.]), wst)
        A.path([spread_q(b, (o,)), qh, qw], hand, [.5, .6, .6], settle=1)
    else: A.path([qw], hand, [.5])
    note(bot, "waiting", o, "err mm", round(1000*float(e), 1), "room", round(float(room), 2))
    return bool(e < .02)


def _free_out(b, arm):
    """on a false return: the free arm goes back out to SPREAD; the holder is not touched"""
    o = opp(arm.side); A = Arm(b, o); A.path([spread_q(b, (o,))], hand_g7(), [.8])


def ready(bot, b, arm, g, d, note):
    """before the lift, when one hand is not enough: the other arm goes out high to its waiting place; the grip is untouched"""
    _set_note(note)
    try: return _wait(bot, b, arm, g, d, note, True)
    except Exception:
        note(bot, "ERROR", traceback.format_exc()[-600:]); return False


def support(bot, b, arm, g, d, note, urgent=False):
    """the arm that grips keeps still; the other palm closes the last 10 cm from its waiting place, touches, presses gently.
    True when it touches (load or bot.between()).  Sets support.pair = Pair(b, arm) for carry."""
    _set_note(note); side = arm.side; o = opp(side); pr = Pair(b, arm); support.pair = pr
    b.firm = list(b.firm); b.firm[0 if o == "left" else 1] = 20                # the free fist takes full grip; the holder's stays
    try:
        F, fo, qo = other_target(b, side, g, d)
        if np.linalg.norm(hands_now(b)[o][0]-(F-qo*.10)) > .05: _wait(bot, b, arm, g, d, note, high=not urgent)
        F, fo, qo = other_target(b, side, g, d); tg = room_goals(bot, {side: hands_now(b)[side], o: (F, fo, qo)})
        pr.zero()                                                                  # the other arm is still and in the air now
        touch = lambda: bool(bot.between()) or pr.load(o) > TOUCH
        e = pr.servo(lambda: tg(0.), .8 if urgent else 1.2, fing={o: hand_g7()}, press=PRESS_OTHER, extra=.3 if urgent else 1., settle=1, stop=touch)
        tg2 = room_goals(bot, hands_now(b))                                        # touched: pin both as they are
        pr.servo(lambda: tg2(0.), .4, press=PRESS_OTHER, extra=.2, settle=1, gain=.1)
        Lh, Lo = pr.load(side), pr.load(o); bt = bool(bot.between())
        note(bot, "support", side, "to", o, "urgent" if urgent else "calm", "err mm", mm(e[o]), "loads", round(Lh, 1), round(Lo, 1), "between", bt)
        ok = bool(bt or Lo >= TOUCH)
        if not ok: _free_out(b, arm)
        return ok
    except Exception:
        note(bot, "ERROR", traceback.format_exc()[-600:])
        try: _free_out(b, arm)
        except Exception: pass
        return False


def carry(bot, b, g, note, up=0.):
    """after support: lift by up (straight up), then both hands to my chest, the relative pose kept; press 12.
    The gripping fingers' orders and firm stay exactly as they are."""
    _set_note(note); pr = getattr(support, "pair", None) or Pair(b); half = float(g.get("half", .1)) if g else .1
    try:
        if up > 0:
            H = hands_now(b); tg = {s: (H[s][0]+np.array([0., 0., float(up)]), H[s][1], H[s][2]) for s in SIDES}
            pr.servo(lambda: tg, 1.0, press=CARRY_PRESS, extra=.4, settle=1, gain=.25)
        bring(bot, b, pr, float(np.clip(.18+half, .30, .42)), CARRY_PRESS, 2.4)
        bt = bool(bot.between()); note(bot, "carry: up", up, "between", bt, "loads", round(pr.load("left"), 1), round(pr.load("right"), 1))
        return bt
    except Exception:
        note(bot, "ERROR", traceback.format_exc()[-600:]); return False


def let_go(bot, b):
    """fists out 8 cm and up while still closed, then open and back to SPREAD; ends there"""
    pr = Pair(b); b.firm = [2, 2]; H = hands_now(b); out = {}
    for s in SIDES:
        p, f, q = H[s]; out[s] = (p-.08*q+np.array([0., 0., .05]), f, q)            # -q is outward from the palm
    q_out, _, _ = pr.plan(out)
    pr.path([q_out], hands_fing(), [.5])                                         # out 8 cm, fists still closed
    pr.path([spread_q(b)], open_fing(), [.6])
