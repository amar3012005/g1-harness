"""The real run in one film: python -m alone.film_real RECORDING.npz ORDERS.log OUT.mp4 BOWL_FROM_S HIT_S"""
import sys, json, subprocess, numpy as np, mujoco, cv2
from . import world as W


def main(npz, log, out, bowl, hit):
    z = np.load(npz); q = z["q"]; end = len(q) / 25; L = W.layout(int(z["seed"])); m = W.build(); m.vis.global_.offwidth, m.vis.global_.offheight = 1600, 1000; d = mujoco.MjData(m); W.dress(m, d, L); R = mujoco.Renderer(m, 720, 1280); E = mujoco.Renderer(m, 240, 320); look = None; O = []; on = False
    for l in open(log):
        j = json.loads(l); on = on or j["order"][0] == "real"
        if on: O.append((j["referee"]["robot_time"], " ".join(j["order"])))
    ff = subprocess.Popen(["/Users/amar/.local/bin/ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1280x720", "-r", "25", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", out], stdin=subprocess.PIPE)
    for a, b, fast, cam in ((0, bowl, 5., "side"), (bowl, hit + .4, 1., "side"), (hit - 1., end, .3, "stumps")):
        for t in np.arange(a, b, fast / 25):
            d.qpos[:] = q[min(len(q) - 1, int(t * 25))]; mujoco.mj_forward(m, d); p = d.qpos[:2]; look = p.copy() if look is None else look + min(1., .1 * max(1, fast / 2)) * (p - look); c = mujoco.MjvCamera(); near = t > 60 and t < bowl - 14
            if cam == "side": c.azimuth, c.elevation, c.distance = 125, -14, 2.9 if near else 3.8; c.lookat[:] = [look[0] + .4, look[1], .8]
            else: c.azimuth, c.elevation, c.distance = 168, -9, 4.6; c.lookat[:] = [L["stumps"][0] - 1.6, L["stumps"][1], .5]
            R.update_scene(d, c); im = R.render().copy(); o = next((x for e, x in O if e >= t + .1), O[-1][1])
            if cam == "side": E.update_scene(d, "eyes"); im[16:256, 944:1264] = E.render(); cv2.putText(im, "what it sees", (950, 280), 0, .55, (255, 255, 255), 1, cv2.LINE_AA)
            for x, y, s, k in (('"The stumps are on the other side. Knock them down."', 42, .8, (255, 255, 255)), ("it chose: " + o, 76, .7, (255, 235, 160)), ("robot time %.0f s, %s" % (t, "real speed" if fast == 1 else "%g x faster" % fast if fast > 1 else "3 x slower"), 106, .6, (220, 220, 220))): cv2.putText(im, x, (24, y), 0, s, k, 2, cv2.LINE_AA)
            ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait()


if __name__ == "__main__": main(*sys.argv[1:4], *map(float, sys.argv[4:]))
