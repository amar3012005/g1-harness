"""The way I picked up my first ball, for every thing: waist and arm planned together, then every
0.2 s each arm joint is measured and its own error is added up, while the target is taken anew.

NOT RUN YET.  Body.fk and Body.send wait for the two new orders of my body (forward kinematics,
joint rows); everything else is independent of how they will be called."""
import math, numpy as np

WAIST = [12, 13, 14]; ARM = {"left": list(range(15, 22)), "right": list(range(22, 29))}
CORR_MAX = .5; TICKS = 10                                            # 10 ticks = 0.2 s


def unit(v): v = np.asarray(v, float); return v/np.linalg.norm(v)


def orient(side, pitch, yaw=0., roll=0.):
    """fingers and palm in the level frame, degrees.  pitch: fingers below horizontal; yaw > 0: turned
    inward; roll 0: palm inward, 90: palm down"""
    s = 1 if side == "left" else -1; p, y, r = np.radians([pitch, yaw, roll])
    ahead, inward, up = np.array([1., 0, 0]), np.array([0, -s, 0.]), np.array([0, 0, 1.])
    h = math.cos(y)*ahead+math.sin(y)*inward; lat = -math.sin(y)*ahead+math.cos(y)*inward
    return math.cos(p)*h-math.sin(p)*up, math.cos(r)*lat+math.sin(r)*(-math.sin(p)*h-math.cos(p)*up)


def grip_plan(width, height, y, angle=None, side="left"):
    """from width and height alone: the way to hold, where the middle of my grip goes, how far I open and close.
    The ball (66 mm wide) was held at 0.30 -> 0.72; wider things need less, thinner ones more"""
    s = 1 if side == "left" else -1
    tight = float(np.clip(.72+(.066-width)*10, .5, 1.1)); pre = float(np.clip(.30-(width-.066)*12, -.2, .35))
    if height < .115:                                                # low and round or lying: straddle it from above, thumb near side, fingers far side
        yaw = float(np.clip(200*(.18-abs(y)), 0, 25))
        if angle is not None: yaw = float(np.clip(-s*math.degrees(angle), -15, 60))      # long things: fingers across the narrow side
        return dict(kind="top", pitch=45., yaw=yaw, roll=90., pre=pre, tight=tight, ahead=.006, inward=.002,
                    up=max(.5*height+.010, .034), far=.10, near=.012, across=.003)
    back = min(.022, max(0, 1.1*(.5*width-.03)))                      # tall: from the side; my thumb must pass in front of a wide thing
    return dict(kind="side", pitch=0., yaw=8.6, roll=0., pre=min(pre, 0.), tight=tight, ahead=-back, inward=-max(0, .5*width-.036),
                up=min(max(.4*height, .052), height-.02), far=.095, near=.02, across=.004)


class Body:
    """everything that depends on the names of my orders is here"""
    def __init__(s, bot, side):
        s.bot, s.side = bot, side; s.names = list(bot.joints()); J = bot.joints(); s.lo = np.array([J[n][1] for n in s.names]); s.hi = np.array([J[n][2] for n in s.names])

    def q(s): J = s.bot.joints(); return np.array([J[n][0] for n in s.names])
    def fk(s, q): raise NotImplementedError("waits for the forward kinematics order: 29 joints -> middle of grip, fingers, palm")
    def send(s, goal, hand, ticks): raise NotImplementedError("waits for the joint row order")


