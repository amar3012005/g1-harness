"""Runs a plan on the robot, stage after stage, without any model.  The robot goes by what it feels; two referees look on from outside: one for the goal, one for every check of the plan.
play(plan, world, ...) -> dict(ok, why, fault, marks, moments ...).  A saved moment lies in front of every stage, so that a part can go on from exactly there with other code (homes/moment.py).
One robot at a time (homes/turn.py).  It costs no model calls."""
import collections, contextlib, hashlib, json, os, time, numpy as np
from .. import fan, turn, shelf as SH
from ..bench import run as RUN, scene as S
from . import plan as PL
DT = .02; PAUSE = .4; REST = 2.; STEPS = 14      # PAUSE: I stand still after a stage, so that its check can be measured; STEPS: goes at stages in one run


class Eyes:
    """both referees and my diary of stages; all of it is part of a saved moment"""
    def __init__(s, goal, plan): s.goal, s.plan, s.marks, s.places, s.traces = goal, plan, [], {}, []
    def see(s): s.goal.see(); s.plan.see()


def card(shelf, plan, k): return shelf.card(k, shelf.instead.get(k)) if k in shelf.names() else PL.card_of(plan, k)


def skill_run(w, shelf, plan, job, s, args):
    """a skill of the shelf, or the files somebody is working on right now"""
    k = s["skill"]; f = (job.get("folders") or {}).get(k)
    if not f: return shelf.run(RUN_BOT(w), k, args)
    c = card(shelf, plan, k); t = w.steps; full = shelf.fit(c, args); m = os.path.basename(c["call"]["file"])
    with SH._orders({n: shelf.folder(n) for n in shelf.names() if n != k} | {k: f}):
        try: r = SH._closed(w, f, m[:-3], c["call"]["function"], full, c["call"].get("ok_when")) if c["call"].get("how") != "body" else getattr(SH._load(os.path.join(f, m)), c["call"]["function"])(RUN_BOT(w), **full)
        except RuntimeError as x: r = dict(ok=False, why="I fell" if w.fell else "stopped: " + str(x), measured={})
    return dict(ok=bool(r["ok"]), why=r["why"], measured=dict(r.get("measured") or {}, seconds=round((w.steps - t) * DT, 1)))


def RUN_BOT(w): from .. import serve as V; return V.Hands(w)


def still(w, seconds):
    w.v = np.zeros(3)
    try:
        for _ in range(int(round(seconds / DT))): w.tick()
    except RuntimeError: pass


def walk_through(w, plan, shelf, job, eyes):
    """the stages.  What I do after a failed one is written in the plan, and I only know what I feel"""
    from ..act import to_me
    ST = plan["stages"]; k = job.get("from", 0); last = job.get("to", len(ST) - 1); again = collections.Counter(); names = [s["name"] for s in ST]; moments = {}
    while k <= last:
        s = ST[k]
        if len(eyes.marks) >= STEPS: return moments
        if job.get("keep", True): moments[k] = save(w, os.path.join(job["out"], "stage%d.bin" % (k + 1)))
        n = eyes.plan.n; mark = dict(stage=k, start=n)
        if s["skill"] not in shelf.names() and s["skill"] not in (job.get("folders") or {}): eyes.marks.append(mark | dict(end=n, ok=False, why="I have no such skill yet", no_skill=True)); return moments
        C = card(shelf, plan, s["skill"])
        try: args = dict(s.get("inputs") or {}); args |= {x: round(float(v), 3) for x, v in zip(("ahead", "left", "up"), to_me(w.pose(), eyes.places[s["to"]])) if x in {a["name"] for a in C["call"]["args"]}} if "to" in s else {}; shelf.fit(C, args)
        except (KeyError, ValueError, TypeError) as x: eyes.marks.append(mark | dict(end=n, ok=False, why=str(x.args[0] if x.args else x), refused=True)); return moments
        L = len(w.__dict__.setdefault("skill_trace", [])); r = skill_run(w, shelf, plan, job, s, args); still(w, PAUSE); eyes.marks.append(mark | dict(end=eyes.plan.n, ok=r["ok"], why=r["why"], measured=r["measured"], args=args)); eyes.traces.append((k, [l for _, t in w.skill_trace[L:] for l in t]))
        if w.fell or w.steps >= w.limit: return moments
        if r["ok"]: k += 1; continue
        what, x = PL.fail(s.get("fail"))
        if what == "again" and again[k] < x: again[k] += 1; continue
        if what == "back" and not again[k]: again[k] += 1; k = names.index(x); continue
        return moments
    return moments


