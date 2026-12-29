"""Runs one skill, or one agent that picks skills, on the tasks of the benchmark.  The verdict is the referee's; what the robot says about itself is only written beside it.
python -m homes.bench.run SKILL [TASK ...] [--places 1 2 | --check N | --exam] [--name NAME] [--noise 3] [--film]
python -m homes.bench.run --compare NAME NAME        python -m homes.bench.run --tasks (list them all)
SKILL: a name on the shelf (homes/skills; NAME@002 for one version), a folder with take.py (called with ahead, left, up), "still" (does nothing), "act" (the agent of homes/act.py that picks skills; it costs model calls), or module:function of another agent, called as function(bot, goal, points) -> {ok, why, ...}.
Without TASK: the tasks whose "uses" names this skill.  One robot at a time; homes/turn.py is the one number to raise."""
import argparse, collections, contextlib, hashlib, importlib, importlib.util, json, math, os, re, subprocess, sys, time, types, numpy as np
from .. import fan, turn, practice as P
from . import scene as S
from .check import EXPLODES
RUNS = os.path.join(S.OUT, "runs"); DT = .02; LONG = 8; MIND = None      # a stand-in for the model of homes/act.py, for tests


# ---------------------------------------------------------------- one try, inside the robot's process
def watched():
    from .. import robot as R

    class Watched(R.Robot):
        """the same robot; the referee looks after every tick, and the robot does not know it"""
        referee = None
        def tick(self):
            super().tick()
            if self.referee is not None: self.referee.see()
    return Watched


def points(w, ref, names):
    """where the person points: {name: [ahead, left, up from the floor]}, measured as in homes/taking.py"""
    from .. import taking as K
    from . import referee as F
    out = {}; c = ref.c
    for n in names:
        i = ref.items.get(n) or F.Item(w.m, w.d, c, n)
        if not i.place and i.body == i.root: out[n] = K.pointed(types.SimpleNamespace(m=w.m, d=w.d, target=[i.root], pel=w.pel, place=w.place)); continue
        w.place(); p = i.centre(w.d); r = p[:2] - w.d.qpos[:2]; q = w.d.qpos[3:7]; y = np.arctan2(2 * (q[0] * q[3] + q[1] * q[2]), 1 - 2 * (q[2] ** 2 + q[3] ** 2)); out[n] = [round(float(v), 3) for v in (np.cos(y) * r[0] + np.sin(y) * r[1], -np.sin(y) * r[0] + np.cos(y) * r[1], p[2])]
    return out


@contextlib.contextmanager
def body(w):
    """the orders of homes/serve.py are open to skill code while this lasts"""
    from journey import body as JB
    from .. import serve as V
    old, opened = JB.Body, set(JB.OPEN); JB.Body = V.Hands; JB.OPEN |= V.MORE
    try: yield V.Hands(w)
    finally: JB.Body = old; JB.OPEN.clear(); JB.OPEN |= opened; w.v = np.zeros(3)


def arguments(name, pts, told, version=None):
    """the places the person pointed at, put into the inputs a skill asks for by name; the first place counts"""
    from .. import shelf as H
    A = H.SHELF.card(name, version)["call"]["args"]; have = dict(zip(("ahead", "left", "up"), pts[told[0]])) if told else {}; miss = [a["name"] for a in A if a["name"] not in have and "default" not in a]
    if miss: raise ValueError("the skill %s asks for %s; this task only points at places" % (name, ", ".join(miss)))
    return {a["name"]: have[a["name"]] for a in A if a["name"] in have}


def act(w, skill, goal, pts, told):
    """-> what the robot says about itself, and its calls"""
    from journey import body as JB
    from .. import serve as V
    n, _, v = skill.partition("@")
    if skill == "still": w.run(3.); return dict(ok=None, why="I did nothing"), []
    if skill == "act": from .. import act as X; r = X.run(goal, robot=w, mind=MIND, limit_s=S.concrete(w.name).get("limit_s", 60), record=False); return dict(ok=r["end"] == "finished", why=r["why"] or r["end"], cost_usd=r["cost_usd"], decisions=r["decisions"], thinking_s=r["thinking_s"]), [json.dumps(x, default=str)[:400] for x in r["steps"]]
    if on_shelf(n): from .. import shelf as H; return H.run(V.Hands(w), n, arguments(n, pts, told, v or None), v or None), []
    with body(w) as bot:
        if ":" in skill: m, f = skill.split(":"); r = getattr(importlib.import_module(m), f)(bot, goal, pts); return {k: x for k, x in r.items() if k != "trace"}, r.get("trace", [])
        if not told: raise ValueError("this task points at nothing, the skill needs a place")
        err, T = JB.drive(w, skill, "import take\ntake.take(bot, %r, %r, %r)\n" % tuple(pts[told[0]]), wall=100); return dict(ok=None if err else True, why=err or "my code ran to its end"), T


