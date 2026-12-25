"""Rough ground, new for every seed: stony surface, rocks to go around, loose stones that roll, holes a leg falls into, and an orange pole to reach.
Only the simulator and the referee know this file's numbers.  The robot has to look.
A way through always exists: 80 cm wide, but it bends (mid)."""
import numpy as np, mujoco, cv2
from scipy.interpolate import PchipInterpolator
from . import SANDBOX
from teach.pm_tracker import DT, SUB
from teach.rax_pick.env import XML
G = mujoco.mjtGeom
X0, X1, WY, CELL = -1.6, 9.2, 2.4, .04; NX, NY = int(round((X1 - X0) / CELL)) + 1, int(round(2 * WY / CELL)) + 1; LOW, HIGH = -.45, 1.15      # hole bottom .. highest rock
DEPTH = .32; LOOSE = 14; HILLS = 1000      # from this seed on the ground also has slopes and steps


def smooth(r, cells):
    """random hills with this many cells between two corners, -1..1"""
    a = r.uniform(-1, 1, (NY // cells + 3, NX // cells + 3)); y, x = np.mgrid[0:NY, 0:NX] / cells; i, j = y.astype(int), x.astype(int); u, v = y - i, x - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (1 - u) * ((1 - v) * a[i, j] + v * a[i, j + 1]) + u * ((1 - v) * a[i + 1, j] + v * a[i + 1, j + 1])


def height(Z, x, y): j, i = (np.asarray(x) - X0) / CELL, (np.asarray(y) + WY) / CELL; return Z[np.clip(np.round(i).astype(int), 0, NY - 1), np.clip(np.round(j).astype(int), 0, NX - 1)]
def ground(L, x, y): return float(height(L["Z"], x, y))


def relief(seed):
    """slopes and steps right across the way: [(kind, from x, to x, height gained)].  No way around"""
    r = np.random.default_rng([9, seed]); x, h, out = r.uniform(1., 1.4), 0., []
    while x < 5.6:
        up = 1 if h < .1 else -1 if h > .4 else r.choice([-1, 1])
        if r.random() < .5: n = int(r.integers(1, 4)); d = r.uniform(.04, .08); w = r.uniform(.32, .42); n = n if up > 0 else max(1, min(n, int(h / d))); d = d if up > 0 else min(d, h); part = [("step", x + i * w, x + i * w + .02, up * d) for i in range(n)]; x += (n - 1) * w
        else: a = np.radians(r.uniform(5, 13)); l = r.uniform(.8, 1.6); g = up * min(l * np.tan(a), .6 - h if up > 0 else h); part = [("slope", x, x + l, g)]; x += l
        out += part; h += sum(p[3] for p in part); x += r.uniform(.5, .9)
    return out, r.uniform(-.15, .15)


def raise_(parts, skew, X, Y):
    B = np.zeros(np.shape(X)); U = X + skew * Y
    for k, a, b, g in parts: B = B + g * np.clip((U - a) / (b - a), 0, 1)
    return B


def layout(seed, hard=1., things=1., parts=None):
    """everything about one piece of ground.  hard: 0 flat and empty, 1 normal"""
    r = np.random.default_rng([7, seed]); goal = np.array([r.uniform(6.6, 7.4), r.uniform(-.9, .9)]); X, Y = np.meshgrid(np.linspace(X0, X1, NX), np.linspace(-WY, WY, NY))
    mid = PchipInterpolator([-2, .9, 2.5, 4., 5.4, goal[0], 12], np.r_[0, 0, r.uniform(-1.1, 1.1, 3), goal[1], goal[1]])      # the way through
    Z = hard * (.022 * smooth(r, 24) + .012 * smooth(r, 8) + .005 * r.uniform(-1, 1, X.shape)); rocks, holes = [], []
    clear = lambda x, y, s: abs(y - mid(x)) > .40 + s and np.hypot(x, y) > .85 + s and np.hypot(x - goal[0], y - goal[1]) > .75 + s and not any(np.hypot(x - a[0], y - a[1]) < s + a[2] + .08 for a in rocks + holes)
    parts, skew = (parts, 0.) if parts is not None else relief(seed) if seed >= HILLS and hard > 0 else ([], 0.); base = raise_(parts, skew, X, Y); things = things * (.6 if seed >= HILLS else 1.)
    for kind, n, lo, hi in ((holes, int(round(11 * hard * things)), .15, .30), (rocks, int(round(22 * hard * things)), .10, .30)):
        for _ in range(4000):
            if len(kind) >= n: break
            x, y, s = r.uniform(.9, goal[0] + .5), r.uniform(-2., 2.), r.uniform(lo, hi)
            if len(kind) < n * .45: y = float(np.clip(r.normal(0, .5), -2, 2))      # some must lie on the straight way
            if clear(x, y, s): kind.append((x, y, s, r.uniform(.6, 1.1), r.uniform(0, np.pi)))
    fine = smooth(r, 3)
    for x, y, s, f, a in rocks:
        u, v = (X - x) * np.cos(a) + (Y - y) * np.sin(a), -(X - x) * np.sin(a) + (Y - y) * np.cos(a); q = (np.abs(u) / s) ** 2.6 + (np.abs(v) / (s * f)) ** 2.6; Z = np.where(q < 1, Z + s * .95 * np.clip(1 - q, 0, 1) ** .45 + .01 * fine, Z)
    for x, y, s, f, a in holes: q = np.hypot(X - x, Y - y) / (s * (1 + .12 * np.cos(3 * np.arctan2(Y - y, X - x) + a))); Z = np.where(q < 1, -DEPTH - .02 * fine, Z)
    Z = np.clip(Z * np.clip((np.hypot(X, Y) - .45) / .35, 0, 1) + base, LOW, HIGH); loose = []      # it starts on level ground
    for _ in range(2000):
        if len(loose) >= int(LOOSE * hard * things): break
        x, y, s = r.uniform(.8, goal[0]), r.uniform(-1.6, 1.6), r.uniform(.02, .045)
        if height(Z - base, x, y) > -.1 and not any(np.hypot(x - a[0], y - a[1]) < a[2] + .05 for a in rocks + holes) and np.hypot(x - goal[0], y - goal[1]) > .3: loose.append((x, y, s, r.uniform(0, 6)))
    return dict(seed=seed, hard=hard, Z=Z, goal=goal, rocks=rocks, holes=holes, loose=loose, mid=mid, base=base, parts=parts)


def build():
    s = mujoco.MjSpec.from_file(XML); w = s.worldbody; s.geom("floor").pos = [0, 0, LOW - .02]
    s.add_texture(name="soil", type=mujoco.mjtTexture.mjTEXTURE_2D, builtin=mujoco.mjtBuiltin.mjBUILTIN_FLAT, width=NX * 3, height=NY * 3, nchannel=3); t = s.add_material(name="soil", specular=.05, shininess=.1); t.textures[mujoco.mjtTextureRole.mjTEXROLE_RGB] = "soil"
    s.add_hfield(name="ground", nrow=NY, ncol=NX, size=[(X1 - X0) / 2, WY, HIGH - LOW, .1], userdata=np.zeros(NX * NY)); w.add_geom(name="ground", type=G.mjGEOM_HFIELD, hfieldname="ground", pos=[(X0 + X1) / 2, 0, LOW], material="soil", friction=[.9, .01, .001])
    p = w.add_body(name="table", pos=[7, 0, 0]); p.add_geom(name="pole", type=G.mjGEOM_CYLINDER, size=[.035, .75, 0], pos=[0, 0, .75], rgba=[1., .42, .02, 1]); p.add_geom(name="flag", type=G.mjGEOM_BOX, size=[.004, .16, .1], pos=[0, .16, 1.38], rgba=[1., .42, .02, 1], contype=0, conaffinity=0)
    b = w.add_body(name="ball", pos=[20, 0, .1]); b.add_freejoint(name="ball_free"); b.add_geom(name="ball", type=G.mjGEOM_SPHERE, size=[.05, 0, 0], mass=.2)      # only because the robot code we reuse looks for it
    for i in range(LOOSE): b = w.add_body(name="stone_%d" % i, pos=[20 + i, 1, .1]); b.add_freejoint(name="stone_%d" % i); b.add_geom(name="stone_%d" % i, type=G.mjGEOM_SPHERE, size=[.035, 0, 0], density=2400, rgba=[.52, .47, .42, 1], friction=[.7, .01, .003], condim=3)      # round: flat ones made the physics blow up
    w.add_light(pos=[0, -3, 6], dir=[.35, .45, -.8], type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL, diffuse=[.5, .48, .44], specular=[.05, .05, .05], castshadow=True)
    tor = s.body("torso_link"); q0 = 0.8307767239493009; cam = lambda n, q, at, fov: tor.add_camera(name=n, pos=at, xyaxes=[0, -1, 0, np.sin(q), 0, np.cos(q)], fovy=fov); cam("head", q0, [.0576235, .01753, .42987], 58.); cam("eyes", .10, [.075, 0, .47], 75.)
    m = s.compile(); m.opt.timestep = DT / SUB;
    for i in range(LOOSE): a = m.joint("stone_%d" % i).dofadr[0]; m.dof_damping[a:a + 3] = .05; m.dof_damping[a + 3:a + 6] = 2e-3; m.dof_armature[a + 3:a + 6] = 2e-4
    m.vis.global_.offwidth, m.vis.global_.offheight = 1600, 1000; return m


def dress(m, qpos, L):
    """put one layout into the model.  Returns (height field, texture) numbers for renderers that must load them again"""
    h = m.hfield("ground").id; a = m.hfield_adr[h]; Z = L["Z"]; m.hfield_data[a:a + NX * NY] = ((Z - LOW) / (HIGH - LOW)).ravel(); r = np.random.default_rng([8, L["seed"]])
    t = m.texture("soil").id; tw, th = int(m.tex_width[t]), int(m.tex_height[t]); z = cv2.resize(Z, (tw, th)); gy, gx = np.gradient(z); z = cv2.resize(Z - L["base"], (tw, th)); shade = np.clip(1 - 9 * (gx + gy), .55, 1.35)[..., None]; up = np.clip((z - .05) / .05, 0, 1)[..., None]; dn = np.clip((-z - .06) / .08, 0, 1)[..., None]
    C = ((np.array([134, 106, 76]) * (1 - up) + np.array([128, 126, 122]) * up) * shade * (1 - dn) + np.array([48, 36, 28]) * dn) * (1 + .13 * r.uniform(-1, 1, (th, tw, 1))); k = int(m.tex_adr[t]); m.tex_data[k:k + 3 * tw * th] = np.clip(C[::-1], 0, 255).astype(np.uint8).ravel()
    m.body_pos[m.body("table").id] = [*L["goal"], ground(L, *L["goal"])]
    for i in range(LOOSE):
        a = m.joint("stone_%d" % i).qposadr[0]; g = m.geom("stone_%d" % i).id
        if i < len(L["loose"]): x, y, s, q = L["loose"][i]; k = .8 * s; m.geom_size[g, 0] = k; b = m.geom_bodyid[g]; m.body_mass[b] = 2400 * 4 / 3 * np.pi * k ** 3; m.body_inertia[b] = .4 * m.body_mass[b] * k * k; m.geom_rbound[g] = k; qpos[a:a + 7] = [x, y, max(ground(L, x + dx, y + dy) for dx in (-s, 0, s) for dy in (-s, 0, s)) + s, np.cos(q / 2), 0, 0, np.sin(q / 2)]
        else: qpos[a:a + 7] = [20 + i, 1, .1, 1, 0, 0, 0]
    mujoco.mj_setConst(m, mujoco.MjData(m)); return h, t      # sizes and weights changed: without this the contacts blow up
