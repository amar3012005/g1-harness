"""A table with one household object, for learning to take things.  World names: table-OBJECT-NUMBER.  The number decides table height, place and turn."""
import functools, numpy as np, mujoco
from . import world as W
G = mujoco.mjtGeom
THINGS = dict(apple=("kitchen-1", "Apple", 0), bigroll=("home-12", "ToiletPaper", 0), pepper=("kitchen-1", "PepperShaker", 0), papertowel=("kitchen-1", "PaperTowelRoll", 0), spray=("home-68", "SprayBottle", 0), potato=("kitchen-1", "Potato", 0), soap=("kitchen-1", "SoapBottle", 0), cup=("home-3", "Cup", 0), box=("home-3", "Box", 0), vase=("kitchen-1", "Vase", 1), lettuce=("kitchen-1", "Lettuce", 0), bread=("home-3", "Bread", 0), toaster=("home-3", "Toaster", 0),
              tomato=("home-25", "Tomato", 0), roll=("home-12", "ToiletPaper", 1), wine=("kitchen-1", "WineBottle", 0), mug=("home-12", "Mug", 0), shortcandle=("home-68", "Candle", 0), atomizer=("home-12", "SprayBottle", 0), bottle=("home-68", "Bottle", 0), tissue=("bedroom-301", "TissueBox", 0), carton=("home-68", "Box", 0))
PRACTICE = ("apple", "bigroll", "pepper", "papertowel", "spray", "potato", "soap", "cup", "box", "vase", "lettuce", "tomato", "bread", "toaster", "wine", "mug"); WIDE = dict(box=.11, vase=.05, lettuce=.09, bread=.10, toaster=.12, tissue=.04, carton=.08); EXAM = ("roll", "shortcandle", "atomizer")


def layout(name):
    _, thing, n = name.split("-"); r = np.random.default_rng([int(n), 77]); return dict(thing=thing, edge=r.uniform(.70, .95), top=r.uniform(.78, .88), deep=r.uniform(.09, .13) + WIDE.get(thing, 0), side=r.uniform(-.05, .30), turn=r.uniform(-np.pi, np.pi), slant=np.radians(r.uniform(-15, 15)))


@functools.lru_cache(4)
def _room(n): return mujoco.MjSpec.from_file(W.path(n))


def build(name):
    L = layout(name); room, kind, k = THINGS[L["thing"]]; low = 0.
    for go in (0, 1):      # first to find its lowest point, then standing on the table
        s = mujoco.MjSpec.from_file(W.XML); w = s.worldbody; s.geom("floor").rgba = [.62, .60, .57, 1]; s.geom("floor").material = ""
        b = w.add_body(name="ball", pos=[1, 0, -3.95]); b.add_freejoint(name="ball_free"); b.add_geom(name="ball", type=G.mjGEOM_SPHERE, size=[.05, 0, 0], mass=.2, contype=0, conaffinity=0); b.gravcomp = 1      # not used here, the robot code looks for it
        c, n = np.cos(L["slant"]), np.sin(L["slant"]); at = lambda x, y, z: [c * x - n * y, n * x + c * y, z]; q = [np.cos(L["slant"] / 2), 0, 0, np.sin(L["slant"] / 2)]
        t = w.add_body(name="table", pos=at(L["edge"] + .25, .1, 0), quat=q); t.add_geom(name="table_top", type=G.mjGEOM_BOX, size=[.25, .6, .015], pos=[0, 0, L["top"] - .015], rgba=[.55, .40, .27, 1], friction=[.8, .005, .0001])
        for y in (-.55, .55): t.add_geom(type=G.mjGEOM_BOX, size=[.02, .02, (L["top"] - .03) / 2], pos=[.2, y, (L["top"] - .03) / 2], rgba=[.3, .3, .32, 1])
        R = _room(room).copy(); body = R.body([b for kk, b in W.things(room) if kk == kind][k]); up = np.array(body.quat); f = w.add_frame(); o = f.attach_body(body, "", "_t"); o.name = W.P + "target"; h = np.array([np.cos(L["turn"] / 2), 0, 0, np.sin(L["turn"] / 2)]); new = np.zeros(4); mujoco.mju_mulQuat(new, h, up); o.quat = new; o.pos = [*at(L["edge"] + L["deep"], L["side"], 0)[:2], L["top"] + .002 - low]
        W.eyes(s); w.add_light(pos=[0, -3, 6], dir=[.35, .45, -.8], type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL, diffuse=[.35, .34, .32], specular=[.03, .03, .03], castshadow=False); s.visual.headlight.ambient = [.35, .35, .35]; m = W.finish(s)
        if go == 0:
            d = mujoco.MjData(m); mujoco.mj_kinematics(m, d); i = m.body(W.P + "target").id; z = 9.
            for g in range(m.ngeom):
                if m.body_rootid[m.geom_bodyid[g]] != i or not (m.geom_contype[g] or m.geom_conaffinity[g]): continue
                X = d.geom_xmat[g].reshape(3, 3); a = m.geom_dataid[g]
                if m.geom_type[g] == G.mjGEOM_MESH: V = m.mesh_vert[m.mesh_vertadr[a]:m.mesh_vertadr[a] + m.mesh_vertnum[a]]
                else: e = m.geom_aabb[g]; V = e[:3] + np.array(np.meshgrid([-1, 1], [-1, 1], [-1, 1])).T.reshape(-1, 3) * e[3:]
                z = min(z, (d.geom_xpos[g] + V @ X.T)[:, 2].min())
            low = z - d.xpos[i][2]
    return m