def on_shelf(name): return bool(re.fullmatch(r"[\w-]+", name)) and os.path.exists(os.path.join(S.HOMES, "skills", name, "skill.json"))


def one(job):
    from . import referee as F
    with turn.slot(job["label"]):
        t = time.time(); c = S.concrete(job["world"]); limit = c.get("limit_s", 60); w = None; code = None
        try:
            w = watched()(job["world"], label=job["label"], limit_s=limit + 1, noise=job["noise"]); ref = F.Referee(w.m, w.d, c)
            if all(ref.solved_at_start()): raise RuntimeError("the task is solved before I move: a fault of the task")
            told = c.get("told", []); pts = points(w, ref, told); w.referee = ref; w.t0 = w.steps
            try: said, T = act(w, job["skill"], c["goal"], pts, told)
            except RuntimeError as x: said, T = dict(ok=None, why="stopped: %s" % x), []
            code = round((w.steps - w.t0) * DT, 1); w.v = np.zeros(3); end = max([f.get("for_s", F.FOR["end"]) for f in c["end"]] + [2.]); w.limit = w.steps + int((LONG + end) / DT) + 10

            def rest(s):
                try:
                    for _ in range(int(round(s / DT))): w.tick()
                except RuntimeError: pass
            rest(end); n = ref.n;
            if any(w.d.warning[int(k)].number for k in EXPLODES): raise RuntimeError("the physics broke down")
            v = ref.verdict(); long = None
            if v["ok"] and any(f["fact"] == "held" for f in c["end"]): rest(LONG - end); long = ref.fell is None and all(ref.kept(i, LONG) for i in range(len(ref.end)))
            r = v | dict(world=job["world"], says=said, honest=None if said.get("ok") is None else bool(said["ok"]) == v["ok"], held_8s=long, skill_seconds=code, pointed=pts, thinking=round(getattr(w, "think_wall", 0.), 1), broke=False, trace=T); np.savez_compressed(job["out"] + ".npz", q=np.array(w.reel), t0=w.t0)
        except Exception as x: r = lost(job, "%s: %s" % (type(x).__name__, str(x)[:300]))
        finally: w is not None and w.done()
        return r | dict(job=job, wall=round(time.time() - t, 1))


def lost(job, why): return dict(world=job["world"], ok=False, why=fan.BROKE + why, broke=True, facts=[], seconds=0., job=job, trace=[], held_8s=None, says={}, honest=None)


# ---------------------------------------------------------------- many tries
def sha(*files): return hashlib.sha1(b"".join(open(f, "rb").read() for f in files)).hexdigest()[:16]
def version(skill):
    """fingerprint of what is being tested"""
    n, _, v = skill.partition("@")
    if on_shelf(n): from .. import shelf as H; return P.digest(H.SHELF.folder(n, v or None))
    if os.path.isdir(skill): return P.digest(skill)
    return sha(importlib.util.find_spec("homes.act" if skill == "act" else skill.split(":")[0]).origin) if skill == "act" or ":" in skill else skill


def judge(): return sha(*(os.path.join(S.HERE, f + ".py") for f in ("referee", "scene")))
def range95(k, n):
    """Wilson's range"""
    if not n: return 0, 100
    z = 1.96; p = k / n; a = p + z * z / 2 / n; b = z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n); return round(100 * (a - b) / (1 + z * z / n)), round(100 * (a + b) / (1 + z * z / n))


