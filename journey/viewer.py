"""Live window on the open ground:  python -m journey.viewer [port]  -> http://127.0.0.1:8793
Follows the newest published run (kind "journey").  Reads only."""
import os, sys, json, time, glob, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from . import world as W
import numpy as np, mujoco, cv2
from teach.live.publish import DIR
from teach.restack.show import STEPS
from .run import load
JPG = dict(main=b"", eyes=b"", map=b""); CAM = dict(az=35., el=-24., dist=3.6); STATE = [{}]; PAGE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "page.html"), "rb").read()


def loop():
    m = W.build(); d = mujoco.MjData(m); r = mujoco.Renderer(m, 760, 1240); s = mujoco.Renderer(m, 360, 480); cur = None; rows = []; pos = at = 0; t0 = time.time(); scan = seen = 0; k = 0; trail = []; meta = {}; L = None; look = None; enc = lambda im, q=82: cv2.imencode(".jpg", im[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, q])[1].tobytes(); size = 4 * (4 + m.nq); ended = 0
    while True:
        now = time.time(); dt = min(.2, now - t0); t0 = now
        if now - scan > .4:
            scan = now
            for f in sorted(glob.glob(os.path.join(DIR, "*.json")))[-15:][::-1]:
                try: j = json.load(open(f))
                except Exception: continue
                if j["kind"] == "journey" and j["nq"] == m.nq:
                    if f != cur: cur = f; meta = j; rows = []; pos = 0; at = 0.; trail = []; look = None; L = W.layout(j["seed"], j["hard"]); mujoco.mj_resetData(m, d); [load(x, m, L, d) for x in (r, s)]; JPG["map"] = ground_map(L)
                    break
        if cur:
            with open(cur[:-5] + ".bin", "rb") as h: h.seek(pos); b = h.read()
            n = len(b) // size
            if n: rows += list(np.frombuffer(b[:n * size], "<f4").reshape(n, -1)); pos += n * size; seen = now
        left = len(rows) - 1 - at
        if left > 0: at = min(len(rows) - 1, at + 25 * dt * (1 if left < 75 else min(6, left / 60)))
        if rows and (left > 0 or k % 12 == 0):
            row = rows[int(at)]; d.qpos[:] = row[4:]; q = d.qpos; mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d); mujoco.mj_camlight(m, d); look = q[:2].copy() if look is None else .85 * look + .15 * q[:2]; c = mujoco.MjvCamera(); c.azimuth, c.elevation, c.distance = CAM["az"], CAM["el"], CAM["dist"]; c.lookat[:] = [look[0] + .5, look[1], .45]; r.update_scene(d, c); JPG["main"] = enc(r.render())
            if k % 3 == 0: s.update_scene(d, "eyes"); JPG["eyes"] = enc(s.render(), 78)
            if not trail or np.hypot(trail[-1][0] - q[0], trail[-1][1] - q[1]) > .04: trail.append((round(float(q[0]), 2), round(float(q[1]), 2)))
        k += 1; notes = []
        try: notes = [x for x in map(json.loads, open(STEPS).read().splitlines()[-60:]) if x["t"] > meta.get("started", now) - 5]
        except (OSError, ValueError): pass
        STATE[0] = dict(label=meta.get("label", "The ground, ready"), live=now - seen < 3 or left > 1, sim_s=round(float(rows[int(at)][0]), 1) if rows else 0, fell=bool(rows and rows[int(at)][2]), trail=trail, notes=notes[::-1], box=[W.X0, W.X1, W.WY], goal=[round(float(v), 2) for v in L["goal"]] if L else None); time.sleep(max(.002, .05 - (time.time() - now)))


def ground_map(L):
    Z = L["Z"] - L["base"]; C = np.full((*Z.shape, 3), (176, 146, 108), np.uint8); C[Z > .06] = (215, 215, 210); C[Z < -.1] = (28, 22, 18); return enc_(cv2.resize(C, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST)[::-1])
def enc_(im): return cv2.imencode(".jpg", im[:, :, ::-1])[1].tobytes()


class Hd(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, b, ct): self.send_response(200); self.send_header("Content-Type", ct); self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        p = self.path.split("?")[0]
        try:
            if p == "/": self.send(PAGE, "text/html; charset=utf-8")
            elif p == "/state": self.send(json.dumps(STATE[0]).encode(), "application/json")
            elif p[1:-4] in JPG and JPG[p[1:-4]]: self.send(JPG[p[1:-4]], "image/jpeg")
            else: self.send_error(404)
        except (BrokenPipeError, ConnectionResetError, OSError): pass
    def do_POST(self):
        try: q = json.loads(self.rfile.read(min(500, int(self.headers.get("Content-Length", 0)))))
        except ValueError: return self.send_error(400)
        for n, (a, b) in dict(az=(-1e4, 1e4), el=(-89, 0), dist=(1, 12)).items():
            if n in q: CAM[n] = float(np.clip(q[n], a, b))
        self.send(b"{}", "application/json")


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8793; h = ThreadingHTTPServer(("127.0.0.1", port), Hd); h.daemon_threads = True; threading.Thread(target=h.serve_forever, daemon=True).start(); print("http://127.0.0.1:%d" % port, flush=True); loop()
