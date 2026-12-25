"""The same 5 unseen things for the version before touch and the one with touch and the grip skill, one try each, in turns; frozen copies."""
import json, os, fcntl, time, cv2
from . import taking as K
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "final6"); lock = open(os.path.join(D, "..", "robot.lock"), "w"); fcntl.flock(lock, fcntl.LOCK_EX); R = []
for k, a in enumerate(("shortcandle-52", "tissue-71", "bottle-63", "carton-76", "atomizer-58")):
    for f in (("before", "after"), ("after", "before"))[k % 2]:      # neither side always goes first
        t = time.time()
        try: r = K.one(os.path.join(D, f), "table-" + a, "Hold: %s touch, new thing %d of 5: %s" % (f, k + 1, a), "strip")
        except Exception as x: print(f, a, "THE RUN BROKE:", repr(x)[:300], flush=True); continue
        if r["strip"] is not None: cv2.imwrite(os.path.join(D, "%s_%s.jpg" % (f, a)), r["strip"][..., ::-1])
        open(os.path.join(D, "%s_%s.txt" % (f, a)), "w").write("\n".join(map(str, r["trace"])))
        R.append({x: r[x] for x in ("world", "ok", "why", "seconds", "held", "fell", "error")} | dict(side=f)); json.dump(R, open(os.path.join(D, "results.json"), "w"), indent=1)
        print("%-6s %-10s %-60s %5.1f robot s, held %3d, wall %3.0f s %s" % (f, a, r["why"], r["seconds"], r["held"], time.time() - t, "CODE STOPPED: " + r["error"][-200:] if r["error"] else ""), flush=True)
print("DONE", {f: "%d of %d" % (sum(x["ok"] for x in R if x["side"] == f), sum(x["side"] == f for x in R)) for f in ("before", "after")})
