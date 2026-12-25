"""One world for several skills: rough ground with an orange pole at its end, behind it a level cricket pitch with a ball stand and three stumps.
Only the simulator and the referee know these numbers."""
import numpy as np, mujoco
from journey import world as J
G = mujoco.mjtGeom; END = 28.; BALL_R, BALL_M = .036, .156; BALLS = ("ball", "ball_1", "ball_2"); TOP = .80; TEE = .10; GAP = .30


class Spec:
    """the unfinished rough-ground world; the pitch is added just before it compiles"""
    def __init__(self, s): object.__setattr__(self, "s", s)
    def __getattr__(self, k): return (lambda: (add(self.s), self.s.compile())[1]) if k == "compile" else getattr(self.s, k)
    def __setattr__(self, k, v): setattr(self.s, k, v)


def build():
    real = mujoco.MjSpec; mujoco.MjSpec = type("S", (), dict(from_file=staticmethod(lambda f: Spec(real.from_file(f)))))
    try: m = J.build()
    finally: mujoco.MjSpec = real
    m.vis.map.znear = .04 / m.stat.extent      # the cameras also see what is right in front of them
    for i in range(m.ngeom):
        if "_hand_" in m.body(m.geom_bodyid[i]).name and m.geom_contype[i]: m.geom_condim[i] = 6; m.geom_friction[i] = [1., .01, .002]
    return m


def add(s):
    w = s.worldbody; b = s.geom("ball"); b.size = [BALL_R, 0, 0]; b.mass = BALL_M; b.rgba = [.8, .04, .04, 1]; b.condim = 6; b.friction = [1., .01, .002]
    for n in BALLS[1:]: b = w.add_body(name=n, pos=[20, 3, .1]); b.add_freejoint(name=n + "_free"); b.add_geom(name=n, type=G.mjGEOM_SPHERE, size=[BALL_R, 0, 0], mass=BALL_M, rgba=[.8, .04, .04, 1], condim=6, friction=[1., .01, .002])
    w.add_geom(name="pitch", type=G.mjGEOM_BOX, size=[(END - J.X1) / 2, 4., .2], pos=[(END + J.X1) / 2, 0, -.2], rgba=[.36, .52, .30, 1], friction=[1., .01, .001])
    t = w.add_body(name="strip", pos=[0, 0, 0]); t.add_geom(type=G.mjGEOM_BOX, size=[8.2, 1.2, .001], pos=[-7.4, 0, .0005], rgba=[.78, .68, .48, 1], contype=0, conaffinity=0)
    for x in (-9., -.8): t.add_geom(type=G.mjGEOM_BOX, size=[.025, 1.2, .001], pos=[x, 0, .0015], rgba=[1, 1, 1, 1], contype=0, conaffinity=0)
    wood, white = [.35, .25, .18, 1], [.9, .9, .9, 1]; t = w.add_body(name="stand", pos=[0, 0, 0]); t.add_geom(name="stand_top", type=G.mjGEOM_BOX, size=[.05, .42, .015], pos=[0, 0, TOP - .015], rgba=wood); t.add_geom(name="stand_leg", type=G.mjGEOM_BOX, size=[.03, .03, TOP / 2], pos=[0, 0, TOP / 2], rgba=wood); t.add_geom(type=G.mjGEOM_BOX, size=[.15, .3, .01], pos=[0, 0, .01], rgba=wood)
    for i in range(3):
        y = (i - 1) * GAP; t.add_geom(type=G.mjGEOM_CYLINDER, size=[.010, TEE / 2, 0], pos=[0, y, TOP + TEE / 2 - .012], rgba=white)
        for a in np.arange(4) * np.pi / 2: t.add_geom(type=G.mjGEOM_CAPSULE, size=[.004, 0, 0], fromto=[.008 * np.cos(a), y + .008 * np.sin(a), TOP + TEE - .02, .019 * np.cos(a), y + .019 * np.sin(a), TOP + TEE], rgba=white)
    for i in range(3): t = w.add_body(name="stump_%d" % i, pos=[25, .09 * (i - 1), .3555]); t.add_freejoint(name="stump_%d_free" % i); t.add_geom(name="stump_%d" % i, type=G.mjGEOM_CYLINDER, size=[.019, .355, 0], mass=.25, rgba=[1, .85, .1, 1], friction=[1., .02, .01])
    for ball in BALLS:
        for other, e in [("pitch", .55)] + [("stump_%d" % i, .3) for i in range(3)]:      # speed after / before a bounce
            z = -np.log(e) / np.hypot(np.pi, np.log(e)); p = s.add_pair(); p.geomname1 = ball; p.geomname2 = other; p.solref = [-400. ** 2, -2 * z * 400.]; p.condim = 4; p.friction = [.5, .5, .005, .0001, .0001]


def layout(seed):
    L = J.layout(seed); X = np.linspace(J.X0, J.X1, J.NX)[None]; L["Z"] = L["Z"] * np.clip((9. - X) / .6, 0, 1); r = np.random.default_rng([31, seed]); side = r.choice([-1, 1])
    L["stumps"] = np.array([r.uniform(25., 25.6), r.uniform(-.5, .5)]); L["stand"] = np.array([r.uniform(10.4, 11.2), side * r.uniform(1.2, 1.7)]); return L


def dress(m, d, L):
    out = J.dress(m, d.qpos, L); m.body_pos[m.body("strip").id] = [*L["stumps"], 0]; m.body_pos[m.body("stand").id] = [*L["stand"], 0]
    for i, n in enumerate(BALLS): a = m.joint(n + "_free").qposadr[0]; d.qpos[a:a + 7] = [L["stand"][0], L["stand"][1] + (i - 1) * GAP, TOP + TEE + BALL_R - .010, 1, 0, 0, 0]
    for i in range(3): a = m.joint("stump_%d_free" % i).qposadr[0]; d.qpos[a:a + 7] = [L["stumps"][0], L["stumps"][1] + .09 * (i - 1), .3555, 1, 0, 0, 0]
    return out
