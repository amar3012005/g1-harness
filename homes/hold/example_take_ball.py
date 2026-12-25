"""Take a red ball wherever it is, stand or floor, into my left hand; tries again by itself."""
import math
LOG = []
LEFT_UP  = [.5,  .2, 0, -1., 0, 0, 0]       # folded close: my weight stays over my feet
RIGHT_UP = [.5, -.2, 0, -1., 0, 0, 0]
HANG_L, HANG_R = [.2, .15, 0, .6, 0, 0, 0], [.2, -.15, 0, .6, 0, 0, 0]
AHEAD, LEFT = 0.41, 0.17
DOWN = dict(palm=(-.5, 0, -1), fingers=(1, 0, -.5))

def see(bot, kind, near=None, n=3):
    got = []
    for _ in range(n):
        b = [x for x in bot.balls() if (x[2] > .6 if kind == "stand" else -.06 < x[2] < .3)]
        if near: b = [x for x in b if math.dist(x, near) < .25]
        if b:
            key = (lambda x: math.dist(x, near)) if near else \
                  (lambda x: -x[1]) if kind == "stand" else (lambda x: math.hypot(x[0], x[1]))
            got.append(min(b, key=key))
        bot.wait(.06)
    if not got: return None
    return [sorted(g[i] for g in got)[len(got)//2] for i in range(3)]

def bar_angle(bot):
    out = []
    for _ in range(4):
        b = [x for x in bot.balls() if x[2] > .6]
        if len(b) > 1:
            r, l = min(b, key=lambda x: x[1]), max(b, key=lambda x: x[1])
            if math.dist(l, r) > .2:
                out.append(math.degrees(math.atan2(r[0]-l[0], l[1]-r[1])))
        bot.wait(.06)
    return sorted(out)[len(out)//2] if out else 0.

def holding(bot): return bot.fingers()['holding']

def to_stand(bot, up=False):
    for _ in range(9):
        b = see(bot, "stand")
        if not b: return False
        dx, dy = b[0]-AHEAD, b[1]-LEFT
        a = 0. if up else bar_angle(bot)
        LOG.append(("stand ball", [round(x, 2) for x in b], round(a)))
        ok = .30 < b[0] < .46 and .02 < b[1] < .25
        if up:
            if ok: break
            bot.step_to(dx, dy, 0)
        elif not (ok and abs(a) < 10) and (abs(dx-.29) > .12 or abs(a) > 6 or abs(dy) > .08):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            bot.step_to(b[0]-(.70*c-LEFT*s), b[1]-(.70*s+LEFT*c), a)
        else:
            bot.hands(.9, 1); bot.arms(left=LEFT_UP, right=RIGHT_UP); bot.wait(1.); up = True
    else:
        return False
    return True

def servo(bot, off, kind, b, seconds, how={}, tol=.011, tries=4):
    """hand to `off` from the ball; look at ball and hand again until it is really there"""
    fix = [0., 0., 0.]
    for k in range(tries):
        want = [b[i]+off[i] for i in range(3)]
        bot.hand_to(*[want[i]+fix[i] for i in range(3)], seconds if k == 0 else .5, **how)
        n = see(bot, kind, b, 2)
        if n is None:
            LOG.append(("ball gone from its place", off)); return None
        b = n; h = bot.hand()
        e = [b[i]+off[i]-h[i] for i in range(3)]
        if max(map(abs, e)) < tol: break
        fix = [max(-.04, min(.04, fix[i]+.7*e[i])) for i in range(3)]
    LOG.append(("stage", off, "tries", k+1, "error", [round(x, 3) for x in e], "ball", [round(x, 3) for x in b]))
    if max(map(abs, e)) > .03: return None        # my hand is not where I want it: touch nothing
    return b

def over(bot):
    """from folded arms to the open hand high beside the ball"""
    b = see(bot, "stand")
    if not b: return None
    # from the folded pose hand_to finds a bad arm posture: swing out and up by my joints first
    bot.arms(left=[.1, .7, .2, -1., 0, 0, 0]); bot.wait(.6)
    bot.arms(left=[-1., .55, .25, -.6, 0, 0, 0]); bot.wait(1.)
    LOG.append(("swung up, hand", bot.hand()))
    bot.hands(-.2, 1)
    b = see(bot, "stand", b) or b
    bot.hand_to(b[0], b[1]+.10, b[2]+.14, 2., straight=False)
    b = servo(bot, (-.008, .10, .13), "stand", b, .6, tol=.02)
    return b

def grab_stand(bot):
    b = over(bot)
    return b is not None and grip(bot, b)

def grip(bot, b):
    for off, sec in (((-.008, .10, .004), 1.2), ((-.008, .055, .002), .7), ((-.002, .006, -.003), .7)):
        b = servo(bot, off, "stand", b, sec, tol=.011 if off[1] > .02 else .006, tries=4 if off[1] > .02 else 7)
        if b is None: return False
    at = (b[0], b[1], b[2])
    # half closed, not yet touching: is the ball still deep in my palm?
    bot.hands(.2, 1); bot.wait(.3)
    b = servo(bot, (-.002, .006, -.003), "stand", b, .4, tol=.007, tries=6)
    if b is None: return False
    close(bot, b, {})
    h = bot.hand(); bot.hand_to(h[0], h[1], h[2]+.05, 1.2); bot.hand_to(h[0], h[1], h[2]+.14, 1.2)
    ok = holding(bot); LOG.append(("lifted", ok))
    return ok

def leave_stand(bot):
    bot.hand_to(.28, .2, 1.1, 1.)
    bot.arms(left=LEFT_UP, right=RIGHT_UP); bot.wait(.8)
    if not back(bot, .45): return False
    bot.arms(left=HANG_L, right=HANG_R); bot.wait(1.2)
    return holding(bot)

def back(bot, far, speed=.3):
    """walk backwards with my balance watched; stop at once when I lean"""
    o = bot.where(); tr = []; got = 0; ok = True; v = .25; ways = []
    for k in range(70):
        f = bot.feel(); w = bot.where()
        got = math.hypot(w['x']-o['x'], w['y']-o['y'])
        tr.append((round(got, 2), round(v, 2), round(f['lean_ahead_deg']), round(f['lean_left_deg'])))
        if got > far: break
        pace = got - ways[-5] if len(ways) >= 5 else 0.
        ways.append(got)
        if pace < .04: v = min(.85, v+.03)        # push harder while nothing moves
        elif pace > .12: v = max(.15, v-.04)
        if abs(f['lean_ahead_deg']) > 8 or abs(f['lean_left_deg']) > 8:
            ok = False; break
        bot.walk(-v, 0, 0); bot.wait(.12)
    bot.stand(); bot.wait(.6)
    LOG.append(("back", round(got, 2), tr[::4]))
    return ok and got > .2

def from_stand(bot):
    if not to_stand(bot): return False
    grab_stand(bot)
    return leave_stand(bot)

def close(bot, at, how):
    """still hand, slow grip"""
    r = lambda v: [round(x, 3) for x in v]
    for g in (.2, .4, .55, .7):
        bot.hands(g, 1); bot.wait(.35)
        n = [x for x in bot.balls() if math.dist(x, at) < .15]
        LOG.append(("grip", g, "hand", r(bot.hand()), "ball", r(n[0]) if n else None, "thumb", r(bot.fingers()['force'][:3]), holding(bot)))
    bot.wait(.5)

def from_floor(bot):
    for _ in range(6):
        b = see(bot, "floor")
        if not b: return False
        LOG.append(("floor ball", [round(x, 2) for x in b]))
        dx, dy = b[0]-.36, b[1]-.14
        if .27 < b[0] < .45 and .05 < b[1] < .23: break
        d = math.hypot(b[0], b[1])
        if d > 3.: return False           # too far or rolling off: another ball is better
        if d < .62:                       # near my feet: step back, do not kick it
            back(bot, .35)
        elif d > 1.1:                     # face it, stop short
            t = math.atan2(b[1], b[0])
            bot.step_to((d-.75)*math.cos(t), (d-.75)*math.sin(t), math.degrees(t))
        else:
            bot.step_to(dx, dy, 0)
    else:
        return False
    bot.hands(-.2, 1)
    bot.bend(1., 2.5); bot.move_joints({"waist_pitch": .45}, 1.)
    b = see(bot, "floor", n=4) or b
    bot.hand_to(b[0]-.03, b[1]+.02, b[2]+.16, 2., straight=False, **DOWN)
    for off, sec in (((0, 0, .09), 1.), ((0, 0, .02), .8)):
        n = servo(bot, off, "floor", b, sec, DOWN, tol=.015)
        if n is None: break                       # my hand may cover it: go by where it was
        b = n
    if n is None: bot.hand_to(b[0], b[1], b[2]+.015, .8, **DOWN)
    at = (b[0], b[1], b[2]); LOG.append(("floor: hand", bot.hand(), "ball", b))
    close(bot, at, DOWN)
    h = bot.hand(); bot.hand_to(h[0], h[1], h[2]+.12, 1., **DOWN)
    ok = holding(bot); LOG.append(("picked up", ok))
    bot.move_joints({"waist_pitch": 0.}, 1.); bot.bend(0, 2.5)
    bot.arms(left=HANG_L, right=HANG_R); bot.wait(1.)
    return ok and holding(bot)

def take(bot, tries=5):
    for k in range(tries):
        if holding(bot): return True
        if see(bot, "stand"): r = from_stand(bot)
        elif see(bot, "floor"): r = from_floor(bot)
        else:                              # turn the chest to look around
            for y in (.8, -.8):
                bot.move_joints({"waist_yaw": y}, 1.)
                b = see(bot, "stand") or see(bot, "floor")
                if b: break
            bot.move_joints({"waist_yaw": 0.}, 1.)
            if not b: bot.note("I see no ball anywhere"); return False
            bot.step_to(0, 0, 45 if y > 0 else -45); r = False
        LOG.append(("try", k+1, "ball in hand" if r else "not yet"))
        if not r: bot.hands(-.2, 1)
    return holding(bot)

def show(bot):
    for x in LOG: bot.note(x)

def run(bot):
    r = take(bot); show(bot); bot.note("END holding: %s" % r)
