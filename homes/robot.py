"""The same G1 as in alone/, in a world somebody else built"""
import copy, numpy as np, mujoco
from journey import body as JB, world as JW
from teach.live.publish import Live
from alone import robot as A
from alone.robot import PickEnv, DEFAULT, DT, AHEAD
from . import world as W, sight, touch, turn, moment


class Eye:
    """one picture maker for all sizes, so that a house is loaded onto the graphics card once, not eight times"""
    def __init__(self, big, h, w): self.big, self.deep = big, False; self.ix = np.ix_(((np.arange(h) + .5) * 720 / h).astype(int), ((np.arange(w) + .5) * 960 / w).astype(int))
    def enable_depth_rendering(self): self.deep = True
    def update_scene(self, d, cam): self.at = d, cam
    def render(self):
        self.big.update_scene(*self.at)
        if self.deep: self.big.enable_depth_rendering()
        try: return self.big.render()[self.ix]
        finally: self.big.disable_depth_rendering()


class Kin:
    """my own body without the room, for working out arm movements"""
    def __init__(self, w):
        self.w = w; self.m = m = copy.copy(W.body_only()); self.s = mujoco.MjData(m); J = [m.joint(n + "_joint") for n in JB.JOINTS]; self.qa = np.array([j.qposadr[0] for j in J]); self.va = np.array([j.dofadr[0] for j in J]); self.lo, self.hi = w.lo, w.hi; self.wr = {s: m.body(s + "_wrist_yaw_link").id for s in ("left", "right")}
        F = [g for g in range(m.ngeom) if "ankle_roll" in m.body(m.geom_bodyid[g]).name and m.geom_contype[g] and m.geom_type[g] == mujoco.mjtGeom.mjGEOM_SPHERE]; assert len(F) == len(w.feet); self.feet = np.array(F); self.cams = [(w.m.camera(n).id, m.camera(n).id) for n in ("head", "eyes", *sight.MORE)]; self.body = [(w.m.body(m.body(b).name).id, b) for b in range(1, m.nbody)]
    hand = PickEnv.hand; ik = PickEnv.ik; q_cmd = property(lambda s: s.w.q_cmd)
    def _fk(self, q): s = self.s; s.qpos[:] = 0; s.qpos[3] = 1; s.qpos[self.qa] = q; mujoco.mj_kinematics(self.m, s); mujoco.mj_comPos(self.m, s); mujoco.mj_camlight(self.m, s); return s


class Where:
    """where the parts of my body are, worked out from joint angles"""
    def __init__(self, m): self.geom_xpos, self.cam_xpos, self.cam_xmat, self.xpos, self.xmat = np.zeros((m.ngeom, 3)), np.zeros((m.ncam, 3)), np.zeros((m.ncam, 9)), np.zeros((m.nbody, 3)), np.zeros((m.nbody, 9))


