"""Film one delivery: python -m bowling.film OUT.mp4 TITLE SWINGFILE '{settings}'.  Real speed from the side, release in slow motion, then from behind the stumps"""
import sys, json, os, subprocess, numpy as np, mujoco, cv2
from . import bowl as B, world as W


def main(out, title, swing, kw):
    plan = json.load(open(os.path.join(B.HERE, swing))); plan.update(kw.pop("plan", {})); fast = []; step = B.Bowler._physics; keep = {}; rep = B.report

    def physics(self):      # keep the pose every 4 ms for the slow motion
        real = mujoco.mj_step; n = [0]

        def one(m, d, *a):
            real(m, d, *a); n[0] += 1
            if n[0] % 4 == 0: fast.append((d.time, d.qpos.copy()))
        mujoco.mj_step = one
        try: step(self)
        finally: mujoco.mj_step = real
    B.Bowler._physics = physics; B.report = lambda w, e: (keep.update(let=w.fine[w.let][0]), rep(w, e))[1]; r, _, F = B.play(plan, **kw); print(json.dumps(r)); T = np.array([t for t, _ in fast]); Q = [q for _, q in fast]; let = keep["let"]
    m = W.build(); m.vis.global_.offwidth, m.vis.global_.offheight = 1280, 720; m.vis.quality.shadowsize = 4096; d = mujoco.MjData(m); R = mujoco.Renderer(m, 720, 1280)
    ff = subprocess.Popen(["/Users/amar/.local/bin/ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1280x720", "-r", "30", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", out], stdin=subprocess.PIPE)

    def shot(t0, t1, pace, cam, text):
        for t in np.arange(t0, t1, pace / 30):
            q = Q[min(len(Q) - 1, int(np.searchsorted(T, t)))]; d.qpos[:] = q; mujoco.mj_forward(m, d); c = mujoco.MjvCamera(); cam(c, q, t); R.update_scene(d, c); im = R.render().copy(); cv2.putText(im, title, (24, 42), cv2.FONT_HERSHEY_SIMPLEX, .9, (255, 255, 255), 2, cv2.LINE_AA); cv2.putText(im, text, (24, 78), cv2.FONT_HERSHEY_SIMPLEX, .7, (255, 235, 160), 2, cv2.LINE_AA); ff.stdin.write(im.tobytes())

    def side(c, q, t): x = max(q[0], min(q[0] + 3.2, .5 * (q[0] + F[min(len(F) - 1, int(np.searchsorted(F[:, 0], t))), 1]))) if t > let + .1 else q[0]; side.x = x if t < side.t else side.x + .08 * (x - side.x); side.t = t; c.lookat[:] = [side.x + .8, q[1], .95]; c.azimuth, c.elevation, c.distance = 100, -8, 4.6
    side.x, side.t = 0., 1e9
    def close(c, q, t): c.lookat[:] = [q[0] + .15, q[1] + .1, 1.05]; c.azimuth, c.elevation, c.distance = 140, -6, 2.5
    def stumps(c, q, t): c.lookat[:] = [W.STUMPS - 2.5, 0, .55]; c.azimuth, c.elevation, c.distance = 168, -9, 5.2
    kmh = "%.1f m/s = %.0f km/h, elbow moves %.0f deg" % (r.get("speed", 0), r.get("kmh", 0), r.get("elbow_change_deg") or 0)
    shot(let - 3.2, min(T[-1], let + 2.3), 1., side, "real speed"); shot(let - .75, let + .35, .2, close, "5 x slower   " + kmh); hit = F[np.argmax(F[:, 1] > W.STUMPS - .3), 0] if (F[:, 1] > W.STUMPS - .3).any() else let + 1.5; shot(hit - .9, min(T[-1], hit + .9), .35, stumps, "3 x slower, behind the stumps"); ff.stdin.close(); ff.wait()


if __name__ == "__main__": main(sys.argv[1], sys.argv[2], sys.argv[3], json.loads(sys.argv[4]))
