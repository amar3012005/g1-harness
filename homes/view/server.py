"""The live window's server:  python -m homes.viewer [port].  Reads only, never touches a robot.
Finds the published runs, keeps a process per world (worker.py) and answers the page.  It holds no simulator itself, so a broken world cannot take it down."""
import glob, json, os, re, struct, subprocess, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
import journey  # noqa: F401  (makes the sandbox importable)
from teach.live.publish import DIR
HERE = os.path.dirname(os.path.abspath(__file__)); HOMES = os.path.dirname(HERE); ROOT = os.path.dirname(HOMES); KEEP = 3; RUN = re.compile(r"^\d+_\d+_\d+$"); META = {}
TYPES = dict(html="text/html; charset=utf-8", js="text/javascript; charset=utf-8", json="application/json", bin="application/octet-stream", jpg="image/jpeg", png="image/png")


class Refused(Exception): pass


def sources(): return max(os.path.getmtime(f) for p in ("*.py", "bench/*.py", "bench/tasks/*.json", "view/worker.py", "../journey/*.py") for f in glob.glob(os.path.join(HOMES, p)))


class Worker:
    def __init__(self): self.made = time.time(); self.lock = threading.Lock(); self.world = None; self.info = None; self.used = time.time(); self.p = subprocess.Popen([sys.executable, "-W", "ignore", "-B", "-m", "homes.view.worker"], cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=open(os.path.join(HOMES, "out", "view_worker.log"), "a"))
    def alive(self): return self.p.poll() is None
    def ask(self, **j):
        with self.lock:
            self.used = time.time()
            try:
                self.p.stdin.write(json.dumps(j).encode() + b"\n"); self.p.stdin.flush(); ok, n = struct.unpack("<BI", self.p.stdout.read(5)); b = self.p.stdout.read(n)
            except (OSError, struct.error, ValueError): self.stop(); raise Refused("the drawing process of this world stopped; I start another one")
        if not ok: raise Refused(b.decode())
        return b
    def stop(self):
        try: self.p.kill(); self.p.wait(5)
        except Exception: pass


class Pool:
    """one process per world, the last few stay, and one waits with everything imported so that a new world appears quickly"""
    def __init__(self): self.lock = threading.Lock(); self.W = {}; self.bad = {}; self.spare = Worker()
    def get(self, world, nq):
        with self.lock:
            k = world, nq; w = self.W.get(k)
            if w and w.alive(): return w
            if k in self.bad and self.bad[k][0] > time.time() - 20: raise Refused(self.bad[k][1])
            w = self.spare
            if not w.alive() or w.made < sources(): w.stop(); w = Worker()      # the code of the worlds changed since it was started
            self.spare = Worker()
            try:
                info = json.loads(w.ask(do="open", world=world))
                if info["nq"] != nq: raise Refused("this world was changed since that run, so it can't be shown any more")
            except Refused as x: w.stop(); self.bad[k] = time.time(), str(x); raise
            w.info = info; self.W[k] = w
            for o in sorted(self.W, key=lambda o: self.W[o].used)[:-KEEP]: self.W.pop(o).stop()
            return w
    def close(self): [w.stop() for w in [self.spare, *self.W.values()]]


POOL = None


def meta(run):
    if not RUN.match(run or ""): raise Refused("no such run")
    if run not in META:
        try: j = json.load(open(os.path.join(DIR, run + ".json")))
        except (OSError, ValueError): raise Refused("no such run")
        META[run] = j
    return META[run]


def rows(run):
    try: return os.path.getsize(os.path.join(DIR, run + ".bin")) // (4 * (4 + meta(run)["nq"]))
    except OSError: return 0


def jump(run):
    """the time at which the shown part begins: a run from a saved moment first stands at the start of its world for a second"""
    j = meta(run)
    if "zero" not in j:
        n = min(rows(run), 200); w = 4 + j["nq"]
        with open(os.path.join(DIR, run + ".bin"), "rb") as f: T = [struct.unpack("<f", (f.seek(4 * w * i), f.read(4))[1])[0] for i in range(n)]
        z = [b for a, b in zip(T, T[1:]) if b - a > 1 or b < a]
        if not z and n < 200: return 0.      # it may still come
        j["zero"] = z[-1] if z else 0.
    return j["zero"]


