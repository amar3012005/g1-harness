"""The live window without a browser:  python -m homes.test_view.  Uses published runs, starts no robot."""
import json, os, struct, subprocess, sys, time, urllib.request, urllib.error, numpy as np
from homes.view import server as S
PORT = 8797


def get(u, body=None): return urllib.request.urlopen("http://127.0.0.1:%d/%s" % (PORT, u), None if body is None else json.dumps(body).encode(), timeout=60).read()
def say(x, ok): print("ok " if ok else "BAD", x, flush=True); bad.append(x) if not ok else None


bad = []; p = subprocess.Popen([sys.executable, "-W", "ignore", "-B", "-m", "homes.viewer", str(PORT)], cwd=S.ROOT)
try:
    for _ in range(100):
        try: get("now"); break
        except OSError: time.sleep(.1)
    L = json.loads(get("now"))["runs"]; seen = {}; [seen.setdefault(r["world"].split(":")[0] + (r["world"].split(":")[1] if ":" in r["world"] else ""), r) for r in L]
    for r in list(seen.values())[:3]:
        t = time.time(); s = json.loads(get("scene?run=" + r["id"])); a = time.time() - t; K = sorted({g["mesh"] for g in s["geoms"] if "mesh" in g}); b = get("mesh?run=" + r["id"], K); x = [g["tex"] for g in s["geoms"] if "tex" in g]; x and get("tex?run=%s&key=%s" % (r["id"], x[0])); t = time.time(); f = get("frames?run=%s&from=0" % r["id"]); n, w = struct.unpack("<2I", f[:8]); D = np.frombuffer(f[8:], "<f4").reshape(n, w); q = D[:, 12:].reshape(n, -1, 7)[..., 3:]
        say("%s: %d shapes (%.0f MB), ready in %.1f s, %d moments in %.2f s" % (r["world"][:60], len(K), len(b) / 1e6, a, n, time.time() - t), n > 5 and w == 12 + 7 * s["n"] and np.isfinite(D).all() and np.abs(np.linalg.norm(q, axis=-1) - 1).max() < 1e-3 and (np.diff(D[:, 0]) > 0).all())
    f = os.path.join(S.DIR, "1_1_1"); nq = 3; T = [i * .04 for i in range(25)] + [61.8 + i * .04 for i in range(100)]; open(f + ".bin", "wb").write(b"".join(struct.pack("<7f", t, *[0.] * 6) for t in T)); json.dump(dict(kind="homes", world="none", label="test", nq=nq, started=0), open(f + ".json", "w"))
    say("a run from a saved moment begins at that moment: %.1f s" % S.jump("1_1_1"), abs(S.jump("1_1_1") - 61.8) < .01); [os.remove(f + e) for e in (".bin", ".json")]; say("the page never slides over a jump", "t-end>1" in get("").decode())
    pid = subprocess.run(["pgrep", "-P", str(p.pid)], capture_output=True, text=True).stdout.split(); [os.kill(int(x), 9) for x in pid]; f = None
    for _ in range(4):
        try: f = get("frames?run=%s&from=0" % L[0]["id"]); break
        except urllib.error.HTTPError: pass
    say("its %d drawing processes were killed: it goes on by itself" % len(pid), bool(f))
    for u in ("scene?run=../../x", "scene?run=1_2_3", "lib/../server.py", "tex?run=%s&key=/etc/passwd" % L[0]["id"]):
        try: get(u); say(u + " is refused", False)
        except urllib.error.HTTPError as x: say("%s is refused (%d)" % (u[:30], x.code), x.code in (404, 409))
finally: p.terminate(); p.wait(10)
print("ok" if not bad else "BAD: %s" % bad); sys.exit(bool(bad))
