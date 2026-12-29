"""Runs a "take it" skill on the table worlds, one robot at a time.  Referee: what truly happened to the thing.
python -m homes.taking FOLDER_WITH_take.py LABEL table-apple-1 ..."""
import sys, os, json, time, numpy as np, mujoco, cv2
from journey import body as JB
from alone import serve as A
from . import moment, robot as R, serve as S, table as TB
DT = A.DT


def pointed(w):
    """where the thing is as my eyes measure it: the point I see in its middle, [ahead, left, up from the floor]"""
    m, d = w.m, w.d; i = w.target[0]; c = d.cam_xpos[m.camera("eyes").id].copy(); g = [k for k in range(m.ngeom) if m.body_rootid[m.geom_bodyid[k]] == i]; mid = np.mean([d.geom_xpos[k] for k in g], 0); v = mid - c; v /= np.linalg.norm(v); z = np.zeros(1, np.int32); l = mujoco.mj_ray(m, d, c, v, None, 1, w.pel, z); p = c + v * l if l > 0 and m.body_rootid[m.geom_bodyid[z[0]]] == i else mid
    e = w.place(); r = p[:2] - d.qpos[:2]; q = d.qpos[3:7]; y = np.arctan2(2 * (q[0] * q[3] + q[1] * q[2]), 1 - 2 * (q[2] ** 2 + q[3] ** 2)); return [round(float(np.cos(y) * r[0] + np.sin(y) * r[1]), 3), round(float(-np.sin(y) * r[0] + np.cos(y) * r[1]), 3), round(float(p[2]), 3)]


LONG = 8      # seconds of the longer watch


def events(w, z0):
    """what truly happened to the thing, from the referee's notes (every 0.2 s): [(second, words)]"""
    F = np.array(w.facts); t = F[:, 0] - w.t0 * DT; up = F[:, 6] - F[0, 6]; far = np.linalg.norm(F[:, 4:7] - F[0, 4:7], axis=1); E = []; first = lambda M: int(np.flatnonzero(M)[0]) if np.any(M) else None
    a, b, c = first(F[:, 7] > 0), first(far > .01), first(up > .05)
    if a is not None: E.append((t[a], "a hand touches the thing for the first time"))
    if b is not None: E.append((t[b], "it has moved 1 cm" + ("" if a is not None and a <= b else ", no hand had touched it")))
    if c is not None:
        k = c + int(np.argmax(up[c:])); E += [(t[c], "it is 5 cm up"), (t[k], "highest: %d cm" % (100 * up[k]))]; l = first(up[k:] < min(.05, up[k] / 2))
        if l is not None: E.append((t[k + l], "it is down again, %s" % ("on the floor" if up[-1] < -.3 else "%d cm from where it stood" % (100 * np.hypot(*(F[-1, 4:6] - F[0, 4:6]))))))
    elif up.min() < -.2: E.append((t[first(up < -.2)], "it falls off the table"))
    if w.fell: E.append((t[-1], "I lie on the floor"))
    return [(round(float(x), 1), y) for x, y in sorted(E, key=lambda e: e[0])]


def one(folder, name, label, pictures=None, limit=60, noise=3, book=None, start=None, call=None):
    """one try.  noise: seed of the trembling in my senses.  book: writes everything down.  start: a saved moment (homes/moment.py) to go on from instead of the beginning.  call: what to run then instead of take.take(...)"""
    w = R.Robot(name, label=label, limit_s=limit, noise=noise)
    try: return _one(w, folder, name, pictures, book, start, call)
    finally: w.done()


