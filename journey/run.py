"""Run a round's skill on pieces of ground, several at once, and write down what happened."""
import os, sys, json, glob, fcntl, numpy as np
from . import ROOT, SANDBOX
from .plan import LOOP


def job(a):
    folder, seed, shake, hard, out, label = a; import cv2, mujoco; from . import body as B; w = B.Explorer(); w.reel = []; tick = w.tick
    say = None
    if label:
        from teach.restack.show import say as s_; say = lambda t: s_(t, kind="note")
    w.reset(seed, label or "", publish=bool(label), hard=hard, shake=shake)
    def t():
        tick()
        if w.steps % 2 == 0: w.reel.append(w.d.qpos.astype(np.float32).copy())
        if label: import time as T; k = (w.steps - n0) * B.DT - (T.time() - c0); k > 0 and T.sleep(k)
    import time; n0, c0 = w.steps, time.time(); w.tick = t
    try: err, tr = B.drive(w, folder, LOOP, say=say)
    except AssertionError as x: return dict(seed=seed, shake=shake, right=False, why="does not count", error=str(x), done=0, left=9., seconds=0, last_touches=[], foot_ticks={}, most_lean=0, trace=[])
    w.tick = tick; v = B.verdict(w, err)
    if w.fell or "code" in v["why"]:
        for _ in range(50): B.PickEnv._physics(w); w.reel.append(w.d.qpos.astype(np.float32).copy())      # let it land, for the film
    r = dict(v, seed=seed, shake=shake, hard=hard, trace=tr, path=w.path[::5])
    if out:
        os.makedirs(out, exist_ok=True); n = os.path.join(out, "run_%d%s" % (seed, "_%d" % shake if shake else "")); np.savez_compressed(n + ".npz", q=np.array(w.reel), seed=seed, hard=hard)
        if not v["right"]: strip(w, n + ".jpg")
        topmap(w, n + "_map.jpg"); L = ["# Ground %d: %s" % (seed, v["why"]), "", facts(r), "", "Way: " + "; ".join("%d s (%.1f, %.1f)" % (p[0] - n0 * B.DT, p[1], p[2]) for p in w.path[::50]) + ". Pole at (%.2f, %.2f)." % tuple(w.L["goal"]), "", "All my notes:"] + ["- " + l.strip() for l in tr if "  NOTE " in l][:80] + ["", "Step by step:", "```"] + squeeze(tr) + ["```"]; open(n + ".md", "w").write("\n".join(L) + "\n")
    return r