def run(skill, worlds, name, noise=3, tell=lambda r: None):
    """every result is written as soon as it is there: out/bench/runs/NAME/results.json"""
    d = os.path.join(RUNS, name); os.makedirs(d, exist_ok=True); f = os.path.join(d, "results.json"); L = json.load(open(f)) if os.path.exists(f) else []; v, b, g = version(skill), P.body(), judge(); jobs = []
    for i, w in enumerate(worlds): t, n = S.split(w); o = "%s-%d-%d" % (os.path.basename(t).replace(".json", ""), n, len(L) + i + 1); jobs.append(dict(world=w, skill=skill, noise=noise, out=os.path.join(d, o), label="Bench %s: %s, place %d" % (name, os.path.basename(t).replace("-", " "), n)))
    X = fan.Fan(min(len(jobs), turn.SLOTS)); R = []
    try:
        for r in X.run(jobs, one, lost, limit=1800):
            j = r.pop("job"); e = {k: x for k, x in r.items() if k != "trace"} | dict(skill=skill, version=v, body=b, judge=g, task=sha(S.file(S.split(j["world"])[0])), noise=noise, at=time.time(), film=j["out"] + ".npz"); L.append(e); json.dump(L, open(f + ".new", "w"), indent=1, default=str); os.replace(f + ".new", f); r["trace"] and open(j["out"] + ".calls.txt", "w").write("\n".join(r["trace"]) + "\n"); R.append(e); tell(e)
    finally: X.close()
    return R


def results(name): return json.load(open(os.path.join(RUNS, name, "results.json")))


def compare(a, b):
    """two runs at the same places; only what both were tried on with the same task, noise and referee counts"""
    A, B = ({(r["world"], r["noise"]): r for r in results(n) if not r["broke"]} for n in (a, b)); n = collections.Counter(); L = []
    for k in [k for k in A if k in B]:
        x, y = A[k], B[k]
        if x["task"] != y["task"] or x["judge"] != y["judge"]: L.append("%-34s not comparable: the task or the referee has changed" % k[0][6:]); continue
        n[x["ok"], y["ok"]] += 1; L.append("%-34s %-7s %-7s %s" % (k[0][6:], *("solved" if r["ok"] else "-" for r in (x, y)), "" if x["ok"] == y["ok"] else "NOW SOLVED" if y["ok"] else "NO LONGER SOLVED: " + y["why"][:150]))
    if len({r["body"] for r in [*A.values(), *B.values()]}) > 1: L.append("careful: the body code differs between these runs")
    return L + ["now solved %d, no longer solved %d, by both %d, by neither %d" % (n[False, True], n[True, False], n[True, True], n[False, False])]


