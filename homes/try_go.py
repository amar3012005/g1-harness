"""One robot, one room after the other: go to the thing the sentence is about.  python -m homes.try_go WORLD ...  (the referee's numbers, not the robot's)"""
import sys, time, json, os, mujoco, numpy as np
from . import robot as R, world as W, go as H
from .robot import DT
def wall(w, q):
    """referee: is a wall, door or tall thing between this place and the target, at 1.6 m height?  The target itself does not count"""
    m, d = w.m, w.d; d.qpos[:] = q; mujoco.mj_forward(m, d); b = min(w.target, key=lambda b: np.hypot(*(d.xpos[b][:2] - q[:2]))); a = np.array([*q[:2], 1.6]); v = np.array([*d.xpos[b][:2], 1.6]) - a; l = np.linalg.norm(v); g = np.zeros(1, np.int32); z = mujoco.mj_ray(m, d, a, v / l, None, 1, w.pel, g)
    return None if z < 0 or z > l - .1 or w.owner(g[0]) == b else (m.body(m.geom_bodyid[g[0]]).name.replace("room/", "")[:30] + " / " + (m.geom(g[0]).name or "")[-30:])


def draw(w, g, F, n):
    """what it remembers seen from above: white floor, black things, blue its way, green the goal, red the plan"""
    import cv2; M = w.memory; I = np.full((*M.E.shape, 3), 150, np.uint8); I[M.E < -.4] = 255; I[M.E > .8] = 0; I[M.tall > .9] = (90, 40, 40); I[M.bump] = (0, 0, 200)
    for P, c in ((F, (255, 80, 0)), (getattr(w, "go_plan", F[:1]), (0, 0, 255))):
        for p in P: a = M.cell(p); I[a[0], a[1]] = c
    a = M.cell(g); I[a[0] - 1:a[0] + 2, a[1] - 1:a[1] + 2] = (0, 180, 0); c = M.cell([0, 0]); k = np.argwhere(abs(M.E) > .4); lo, hi = np.minimum(k.min(0), a) - 6, np.maximum(k.max(0), a) + 6; J = cv2.resize(I[max(0, lo[0]):hi[0], max(0, lo[1]):hi[1]][::-1, ::-1], None, fx=4, fy=4, interpolation=0); cv2.imwrite(os.path.join(os.path.dirname(__file__), "out", "map_%s.png" % n), J)


if __name__ == "__main__" and sys.argv[1] == "check":      # the walls check for runs already done
    for n in sys.argv[2:]: w = R.Robot(n, label="check"); print(n, "wall between:", wall(w, np.load(os.path.join(os.path.dirname(__file__), "out", "go_%s.npz" % n))["q"][-1]), flush=True)
    sys.exit()
for n in (sys.argv[1:] if __name__ == "__main__" else []):
    w = R.Robot(n, label="A: Go there (habit): " + n); g = min((w.d.xpos[b][:2].copy() for b in w.target), key=lambda p: np.hypot(*p)) if w.target else np.array([3., 0.]); t = time.time(); s = w.steps
    try: r = H.go(w, g, tall="fridge" in W.WORLDS[n][1])
    except RuntimeError as x: r = dict(arrived=False, why=str(x))
    F = np.array(w.reel)[int(s * DT * 25):, :2]; v = np.hypot(*(np.diff(F, axis=0) * 25).T); v = np.convolve(v, np.ones(15) / 15, "same"); m = v > .08; on = np.nonzero(m)[0]; inner = m[on[0]:on[-1]] if len(on) else m; stops = int((np.diff(inner.astype(int)) == -1).sum()); sec = (w.steps - s) * DT
    from .serve import Server; S = Server.__new__(Server); S.w = w; S.kind = n; gap = S.gap(w.target) if w.target else None; hit = sorted({b.replace("room/", "")[:28] for a, b in w.touch()} - {"world"}); draw(w, g, F, n); print(json.dumps(dict(world=n, **r, fell=w.fell, gap=gap, way=round(float(v.sum() / 25), 1), speed=round(float(v[m].mean()), 2) if m.any() else 0, full_stops=stops, times_real=round(sec / (time.time() - t), 2)), default=str), flush=True); F_ = np.array(w.reel); np.savez_compressed(os.path.join(os.path.dirname(__file__), "out", "go_%s.npz" % n), q=np.array(w.reel), world=n, trace=np.array(w.__dict__.get("go_trace", []))); w.target and print("   wall between:", wall(w, F_[-1]), flush=True)
