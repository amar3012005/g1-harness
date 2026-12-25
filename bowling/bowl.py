"""The whole G1 bowls: run-up, ball at the chin, straight-arm swing over the top, fingers open, follow-through.
Legs and balance: the frozen SONIC controller.  Waist and bowling arm during the swing: the calculated path plus its calculated motor torques."""
import json, os, numpy as np, mujoco
from . import world as W, swing as S
from journey.body import Steps
from teach.pm_tracker import DEFAULT, DT, SUB
from teach.rax_pick.env import PickEnv, CENTER, CLOSED
from teach.restack.worker import Worker, AHEAD, wrap
HERE = os.path.dirname(os.path.abspath(__file__)); DRIVE = np.arange(12, 22); KP = np.array([300., 300, 300, 150, 150, 100, 100, 40, 40, 40]); KD = np.array([12., 12, 12, 5, 5, 3, 3, 1, 1, 1])
CHIN = np.array([-1.1, .15, -.3, -.6, 0, 0, 0.])      # ball held in front of the chest: shoulder forward, elbow bent


class Bowler(Worker):
    def __init__(self): PickEnv.__init__(self, 0, W.build()); self.gait = Steps(self); self.sw = S.Swing()

    def _track(self): pass

    def start(self, x0, seed, plan, grip):
        m, d = self.m, self.d; self.rng = np.random.default_rng([seed, 5]); mujoco.mj_resetData(m, d); self._sonic_reset(); self.b13 = np.zeros(13); self.bow_goal = np.zeros(13); self.bow_rate = .8; d.qpos[0] = x0; d.qpos[1] = plan.get("y0", 0.); d.qpos[3] = 1.; self.up = DEFAULT[12:].copy(); self.up[3:10] = CHIN; q = DEFAULT.copy(); q[12:] = self.up; d.qpos[self.qa] = q; d.qpos[self.hq[:7]] = CLOSED["left"] * .45
        mujoco.mj_kinematics(m, d); d.qpos[2] += .005 - min(d.geom_xpos[g, 2] - m.geom_size[g, 0] for g in self.feet); mujoco.mj_forward(m, d); w = self.wr["left"]; self.at = np.array(plan.get("sit", [0., 0, 0])); d.qpos[self.bq:self.bq + 3] = d.xpos[w] + d.xmat[w].reshape(3, 3) @ (CENTER["left"] + self.at); mujoco.mj_forward(m, d)
        self.q_cmd = q.copy(); self.gait.reset(); self.steps = 0; self.limit = 5000; self.fell = False; self.lean = 0.; self.imu_bias = np.radians(self.rng.normal(0, .3, 3)); self.up_goal = self.up.copy(); self.up_rate = 2.; self.h = np.array([grip, 0.]); self.h_goal = self.h.copy(); self.v = np.zeros(3); self.walk = False; self.yaw = 0.; self.live = None; self.Q = [np.concatenate([q, [grip, 0, 0, 0]])] * (AHEAD + 1); self.go = None; self.open_at = None; self.film = []; self.grip = grip; self.plan = plan; self.fingers_open = False
        g = self.ha[:7]; k = plan.get("finger", 8.); m.actuator_gainprm[g, 0] = k; m.actuator_biasprm[g, 1] = -k; m.actuator_biasprm[g, 2] = -.1      # firm grip; the motors' real torque limits still hold
        self.share = np.r_[np.full(3, plan.get("waist", 1.)), np.ones(7)]; self.prepare(plan); self.run(1.)

    def track(self): return np.zeros(3)      # no room tracking needed here

    def prepare(self, plan):
        """swing path and the torques it needs, 1000 times a second; before it a calm way from the chin to the start"""
        s = self.sw; x = np.array(plan["x"]); t, q, v, a = s.path(x); z = plan.get("slower", 1.); t = t * z; self.T = float(t[-1]); from scipy.interpolate import CubicSpline
        c = CubicSpline(t, q); lead = plan.get("lead", .6); n = int((lead + self.T + .5) * 1000); Q = np.zeros((n, 10)); f0 = np.r_[0, 0, 0, CHIN]; f1 = np.r_[S.REST, s.elbow, 0, 0, 0]
        for i in range(n):
            u = i / 1000 - lead
            if u < 0: e = np.clip(1 + u / lead, 0, 1); e = e ** 3 * (10 - 15 * e + 6 * e * e); Q[i] = f0 + (f1 - f0) * e
            else: Q[i] = np.r_[c(min(u, self.T)), s.elbow, 0, 0, 0]
        V = np.gradient(Q, .001, axis=0); A = np.gradient(V, .001, axis=0); F = np.zeros_like(Q); m, d = s.m, s.d
        for i in range(0, n, 5):
            d.qpos[:] = m.qpos0; d.qpos[2] = .79; d.qpos[s.qa] = s.q0; d.qpos[s.qa[DRIVE]] = Q[i]; d.qvel[:] = 0; d.qvel[s.va[DRIVE]] = V[i]; d.qacc[:] = 0; d.qacc[s.va[DRIVE]] = A[i]; mujoco.mj_inverse(m, d); F[i:i + 5] = d.qfrc_inverse[s.va[DRIVE]]
        self.P, self.PV, self.PF, self.lead = Q, V, F, lead; self.t_let = lead + z * plan["facts"]["t"] - plan.get("early", .04)

    def bowl(self): self.go = self.steps

    def tick(self):
        if self.go is not None:      # tell the balance controller the coming pose; it plays AHEAD ticks later
            i = min(int((self.steps - self.go) * DT * 1000), len(self.P) - 1); self.up[:10] = self.P[i]; self.up_goal[:10] = self.up[:10]
            if i == len(self.P) - 1 and not self.after: self.after = True
        super().tick()

    def _physics(self):
        m, d = self.m, self.d; a = self.act[DRIVE]; kp0, kd0, c0 = m.actuator_gainprm[a, 0].copy(), -m.actuator_biasprm[a, 2].copy(), d.ctrl[a].copy()
        for k in range(SUB):
            if self.go is not None:
                t = (self.steps - self.go - AHEAD) * DT + k * DT / SUB; i = int(round(t * 1000))
                if 0 <= i < len(self.P):
                    b = self.share * min(1., i / 200) * min(1., (len(self.P) - i) / 200); b[:3] *= np.clip(1 - (t - self.t_let - self.plan.get("back", .06)) / .15, 0, 1); b[3:] *= np.clip(1 - (t - self.t_let - .25) / .25, 0, 1)
                    kp, kd = (1 - b) * kp0 + b * KP, (1 - b) * kd0 + b * KD; f = (1 - b) * kp0 * c0 + b * (KP * self.P[i] + KD * self.PV[i] + self.PF[i]); m.actuator_gainprm[a, 0] = kp; m.actuator_biasprm[a, 1] = -kp; m.actuator_biasprm[a, 2] = -kd; d.ctrl[a] = f / kp
                    if t >= self.t_let and not self.fingers_open: self.fingers_open = True; self.let = len(self.fine)
                if self.fingers_open: d.ctrl[self.ha[:7]] = -.25 * CLOSED["left"] * np.array([1, 1, 1, 0, 0, 0, 0]); self.h[0] = self.h_goal[0] = 0.
            mujoco.mj_step(m, d); held = any(self.hand[c.geom1] or self.hand[c.geom2] for c in d.contact[:d.ncon] if self.bg in (c.geom1, c.geom2)); self.fine.append((d.time, *d.qpos[self.bq:self.bq + 3], *d.qvel[self.bv:self.bv + 3], held, d.qpos[self.qa[18]], *d.xpos[self.sw.sh], *d.xpos[self.wr["left"]], *d.qpos[self.qa[12:19]], *d.qpos[self.hq[:7]]))
        self.film.append(d.qpos.copy())


