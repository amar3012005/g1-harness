"""What can my hand hold, and how?  The hand alone, moved by a carrier, takes simple shapes from a table: approach, close, lift 10 cm, shake, then pulled down until it slips.
No learning: every combination is simply tried in physics and measured.   python -m homes.griplab [quick]"""
import os, sys, json, time, itertools, numpy as np, mujoco
from journey.world import XML
G = mujoco.mjtGeom; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "griplab.json"); J = ("thumb_0", "thumb_1", "thumb_2", "index_0", "index_1", "middle_0", "middle_1")
FIST = np.array([0, .9, 1.4, -1.5, -1.6, -1.5, -1.6])
APPROACH = {"side": (0, 0), "slanted": (45, 90), "above": (80, 90)}      # fingers below horizontal, palm rolled down
CLOSE = {"even": (1., 1.), "flat": (1., .35), "curled": (.55, 1.)}       # first and second finger joint
FINGERS = {"all": (1, 1), "index": (1, 0)}


def orient(pitch, roll):      # left hand: columns fingers, back of the hand, up along the thumb axis
    p, r = np.radians([pitch, roll]); f = np.array([np.cos(p), 0, -np.sin(p)]); inw = np.array([0, -1., 0]); up = np.array([0, 0, 1.]); n = np.cos(r) * inw + np.sin(r) * (-np.sin(p) * np.array([1., 0, 0]) - np.cos(p) * up); return np.stack([f, -n, np.cross(f, -n)], 1)


def model(shape, size, mass=.2):
    s = mujoco.MjSpec(); w = s.worldbody; w.add_geom(name="table", type=G.mjGEOM_BOX, size=[.5, .5, .02], pos=[0, 0, -.02], friction=[.8, .005, .0001])
    src = mujoco.MjSpec.from_file(XML); so = src.option; s.option.cone, s.option.impratio, s.option.integrator, s.option.solver, s.option.iterations, s.option.ls_iterations, s.option.timestep = so.cone, so.impratio, so.integrator, so.solver, so.iterations, so.ls_iterations, .002; b = src.body("left_wrist_yaw_link")
    for k in list(src.keys): src.delete(k)
    for j in list(b.joints): src.delete(j)
    w.add_body(name="lead", mocap=True); c = w.add_body(name="carrier", gravcomp=1); c.add_freejoint(name="carrier"); c.add_geom(type=G.mjGEOM_SPHERE, size=[.02, 0, 0], mass=3, contype=0, conaffinity=0); e = s.add_equality(type=mujoco.mjtEq.mjEQ_WELD, name1="lead", name2="carrier", objtype=mujoco.mjtObj.mjOBJ_BODY); e.data[:11] = [0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1]; e.solref = [.005, 1]; a = c.add_frame().attach_body(b, "", ""); a.pos = [0, 0, 0]; a.quat = [1, 0, 0, 0]
    o = w.add_body(name="thing"); o.add_freejoint(); h = size[1] / 2; r = size[0] / 2
    o.pos = [0, 0, (r if shape in ("ball", "lying") else h) + .001]
    if shape == "ball": o.add_geom(name="thing", type=G.mjGEOM_SPHERE, size=[r, 0, 0], mass=mass)
    elif shape == "round": o.add_geom(name="thing", type=G.mjGEOM_CYLINDER, size=[r, h, 0], mass=mass)
    elif shape == "box": o.add_geom(name="thing", type=G.mjGEOM_BOX, size=[r, r, h], mass=mass)
    else: o.quat = [np.sqrt(.5), np.sqrt(.5), 0, 0]; o.add_geom(name="thing", type=G.mjGEOM_CYLINDER, size=[r, h, 0], mass=mass)      # lying across, left to right
    m = s.compile()
    for i in range(m.ngeom):
        if "_hand_" in m.body(m.geom_bodyid[i]).name and m.geom_contype[i]: m.geom_condim[i] = 6; m.geom_friction[i] = [1., .01, .002]
    return m


