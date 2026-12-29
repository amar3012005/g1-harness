"""python -m homes.fast.test_fan      no robot: a process that dies or hangs costs one job and gives its turn back, the clock counts work and not waiting"""
import os, time, subprocess, sys
import tempfile; os.environ.get("G1_TURNS") or os.environ.update(G1_TURNS=tempfile.mkdtemp())      # dummy jobs, no robot: they need not wait for the real one
from homes import fan, turn
from homes.fast.clock import worked
def job(j):
    with turn.slot("test"):
        if j[1] == "bad-3": os._exit(9)
        if j[1] == "bad-5": subprocess.Popen(["sleep", "987"]); time.sleep(987)
        return dict(ok=True, world=j[1])
if __name__ == "__main__":
    F = fan.Fan(3); t = time.time(); R = list(F.run([("", "bad-%d" % i, None) for i in range(10)], job, limit=4)); t = time.time() - t; F.close(); W = sorted(r["why"] for r in R if not r["ok"]); assert len(R) == 10 and len(W) == 2 and "died" in W[1] and "hung for 4 s" in W[0], R; assert t < 25, t; assert subprocess.run(["pgrep", "-f", "sleep 987"], capture_output=True).returncode == 1
    a = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(3)"]); b = subprocess.Popen([sys.executable, "-c", "while 1: pass"]); time.sleep(2); x, y = worked(a.pid), worked(b.pid); a.kill(); b.kill(); a.wait(); b.wait(); assert x < .5 < y, (x, y); assert worked(a.pid) is None; print("ok: 8 of 10 kept, one died, one hung (%.0f s in all); waiting counts %.2f s, working %.2f s" % (t, x, y))
