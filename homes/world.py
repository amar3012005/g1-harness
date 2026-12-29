"""Worlds other people built, with our G1 in them.  Rooms: MolmoSpaces (Ai2), obstacle course: g1-100m-obstacle-course.  See ../../worlds.
Every world is turned and shifted so that the robot starts at (0, 0) looking along x.  Only the simulator and the referee know what stands where."""
import os, json, functools, numpy as np, mujoco
from journey import ROOT
from journey.world import XML, DT, SUB
G = mujoco.mjtGeom; W = os.path.join(os.path.dirname(ROOT), "worlds"); STARTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "starts.json"); P = "room/"
# world: (file, what the person says, kind of thing it is about)
WORLDS = {
    "course": ("course/competition_100m_course.xml", "Go through the obstacle course to the red line at the end.", None),
    "kitchen-1": ("rooms/scenes/ithor/FloorPlan1_physics.xml", "Pick up the apple.", "Apple"),
    "kitchen-10": ("rooms/scenes/ithor/FloorPlan10_physics.xml", "Open the fridge.", "Fridge"),
    "living-203": ("rooms/scenes/ithor/FloorPlan203_physics.xml", "Go to the sofa.", "Sofa"),
    "living-212": ("rooms/scenes/ithor/FloorPlan212_physics.xml", "Press the light switch.", "LightSwitch"),
    "bedroom-301": ("rooms/scenes/ithor/FloorPlan301_physics.xml", "Put the basketball on the bed.", "BasketBall"),
    "home-3": ("rooms/scenes/procthor/val_3.xml", "Go to the kitchen and bring me the apple.", "Apple"),
    "home-12": ("rooms/scenes/procthor/val_12.xml", "Go to the bathroom.", "Toilet"),
    "home-25": ("rooms/scenes/procthor/val_25.xml", "Throw the tomato in the garbage can.", "Tomato"),
    "home-47": ("rooms/scenes/procthor/val_47.xml", "Bring me the teddy bear.", "TeddyBear"),
    "home-68": ("rooms/scenes/procthor/val_68.xml", "Find the fridge and stand in front of it.", "Fridge"),
}


ROOMS = tuple(WORLDS)


class _Worlds(dict):
    def __missing__(self, n):
        if n.startswith("bench:"): from .bench import scene; return (None, scene.concrete(n)["goal"], "Target")
        if n.startswith("table-"): return (None, "Take the %s." % n.split("-")[1], "Target")
        raise KeyError(n)


WORLDS = _Worlds(WORLDS)


def path(name): return os.path.join(W, WORLDS[name][0])


@functools.lru_cache(None)
def things(name):
    """[(kind, body name)] of the things in a room"""
    if name.startswith("table-"): return [("Target", "target")]
    if name.startswith("bench:"): from .bench import referee; return referee.target(name)
    f = path(name).replace(".xml", "_metadata.json"); return [(v["category"], k) for k, v in json.load(open(f))["objects"].items()] if os.path.exists(f) else []


def eyes(s):
    tor = s.body("torso_link"); q0 = 0.8307767239493009
    for n, q, at, fov in (("head", q0, [.0576235, .01753, .42987], 58.), ("eyes", .10, [.075, 0, .47], 75.)): tor.add_camera(name=n, pos=at, xyaxes=[0, -1, 0, np.sin(q), 0, np.cos(q)], fovy=fov)
    from . import sight; sight.add(tor)


@functools.lru_cache(None)
def body_only():
    """the robot without any room: enough to work out where my own hands, feet and eyes are"""
    s = mujoco.MjSpec.from_file(XML); eyes(s); return s.compile()


def build(name, start=None):
    if name.startswith("table-"): from . import table; return table.build(name)
    if name.startswith("bench:"): from .bench import scene; return scene.build(name)
    return finish(spec(name, start))


def _far(s):      # far below: only because the robot code we reuse looks for them
    w = s.worldbody; t = w.add_body(name="table", pos=[0, 0, -3.5]); t.add_geom(name="table_top", type=G.mjGEOM_BOX, size=[.1, .1, .1]); b = w.add_body(name="ball", pos=[1, 0, -3.95]); b.add_freejoint(name="ball_free"); b.add_geom(name="ball", type=G.mjGEOM_SPHERE, size=[.05, 0, 0], mass=.2, contype=0, conaffinity=0); return b


def _light(s): s.worldbody.add_light(pos=[0, -3, 6], dir=[.35, .45, -.8], type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL, diffuse=[.35, .34, .32], specular=[.03, .03, .03], castshadow=False); s.visual.headlight.ambient = [.35, .35, .35]


def spec(name, start=None, drop=()):
    """a room with the robot in it, not yet compiled.  drop: bodies of the room to leave out"""
    s = mujoco.MjSpec.from_file(XML); w = s.worldbody; s.geom("floor").pos = [0, 0, -4]; start = json.load(open(STARTS))[name]["start"] if start is None else start; _far(s); r = mujoco.MjSpec.from_file(path(name)); [r.delete(r.body(b)) for b in drop]
    x, y, a = start; c, n = np.cos(-a), np.sin(-a); f = w.add_frame(pos=[-(c * x - n * y), -(n * x + c * y), 0], quat=[np.cos(-a / 2), 0, 0, np.sin(-a / 2)]); s.attach(r, prefix=P, frame=f); eyes(s); _light(s); return s


def empty():
    """the robot on a bare floor, not yet compiled"""
    s = mujoco.MjSpec.from_file(XML); s.geom("floor").rgba = [.62, .60, .57, 1]; s.geom("floor").material = ""; _far(s).gravcomp = 1; eyes(s); _light(s); return s


def finish(s):
    m = s.compile(); m.opt.enableflags |= int(mujoco.mjtEnableBit.mjENBL_SLEEP); m.opt.timestep = DT / SUB;      # things nobody touches rest until touched: four times faster
    m.vis.global_.offwidth, m.vis.global_.offheight = 1600, 1000; m.vis.map.znear = .04 / m.stat.extent; m.vis.map.zfar = max(m.vis.map.zfar, 60 / m.stat.extent)
    for i in range(m.ngeom):
        if "_hand_" in m.body(m.geom_bodyid[i]).name and m.geom_contype[i]: m.geom_condim[i] = 6; m.geom_friction[i] = [1., .01, .002]
    return m