def save(w, file):
    from .. import moment
    b = moment.save(w); open(file, "wb").write(b); return dict(file=file, sha=hashlib.sha1(b).hexdigest())


def pictures(w, a, b, file, look=None):
    """eight moments between two ticks, seen from the side"""
    import cv2, mujoco
    Q = np.array(w.reel); m = w.m; K = np.linspace(max(0, a // 2), max(1, min(len(Q), b // 2) - 1), 8).astype(int); R = mujoco.Renderer(m, 360, 480); d = mujoco.MjData(m); P = []; g = np.zeros(1, np.int32)
    for k in K:
        d.qpos[:] = Q[k][:m.nq]; mujoco.mj_forward(m, d); q = d.qpos[3:7]; y = np.degrees(np.arctan2(2 * (q[0] * q[3] + q[1] * q[2]), 1 - 2 * (q[2] ** 2 + q[3] ** 2))); at = np.array([d.qpos[0] + .3 * np.cos(np.radians(y)), d.qpos[1] + .3 * np.sin(np.radians(y)), .8])
        def free(z): e = np.radians(20); u, v = np.radians(z), None; v = -np.array([np.cos(u) * np.cos(e), np.sin(u) * np.cos(e), -np.sin(e)]); x = mujoco.mj_ray(m, d, at + .5 * v, v, None, 1, -1, g); return 9. if x < 0 else x + .5
        z = max((y - 110, y + 110, y - 60, y + 60, y + 180), key=lambda z: min(free(z), 1.9)); c = mujoco.MjvCamera(); c.lookat[:] = at; c.azimuth, c.elevation, c.distance = z, -20, max(.9, min(1.9, free(z) - .1)); R.update_scene(d, c); x = R.render().copy(); cv2.putText(x, "%.1f s" % ((k * 2 - w.t_plan) * DT), (8, 24), 0, .7, (255, 255, 0), 2); P.append(x)
    R.close(); cv2.imwrite(file, np.vstack([np.hstack(P[:4]), np.hstack(P[4:])])[..., ::-1])


def one(job):
    """job: plan, world, shelf (folder), versions {skill: version}, folders {skill: folder}, noise, label, out, start (a moment) and from, to (stages)"""
    from ..act import to_room
    from ..bench import referee as F
    os.makedirs(job["out"], exist_ok=True)
    with turn.slot(job["label"]):
        t = time.time(); w = None; plan = job["plan"]; c = S.concrete(job["world"]); limit = c.get("limit_s", 60)
        try:
            shelf = SH.Shelf(job.get("shelf")); w = RUN.watched()(job["world"], label=job["label"], limit_s=limit + 1, noise=job["noise"]); fs = PL.facts(plan)
            goal = F.Referee(w.m, w.d, c); marks = F.Referee(w.m, w.d, c | dict(end=[f for _, _, f in fs], order=[])); eyes = Eyes(goal, marks)
            if job.get("start"):
                from .. import moment
                b = open(job["start"]["file"], "rb").read()
                if hashlib.sha1(b).hexdigest() != job["start"]["sha"]: raise RuntimeError("this moment was changed after it was saved")
                moment.load(w, b); eyes = w.referee; goal, marks = eyes.goal, eyes.plan; w.limit += int(30 / DT)
            else:
                if all(goal.solved_at_start()): raise RuntimeError("the task is solved before I move: a fault of the task")
                me = w.pose(); eyes.places = {n: to_room(me, p) for n, p in RUN.points(w, goal, c.get("told", [])).items()}; w.referee = eyes; w.t0 = w.t_plan = w.steps
            begin = len(eyes.marks); whole = job.get("to", len(plan["stages"]) - 1) == len(plan["stages"]) - 1
            with shelf.trying(**(job.get("versions") or {})): moments = walk_through(w, plan, shelf, job, eyes)
            told = max([f.get("for_s", F.FOR["end"]) for f in c["end"]] + [REST]); w.limit = max(w.limit, w.steps + int(told / DT) + 10); whole and still(w, told)
            if any(w.d.warning[int(k)].number for k in RUN.EXPLODES): raise RuntimeError("the physics broke down")
            v = goal.verdict(); bad = [(b, F.words(f), m) for f, b, m in zip(goal.always, goal.bad, goal.worst) if b is not None]; x = PL.fault(plan, fs, eyes.marks, goal_logs(marks), bad, v if whole else dict(ok=False, why="only a part of the plan was played")); done = {m["stage"]: m for m in eyes.marks}
            now = [dict(stage=i, what=k, says=F.words(f), ok=PL._held(marks.log[j], done[i]["end"], PL.SETTLE) if k == "check" else None, at_the_end=marks.last[j]) for j, (i, k, f) in enumerate(fs) if i in done and k == "check"]
            if x and x["kind"] in ("check", "lost"): x["measured"] = next((n["at_the_end"] for n in now if n["stage"] == x["stage"] and n["says"] in x["says"]), {})
            r = dict(ok=v["ok"], why=v["why"], fault=x, facts=v["facts"], checks=now, marks=eyes.marks, begin=begin, moments=moments, fell=bool(w.fell), seconds=round((w.steps - w.t_plan) * DT, 1), broke=False, traces=eyes.traces)
            np.savez_compressed(os.path.join(job["out"], "motion.npz"), q=np.array(w.reel), t0=w.t_plan)
            if x and job.get("pictures", True):
                M = [m for m in eyes.marks if m["stage"] in (x["stage"], x["during"])]; o = w.t_plan
                if M: pictures(w, o + max(M[0]["start"], x["tick"] - 500), o + max(x["tick"] + 25, M[0]["start"] + 50), os.path.join(job["out"], "pictures.jpg"))
        except Exception as x: r = lost(job, "%s: %s" % (type(x).__name__, str(x)[:300]))
        finally: w is not None and w.done()
        r.pop("job", None); T = r.pop("traces", []); open(os.path.join(job["out"], "calls.txt"), "w").write("\n\n".join("## stage %d, %s\n%s" % (k + 1, plan["stages"][k]["name"], "\n".join(t)) for k, t in T) + "\n"); r |= dict(world=job["world"], noise=job["noise"], out=job["out"], wall=round(time.time() - t, 1)); json.dump(r, open(os.path.join(job["out"], "run.json"), "w"), indent=1, default=str); return r | dict(job=job)


def goal_logs(ref): return [bytes(l) for l in ref.log]
def lost(job, why): return dict(world=job["world"], ok=False, why=fan.BROKE + why, broke=True, fault=None, marks=[], begin=0, checks=[], facts=[], moments={}, seconds=0., fell=False, job=job)


def play(jobs):
    """one after the other; a robot that dies costs only its own run"""
    X = fan.Fan(1)
    try:
        for r in X.run(jobs, one, lost, limit=1200): r.pop("job", None); r["moments"] = {int(k): v for k, v in r["moments"].items()}; yield r
    finally: X.close()


def tell(plan, r, all_=True):
    """a run in words"""
    ST = plan["stages"]; L = []
    for m in r["marks"][0 if all_ else r["begin"]:]: L.append("%5.1f s  %s: %s, %s" % (m["start"] * DT, ST[m["stage"]]["name"], "I say it worked" if m["ok"] else "I say it did not work", m["why"]))
    for c in r["checks"]: L.append("         check %s: %s (%s)" % ("true " if c["ok"] else "FALSE", c["says"], ", ".join("%s %s" % (k.replace("_", " "), v) for k, v in c["at_the_end"].items())))
    if r["fault"]: L.append("First fault, at %.1f s, %s: %s" % (r["fault"]["at_s"], r["fault"]["owner"], r["fault"]["says"]))
    return "\n".join(L + ["The goal: " + ("reached" if r["ok"] else r["why"])])
