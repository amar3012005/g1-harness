"""Recorded tries side by side, no robot is started:  python -m homes.collage OUT.mp4 RESULTS.json WORLD ..."""
import sys, os, json, glob, subprocess, numpy as np, mujoco, cv2
from teach.live.publish import DIR
from . import world as W
if __name__ == "__main__":
    out, res, names = sys.argv[1], {x["world"]: x for x in json.load(open(sys.argv[2]))}, ["table-" + a for a in sys.argv[3:]]; T = []; w, h, cols = 480, 360, 4
    for n in names:
        f = [f for f in sorted(glob.glob(DIR + "/*.json")) if json.load(open(f)).get("world") == n][-1]; m = W.build(n); q = np.fromfile(f[:-5] + ".bin", "<f4"); q = q[:len(q) // (4 + m.nq) * (4 + m.nq)].reshape(-1, 4 + m.nq)[:, 4:]; T.append((n, m, mujoco.MjData(m), mujoco.Renderer(m, h, w), q)); print(n, len(q) / 25, "s", flush=True)
    N = max(len(t[4]) for t in T) + 50; rows = -(-len(T) // cols); ff = subprocess.Popen(["/Users/amar/.local/bin/ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (cols * w, rows * h), "-r", "25", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "24", "-movflags", "+faststart", out], stdin=subprocess.PIPE); last = {}
    for k in range(N):
        im = np.zeros((rows * h, cols * w, 3), np.uint8)
        for j, (n, m, d, r, q) in enumerate(T):
            i = min(k, len(q) - 1)
            if k <= len(q) or j not in last:
                d.qpos[:] = q[i]; mujoco.mj_forward(m, d); c = mujoco.MjvCamera(); c.lookat[:] = [q[i][0] * .5 + .45, q[i][1] * .5 + .05, .9]; c.azimuth, c.elevation, c.distance = 120, -16, 1.75; r.update_scene(d, c); x = r.render().copy(); x[:34] = (x[:34] * .35).astype(np.uint8); done = k >= len(q); t = "%s  %.0f s%s" % (n.split("-")[1], i / 25, ("  TAKEN" if res[n]["ok"] else "  lost") if done else ""); cv2.putText(x, t, (10, 24), 0, .65, (150, 255, 150) if done and res[n]["ok"] else (255, 255, 255), 2, cv2.LINE_AA); last[j] = x
            im[j // cols * h:(j // cols + 1) * h, j % cols * w:(j % cols + 1) * w] = last[j]
        ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait()
