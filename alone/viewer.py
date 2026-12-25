"""Live window on the G1 that is alone with its goal:  python -m alone.viewer [port].  Reads only: the body's recordings (out/*.npz), its orders (out/orders.log) and the agent's diary."""
import os, sys, json, time, glob, threading, numpy as np, mujoco, cv2
from http.server import ThreadingHTTPServer
from journey import viewer as V
from . import world as W
from teach.live.publish import DIR
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); STATE = [{}]; JPG = V.JPG; CAM = V.CAM; CAM.update(az=125., el=-14., dist=3.4); CSS = open(os.path.join(os.path.dirname(V.__file__), "page.html")).read().split("<style>")[1].split("</style>")[0]
PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>G1 alone with its goal, live</title><style>%s
#order{font-size:17px;padding:10px 14px;margin:0;font-family:ui-monospace,Menlo,monospace;overflow-wrap:anywhere}#diary li,#notes li{white-space:pre-wrap;overflow-wrap:anywhere}</style>
<header><h1>G1 alone: &ldquo;The stumps are on the other side. Knock them down.&rdquo;</h1><span id="say" role="status">Connecting…</span></header>
<main><div class="col"><section><img id="main" alt="Live 3D view. Drag to turn, scroll to zoom."></section><section><h2>Order it gave its body</h2><p id="order"></p></section><section><h2>Its diary (newest first)</h2><ul id="diary"></ul></section></div>
<div class="col"><section><h2>What the robot sees</h2><img id="eyes" alt="Robot's forward camera"></section><section><h2>Orders and what the body answered (newest first)</h2><ul id="notes"></ul></section></div></main>
<script>const $=i=>document.getElementById(i),cam={az:125,el:-14,dist:3.4};
function pull(id,ms){const im=new Image;im.onload=()=>{$(id).src=im.src;setTimeout(()=>pull(id,ms),ms)};im.onerror=()=>setTimeout(()=>pull(id,ms),700);im.src=id+".jpg?"+Date.now()}pull("main",55);pull("eyes",180);
const send=()=>fetch("/",{method:"POST",body:JSON.stringify(cam)});let drag=null;const M=$("main");M.onpointerdown=e=>{e.preventDefault();drag=[e.clientX,e.clientY];M.setPointerCapture(e.pointerId)};M.onpointerup=()=>drag=null;M.onpointermove=e=>{if(!drag)return;cam.az-=(e.clientX-drag[0])*.4;cam.el=Math.max(-85,Math.min(-2,cam.el-(e.clientY-drag[1])*.3));drag=[e.clientX,e.clientY];send()};M.addEventListener("wheel",e=>{e.preventDefault();cam.dist=Math.max(1.2,Math.min(12,cam.dist*(1+e.deltaY*.001)));send()},{passive:false});
const fill=(id,a)=>{const t=JSON.stringify(a);if($(id).dataset.t===t)return;$(id).dataset.t=t;$(id).replaceChildren(...a.map(x=>{const l=document.createElement("li");l.textContent=x;return l}))};
async function tick(){try{const S=await(await fetch("/state")).json();$("say").textContent=S.say;$("say").className=S.fell?"bad":"";$("order").textContent=S.order;fill("diary",S.diary);fill("notes",S.notes)}catch(e){$("say").textContent="No connection"}setTimeout(tick,300)}tick()</script></html>""" % CSS


def orders():
    """every order with the number of the world it belongs to"""
    n = 0; out = []
    try: L = open(os.path.join(OUT, "orders.log")).read().splitlines()
    except OSError: return out
    for l in L:
        try: j = json.loads(l)
        except ValueError: continue
        if j["order"][:1] in (["practice"], ["real"]) and j["answer"].startswith("I stand in"): n += 1
        out.append(dict(j, world=n))
    return out


def loop():
    m = W.build(); d = mujoco.MjData(m); r, s = mujoco.Renderer(m, 760, 1240), mujoco.Renderer(m, 360, 480); enc = lambda im, q=82: cv2.imencode(".jpg", im[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, q])[1].tobytes(); cur = None; q = []; pos = 0; meta = {}; at = 0.; mt = 0; scan = 0; O = []; D = []; files = []; look = None; t0 = time.time(); k = 0; fresh = 0
    while True:
        now = time.time(); dt = min(.2, now - t0); t0 = now
        if now - scan > .5:
            scan = now; O = orders()
            try: D = [x.strip().lstrip("- ") for x in open(os.path.join(HERE, "me", "DIARY.md")) if x.strip() and not x.startswith("#")][::-1]
            except OSError: pass
            news = []
            for f in sorted(glob.glob(os.path.join(DIR, "*.json")))[-12:]:
                try: J = json.load(open(f))
                except Exception: continue
                if J["kind"] == "alone" and J["nq"] == m.nq: news.append((f, J))
            if news and news[-1][0] != cur:      # straight to the newest world
                cur, meta = news[-1]; L = W.layout(meta["seed"]); mujoco.mj_resetData(m, d); h, tx = W.dress(m, d, L)
                for x in (r, s): x._gl_context.make_current() if x._gl_context else None; mujoco.mjr_uploadHField(m, x._mjr_context, h); mujoco.mjr_uploadTexture(m, x._mjr_context, tx)
                q = []; pos = 0; at = 0.; look = None
        if cur:
            with open(cur[:-5] + ".bin", "rb") as g: g.seek(pos); b = g.read()
            size = 4 * (4 + m.nq); n = len(b) // size
            if n: q += list(np.frombuffer(b[:n * size], "<f4").reshape(n, -1)); pos += n * size
        left = len(q) - 1 - at
        if left > 0: at = min(len(q) - 1, at + 25 * dt * max(1., left / 40.))
        if len(q) and (left > 0 or k % 12 == 0):
            d.qpos[:] = q[int(at)][4:]; p = d.qpos; mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d); mujoco.mj_camlight(m, d); look = p[:2].copy() if look is None else .85 * look + .15 * p[:2]; c = mujoco.MjvCamera(); c.azimuth, c.elevation, c.distance = CAM["az"], CAM["el"], CAM["dist"]; c.lookat[:] = [look[0] + .2, look[1], .75]; r.update_scene(d, c); JPG["main"] = enc(r.render())
            if k % 3 == 0: s.update_scene(d, "eyes"); JPG["eyes"] = enc(s.render(), 78)
        k += 1; n = max([o['world'] for o in O] + [0]); T = float(q[int(at)][0]) if len(q) else 0.; mine = [o for o in O if o["world"] == n]; now_o = next((o for o in mine if o["referee"]["robot_time"] >= T + .1), mine[-1] if mine else None); fell = bool(len(q) and q[int(at)][2])
        STATE[0] = dict(say=meta.get("label", "Waiting for the first world") + ", robot time %.0f s" % T + (", fell" if fell else "") + (" · moving" if left > 1 else " · thinking about the next order"), fell=fell, order="./body " + " ".join(now_o["order"]) if now_o else "", diary=D[:30], notes=["world %d   %s\n%s" % (o["world"], " ".join(o["order"]), o["answer"][-420:].strip()) for o in O[::-1][:25]]); time.sleep(max(.004, .035 - (time.time() - now)))


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8794; V.PAGE = PAGE.encode(); V.STATE = STATE; h = ThreadingHTTPServer(("127.0.0.1", port), V.Hd); h.daemon_threads = True; threading.Thread(target=h.serve_forever, daemon=True).start(); print("http://127.0.0.1:%d" % port, flush=True); loop()