class Lab:
    def __init__(self, shape, size): self.m = m = model(shape, size); self.d = mujoco.MjData(m); self.shape, self.size = shape, size; self.a = np.array([m.actuator("left_hand_%s_joint" % j).id for j in J]); self.q = np.array([m.joint("left_hand_%s_joint" % j).qposadr[0] for j in J]); self.o = m.body("thing").id; self.c = m.joint("carrier").qposadr[0]; self.v = m.jnt_dofadr[m.body_jntadr[self.o]]

    def grip(self, approach, thumb, close, fingers, dx, dy, tight=1., off=(0, 0, 0), pull=True):
        m, d = self.m, self.d; mujoco.mj_resetData(m, d); R = orient(*APPROACH[approach]); q = np.zeros(4); mujoco.mju_mat2Quat(q, R.ravel()); h = self.size[1]; mid = d.qpos[m.jnt_qposadr[m.body_jntadr[self.o]]:][:3].copy()
        if approach == "side": mid[2] = max(.048, .42 * h if self.shape in ('round', 'box') else mid[2])
        c = R @ [.1325 + dx, -.0465 - dy, 0]; end = mid - c + np.asarray(off, float); start = end + (R[:, 1] * .09 if approach == "side" else np.array([0, 0, .12])); u, v = CLOSE[close]; k = np.array([1, 1, 1, u, v, u, v]); g = FIST * k * tight; g[0] = thumb; f = FINGERS[fingers]; g[5:] *= f[1]; open_ = np.array([thumb, -.3, 0, 0, 0, 0, 0]); d.mocap_quat[0] = q; d.mocap_pos[0] = start; d.qpos[self.c:self.c + 3] = start; d.qpos[self.c + 3:self.c + 7] = q; d.qpos[self.q] = open_; mujoco.mj_forward(m, d); gain(m, self.a, 2.)

        def go(n, p0, p1, h0, h1, load=0.):
            for i in range(n):
                t = (i + 1) / n; s = t * t * (3 - 2 * t); d.mocap_pos[0] = p0 + s * (p1 - p0); d.ctrl[self.a] = h0 + t * (h1 - h0); d.qfrc_applied[self.v + 2] = -load * t; mujoco.mj_step(m, d)
        go(200, start, end, open_, open_); z = d.xpos[self.o].copy(); go(100, end, end, open_, open_ + .5 * (g - open_)); gain(m, self.a, 20.); go(200, end, end, open_ + .5 * (g - open_), g); top = end + [0, 0, .10]; go(250, end, top, g, g)
        rel = lambda: R.T @ (d.xpos[self.o] - d.qpos[self.c:self.c + 3]); a = rel()
        if d.xpos[self.o][2] < mid[2] * 0 + z[2] + .06: return dict(ok=False)
        for w in ([.05, 0, 0], [-.05, 0, 0], [0, .05, 0], [0, -.05, 0]): go(80, top, top + w, g, g); go(80, top + w, top, g, g)      # about 0.8 g sideways
        go(250, top, top, g, g); b = rel(); ok = d.xpos[self.o][2] > z[2] + .06; r = dict(ok=bool(ok), slip_mm=round(1000 * float(np.linalg.norm(a - b)), 1))
        if ok and pull:
            for n in range(1, 13):
                for _ in range(60): d.qfrc_applied[self.v + 2] = -2.5 * n; mujoco.mj_step(m, d)
                if d.xpos[self.o][2] < z[2] + .05: break
                r["pull_n"] = 2.5 * n
        return r


def gain(m, a, k): m.actuator_gainprm[a, 0] = k; m.actuator_biasprm[a, 1] = -k


def shapes():
    for d in (.03, .045, .06, .075, .09, .105): yield "round", (d, .18)
    for d in (.03, .045, .06, .075, .09, .105): yield "box", (d, .16)
    for d in (.05, .065, .08, .095, .11): yield "ball", (d, d)
    for d in (.05, .075, .10, .12): yield "round", (d, .09)
    for d in (.02, .035, .05): yield "lying", (d, .18)


if __name__ == "__main__":
    from . import turn; turn.take("griplab"); quick = "quick" in sys.argv; part = [int(x) for x in sys.argv[1].split("/")] if len(sys.argv) > 1 and "/" in sys.argv[1] else (0, 1); OUT = OUT.replace(".json", "_part%d.json" % part[0]) if part[1] > 1 else OUT; T = time.time(); R = []
    for num, (shape, size) in enumerate(shapes()):
        if num % part[1] != part[0]: continue
        L = Lab(shape, size); t = time.time(); A = [a for a in APPROACH if not (shape in ("ball", "lying") and size[0] < .06 and a == "side") and not (size[1] > .15 and shape != "lying" and a != "side")]; best = []
        for a, th, c, f, tg, dx, dy in itertools.product(A, (-.6, 0., .6), CLOSE, FINGERS, (.55, .75, 1.), (-.05, -.03, -.01, .01, .03), (-.015, 0., .015)):
            if f == "index" and (c != "even" or th != -.6 and th != .6): continue
            if quick and (th or c != "even" or f != "all"): continue
            r = L.grip(a, th, c, f, dx, dy, tg, pull=False)
            if r["ok"]: best.append(dict(approach=a, thumb=th, close=c, fingers=f, tight=tg, dx=dx, dy=dy, **r))
        n = {}      # a grip is good when its neighbours hold too
        for b in best: b["near"] = sum(1 for x in best if all(x[k] == b[k] for k in ("approach", "thumb", "close", "fingers", "tight")) and abs(x["dx"] - b["dx"]) < .021 and abs(x["dy"] - b["dy"]) < .016) / (9 if abs(b["dx"]) < .04 and b["dx"] < .02 and b["dy"] == 0 else 6 if -.04 < b["dx"] < .02 or b["dy"] == 0 else 4)
        best.sort(key=lambda b: (-b["near"], b["slip_mm"])); pick = []
        for b in best:
            if sum(x["approach"] == b["approach"] for x in pick) < 2 and len(pick) < 5: pick.append(b)
        for b in pick:
            K = {k: b[k] for k in ("approach", "thumb", "close", "fingers", "tight", "dx", "dy")}; O = [L.grip(**K, off=o, pull=False)["ok"] for o in itertools.product((-.01, 0, .01), (-.01, 0, .01), (-.008, .008))]; b["survives_1cm_error"] = round(float(np.mean(O)), 2); b["pull_n"] = L.grip(**K).get("pull_n", 0)
        pick.sort(key=lambda b: (-b["survives_1cm_error"], -b["pull_n"])); R.append(dict(shape=shape, across_cm=round(100 * size[0], 1), tall_cm=round(100 * size[1], 1), held=len(best), grips=pick)); json.dump(R, open(OUT, "w"), indent=1); p = pick[0] if pick else {}
        print("%-6s %4.1f cm across, %4.1f tall: %3d combinations hold | best %s | %.0f s" % (shape, 100 * size[0], 100 * size[1], len(best), {k: p[k] for k in p if k != "ok"}, time.time() - t), flush=True)
    print("done %.0f s" % (time.time() - T))
