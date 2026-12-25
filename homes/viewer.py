"""Three robots in other people's worlds, live, side by side:  python -m homes.viewer [port].  Reads only."""
import os, sys, json, time, glob, threading, numpy as np, mujoco, cv2
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from . import world as W, sight
from teach.live.publish import DIR
HERE = os.path.dirname(os.path.abspath(__file__)); WHO = sys.argv[2] if len(sys.argv) > 2 else "h"; FOLD = dict(h="hold", t="team"); JPG = {}; STATE = {w: dict(say="Waiting", order="", diary=[]) for w in WHO}; STATE["score"] = ""; BASE = {w: (60., -20., 2.1) if w == 'h' else (None, -22., 2.6) for w in WHO}; TURN = dict(BASE)      # view: None = by itself, else the direction a person dragged it to
PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>G1 in unknown worlds, live</title><style>
:root{color-scheme:dark}body{margin:0;background:#111315;color:#e8eaec;font:15px/1.45 system-ui,sans-serif}header{padding:14px 18px 4px}h1{font-size:19px;margin:0}header p{margin:2px 0 8px;color:#a9b0b6}main{max-width:1100px;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,460px),1fr));gap:14px;padding:0 18px 18px}
section{background:#1b1e21;border-radius:10px;overflow:hidden}section img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover;background:#000}.eye{width:38%!important;margin:-29% 0 0 60%;position:relative;border:1px solid #444;border-radius:6px;box-sizing:border-box}h2{font-size:16px;margin:12px 14px 2px}.s{margin:0 14px;color:#a9b0b6}.o{margin:8px 14px;font:13px ui-monospace,Menlo,monospace;overflow-wrap:anywhere}ul{margin:6px 14px 14px;padding-left:18px;max-height:230px;overflow:auto}li{margin:3px 0;overflow-wrap:anywhere}</style>
<header><h1>G1 learns, live</h1><p id="score"></p></header><main>@@</main><script>const WHO="%%",$=i=>document.getElementById(i);
for(const w of WHO)for(const k of ["m","e"]){const f=()=>{const i=new Image;i.onload=()=>{$(k+w).src=i.src;setTimeout(f,k=="m"?70:300)};i.onerror=()=>setTimeout(f,900);i.src=k+w+".jpg?"+Date.now()};f()}
const send=o=>fetch("cam",{method:"POST",body:JSON.stringify(o)});for(const w of WHO){const M=$("m"+w);let g=null;M.style.cursor="grab";M.style.touchAction="none";M.title="Drag to turn, scroll to zoom, double-click for the automatic view";M.onpointerdown=e=>{e.preventDefault();g=[e.clientX,e.clientY];M.setPointerCapture(e.pointerId)};M.onpointerup=()=>g=null;M.onpointermove=e=>{if(!g)return;const x=e.clientX-g[0],y=e.clientY-g[1];if(Math.abs(x)+Math.abs(y)<4)return;g=[e.clientX,e.clientY];send({w,az:-x*.4,el:-y*.3})};M.ondblclick=()=>send({w,auto:1});M.addEventListener("wheel",e=>{e.preventDefault();send({w,az:0,zoom:1+e.deltaY*.001})},{passive:false})}
async function t(){try{const S=await(await fetch("state")).json();for(const w of WHO){$("h"+w).textContent=S[w].world||"Waiting for a world";$("s"+w).textContent=S[w].say;$("o"+w).textContent=S[w].order;const j=JSON.stringify(S[w].diary);if($("d"+w).dataset.j!=j){$("d"+w).dataset.j=j;$("d"+w).replaceChildren(...S[w].diary.map(x=>{const l=document.createElement("li");l.textContent=x;return l}))}}$("score").textContent=S.score}catch(e){}setTimeout(t,500)}t()</script></html>""".replace("%%", WHO).replace("@@", "".join('<section><img id="m%s" alt="Robot %s, live"><img class="eye" id="e%s" alt="What it sees"><h2 id="h%s"></h2><p class="s" id="s%s" role="status"></p><p class="o" id="o%s"></p><ul id="d%s"></ul></section>' % ((w,) * 7) for w in WHO))


class Hd(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        p = self.path.split("?")[0].strip("/"); b, t = (PAGE.encode(), "text/html; charset=utf-8") if not p else (json.dumps(STATE).encode(), "application/json") if p == "state" else (JPG.get(p[:-4]), "image/jpeg")
        self.send_response(200 if b else 404); self.send_header("Content-Type", t); self.send_header("Cache-Control", "no-store"); self.end_headers(); b and self.wfile.write(b)


    def do_POST(self):
        try: j = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); w = j["w"]; TURN[w] = (None if j.get("auto") else float(j["az"]) + (getattr(P.get(w), "az", 0.) if TURN[w][0] is None else TURN[w][0]), float(np.clip(TURN[w][1] + float(j.get("el", 0)), -85, -3)), float(np.clip(TURN[w][2] * float(j.get("zoom", 1)), .9, 9))) if not j.get("auto") else BASE[w]
        except Exception as x: print(x, flush=True)
        self.send_response(204); self.end_headers()


P = {}


class One:
    def __init__(self, w): self.w = w; self.cur = None; self.m = None; self.at = 0.; self.look = None; self.shown = 0
    def open(self, f, J):
        self.cur = f; self.J = J; self.r = None; m = self.m = W.build(J["world"]); self.d = mujoco.MjData(m); self.r = mujoco.Renderer(m, 540, 720); self.pos = 0; self.q = []; self.at = 0.; self.look = None; self.size = 4 * (4 + m.nq); self.t = time.time(); self.big = None
    def peek(self, m, d, t):
        """the picture of the eye my agent used last"""
        cam, a = "eyes", None
        try: L = json.load(open(sight.FILE)) if os.path.getmtime(sight.FILE) > self.J.get("started", 0) - 5 else []; x = [x for x in L if x[0] <= t + .1]; cam, a = (x[-1][1], x[-1][2:]) if x else (cam, a)
        except (OSError, ValueError): pass
        if cam == "around": cam = "eyes"
        if a: m.cam_quat[m.camera("gaze").id] = sight.quat(*a); mujoco.mj_camlight(m, d)
        self.cam = cam; self.r.update_scene(d, cam); im = cv2.cvtColor(self.r.render(), cv2.COLOR_RGB2BGR); cv2.putText(im, "eye: " + cam, (14, 40), 0, 1.2, (0, 0, 0), 6); cv2.putText(im, "eye: " + cam, (14, 40), 0, 1.2, (255, 255, 255), 2); JPG["e" + self.w] = cv2.imencode(".jpg", im, [1, 75])[1].tobytes()

    def step(self, k):
        if not self.cur: return
        with open(self.cur[:-5] + ".bin", "rb") as g: g.seek(self.pos); b = g.read(self.size * 1500)
        n = len(b) // self.size
        if n: self.q += list(np.frombuffer(b[:n * self.size], "<f4").reshape(n, -1)); self.pos += n * self.size
        now = time.time(); dt = min(.5, now - self.t); self.t = now; left = len(self.q) - 1 - self.at
        if not self.q or (left <= 0 and k % 60): STATE[self.w]["say"] = STATE[self.w]["say"].replace("moving", "thinking") if left <= 0 else STATE[self.w]["say"]; return
        self.at = min(len(self.q) - 1, self.at + 25 * dt * max(1., left / 40.)); f = self.q[int(self.at)]; m, d = self.m, self.d; d.qpos[:] = f[4:]; mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d); mujoco.mj_camlight(m, d); p = d.qpos; self.look = p[:2].copy() if self.look is None else .85 * self.look + .15 * p[:2]
        y = np.degrees(np.arctan2(2 * (p[3] * p[6] + p[4] * p[5]), 1 - 2 * (p[5] ** 2 + p[6] ** 2))); c = mujoco.MjvCamera(); c.lookat[:] = [self.look[0] + (.3 if self.w == 'h' else 0), self.look[1], .9 if self.w == 'h' else .8]; turn, el, far = TURN[self.w]; gid = np.zeros(1, np.int32)

        def free(az, el=el):      # how far the camera can go back in this direction before it is inside a wall or cupboard
            a, e = np.radians(az), np.radians(-el); v = -np.array([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), -np.sin(e)]); z = mujoco.mj_ray(m, d, np.array([*self.look, .95]) + .4 * v, v, None, 1, -1, gid); return 9. if z < 0 else z + .4
        if turn is None:
            if k % 8 == 0 or not hasattr(self, "goal"): o = {b: min(free(b), 2.6) - .006 * abs((b - y + 180) % 360 - 180) - (.25 if abs((b - getattr(self, "goal", b) + 180) % 360 - 180) > 20 else 0) for b in y + np.arange(-180, 180, 20)}; self.goal = max(o, key=o.get)
        else: self.goal = turn
        self.az = getattr(self, "az", self.goal); self.az += (.12 if turn is None else 1.) * ((self.goal - self.az + 180) % 360 - 180); c.azimuth, c.elevation, c.distance = self.az, el, max(.9, min(far, free(self.az) - .12))
        self.r.update_scene(d, c); JPG["m" + self.w] = cv2.imencode(".jpg", self.r.render()[..., ::-1], [1, 80])[1].tobytes()
        if k % 5 == 0: self.peek(m, d, f[0])
        STATE[self.w].update(eye=getattr(self, 'cam', 'eyes'), world="%s: %s" % (self.J["world"], W.WORLDS[self.J["world"]][1]), say="robot time %.0f s%s, %s" % (f[0], ", fell" if f[2] else "", "moving" if left > 1 else "thinking"))


def loop():
    P.update({w: One(w) for w in WHO}); k = 0; scan = 0
    while True:
        t = time.time()
        if t - scan > 1:
            scan = t; new = {}
            for f in sorted(glob.glob(os.path.join(DIR, "*.json"))):
                try: J = json.load(open(f))
                except Exception: continue
                if J["kind"] == "homes" and time.time() - os.path.getmtime(f) < 1200: new[J["label"][0].lower()] = (f, J)
            for w, (f, J) in new.items():
                if w in P and P[w].cur != f:
                    try: P[w].open(f, J)
                    except Exception as x: print(x, flush=True); P[w].cur = None
            for w in WHO:
                if w in FOLD:      # a harness agent: what it thinks and does, newest first
                    try: STATE[w]["diary"] = [x[:420] for x in open(os.path.join(HERE, FOLD[w] + ".thinking.log")).read().splitlines() if x.strip()][::-1][:16]; T = json.load(open(os.path.join(HERE, FOLD[w], "tries.json"))); STATE[w]["order"] = "tries so far: %d, taken: %d" % (len(T), sum(x["ok"] for x in T)); STATE["score"] = T[-1]["world"][6:] + ": " + T[-1]["why"] + " (last try)"
                    except (OSError, ValueError, IndexError): pass
                    continue
                try: STATE[w]["diary"] = [x.strip().lstrip("- ") for x in open(os.path.join(HERE, w, "DIARY.md")) if x.strip() and not x.startswith("# My")][::-1][:14]
                except OSError: pass
                try: o = json.loads(open(os.path.join(HERE, "out", w + ".log")).read().splitlines()[-1]); STATE[w]["order"] = "last order: ./body " + " ".join(o["order"])
                except (OSError, IndexError, ValueError): pass
            if not set(WHO) & set(FOLD): STATE["score"] = "%d of %d worlds finished" % (sum(os.path.exists(os.path.join(HERE, "out", n + ".json")) for n in W.WORLDS), len(W.WORLDS))
        for p in P.values():
            try: p.step(k)
            except Exception as x: print("step", x, flush=True)
        k += 1; time.sleep(max(.003, .08 - (time.time() - t)))


if __name__ == "__main__": h = ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 8795), Hd); h.daemon_threads = True; threading.Thread(target=h.serve_forever, daemon=True).start(); print("live", flush=True); loop()