class Arm:
    def __init__(s, bot, side):
        s.b = Body(bot, side); s.side = side; s.ids = ARM[side]; s.sign = 1 if side == "left" else -1
        s.want = None; s.corr = np.zeros(7); s.cmd = s.b.q(); s.hand = 0.

    def nominal(s): return np.array([-.3, .25*s.sign, 0, .3, 0, 0, 0])

    def solve(s, pos, f, p, q0, free, post, weight, rounds=12):
        """joints that bring the hand to pos/f/p and stay near a natural posture"""
        q = np.array(q0, float); free = np.array(free); lo = s.b.lo[free]+.03; hi = s.b.hi[free]-.03

        def res(q):
            c, a, b = s.b.fk(q); return np.concatenate([(c-pos)/.005, (a-f)/.05, (b-p)/.05, (q[free]-post)*weight])
        r = res(q); lam = 1e-2
        for _ in range(rounds):
            J = np.zeros((len(r), len(free)))
            for j, k in enumerate(free): q1 = q.copy(); q1[k] += 1e-3; J[:, j] = (res(q1)-r)/1e-3
            H = J.T@J
            for _ in range(6):
                d = -np.linalg.solve(H+lam*np.diag(np.diag(H))+1e-6*np.eye(len(free)), J.T@r); d *= min(1, .4/(np.abs(d).max()+1e-9))
                q1 = q.copy(); q1[free] = np.clip(q[free]+d, lo, hi); r1 = res(q1)
                if r1@r1 < r@r: break
                lam *= 6
            else: break
            small = np.abs(q1-q).max() < 1e-3; q, r = q1, r1; lam = max(lam/6, 1e-5)
            if small: break
        return q, float(np.linalg.norm(s.b.fk(q)[0]-pos))

    def plan_waist(s, pos, f, p):
        """waist turn and lean that leave the arm in a comfortable posture; also tells whether I stand well (error in m)"""
        free = [12, 14]+s.ids; q0 = s.b.q(); q0[WAIST] = 0; q0[s.ids] = s.nominal() if s.want is None else s.want
        q, e = s.solve(pos, f, p, q0, free, np.r_[0, .05, s.nominal()], np.r_[2.5, 1.5, np.full(7, .35)], 40); return q[WAIST], e

    def servo(s, target, seconds, hand=None, waist=None, gain=.4, tol=None, extra=1.5, settle=1):
        """target() -> pos, fingers, palm in my frame NOW.  tol = (m, m across the fingers).  Returns (error, error across)"""
        q = s.b.q(); p0, f0, m0 = s.b.fk(q); w0 = s.cmd[WAIST].copy(); w1 = w0 if waist is None else np.asarray(waist, float)
        h0 = s.hand; h1 = h0 if hand is None else hand; n = max(1, round(seconds*50/TICKS)); good = 0; mean = None
        if s.want is None: s.want = q[s.ids].copy(); s.corr = (s.cmd-q)[s.ids]
        for k in range(1, n+int(extra*50/TICKS)+1):
            a = min(1, k/n); pt, ft, mt = target(); f = unit(f0+a*(ft-f0)); m = m0+a*(mt-m0); m = unit(m-f*(m@f))
            q0 = q.copy(); q0[s.ids] = s.want; best, _ = s.solve(p0+a*(pt-p0), f, m, q0, s.ids, s.nominal(), np.full(7, .12)); s.want = best[s.ids]
            goal = s.cmd.copy(); goal[WAIST] = w0+a*(w1-w0); goal[s.ids] = np.clip(s.want+s.corr, s.b.lo[s.ids]+.01, s.b.hi[s.ids]-.01)
            s.hand = h0+a*(h1-h0); s.b.send(goal, s.hand, TICKS); s.cmd = goal
            q = s.b.q(); s.corr = np.clip(s.corr+gain*(s.want-q[s.ids]), -CORR_MAX, CORR_MAX)
            pt, ft, mt = target(); d = s.b.fk(q)[0]-pt; mean = d if mean is None else .6*mean+.4*d
            side = unit([-ft[1], ft[0], 0]); e, across = float(np.linalg.norm(mean)), float(abs(mean@side))
            good = good+1 if tol and e < tol[0] and across < tol[1] and abs(d@side) < 1.5*tol[1] else 0
            if k >= n and (tol is None or good >= settle): break
        return e, across