def topmap(w, file):
    """for the report only: the ground from above and the way I took"""
    import cv2; from . import world as W; Z = w.L["Z"] - w.L["base"]; k = 4; C = np.full((*Z.shape, 3), (108, 146, 176), np.uint8); C[Z > .06] = (215, 215, 215); C[Z < -.1] = (18, 22, 28); C = cv2.resize(C, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST); pt = lambda x, y: (int((x - W.X0) / W.CELL * k), int((y + W.WY) / W.CELL * k))
    for x, y, s, _ in w.L["loose"]: cv2.circle(C, pt(x, y), 4, (60, 60, 200), -1)
    P = w.path
    for a, b in zip(P, P[1:]): cv2.line(C, pt(*a[1:3]), pt(*b[1:3]), (216, 91, 10), 2)
    cv2.circle(C, pt(*w.L["goal"]), 9, (0, 106, 255), -1); C = C[::-1].copy()
    for p in P[::50]: x, y = pt(*p[1:3]); y = C.shape[0] - 1 - y; cv2.circle(C, (x, y), 3, (0, 0, 0), -1); cv2.putText(C, "%d" % (p[0] - P[0][0]), (x + 4, y - 4), cv2.FONT_HERSHEY_SIMPLEX, .42, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.imwrite(file, C)


def facts(r): return "After %.0f s: %d %% of the way done, %.1f m left. %s%s Most lean %d deg.%s" % (r["seconds"], r["done"], r["left"], "Fell at x %.1f, y %.1f. " % tuple(r["fell_at"]) if r.get("fell_at") else "", ("Last touches before that: " + "; ".join(r["last_touches"]) + ".") if r["last_touches"] else "No rock, hole or loose stone was touched in the last two seconds.", r["most_lean"], " Error: " + r["error"] if r["error"] else "")


def thin(T):
    """feel and where only every half second, all of them in the last two seconds"""
    if not T: return T
    end = float(T[-1].split(" s ")[0]); out = []; at = {}
    for l in T:
        t = float(l.split(" s ")[0]); k = next((w for w in ("feel(", "where(", "look(") if l.split(" s ", 1)[1].strip().startswith(w)), None)
        if k and t < end - 2 and t - at.get(k, -9) < .5: continue
        at[k] = t; out.append(l)
    return out


def squeeze(T, first=25, last=260): T = thin(T); return T if len(T) <= first + last else T[:first] + ["   ... %d lines left out ..." % (len(T) - first - last)] + T[-last:]


def camera(m, q, az=None, dist=2.6, el=-22, look=None):
    import mujoco; c = mujoco.MjvCamera(); y = np.degrees(np.arctan2(2 * (q[3] * q[6] + q[4] * q[5]), 1 - 2 * (q[5] ** 2 + q[6] ** 2))); c.azimuth, c.elevation, c.distance = (40 if az is None else az), el, dist; c.lookat[:] = [q[0] + .2, q[1], .5] if look is None else look; return c


def load(r, m, L, d):
    import mujoco; from . import world as W; h, t = W.dress(m, d.qpos, L); r._gl_context.make_current(); mujoco.mjr_uploadHField(m, r._mjr_context, h); mujoco.mjr_uploadTexture(m, r._mjr_context, t)


def strip(w, file):
    import mujoco, cv2; d = mujoco.MjData(w.m); r = mujoco.Renderer(w.m, 300, 400); load(r, w.m, w.L, d); H = w.reel; n = len(H); ix = np.linspace(max(0, n - 150), n - 1, 8).astype(int); I = []
    for i in ix: d.qpos[:] = H[i]; mujoco.mj_forward(w.m, d); r.update_scene(d, camera(w.m, H[i])); im = r.render()[:, :, ::-1].copy(); cv2.putText(im, "%.1f s" % ((i - n) * .04), (8, 24), cv2.FONT_HERSHEY_SIMPLEX, .7, (255, 255, 255), 2); I.append(im)
    cv2.imwrite(file, np.vstack([np.hstack(I[:4]), np.hstack(I[4:])])); r.close()


def many(folder, seeds, shakes=(0,), hard=1., out=None, workers=5, live=None):
    from multiprocessing import get_context
    with open(os.path.join(ROOT, "runs", "lock"), "w") as l:
        fcntl.flock(l, fcntl.LOCK_EX)
        with get_context("spawn").Pool(min(5, workers)) as P: return P.map(job, [(folder, s, k, hard, out, live if s == seeds[0] and k == shakes[0] else None) for k in shakes for s in seeds], 1)


def film(npz, mp4, title="", az=35):
    """a film with the robot from outside"""
    import mujoco, cv2, subprocess; from . import world as W; z = np.load(npz); m = W.build(); d = mujoco.MjData(m); r = mujoco.Renderer(m, 720, 1280); load(r, m, W.layout(int(z["seed"]), float(z["hard"])), d); p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1280x720", "-r", "25", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", mp4], stdin=subprocess.PIPE); at = None
    for q in z["q"]:
        at = q[:2].copy() if at is None else .92 * at + .08 * q[:2]; d.qpos[:] = q; mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d); mujoco.mj_camlight(m, d); r.update_scene(d, camera(m, q, az, 3.6, -27, [at[0] + .6, at[1], .35])); im = r.render().copy()
        if title: cv2.putText(im, title, (24, 44), cv2.FONT_HERSHEY_SIMPLEX, .9, (0, 0, 0), 5, cv2.LINE_AA); cv2.putText(im, title, (24, 44), cv2.FONT_HERSHEY_SIMPLEX, .9, (255, 255, 255), 2, cv2.LINE_AA)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); r.close(); return mp4


def report(J, n, R):
    ok = sum(r["right"] for r in R); L = ["# Round %d: %d of %d reached the pole" % (n, ok, len(R)), ""] + ["- Ground %d%s: **%s**. %s" % (r["seed"], " (other noise)" if r["shake"] else "", r["why"], facts(r)) for r in R]; open(os.path.join(J, "round%d" % n, "REPORT.md"), "w").write("\n".join(L) + "\n"); json.dump([{k: v for k, v in r.items() if k != "trace"} for r in R], open(os.path.join(J, "round%d" % n, "result.json"), "w"), indent=1); return "\n".join(L)
