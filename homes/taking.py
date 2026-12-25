"""Runs a "take it" skill on the table worlds, one robot at a time.  Referee: what truly happened to the thing.
python -m homes.taking FOLDER_WITH_take.py LABEL table-apple-1 ..."""
import sys, os, json, time, numpy as np, mujoco, cv2
from journey import body as JB
from alone import serve as A
from . import robot as R, serve as S, world as W, table as TB
DT = A.DT


def pointed(w):
    """where the thing is as my eyes measure it: the point I see in its middle, [ahead, left, up from the floor]"""
    m, d = w.m, w.d; i = w.target[0]; c = d.cam_xpos[m.camera("eyes").id].copy(); g = [k for k in range(m.ngeom) if m.body_rootid[m.geom_bodyid[k]] == i]; mid = np.mean([d.geom_xpos[k] for k in g], 0); v = mid - c; v /= np.linalg.norm(v); z = np.zeros(1, np.int32); l = mujoco.mj_ray(m, d, c, v, None, 1, w.pel, z); p = c + v * l if l > 0 and m.body_rootid[m.geom_bodyid[z[0]]] == i else mid
    e = w.place(); r = p[:2] - d.qpos[:2]; q = d.qpos[3:7]; y = np.arctan2(2 * (q[0] * q[3] + q[1] * q[2]), 1 - 2 * (q[2] ** 2 + q[3] ** 2)); return [round(float(np.cos(y) * r[0] + np.sin(y) * r[1]), 3), round(float(-np.sin(y) * r[0] + np.cos(y) * r[1]), 3), round(float(p[2]), 3)]


def one(folder, name, label, pictures=None, limit=60):
    w = R.Robot(name, label=label, limit_s=limit); m, d = w.m, w.d; i = w.target[0]; z0 = d.xpos[i][2]; w.lost_below = z0 - .3 if name.startswith('table-') else -9.; at = pointed(w)      # once it lies on the floor the try is over
    if name.startswith("table-") and at[2] < TB.layout(name)["top"] - .02: raise RuntimeError("the thing does not stand on the table at the start: a fault of the world, not of the robot")
    old, opened, me = JB.Body, set(JB.OPEN), A.ME; JB.Body = S.Hands; JB.OPEN |= S.MORE; w.t0 = w.steps; err, T = None, []
    try: err, T = JB.drive(w, folder, "import take\ntake.take(bot, %r, %r, %r)\n" % tuple(at), wall=100)
    except RuntimeError as x: err = str(x)
    finally: JB.Body = old; JB.OPEN.clear(); JB.OPEN |= opened; w.v = np.zeros(3)
    held = 0
    if not w.fell and w.steps < w.limit + 200:      # it stands still for 2 s: does the thing stay in the hand?
        w.limit += 200
        try:
            for _ in range(100): w.tick(); held += bool(d.xpos[i][2] > z0 + .05 and (w.holding("left") or w.holding("right") or w.between()))
        except RuntimeError: pass
    F = np.array(w.facts); up = float(F[:, 6].max() - F[0, 6]); touched = bool(F[:, 7].any()); ok = held >= 95 and not w.fell; z = d.xpos[i][2] - z0
    why = "taken" if ok else "I fell" if w.fell else "never touched it" if not touched else "touched it but never lifted it" + (", it fell off the table" if z < -.2 else ", it was knocked over or moved" if np.hypot(*(d.xpos[i][:2] - F[0, 4:6])) > .06 else "") if up < .05 else "lifted it %d cm, then lost it" % (100 * up)
    if pictures == "strip":      # eight moments seen from the side, for finding causes
        Q = np.array(w.reel); k0 = next((int(f[0] * 25) for f in F if np.linalg.norm(f[4:7] - F[0, 4:7]) > .01), len(Q) - 60); a = max(0, k0 - 50); K = np.linspace(a, min(len(Q) - 1, a + 200), 8).astype(int); r = mujoco.Renderer(m, 360, 360); d2 = mujoco.MjData(m); P = []
        for k in K:
            d2.qpos[:] = Q[k][:m.nq]; mujoco.mj_forward(m, d2); c = mujoco.MjvCamera(); c.lookat[:] = [*F[0, 4:6], F[0, 6] + .05]; c.azimuth, c.elevation, c.distance = 60, -25, .85; r.update_scene(d2, c); x = r.render().copy(); cv2.putText(x, "%.1f s" % (k / 25 - w.t0 * DT), (8, 24), 0, .7, (255, 255, 0), 2); P.append(x)
        r.close(); pictures = np.vstack([np.hstack(P[:4]), np.hstack(P[4:])])
    elif pictures:
        im = [w.see()[0], w.see("head")[0]]; c = mujoco.MjvCamera(); c.lookat[:] = [*(d.xpos[w.pel][:2] * .4 + d.xpos[i][:2] * .6), .95]; c.azimuth, c.elevation, c.distance = 125, -18, 1.5; r = w.eye; one_ = r.r if hasattr(r, "r") else None
        cv2.imwrite(pictures, np.hstack([cv2.resize(x, (640, 480)) for x in im])[..., ::-1])
    return dict(world=name, ok=ok, why=why, seconds=round((w.steps - w.t0) * DT, 1), pointed=at, error=err, trace=T, held=held, fell=bool(w.fell), reel=np.array(w.reel), strip=pictures if isinstance(pictures, np.ndarray) else None)


if __name__ == "__main__":
    f, label = os.path.abspath(sys.argv[1]), sys.argv[2]
    for n in sys.argv[3:]:
        t = time.time(); r = one(f, n, "%s: %s" % (label, n), "/tmp/taking_%s.jpg" % n); r.pop("reel"); r.pop("strip"); T = r.pop("trace"); print("\n".join(T[-14:])); print(json.dumps(r), "| %.0f s" % (time.time() - t), flush=True)
