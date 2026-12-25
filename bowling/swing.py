"""Calculate the bowling swing: waist and left arm, elbow straight, motors within their strength.  Kinematics and inverse dynamics only, nothing is trained"""
import sys, json, numpy as np, mujoco
from . import world as W
from teach.pm_tracker import DEFAULT
from teach.rax.world import JOINTS
from teach.rax_pick.env import CENTER, CLOSED, HANDJ
from scipy.interpolate import CubicSpline
FEET = np.array([40., 35., 25.])      # what the feet can hold against tipping sideways, forward/back and twisting, about, in Nm
IDX = [12, 13, 14, 15, 16, 17]; N = 5      # waist turn, side, bend; shoulder forward/back, sideways, turn; inner knots
REST = np.array([.35, 0., .0, -.6, .15, 0.])      # arm straight in front, low, body turned a little to the ball side


class Swing:
    def __init__(self, calm=.2):
        self.calm = calm
        self.m = m = W.build(); self.d = mujoco.MjData(m); J = [m.joint(n + "_joint") for n in JOINTS]; self.qa = np.array([j.qposadr[0] for j in J]); self.va = np.array([j.dofadr[0] for j in J]); self.lo = np.array([j.range[0] for j in J]); self.hi = np.array([j.range[1] for j in J]); self.wr = m.body("left_wrist_yaw_link").id; self.sh = m.body("left_shoulder_yaw_link").id
        self.tau = np.array([m.actuator_forcerange[m.actuator(n + "_joint").id, 1] for n in JOINTS]); m.body_mass[self.wr] += W.BALL_M; self.hq = [m.joint(n).qposadr[0] for n in HANDJ[:7]]; m.dof_damping[self.va] = 0; m.dof_frictionloss[self.va] = 0
        self.elbow = float(max(np.linspace(self.lo[18], self.hi[18], 60), key=self.reach)); self.q0 = DEFAULT.copy(); self.q0[18] = self.elbow; self.q0[19:22] = 0
        self.names = [m.body(m.geom_bodyid[g]).name for g in range(m.ngeom)]; self.fore = [n.startswith("left_") and any(z in n for z in ("elbow", "wrist", "hand")) for n in self.names]

    def reach(self, e): d = self.d; mujoco.mj_resetData(self.m, d); d.qpos[self.qa[18]] = e; mujoco.mj_kinematics(self.m, d); return np.linalg.norm(d.xpos[self.wr] - d.xpos[self.sh])

    def path(self, x):
        """x: duration, knots -> (times, joints, speeds, accelerations)"""
        T = np.clip(x[0], .45, 1.4); K = np.vstack([REST, x[1:].reshape(N + 1, 6)]); c = CubicSpline(np.linspace(0, T, N + 2), K, bc_type="clamped"); t = np.linspace(0, T, 71); return t, c(t), c(t, 1), c(t, 2)

    def judge(self, x, full=False):
        m, d = self.m, self.d; t, q, v, a = self.path(x); lo, hi = self.lo[IDX] + .04, self.hi[IDX] - .04; over = np.maximum(q - hi, lo - q).clip(0).sum(); fast = (np.abs(v) - np.array([14, 10, 10, 20, 20, 20])).clip(0).sum() / 10; P, V, S, TQ, hit = [], [], [], [], 0
        for k in range(len(t)):
            d.qpos[:] = m.qpos0; d.qpos[2] = .79; d.qpos[self.qa] = self.q0; d.qpos[self.qa[IDX]] = q[k]; d.qpos[self.hq] = CLOSED["left"] * .6; d.qvel[:] = 0; d.qvel[self.va[IDX]] = v[k]; d.qacc[:] = 0; d.qacc[self.va[IDX]] = a[k]; mujoco.mj_inverse(m, d)
            TQ.append(np.abs(d.qfrc_inverse[self.va][12:22]) / self.tau[12:22]); f = d.qfrc_inverse; S.append((np.abs(f[3:6] + np.cross([0, 0, .79], f[:3])) / FEET).max())
            for c in d.contact[:d.ncon]:
                if self.fore[c.geom1] != self.fore[c.geom2] and c.dist < 0: hit += 1
            R = d.xmat[self.wr].reshape(3, 3); p = d.xpos[self.wr] + R @ CENTER["left"]; J = np.zeros((3, m.nv)); mujoco.mj_jac(m, d, J, None, p, self.wr); P.append(np.r_[p, d.xpos[self.sh]]); V.append(J @ d.qvel)
        P, V, TQ, S = map(np.array, (P, V, TQ, S)); up = (P[:, 2] - P[:, 5]) / np.linalg.norm(P[:, :3] - P[:, 3:], axis=1)      # 1 = arm straight up
        el = np.degrees(np.arctan2(V[:, 2], np.hypot(V[:, 0], V[:, 1]))); side = np.degrees(np.arctan2(V[:, 1], V[:, 0])); val = V[:, 0] - .04 * np.abs(el - 2).clip(4) - .06 * np.abs(side).clip(3) - 12 * (.8 - up).clip(0); h = int(np.ceil(.045 / t[1])); val = np.min([np.roll(val, j) for j in range(-h, h + 1)], axis=0); k = int(np.argmax(val[15:-12]) + 15); back = ((P[:k, 0] - P[:k, 3]).min() + .3).clip(0)      # the arm must come from behind
        cost = -val[k] + 30 * over + 5 * fast + 1.2 * (TQ - .85).clip(0).sum() + 4 * hit + self.calm * (S - 1).clip(0).sum() + 6 * back
        return (cost, dict(t=float(t[k]), speed=float(np.linalg.norm(V[k])), v=V[k].round(2).tolist(), up=round(float(up[k]), 2), rise=round(float(el[k]), 1), hand=P[k, :3].round(2).tolist(), shoulder=P[k, 3:].round(2).tolist(), torque=TQ.max(0).round(2).tolist(), feet_load=round(float(S.max()), 2), over=round(float(over), 3), hit=hit, T=float(t[-1]), joint_speed=np.abs(v).max(0).round(1).tolist())) if full else cost