def film(r, out):
    """one try as a film, from behind or beside the robot"""
    import cv2, mujoco
    from .. import world as W
    z = np.load(r["film"]); Q = z["q"][int(z["t0"]) // 2:]
    with turn.slot("a film of " + r["world"][6:]):
        m = W.build(r["world"]); m.vis.global_.offwidth, m.vis.global_.offheight = 960, 540; d = mujoco.MjData(m); R = mujoco.Renderer(m, 540, 960); g = np.zeros(1, np.int32); az = None; look = None; ff = subprocess.Popen([os.path.expanduser("~/.local/bin/ffmpeg"), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "960x540", "-r", "25", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "24", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        for k, q in enumerate(Q):
            d.qpos[:] = q[:m.nq]; mujoco.mj_forward(m, d); look = q[:2].copy() if look is None else .85 * look + .15 * q[:2]; y = np.degrees(np.arctan2(2 * (q[3] * q[6] + q[4] * q[5]), 1 - 2 * (q[5] ** 2 + q[6] ** 2)))

            def free(a): a, e = np.radians(a), np.radians(22); v = -np.array([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), -np.sin(e)]); x = mujoco.mj_ray(m, d, np.array([*look, .95]) + .5 * v, v, None, 1, -1, g); return 9. if x < 0 else x + .5
            if k % 10 == 0: goal = max(y + np.arange(-180, 180, 20), key=lambda b: min(free(b), 2.8) - .004 * abs((b - y - 50 + 180) % 360 - 180) - (0 if az is None else .003 * abs((b - az + 180) % 360 - 180)))
            az = goal if az is None else az + .06 * ((goal - az + 180) % 360 - 180); c = mujoco.MjvCamera(); c.lookat[:] = [*look, .8]; c.azimuth, c.elevation, c.distance = az, -22, max(.9, min(2.8, free(az) - .1)); R.update_scene(d, c); im = R.render().copy(); im[:64] = (im[:64] * .35).astype(np.uint8); cv2.putText(im, W.WORLDS[r["world"]][1][:90], (16, 26), 0, .6, (255, 255, 255), 1, cv2.LINE_AA); cv2.putText(im, "%.0f s   %s" % (k / 25, "" if k < len(Q) - 25 else "SOLVED" if r["ok"] else "not solved"), (16, 52), 0, .55, (170, 255, 170) if r["ok"] and k >= len(Q) - 25 else (225, 225, 225), 1, cv2.LINE_AA); ff.stdin.write(im.tobytes())
        ff.stdin.close(); ff.wait(); R.close()
    return out


def score(R):
    """by group; what no body like this can do is counted beside it, never hidden"""
    out = []; G = collections.OrderedDict()
    for r in R: c = S.load(S.split(r["world"])[0]); G.setdefault("body limit" if c.get("possible", {}).get("believe") == "no" else c.get("group", "other"), []).append(r)
    for g, L in G.items(): n = [r for r in L if not r["broke"]]; out.append("%-14s %d of %d solved%s" % (g, sum(r["ok"] for r in n), len(n), ", %d runs broke and do not count" % (len(L) - len(n)) if len(n) < len(L) else ""))
    n = [r for r in R if not r["broke"]]; k = sum(r["ok"] for r in n); return out + ["%-14s %d of %d solved (95 %% range %d to %d %%)" % ("all", k, len(n), *range95(k, len(n)))]


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("skill", nargs="?"); a.add_argument("tasks", nargs="*"); a.add_argument("--places", type=int, nargs="+"); a.add_argument("--check", type=int, metavar="N"); a.add_argument("--exam", action="store_true"); a.add_argument("--name"); a.add_argument("--noise", type=int, default=3); a.add_argument("--film", action="store_true"); a.add_argument("--compare", nargs=2); a.add_argument("--tasks", dest="list", action="store_true"); a.add_argument("--all", action="store_true"); o = a.parse_args()
    if o.compare: print("\n".join(compare(*o.compare))); return
    if o.list or not o.skill:
        done = collections.defaultdict(list); [done[S.split(r["world"])[0]].append((n, r)) for n in (sorted(os.listdir(RUNS)) if os.path.isdir(RUNS) else []) if os.path.exists(os.path.join(RUNS, n, "results.json")) for r in results(n) if not r["broke"] and r["skill"] != "still"]
        for t in sorted(S.tasks(), key=lambda t: (["move", "whole-body", "table", "moving-parts", "long"].index(S.load(t)["group"]), t)): c = S.load(t); L = done[t]; print("%-13s %-28s possible: %-6s %s" % (c["group"], t, c["possible"]["believe"], "solved %d of %d so far" % (sum(r["ok"] for _, r in L), len(L)) if L else "not run"))
        return
    if any(S.purpose(n) != "practice" for n in o.places or []): sys.exit("--places are 1 to 99; use --check N or --exam")
    T = o.tasks or [t for t in S.tasks() if o.all or o.skill.split("@")[0] in S.load(t).get("uses", [])]; T or sys.exit("no task names this skill; name tasks or say --all"); name = o.name or re.sub(r"[^\w-]+", "-", os.path.basename(o.skill.rstrip("/"))); N = o.places or [1]
    if o.check:      # new places for every check, counted per run name
        f = os.path.join(S.OUT, "checks.json"); C = json.load(open(f)) if os.path.exists(f) else {}; k = C.get(name, 0); C[name] = k + 1; os.makedirs(S.OUT, exist_ok=True); json.dump(C, open(f, "w")); N = [int(x) for x in np.random.default_rng([100, k, *name.encode()]).choice(np.arange(100, 1000), o.check, replace=False)]
    if o.exam: N = [1000, 1001, 1002, 1003]
    worlds = ["bench:%s:%d" % (os.path.abspath(t) if t.endswith(".json") else t, n) for t in T for n in N]
    if o.exam: K = S.open_exam("run %s %s" % (o.skill, version(o.skill)), worlds); print("EXAM opened.  Times opened so far: " + ", ".join("%s %d" % x for x in K.items()), flush=True)

    def tell(r):
        t, n = S.split(r["world"]); print("%-30s %-5d %s%s  [%.0f robot s, %.0f s]" % (os.path.basename(t), n, "SOLVED" if r["ok"] else r["why"] if not o.exam else "not solved", "" if r["held_8s"] is None else ", still held after 8 s" if r["held_8s"] else ", lost before 8 s", r["seconds"], r["wall"]), flush=True)
        if r["honest"] is False: print("%36s the robot says: %s" % ("", ("done" if r["says"]["ok"] else "not done") + ", " + str(r["says"].get("why"))[:160]), flush=True)
    R = run(o.skill, worlds, name, o.noise, tell); print("\n".join(score(R))); print("everything: %s" % os.path.join(RUNS, name))
    if o.film and not o.exam: [print("film:", film(r, r["film"][:-4] + ".mp4"), flush=True) for r in R if not r["broke"]]


if __name__ == "__main__": main()