def play(plan, seed=0, runup=0., speed=1.5, grip=.75, x0=None):
    w = Bowler(); m = w.m; w.bg = m.geom("ball").id; w.hand = [("_hand_" in m.body(m.geom_bodyid[g]).name or "wrist" in m.body(m.geom_bodyid[g]).name) for g in range(m.ngeom)]; w.fine = []; w.after = False; err = None
    try:
        w.start(-.15 - runup if x0 is None else x0, seed, plan, grip)
        if runup:
            w.walk = True; w.gait.jog_goal = 1. if speed > .75 else 0.; t = 0
            w.v[:] = [speed, 0, 0]
            ph = plan.get("phase"); near = lambda: ph is None or (w.gait.ph - ph) % 1. < .04
            while (w.d.qpos[0] < -.15 - plan.get("before", 1.8) or not near()) and t < 600: q = w.d.qpos; y = np.arctan2(2 * (q[3] * q[6] + q[4] * q[5]), 1 - 2 * (q[5] ** 2 + q[6] ** 2)); w.v[2] = np.clip(-2 * y - .8 * (q[1] - plan.get("y0", 0.)), -.4, .4); w.run(DT); t += 1
        w.bowl(); n = int((AHEAD * DT + w.lead + w.T + plan.get("on", 1.)) / DT)
        for k in range(n):
            if runup and k * DT > plan.get("keep", 2.4): w.v[0] = max(0., w.v[0] - .03); w.gait.jog_goal = 0.
            w.run(DT)
        w.v[:] = 0; w.walk = False; w.go = None; w.up_goal = DEFAULT[12:].copy(); w.run(2.)
    except RuntimeError as x: err = str(x)
    return report(w, err)