def _one(w, folder, name, pictures, book, start, call):
    m, d = w.m, w.d; i = w.target[0]; z0 = float(d.xpos[i][2]); at = pointed(w)
    if name.startswith("table-") and at[2] < TB.layout(name)["top"] - .02: raise RuntimeError("the thing does not stand on the table at the start: a fault of the world, not of the robot")
    w.lost_below = z0 - .3 if name.startswith('table-') else -9.; w.t0 = w.steps      # once it lies on the floor the try is over
    if start is not None: moment.load(w, start)
    old, opened = JB.Body, set(JB.OPEN); JB.Body = S.Hands; JB.OPEN |= S.MORE; err, T = None, []
    try: err, T = JB.drive(w, folder, "import take\n" + (call or "take.take(bot, %r, %r, %r)" % tuple(at)) + "\n", wall=100, book=book)
    except RuntimeError as x: err = str(x)
    finally: JB.Body = old; JB.OPEN.clear(); JB.OPEN |= opened; w.v = np.zeros(3)
    held = 0; mine = lambda: bool(d.xpos[i][2] > z0 + .05 and (w.holding("left") or w.holding("right") or w.between()))
    if not w.fell and w.steps < w.limit + 200:      # it stands still for 2 s: does the thing stay in the hand?
        w.limit += 200
        try:
            for _ in range(100): w.tick(); held += mine()
        except RuntimeError: pass
    F = np.array(w.facts); up = float(F[:, 6].max() - F[0, 6]); touched = bool(F[:, 7].any()); ok = held >= 95 and not w.fell; z = d.xpos[i][2] - z0
    why = "taken" if ok else "I fell" if w.fell else "never touched it" if not touched else "touched it but never lifted it" + (", it fell off the table" if z < -.2 else ", it was knocked over or moved" if np.hypot(*(d.xpos[i][:2] - F[0, 4:6])) > .06 else "") if up < .05 else "lifted it %d cm, then lost it" % (100 * up)
    r = dict(world=name, ok=ok, why=why, seconds=round((w.steps - w.t0) * DT, 1), pointed=at, error=err, trace=T, held=held, fell=bool(w.fell), reel=np.array(w.reel), acts=np.array(w.acts), t0=w.t0, at=dict(body=w.qa.tolist(), hand=w.hq.tolist()), strip=None)
    if pictures == "strip":      # eight moments seen from the side, for finding causes
        Q = r["reel"]; k0 = next((int(f[0] * 25) for f in F if np.linalg.norm(f[4:7] - F[0, 4:7]) > .01), len(Q) - 60); a = max(0, k0 - 50); K = np.linspace(a, min(len(Q) - 1, a + 200), 8).astype(int); e = mujoco.Renderer(m, 360, 360); d2 = mujoco.MjData(m); P = []
        for k in K:
            d2.qpos[:] = Q[k][:m.nq]; mujoco.mj_forward(m, d2); c = mujoco.MjvCamera(); c.lookat[:] = [*F[0, 4:6], F[0, 6] + .05]; c.azimuth, c.elevation, c.distance = 60, -25, .85; e.update_scene(d2, c); x = e.render().copy(); cv2.putText(x, "%.1f s" % (k / 25 - w.t0 * DT), (8, 24), 0, .7, (255, 255, 0), 2); P.append(x)
        e.close(); r["strip"] = np.vstack([np.hstack(P[:4]), np.hstack(P[4:])])
    elif pictures: cv2.imwrite(pictures, np.hstack([cv2.resize(x, (640, 480)) for x in (w.see()[0], w.see("head")[0])])[..., ::-1])
    good, miss = held, 0      # the verdict stands.  A separate fact: is it still in the hand after 8 s?  Stops 0.5 s after it is lost
    if ok:
        w.limit = max(w.limit, w.steps + 50 * (LONG - 2) + 1); w.lost_below = -9.
        try:
            while good + miss < 50 * LONG and miss < 25 and not w.fell: w.tick(); g = mine(); good += g; miss += not g
        except RuntimeError: pass
    long = bool(ok and not w.fell and good >= .95 * 50 * LONG); return r | dict(held_2s=ok, held_8s=long, held_for=round(good * DT, 1), fell_later=bool(w.fell and not r["fell"]), events=events(w, z0), referee=F)


if __name__ == "__main__":
    f, label = os.path.abspath(sys.argv[1]), sys.argv[2]
    for n in sys.argv[3:]:
        t = time.time(); r = one(f, n, "%s: %s" % (label, n), "/tmp/taking_%s.jpg" % n); [r.pop(k) for k in ("reel", "acts", "at", "strip", "referee")]; T = r.pop("trace"); print("\n".join(T[-14:])); print(json.dumps(r), "| %.0f s" % (time.time() - t), flush=True)
