"""One G1 with all connected skills.  Every skill starts from where the robot stands and ends standing.  Each returns what the robot itself could notice, never the referee's view."""
import os, json, numpy as np, mujoco
from journey import ROOT, body as JB
from teach.pm_tracker import DEFAULT, DT, SUB
from teach.rax_pick.env import PickEnv, CLOSED
from teach.restack.worker import AHEAD, wrap
from journey.plan import LOOP
from teach.live.publish import Live
from bowling import swing as S
from bowling.bowl import Bowler, CHIN
from . import world as W
GROUND = os.path.join(ROOT, "journeys", "hills-exam", "skill_words"); SWING = os.path.join(ROOT, "bowling", "swing_.1.json")


class Robot(JB.Explorer):
    prepare = Bowler.prepare; sit = np.zeros(3)

    def __init__(self):
        PickEnv.__init__(self, 0, W.build()); m = self.m; self.gait = JB.Steps(self); R = mujoco.Renderer; self.eye, self.eyez, self.big, self.bigz = R(m, 240, 320), R(m, 240, 320), R(m, 720, 960), R(m, 720, 960); self.eyez.enable_depth_rendering(); self.bigz.enable_depth_rendering(); self.sw = S.Swing(); self.go = None

    def reset(self, seed, start=None, limit_s=1500, label=None):
        m, d = self.m, self.d; self.rng = np.random.default_rng([seed, 3]); mujoco.mj_resetData(m, d); self._sonic_reset(); self.L = W.layout(seed); h, t = W.dress(m, d, self.L)
        for r in (self.rgb, self.dep, self.eye, self.eyez, self.big, self.bigz):
            r._gl_context.make_current() if r._gl_context else None; mujoco.mjr_uploadHField(m, r._mjr_context, h); mujoco.mjr_uploadTexture(m, r._mjr_context, t)
        if start is not None: d.qpos[:2] = start
        self.b13 = np.zeros(13); self.bow_goal = np.zeros(13); self.bow_rate = .8; d.qpos[3] = 1.; d.qpos[self.qa] = DEFAULT; mujoco.mj_kinematics(m, d); d.qpos[2] += .005 - min(d.geom_xpos[g, 2] - m.geom_size[g, 0] for g in self.feet); mujoco.mj_forward(m, d)
        self.q_cmd = DEFAULT.copy(); self.gait.reset(); self.steps = 0; self.limit = int(limit_s / DT); self.fell = False; self.lean = 0.; self.imu_bias = np.radians(self.rng.normal(0, .3, 3)); self.up = DEFAULT[12:].copy(); self.up_goal = self.up.copy(); self.up_rate = 1.5; self.h = np.zeros(2); self.h_goal = np.zeros(2); self.v = np.zeros(3); self.walk = False; self.yaw = 0.; self.est = None; self.hands_ = {}; self.m.actuator_gainprm[self.ha, 0] = 2.; self.m.actuator_biasprm[self.ha, 1] = -2.
        self.off = np.zeros(3); self.gone = None; self.scale = self.rng.normal(0, .012); self.path = []; self.log = []; self.live = Live("alone", label, m.nq, seed=int(seed)) if label else None; self.Q = [np.concatenate([DEFAULT, [0, 0, 0, 0]])] * (AHEAD + 1); self.reel = []; self.has = None; self.go = None; self.run(1.); self.t0 = self.steps; self.seed = seed

    # ------------------------------------------------------------ one tick
    def tick(self):
        if self.go is not None: i = min(int((self.steps - self.go) * DT * 1000), len(self.P) - 1); self.up[:10] = self.P[i]; self.up_goal[:10] = self.up[:10]
        super().tick()
        if self.steps % 2 == 0: self.reel.append(self.d.qpos.astype(np.float32).copy())

    def _physics(self):
        if self.go is None:
            k = min(1., np.abs(self.b13).max() / 1.5)      # bent down I steer both arms myself (the shared code does it for the right one only)
            if k > 0: a = self.act[15:22]; self.d.ctrl[a] = (1 - k) * self.d.ctrl[a] + k * self.up[3:10]
            return PickEnv._physics(self)
        real = mujoco.mj_step

        def one(m, d, *a): real(m, d, *a); self.aim_now()
        mujoco.mj_step = one
        try: Bowler._physics(self)
        finally: mujoco.mj_step = real
        self.film.clear()

    def aim_now(self):
        """every millisecond of the swing: where would the ball go if I let go now?  Open the fingers when that is the stumps.  (Speed and place of my own hand are exact here.)"""
        d = self.d; v = d.qvel[self.bv:self.bv + 2]; c, s = np.cos(self.fr[2]), np.sin(self.fr[2]); p = d.qpos[self.bq:self.bq + 2] - self.fr[:2]; k = len(self.feel) % SUB; self.feel.append((c * p[0] + s * p[1], -s * p[0] + c * p[1], c * v[0] + s * v[1], -s * v[0] + c * v[1])); t = (self.steps - self.go - AHEAD) * DT + k * DT / SUB
        if self.fingers_open or not self.plan.get("aim"): return
        if self.t0_let - .035 < t < self.t0_let + .05:
            x, y, vx, vy = self.feel[-1]; o = self.feel[-11]; g = self.plan["delay"] / .010; vx, vy = vx + (vx - o[2]) * g, vy + (vy - o[3]) * g; line = y + vy / max(vx, 1.) * (9. - x) + self.plan["drift"]; self.t_let = t if line <= 0 else 99.
        elif t >= self.t0_let + .05: self.t_let = min(self.t_let, t)

    def calm(self): g = self.gait; g.lift, g.period, g.low, g.jog_goal = .09, 1.1, 0., 0.; g.want[:] = 0; self.v = np.zeros(3)
    def still(self, s=.8): self.v = np.zeros(3); self.gait.jog_goal = 0.; self.run(.5); self.walk = False; self.run(s)
    def pose(self): P = np.array([self.place() for _ in range(12)]); return np.array([P[:, 0].mean(), P[:, 1].mean(), P[0, 2] + wrap(P[:, 2] - P[0, 2]).mean()])
    def arms_down(self):
        k = 3 if self.has is None else 10; self.up_goal[k:] = DEFAULT[12 + k:]; self.up_goal[:3] = 0; self.run(.6)

    # ------------------------------------------------------------ eyes
    def see(self, cam="eyes"):
        """picture, and for every pixel its place in my level frame: ahead, left, up from the floor"""
        return JB.Body(self)._depth(self.big, self.bigz, cam)

    def level(self): B = np.zeros(9); mujoco.mju_quat2Mat(B, self.quat()); B = B.reshape(3, 3); y = np.arctan2(B[1, 0], B[0, 0]); c, s = np.cos(-y), np.sin(-y); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ B

    def ray(self, u, v, cam="eyes"):
        """direction of a pixel in my level frame, and the focal length in pixels"""
        i = self.m.camera(cam).id; f = 360 / np.tan(np.radians(self.m.cam_fovy[i]) / 2); X = np.array([(u - 479.5) / f, -(v - 359.5) / f, -1]); return self.level() @ self._fk(self.encoders()).cam_xmat[i].reshape(3, 3) @ X, f

    def low(self, p):
        """level frame (up from the floor) to pelvis frame"""
        k = self._fk(self.encoders()); B = self.level(); fl = min((B @ k.geom_xpos[g])[2] for g in self.feet) - .005; return B.T @ (np.asarray(p) + [0, 0, fl])

    def reds(self, cam="eyes"):
        """red balls I see: middle of each in my level frame"""
        import cv2; im, P = self.see(cam); a = im.astype(int); M = ((a[..., 0] > 80) & (a[..., 0] > 2.6 * a[..., 1]) & (a[..., 0] > 2.6 * a[..., 2])).astype(np.uint8); n, lab, _, _ = cv2.connectedComponentsWithStats(M); out = []
        for j in range(1, n):
            v, u = np.nonzero(lab == j); p = P[v, u]; p = p[np.isfinite(p[:, 0])]
            if len(p) > 12: r = self.ray(u.mean(), v.mean(), cam)[0]; out.append(np.median(p, 0) + r / np.linalg.norm(r) * W.BALL_R * .7)
        return out

    def stumps(self):
        """(bearing to the left in rad, distance, pixels) of the yellow stumps, or None"""
        self.big.update_scene(self.d, "eyes"); a = self.big.render().astype(int); M = (a[..., 0] > 100) & (a[..., 1] > .7 * a[..., 0]) & (a[..., 2] < .48 * a[..., 0]) & (a[..., 1] < 1.08 * a[..., 0]); v, u = np.nonzero(M)
        if len(u) < 25: return None
        r, f = self.ray(u.mean(), v.mean()); return float(np.arctan2(r[1], r[0])), float(f * .71 / (np.percentile(v, 98) - np.percentile(v, 2) + 1)), int(len(u))

    # ------------------------------------------------------------ skills
    def cross(self):
        self.calm(); me = self; z = self.pose(); t0 = self.steps

        class Body(JB.Body):      # the skill counts from where it starts
            def _in(s, p): c, n = np.cos(z[2]), np.sin(z[2]); q = np.asarray(p) - z; return [round(float(c * q[0] + n * q[1]), 3), round(float(-n * q[0] + c * q[1]), 3), round(float(wrap(q[2])), 3)]
            def _t(s): return (me.steps - t0) * DT
            def where(s): p = s._in(me.place()); return dict(x=p[0], y=p[1], heading=p[2], seconds=round(s._t(), 2))
            def look(s): r = super().look(); r["me"] = s._in(r["me"]); return r
        old, JB.Body = JB.Body, Body; lim, self.limit = self.limit, min(self.limit, self.steps + int(90 / DT))
        try: err, T = JB.drive(self, GROUND, LOOP)
        finally: JB.Body = old; self.limit = lim
        self.trace = T
        if self.fell: raise RuntimeError("fell")
        self.calm(); self.arms_down(); self.still(); return ("I stopped before the end: " + err[-200:]) if err else "My legs say: done, the orange pole is right in front of me."

    def step_to(self, ahead, left, turn=0., limit=45, tol=.05):
        """walk to a place in my own frame, then face `turn` (rad, left positive)"""
        self.calm(); p0 = self.pose(); c, s = np.cos(p0[2]), np.sin(p0[2]); goal = np.array([p0[0] + c * ahead - s * left, p0[1] + s * ahead + c * left]); Y = p0[2] + turn; self.walk = True; e = p0.copy(); ok = 0; push = 0.; mark = 9.; stuck = 0; far = np.hypot(ahead, left) > .7
        for k in range(int(limit / DT)):
            p = self.place(); e = np.array([*(e[:2] * .8 + p[:2] * .2), e[2] + .3 * wrap(p[2] - e[2])]); r = goal - e[:2]; l = np.hypot(*r); far = far and l > .35; w = wrap((np.arctan2(r[1], r[0]) if far else Y) - e[2]); c, s = np.cos(e[2]), np.sin(e[2]); b = np.array([c * r[0] + s * r[1], -s * r[0] + c * r[1]])
            err = l + .3 * abs(w)
            if k % 40 == 39:      # every 0.8 s: did that bring me closer?
                if mark - err < .015: stuck += 1; push = min(.12, push + .04)
                else: stuck = 0
                mark = err
                if stuck > 4: break
            if far: self.v = np.array([np.clip(1.2 * l, .2 + push, .6) if abs(w) < .5 else 0., 0, np.clip(1.6 * w, -.6, .6)])
            else:
                u = np.where(np.abs(b) < tol, 0., np.sign(b) * np.clip(np.abs(b) * 1.5, [.22 + push, .25 + push], .6)); u[1] = np.clip(u[1], -.4, .4); u[0] = min(u[0], -.3 - push) if u[0] < 0 else u[0]; self.v = np.array([*u, np.clip(1.6 * w, -.5, .5)]); ok = ok + 1 if l < tol * 1.5 and abs(w) < .05 else 0
                if ok > 8: break
            self.tick()
        self.still(); p = self.pose() - p0; c, s = np.cos(p0[2]), np.sin(p0[2]); return "I now stand %.2f m ahead and %.2f m left of where I was, turned %d deg.%s" % (c * p[0] + s * p[1], -s * p[0] + c * p[1], round(np.degrees(wrap(p[2]))), "" if ok > 8 else " I did not get quite where I wanted.")

    def hand_at(self, side="left"): return self.hand(side, self._fk(self.encoders()))[0]

    def reach(self, goal, seconds, palm=(0, -1, 0), fingers=(1, 0, 0), straight=True, fixes=2, side="left"):
        """a hand to goal(), a place in the pelvis frame worked out anew at every correction because I sway.  Path first, then corrected at rest: my arms follow 0.2 s late"""
        K = self.__dict__.setdefault("hands_", {}); a, fix, q = K.get(side, (None, None, None)) if straight else (None,) * 3; J, U = (slice(15, 22), slice(3, 10)) if side == "left" else (slice(22, 29), slice(10, 17)); now = self.up_goal.copy(); base = self.q_cmd.copy(); base[12:15] = now[:3]
        if q is None: q = base.copy(); q[J] = now[U]; fix = np.zeros(3); a = None
        q[12:15] = now[:3]; n = max(2, int(seconds / .1)); G = np.asarray(goal(), float); ik = lambda p, q, t: self.ik(side, p, fingers=fingers, palm=palm, use_waist=False, seed=q, tries=t); u = np.arange(1, n + 1) / n; u = u * u * (3 - 2 * u); Q = []
        if a is None: e = ik(G, q, 8); Q = [q + (e["q"] - q) * v for v in u]
        else:
            x = q
            for v in u: x = ik(a + (G - a) * v + fix, x, 1)["q"]; Q.append(x)
        for q in Q: self.up_goal[U] = q[J]; self.run(.1)
        for _ in range(fixes): self.run(.4); G = np.asarray(goal(), float); H = np.mean([self.hand_at(side) for _ in range(5)], 0); fix = np.clip(fix + .8 * (G - H), -.09, .09); q = ik(G + fix, q, 1)["q"]; self.up_goal[U] = q[J]
        self.run(.3); K[side] = (G, fix, q)

    BENT = np.array([-2.28, 1.92, -.56]); PITCH = .92

    def bend(self, amount, seconds=3.):
        """0 upright .. 1 so low at hips and knees that a hand reaches the floor"""
        g = np.zeros(13)
        for o in (0, 6): g[[o, o + 3, o + 4]] = amount * (self.BENT - DEFAULT[[o, o + 3, o + 4]])
        g[12] = amount * self.PITCH; self.v = np.zeros(3); self.walk = False; self.bow_rate = max(.02, float(np.abs(g - self.b13).max()) / seconds); self.bow_goal = g; self.run(seconds + .6)

    def holding(self):
        """a ball stays with my closed left hand (stands for what fingers and palm feel)"""
        if self.h[0] < .4: self.has = None; return False
        c = self.d.xpos[self.wr["left"]] + self.d.xmat[self.wr["left"]].reshape(3, 3) @ [.1325, -.0465, 0]; near = [n for n in W.BALLS if np.linalg.norm(self.d.xpos[self.m.body(n).id] - c) < .07]; self.has = near[0] if near else None; return bool(near)

    def bowl(self, extra=None):
        if not self.holding(): return "I cannot bowl: I have no ball in my hand."
        self.calm(); self.up_goal[3:10] = DEFAULT[15:22]; self.run(1.3)      # the hand at my chin would hide the stumps
        for _ in range(2):
            A = [x for x in (self.stumps() for _ in range(6)) if x]
            if len(A) < 4: return "I cannot bowl: I do not see the yellow stumps in front of me."
            b, D = float(np.mean([x[0] for x in A])), float(np.median([x[1] for x in A]))
            if abs(b) > .05: self.step_to(0, 0, b)
        if not 12.6 < D < 16.5: return "I cannot bowl from here: the stumps are about %.1f m away; I need 13 to 16 m, because I run up first." % D
        P = self.see()[1]; P = P[np.isfinite(P[..., 0])]; K = P[(P[:, 0] > .6) & (P[:, 0] < 4.5) & (abs(P[:, 1]) < .45) & (P[:, 2] > .12) & (P[:, 2] < 1.6)]
        if len(K) > 60: return "I cannot bowl from here: something stands in my run-up, %.1f m ahead." % np.percentile(K[:, 0], 5)
        plan = json.load(open(SWING)); plan.update(phase=.65, early=-.03, finger=20, waist=1, before=2.2, back=0, y0=-1.62, aim=1, delay=.010, drift=.72); plan.update(extra or {}); y0 = plan["y0"]; me = self.pose(); self.D = D; q = self.d.qpos; true = np.array([q[0], q[1], np.arctan2(2 * (q[3] * q[6] + q[4] * q[5]), 1 - 2 * (q[5] ** 2 + q[6] ** 2))])
        run = b + np.arcsin(y0 / D); frame = lambda o: np.array([o[0] + np.cos(o[2] + b) * D - 9 * np.cos(o[2] + run), o[1] + np.sin(o[2] + b) * D - 9 * np.sin(o[2] + run), o[2] + run]); F = frame(me); self.fr = frame(true)      # the stumps stand at (9, 0) of this frame
        self.calm(); self.plan = plan; self.up_rate = 2.; self.up_goal[3:10] = CHIN; self.run(1.2); self.share = np.ones(10); self.prepare(plan); self.t0_let = self.t_let; self.t_let = 99. if plan["aim"] else self.t_let; m = self.m
        self.bg = m.geom(self.has).id; j = m.joint(self.has + "_free"); keep = self.bq, self.bv; self.bq, self.bv = j.qposadr[0], j.dofadr[0]; self.fine, self.film, self.feel, self.after, self.fingers_open, self.let = [], [], [], False, False, None
        e = me.copy(); self.walk = True; self.v[:] = [1.2, 0, 0]; self.gait.jog_goal = 1.; t = 0
        try:
            while True:
                p = self.place(); e = np.array([*(e[:2] * .7 + p[:2] * .3), e[2] + .3 * wrap(p[2] - e[2])]); r = e[:2] - F[:2]; c, s = np.cos(F[2]), np.sin(F[2]); x, y = c * r[0] + s * r[1], -s * r[0] + c * r[1]
                if t > 900 or (x > -.15 - plan["before"] and (self.gait.ph - plan["phase"]) % 1. < .04): break
                self.v[2] = np.clip(-2 * wrap(e[2] - F[2]) - .8 * (y - y0), -.4, .4); self.run(DT); t += 1
            self.v[2] = 0; self.hand = [("_hand_" in m.body(m.geom_bodyid[g]).name or "wrist" in m.body(m.geom_bodyid[g]).name) for g in range(m.ngeom)]; self.go = self.steps
            for k in range(int((AHEAD * DT + self.lead + self.T + 1.) / DT)):
                if k * DT > 2.4: self.v[0] = max(0., self.v[0] - .03); self.gait.jog_goal = 0.
                self.run(DT)
        finally:
            self.go = None; self.bq, self.bv = keep; self.last = (np.array(self.fine), np.array(self.feel), self.let); self.__dict__.pop("hand", None)
        self.has = None; self.h_goal[0] = 0.; self.calm(); self.walk = False; self.up_goal = DEFAULT[12:].copy(); self.run(2.5); return "I bowled. The ball has left my hand. Look to see what it did."