def report(w, err):
    F = np.array(w.fine); d = w.d; held = F[:, 7] > 0; o = getattr(w, "let", None); r = dict(fell=w.fell, end=round(len(w.film) * DT, 1), error=err, most_lean=round(w.lean), dropped=False)
    last = int(np.nonzero(held)[0].max()) if held.any() else 0; r["held_until"] = round((last - (o or 0)) / 1000, 3); r["dropped"] = o is None or last < o - 60
    if o and not r["dropped"]:
        k = min(len(F) - 1, last + 3); v = F[k, 4:7]; p = F[k, 1:4]; sh = F[k, 9:12]; e = np.degrees(F[max(0, last - 200):last, 8]); g = np.nonzero(F[last:, 3] < W.BALL_R + .004)[0]; r.update(speed=round(float(np.linalg.norm(v)), 2), kmh=round(float(np.linalg.norm(v)) * 3.6, 1), v=v.round(2).tolist(), height=round(float(p[2]), 2), arm_up_deg=round(float(np.degrees(np.arcsin((p[2] - sh[2]) / np.linalg.norm(p - sh)))), 0), opened_to_gone_ms=int(last - o), elbow_change_deg=round(float(e.max() - e.min()), 1) if len(e) else None, bounce_x=round(float(F[last + g[0], 1]), 2) if len(g) else None, release_x=round(float(p[0]), 2))
    m = w.m; tip = [abs(m.body("stump_%d" % i).id and d.xmat[m.body("stump_%d" % i).id][8]) for i in range(3)]; r["stumps_down"] = int(sum(t < .8 for t in tip)); X = F[last:]; c = np.nonzero(X[:, 1] > W.STUMPS)[0]; r["at_stumps_y"] = round(float(X[c[0], 2]), 2) if len(c) else None; r["at_stumps_z"] = round(float(X[c[0], 3]), 2) if len(c) else None; r["ball_end"] = F[-1, 1:4].round(2).tolist(); return r, np.array(w.film), F


if __name__ == "__main__":
    import sys
    plan = json.load(open(os.path.join(HERE, "swing.json"))); r, film, F = play(plan, **json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}); print(json.dumps(r)); np.savez_compressed(os.path.join(HERE, "last.npz"), film=film)
