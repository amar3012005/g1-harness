"""A cricket pitch at the robot's size: ball, three loose stumps, white crease lines"""
import numpy as np, mujoco
from journey import SANDBOX
from teach.rax_pick.env import XML
from teach.pm_tracker import DT, SUB
BALL_R, BALL_M, STUMPS = .036, .156, 9.      # a real cricket ball; the stumps stand 9 m away (a real pitch is 20 m, for people 1.8 m tall)


def build(stumps=STUMPS):
    s = mujoco.MjSpec.from_file(XML); w = s.worldbody; G = mujoco.mjtGeom
    w.add_geom(name="strip", type=G.mjGEOM_BOX, size=[8.5, 1.2, .001], pos=[4., 0, .0005], rgba=[.78, .68, .48, 1], contype=0, conaffinity=0)
    for x in (.0, stumps - .8): w.add_geom(type=G.mjGEOM_BOX, size=[.025, 1.2, .001], pos=[x, 0, .0015], rgba=[1, 1, 1, 1], contype=0, conaffinity=0)
    w.add_body(name="table", pos=[-30, 0, 0])      # the robot class expects one; far away, empty
    b = w.add_body(name="ball", pos=[-20, 0, 1]); b.add_freejoint(name="ball_free"); b.add_geom(name="ball", type=G.mjGEOM_SPHERE, size=[BALL_R, 0, 0], mass=BALL_M, rgba=[.75, .05, .05, 1], condim=6, friction=[1., .01, .002])
    for i, y in enumerate((-.09, 0, .09)):
        t = w.add_body(name="stump_%d" % i, pos=[stumps, y, .3555]); t.add_freejoint(name="stump_%d_free" % i); t.add_geom(name="stump_%d" % i, type=G.mjGEOM_CYLINDER, size=[.019, .355, 0], mass=.25, rgba=[1, .85, .1, 1], friction=[1., .02, .01])
    for other, e in [("floor", .55)] + [("stump_%d" % i, .3) for i in range(3)]:      # how well the ball bounces: speed after / before
        z = -np.log(e) / np.hypot(np.pi, np.log(e)); p = s.add_pair(); p.geomname1 = "ball"; p.geomname2 = other; p.solref = [-400. ** 2, -2 * z * 400.]; p.condim = 4; p.friction = [.5, .5, .005, .0001, .0001]
    s.body("torso_link").add_camera(name="head", pos=[.058, .0175, .43], xyaxes=[0, -1, 0, .74, 0, .67], fovy=58)
    w.add_camera(name="side", pos=[2.2, -5.2, 1.5], xyaxes=[1, 0, 0, 0, .12, 1]); w.add_camera(name="close", pos=[2.4, 2.2, 1.35], xyaxes=[-.68, .73, 0, -.1, -.1, 1]); w.add_camera(name="bat", pos=[stumps + 1.8, .5, 1.3], xyaxes=[.25, 1, 0, -.1, 0, 1])
    m = s.compile(); m.opt.timestep = DT / SUB
    for i in range(m.ngeom):
        if "_hand_" in m.body(m.geom_bodyid[i]).name and m.geom_contype[i]: m.geom_condim[i] = 6; m.geom_friction[i] = [1., .01, .002]
    return m