def runs(n=14):
    L = sorted((f[:-5] for f in os.listdir(DIR) if f.endswith(".json")), key=lambda r: [int(x) for x in r.split("_")] if RUN.match(r) else [0], reverse=True); O = []
    for r in L[:400]:
        try: j = meta(r)
        except Refused: continue
        if j.get("kind") == "homes" and j.get("world") and rows(r) > 5: O.append(r)
        if len(O) == n: break
    return O


def last(run):
    n = rows(run); w = 4 * (4 + meta(run)["nq"])
    with open(os.path.join(DIR, run + ".bin"), "rb") as f: f.seek((n - 1) * w); return struct.unpack("<4f", f.read(16))


def turn():
    """(process, who) that has the robot now"""
    try: p, _, *w = open(os.path.join(HOMES, "out", "slots", "0")).read().split(" ", 2); p = int(p); os.kill(p, 0); return p, " ".join(w)
    except (OSError, ValueError): return None, ""


def now():
    L = runs(); pid, who = turn(); O = []
    for i, r in enumerate(L):
        j = meta(r); t = last(r); age = time.time() - os.path.getmtime(os.path.join(DIR, r + ".bin")); state = "over" if i else "moving" if age < 1.2 else "still" if pid == int(r.split("_")[1]) else "over"
        O.append(dict(id=r, label=j["label"], world=j["world"], started=j["started"], seconds=round(t[0] - jump(r), 1), fell=bool(t[2]), state=state))
    says = []
    for f in glob.glob(os.path.join(HOMES, "*.thinking.log")):
        if time.time() - os.path.getmtime(f) < 900: says = [x.strip()[:260] for x in open(f, errors="replace").read().splitlines()[-200:] if x.strip()][-3:][::-1]
    return dict(runs=O, says=says, busy=who if pid else "", at=time.time())


class Hd(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def out(self, b, kind="json", code=200, keep=False):
        self.send_response(code); self.send_header("Content-Type", TYPES[kind]); self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "max-age=31536000, immutable" if keep else "no-store"); self.end_headers(); self.wfile.write(b)

    def go(self, body=None):
        u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}; p = u.path.strip("/")
        try:
            if not p: return self.out(open(os.path.join(HERE, "page.html"), "rb").read(), "html")
            if p in ("lib/three.module.js", "lib/three.core.js", "lib/RoomEnvironment.js"): return self.out(open(os.path.join(HERE, p), "rb").read(), "js", keep=True)
            if p == "now": return self.out(json.dumps(now()).encode())
            if p not in ("scene", "mesh", "tex", "frames"): return self.out(b"{}", code=404)
            j = meta(q.get("run")); w = POOL.get(j["world"], j["nq"])
            if p == "scene": return self.out(json.dumps(w.info).encode())
            if p == "mesh": return self.out(w.ask(do="mesh", keys=json.loads(body)), "bin")
            if p == "tex": return self.out(w.ask(do="tex", key=q["key"]), q["key"][-3:], keep=True)
            start = max(0, int(q.get("from", 0))); end = time.time() + 1.
            while rows(q["run"]) <= start and time.time() < end: time.sleep(.015)
            L = runs(1); return self.out(w.ask(do="frames", file=os.path.join(DIR, q["run"] + ".bin"), start=start, most=500, newest=bool(L) and L[0] == q["run"]), "bin")
        except Refused as x: self.out(json.dumps(dict(error=str(x))).encode(), code=409)
        except (BrokenPipeError, ConnectionResetError): self.close_connection = True
        except Exception as x:
            print(type(x).__name__, x, flush=True)
            try: self.out(json.dumps(dict(error="%s: %s" % (type(x).__name__, x))).encode(), code=500)
            except OSError: self.close_connection = True
    def do_GET(self): self.go()
    def do_POST(self): self.go(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 1 << 20)))


def main(port=8795):
    global POOL
    h = ThreadingHTTPServer(("127.0.0.1", port), Hd); h.daemon_threads = True; POOL = Pool(); print("live on http://localhost:%d" % port, flush=True)
    import signal; signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    try: h.serve_forever()
    except KeyboardInterrupt: pass
    finally: POOL.close()
