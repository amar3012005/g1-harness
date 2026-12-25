"""The agent's own practice order:  ./try apple-1 wine-3 ...   Counted; exam things are refused."""
import os, sys, json, shutil, time, fcntl, cv2
from . import taking as K, table as T
F = os.environ.get("G1_TEAM", "hold"); H = os.path.join(os.path.dirname(os.path.abspath(__file__)), F); MOST = 999 if F == "hold" else 5
f = os.path.join(H, "tries.json"); L = json.load(open(f)) if os.path.exists(f) else []; A = sys.argv[1:][:4]; V = os.path.join(H, "..", F + "_versions"); os.makedirs(V, exist_ok=True)
if not A: sys.exit("Which things? ./try apple-1 cup-2 ... up to 4 in one go. There are: %s; the number (1 to 99) decides place, turn and table height." % ", ".join(T.PRACTICE))
for c in sorted(x for x in os.listdir(os.path.join(H, "skill")) if x.endswith(".py")):      # code that cannot load costs no try
    try: compile(open(os.path.join(H, "skill", c)).read(), c, "exec")
    except SyntaxError as x: sys.exit("NOT RUN, no try used: my code does not load: %s line %s: %s" % (c, x.lineno, x.msg))
GIVEN = {("soap-5", 3), ("potato-11", 10), ("apple-20", 11), ("soap-22", 11), ("bigroll-23", 11), ("spray-14", 16), ("papertowel-16", 16), ("soap-22", 18), ("pepper-25", 19)}      # a fault of the world threw the thing off the table before I moved
used = lambda: sum(F != "hold" or x["version"] != 14 and (x["world"][6:], x["version"]) not in GIVEN for x in L)      # version 14 never loaded; those tries are given back too
lock = open(os.path.join(H, "..", "out", "robot.lock"), "w"); fcntl.flock(lock, fcntl.LOCK_EX)      # one robot at a time on this computer: I wait for my turn
n = len(os.listdir(V)) + 1; shutil.copytree(os.path.join(H, "skill"), os.path.join(V, "%03d" % n), ignore=shutil.ignore_patterns("__pycache__"))
for a in A:
    if used() >= MOST: print("No tries left. I write answer.json."); break
    if a.count("-") != 1 or a.split("-")[0] not in T.PRACTICE or not a.split("-")[1].isdigit(): print(a, ": no such practice thing. There are:", ", ".join(T.PRACTICE)); continue
    try: r = K.one(os.path.join(H, "skill"), "table-" + a, F[0].upper() + ": try %d: take the %s" % (used() + 1, a), "strip")
    except Exception as x: print("%s: the run broke: %s" % (a, x)); continue
    L.append({k: r[k] for k in ("world", "ok", "why", "seconds")} | dict(version=n, at=time.time())); json.dump(L, open(f, "w"), indent=1); p = "last_%s.jpg" % a.split("-")[0]; cv2.imwrite(os.path.join(H, p), r["strip"][..., ::-1])
    print("\n## %s: %s%s (%.0f s, held in the last 2 s: %d %%)\npointed at %s. Pictures of the important moments: %s" % (a, "TAKEN" if r["ok"] else "NOT TAKEN: " + r["why"], "" if not r["error"] else "; my code stopped: " + r["error"][-500:], r["seconds"], r["held"], r["pointed"], p)); print("\n".join(x[:300] for x in r["trace"][-45:]), flush=True)
print("\n%d of %d tries used." % (used(), MOST))
