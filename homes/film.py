"""Runs as a film, from behind the robot:  python -m homes.film OUT.mp4 LOG WORLD:SPEED ..."""
import sys, os, json, subprocess, numpy as np, mujoco, cv2
from . import world as W
HERE = os.path.dirname(os.path.abspath(__file__))


def main(out, log, *parts):
    ff = subprocess.Popen(["/Users/amar/.local/bin/ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1280x720", "-r", "25", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", out], stdin=subprocess.PIPE); L = [json.loads(l) for l in open(log)]
    for part in parts:
        n, fast = part.split(":"); fast = float(fast); q = np.load(os.path.join(HERE, "out", n + ".npz"), allow_pickle=True)["q"]; m = W.build(n); m.vis.global_.offwidth, m.vis.global_.offheight = 1280, 960; d = mujoco.MjData(m); R = mujoco.Renderer(m, 720, 1280); E = mujoco.Renderer(m, 270, 360); O = [(o["robot_time"], " ".join(o["order"])) for o in L if o["world"] == n and o["order"][0] in ("go", "turn", "around", "walk", "run")]; pel = m.body("pelvis").id; g = np.zeros(1, np.int32); look = None; az = goal = None; rest = 0
        for k, i in enumerate(np.r_[np.arange(0, len(q), fast), np.full(40, len(q) - 1)]):
            p = q[int(i)]; d.qpos[:] = p[:m.nq]; mujoco.mj_forward(m, d); look = p[:2].copy() if look is None else .8 * look + .2 * p[:2]; y = np.degrees(np.arctan2(2 * (p[3] * p[6] + p[4] * p[5]), 1 - 2 * (p[5] ** 2 + p[6] ** 2)))

            def free(a):
                a, e = np.radians(a), np.radians(24); v = -np.array([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), -np.sin(e)]); z = mujoco.mj_ray(m, d, np.array([*look, .95]) + .4 * v, v, None, 1, -1, g); return 9. if z < 0 else z + .4
            if k % 6 == 0: S = {b: min(free(b), 2.8) - .006 * abs((b - y + 180) % 360 - 180) - (0 if goal is None or abs((b - goal + 180) % 360 - 180) <= 20 else .3) for b in y + np.arange(-180, 180, 20)}; goal = max(S, key=S.get)
            az = goal if az is None else az + .12 * ((goal - az + 180) % 360 - 180); c = mujoco.MjvCamera(); c.lookat[:] = [*look, .8]; c.azimuth, c.elevation, c.distance = az, -24, max(.9, min(2.8, free(az) - .12)); R.update_scene(d, c); im = R.render().copy(); E.update_scene(d, "eyes"); im[434:704, 904:1264] = E.render(); o = next((x for t, x in O if t >= i / 25 + 1.1), O[-1][1])
            im[:112] = (im[:112] * .35).astype(np.uint8)
            for x, h, s, col in (('"%s"' % W.WORLDS[n][1], 40, .85, (255, 255, 255)), ("it chose: " + o, 72, .65, (255, 235, 160)), ("robot time %.0f s, shown %g x faster" % (i / 25, fast), 100, .55, (215, 215, 215))): cv2.putText(im, x, (24, h), 0, s, col, 2 if h == 40 else 1, cv2.LINE_AA)
            ff.stdin.write(im.tobytes())
        R.close(); E.close()
    ff.stdin.close(); ff.wait()


if __name__ == "__main__": main(*sys.argv[1:])