def solve(a):
    seed, calm = a; s = Swing(calm); r = np.random.default_rng(seed); K = np.array([[.6, -.1, 0, .3, .2, 0], [.6, -.2, .1, 1.2, .3, 0], [.2, -.3, .25, 2.1, .4, 0], [-.3, -.3, .4, 2.5, .7, 0], [-.6, -.2, .4, 2.3, .9, 0], [-.6, 0, .3, 1.5, .5, 0]]); mu = np.r_[.9, K.ravel()]; mu[1:] += r.normal(0, .15, mu.size - 1); sd = np.r_[.12, np.tile([.35, .15, .15, .5, .5, .5], N + 1)]; best = (1e9, mu)
    for i in range(90):
        X = mu + sd * r.normal(size=(56, mu.size)); X[0] = best[1]; C = np.array([s.judge(x) for x in X]); o = np.argsort(C)[:9]
        if C[o[0]] < best[0]: best = (C[o[0]], X[o[0]].copy())
        mu = .3 * mu + .7 * X[o].mean(0); sd = .3 * sd + .7 * X[o].std(0) + .004
    return best[0], best[1].tolist(), s.judge(best[1], True)[1], s.elbow


if __name__ == "__main__":
    from multiprocessing import get_context
    with get_context("spawn").Pool(5) as P: R = sorted(P.map(solve, [(i, float(sys.argv[2])) for i in range(5)]), key=lambda r: r[0])
    for r in R: print(round(r[0], 2), json.dumps(r[2]))
    json.dump(dict(x=R[0][1], elbow=R[0][3], facts=R[0][2]), open(sys.argv[1], "w"), indent=1)