class Robot(A.Robot):
    def __init__(self, name, label=None, limit_s=1500, noise=3):
        """noise: the seed of all trembling in my senses.  Waits until it is my turn on this computer; done() gives the turn back"""
        label = label or "Robot in " + name; turn.hold(self, label)
        try: self.make(name, label, limit_s, noise)
        except BaseException: self.done(); raise

    def make(self, name, label, limit_s, noise):
        model = W.build(name); real = mujoco.Renderer; one = real(model, 720, 960); mujoco.Renderer = lambda m, h=240, w=320: Eye(one, h, w)
        try: self.begin(name, model, label, limit_s, noise)
        finally: mujoco.Renderer = real

    def _fk(self, q):
        """same numbers as before, worked out without the room"""
        k = self.kin; s = k._fk(q); o = self.where_; o.geom_xpos[self.feet] = s.geom_xpos[k.feet]
        for a, b in k.cams: o.cam_xpos[a] = s.cam_xpos[b]; o.cam_xmat[a] = s.cam_xmat[b]
        for a, b in k.body: o.xpos[a] = s.xpos[b]; o.xmat[a] = s.xmat[b]
        return o

    def ik(self, *a, **k): return self.kin.ik(*a, **k)

    def begin(self, name, model, label, limit_s, noise=3):
        PickEnv.__init__(self, 0, model); self.name = name; self.kin = Kin(self); moment.built(self); self.where_ = Where(model); m, d = self.m, self.d; self.q_cmd = DEFAULT.copy(); self.gait = JB.Steps(self.kin); R = mujoco.Renderer; self.eye, self.eyez, self.big, self.bigz = R(m, 240, 320), R(m, 240, 320), R(m, 720, 960), R(m, 720, 960); self.eyez.enable_depth_rendering(); self.bigz.enable_depth_rendering(); self.go = None
        self.noise = noise; self.skin = touch.Touch(self, 11 if noise == 3 else [11, noise]); self.root = m.body_rootid[self.pel]; self.kind = [("L" if n.startswith("left_hand") else "R" if n.startswith("right_hand") else "-") + ("t" if "thumb" in n else "p" if "palm" in n else "f") for n in (m.body(m.geom_bodyid[g]).name for g in range(m.ngeom))]
        for g in range(m.ngeom):      # in this model my palms belong to the wrist body: they are part of my hands all the same
            n = m.body(m.geom_bodyid[g]).name
            if n in ('left_wrist_yaw_link', 'right_wrist_yaw_link') and m.geom_contype[g] and m.geom_pos[g][0] > .05: self.kind[g] = ('L' if n[0] == 'l' else 'R') + 'p'
        self.target = [m.body(W.P + b).id for k, b in W.things(name) if k == W.WORLDS[name][2]]; self.facts = []
        self.rng = np.random.default_rng(noise); self.L = dict(base=np.zeros((JW.NY, JW.NX)), holes=[], rocks=[]); mujoco.mj_resetData(m, d); self._sonic_reset(); self.b13 = np.zeros(13); self.bow_goal = np.zeros(13); self.bow_rate = .8; d.qpos[:2] = 0; d.qpos[3:7] = [1, 0, 0, 0]; d.qpos[self.qa] = DEFAULT; mujoco.mj_kinematics(m, d); d.qpos[2] += .006 - min(d.geom_xpos[g, 2] - m.geom_size[g, 0] for g in self.feet); mujoco.mj_forward(m, d)
        self.q_cmd = DEFAULT.copy(); self.gait.reset(); self.steps = 0; self.limit = int(limit_s / DT); self.fell = False; self.lean = 0.; self.imu_bias = np.radians(self.rng.normal(0, .3, 3)); self.up = DEFAULT[12:].copy(); self.up_goal = self.up.copy(); self.up_rate = 1.5; self.h = np.zeros(2); self.h_goal = np.zeros(2); self.v = np.zeros(3); self.walk = False; self.yaw = 0.; self.est = None; self.hands_ = {}
        self.off = np.zeros(3); self.gone = None; self.scale = self.rng.normal(0, .012); self.path = []; self.log = []; self.live = Live("homes", label, m.nq, world=name) if label else None; self.Q = [np.concatenate([DEFAULT, [0, 0, 0, 0]])] * (AHEAD + 1); self.reel = []; self.acts = []; self.has = None; self.seed = 0; self.gaze = sight.Gaze(self); self.run(1.); self.t0 = self.steps

    SAFE = True

    def careful(self, v):
        """reflex under every walking order: never everything at once (forwards + sideways + turning spread my feet until I fell), gentle changes, less while I lean"""
        v = np.asarray(v, float); use = abs(v[0]) / .62 + abs(v[1]) / .30 + abs(v[2]) / .75
        most = 1.3 if abs(v[1]) < .02 and v[0] >= 0 else 1.      # plain walking in a curve is fine
        P = self.trail = (getattr(self, "trail", []) + [self.d.qpos[:2].copy()])[-40:]; still = np.hypot(v[0], v[1]) > .15 and len(P) == 40 and np.hypot(*(P[-1] - P[0])) < .04
        self.give = g = float(np.clip(getattr(self, "give", 0.) + (.03 if still else -.01), 0, 1))
        if g > 0:      # told to walk but my feet do not start: one thing at a time, that one strongly; the rest follows when I move
            a = 0 if abs(v[0]) >= abs(v[1]) else 1; keep = np.full(3, 1 - g); keep[a] = 1; v = v * keep; use = abs(v[0]) / .62 + abs(v[1]) / .30 + abs(v[2]) / .75; most += .3 * g
        if use > most: v = v * most / use
        lean = self.tilt(); v = v * np.clip(2. - lean / 10, .0, 1); old = getattr(self, "soft", np.zeros(3)); self.soft = old + np.clip(v - old, [-.03, -.012, -.025], [.015, .012, .025]); return self.soft.copy()

    def tick(self):
        if self.SAFE and self.gait.jog_goal == 0: want = self.v; self.v = self.careful(want); super().tick(); self.v = want
        else: super().tick()
        self.gaze.tick(); self.skin.tick()
        if self.steps % 2 == 0: self.acts.append(np.concatenate([self.q_cmd, self.d.ctrl[self.ha], [self.skin.sum('left'), self.skin.sum('right'), self.tilt()]]).astype(np.float32))      # beside each picture of `reel`: what was ordered and felt
        if self.steps % 10 == 0 and self.target:      # for the referee only
            m, d = self.m, self.d; T = self.target; j = min(T, key=lambda i: np.hypot(*(d.xpos[i] - d.xpos[self.pel])[:2])); touch = any(self.kind[a][0] in "LR" and self.owner(b) == j for c in d.contact[:d.ncon] for a, b in ((c.geom1, c.geom2), (c.geom2, c.geom1))); self.limit = min(self.limit, self.steps + 25) if d.xpos[j][2] < getattr(self, 'lost_below', -9.) else self.limit; self.facts.append([self.steps * DT, *d.xpos[self.pel], *d.xpos[j], float(touch), float(d.xmat[self.pel][0]), float(d.xmat[self.pel][3])])

    def small_step(self, ahead, left, turn=0., limit=7.):
        """short exact moves in any direction.  Low slow steps are swallowed by my balance (my feet never leave the floor), so I step high and briskly until I am nearly there"""
        wrap = lambda a: (a + np.pi) % (2 * np.pi) - np.pi; g = self.gait; keep = g.lift, g.period, self.SAFE; p0 = self.pose(); c, s = np.cos(p0[2]), np.sin(p0[2]); goal = p0[:2] + [c * ahead - s * left, s * ahead + c * left]; Y = p0[2] + turn; e = p0.copy(); t0 = self.steps; old = []; v = np.zeros(3)
        try:
            self.SAFE = False
            while (self.steps - t0) * DT < limit:
                p = self.place(); e = np.array([*(e[:2] * .7 + p[:2] * .3), e[2] + .3 * wrap(p[2] - e[2])]); r = goal - e[:2]; w = wrap(Y - e[2]); c, s = np.cos(e[2]), np.sin(e[2]); b = np.array([c * r[0] + s * r[1], -s * r[0] + c * r[1]]); l = np.hypot(*b); old.append(e[:2].copy()); go = (old[-1] - old[max(0, len(old) - 26)]) / (.02 * min(25, max(1, len(old) - 1))); rest = r - .28 * go      # where I come to rest if I stop now
                d0 = goal - p0[:2]; D = np.hypot(*d0); on = (e[:2] - p0[:2]) @ d0 / max(D, 1e-6)      # how far I really came
                if (D < .03 or on > min(.03, .4 * D) and len(old) > 26 and (np.hypot(*rest) < .03 or rest @ d0 < 0)) and abs(w) < .12: break
                u = b / max(l, 1e-6) * (l > .035); want = np.array([u[0] * (.32 if u[0] > 0 else .38), u[1] * .42, np.clip(1.6 * w, -.5, .5)]); v = v + np.clip(want - v, -.03, .03); g.lift, g.period = .16, 1.; self.walk = True; self.v = v * np.clip(2. - self.tilt() / 10, 0, 1); self.tick()
        finally: g.lift, g.period, self.SAFE = keep; self.v = np.zeros(3); self.soft = np.zeros(3); self.give = 0.
        self.still(.3); p = self.pose() - p0; c, s = np.cos(p0[2]), np.sin(p0[2]); return dict(ahead=round(float(c * p[0] + s * p[1]), 3), left=round(float(-s * p[0] + c * p[1]), 3), turned_deg=round(float(np.degrees(wrap(p[2]))), 1), seconds=round((self.steps - t0) * DT, 1))

    fing = None      # single finger joints, when my code sets them

    def _physics(self):
        if self.fing is not None: self.d.ctrl[self.ha] = self.fing
        return super()._physics()

    def see(self, cam="eyes"):
        assert cam in ("eyes", "head", *sight.MORE), "my cameras: eyes, head, gaze, chest, back, around"; self.gaze.used(cam); return sight.around(self) if cam == "around" else super().see(cam)

    def owner(self, g):
        """the whole target this geom belongs to, or 0"""
        b = self.m.geom_bodyid[g]
        while b and b not in self.target: b = self.m.body_parentid[b]
        return b

    def under(self, b):
        while b and b not in self.target: b = self.m.body_parentid[b]
        return b

    def top(self, g): return self.m.body_rootid[self.m.geom_bodyid[g]]

    def touch(self):
        """for the referee only: what my body touches"""
        m, d = self.m, self.d; out = set()
        for c in d.contact[:d.ncon]:
            for a, b in ((c.geom1, c.geom2), (c.geom2, c.geom1)):
                if m.body_rootid[m.geom_bodyid[a]] == self.root != m.body_rootid[m.geom_bodyid[b]]: out.add((m.body(m.geom_bodyid[a]).name, m.body(m.geom_bodyid[b]).name))
        return sorted(out)

    def between(self):
        """a thing that both my hands touch and that nothing else carries: held between my two hands"""
        m, d = self.m, self.d; F, other = {}, set()
        for c in d.contact[:d.ncon]:
            for a, b in ((c.geom1, c.geom2), (c.geom2, c.geom1)):
                i = m.body_rootid[m.geom_bodyid[b]]
                if i == self.root: continue
                if self.kind[a][0] in ("L", "R"): F.setdefault(i, set()).add(self.kind[a][0])
                elif m.body_rootid[m.geom_bodyid[a]] != self.root and m.geom_bodyid[a] != m.geom_bodyid[b]: other.add(i)
        return any(len(v) == 2 and i not in other for i, v in F.items())

    def holding(self, side="left"):
        """something between my thumb and my fingers or palm (what fingertips would feel)"""
        s = "L" if side == "left" else "R"; m, d = self.m, self.d; F = {}
        for c in d.contact[:d.ncon]:
            for a, b in ((c.geom1, c.geom2), (c.geom2, c.geom1)):
                if self.kind[a][0] == s and m.body_rootid[m.geom_bodyid[b]] != self.root: F.setdefault(m.body_rootid[m.geom_bodyid[b]], set()).add(self.kind[a][1])
        ok = any("t" in v and len(v) > 1 for v in F.values()); self.has = True if ok else None; return ok
