"""python -m alone.film RECORDING.npz OUT.mp4 TITLE [from_s] [to_s] [times faster]"""
import sys, subprocess, numpy as np, mujoco, cv2
from . import world as W


def main(npz, out, title, a=0., b=1e9, fast=1.):
    z = np.load(npz); q = z["q"]; m = W.build(); m.vis.global_.offwidth, m.vis.global_.offheight = 1600, 1000; d = mujoco.MjData(m); W.dress(m, d, W.layout(int(z["seed"]))); R = mujoco.Renderer(m, 720, 1280); E = mujoco.Renderer(m, 240, 320); look = None
    ff = subprocess.Popen(["/Users/amar/.local/bin/ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1280x720", "-r", "25", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", out], stdin=subprocess.PIPE)
    for i in np.arange(a * 25, min(len(q), b * 25), fast):
        d.qpos[:] = q[int(i)]; mujoco.mj_forward(m, d); p = d.qpos[:2]; look = p.copy() if look is None else .9 * look + .1 * p; c = mujoco.MjvCamera(); c.azimuth, c.elevation, c.distance = 125, -14, 3.4; c.lookat[:] = [look[0] + .3, look[1], .75]; R.update_scene(d, c); im = R.render().copy(); E.update_scene(d, "eyes"); im[16:256, 944:1264] = E.render()
        for t, y, s in ((title, 42, .9), ("robot time %.0f s%s" % (i / 25, ", shown %g x faster" % fast if fast != 1 else ""), 76, .65)): cv2.putText(im, t, (24, y), cv2.FONT_HERSHEY_SIMPLEX, s, (255, 255, 255), 2, cv2.LINE_AA)
        ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait(); print(out, len(q) / 25, "s")


if __name__ == "__main__": main(*sys.argv[1:4], *[float(x) for x in sys.argv[4:]])
