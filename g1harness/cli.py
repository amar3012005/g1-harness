"""./g1 skills                                   all skills, who owns them, which version is stable
./g1 history SKILL                          every version with its test results
./g1 rollback SKILL [--to vNNN] [--together] [--why TEXT]
./g1 test "set down"|"pick up" [--rooms N] [--use SKILL=vNNN ...]     run versions on the robot in the simulator
./g1 watch TASK VIDEO [--about TEXT]        learn a task from a video
./g1 rewatch TASK [--round RUNFOLDER]       watch again, with the failures from practice
./g1 use TASK N                             go back to an earlier watching
./g1 go TASK|RUNFOLDER                      next step: takes the answers that are there, says what is still open
./g1 learn "GOAL" [--task NAME] [--video NAME] [--dollars 5]    one goal in plain words: plan it, practise it, hand each fault to its part, prove it (homes/learn).
                                              The same line again goes on where it stopped.  ./g1 learn alone lists what there is
./g1 plan FILE|TASK [--task NAME]             check a plan, or turn an old TASK.md into one
./g1 replay JOBFOLDER [--whole]               a part tries its changed skill from the moment before its stage
./g1 improve "set down"|"pick up" [--rooms N]    one round: test, hand out the failures
./g1 rounds                                   rounds that are still open;  ./g1 giveup RUNFOLDER --why TEXT closes one without accepting anything
./g1 try JOBFOLDER [--rooms shock|65000,...]     an agent tries its changed skill on the robot (counted)
   add --agents claude to learn, watch, rewatch, go or improve to let command line agents fill the open jobs"""
import os, sys, json, glob, argparse
from . import ROOT, runner
from .library import Library


def _open(state, todo): print("%s: %s" % (state, "finished" if not todo else "%d open job(s)" % len(todo))); [print("  " + os.path.join(os.path.relpath(f, ROOT), "BRIEF.md")) for f in todo]


def _watch(W, agents):
    from . import watch
    while True:
        state, todo = watch.step(W)
        if state == "done" or agents == "desk": return _open("watching, step '%s'" % state, todo)
        left = runner.run(todo, agents)
        if left: return _open("the agents left something open, step '%s'" % state, left)


def _round(d, agents):
    from . import coordinator as C
    J = [j["folder"] for j in json.load(open(os.path.join(d, "round.json")))["jobs"].values()]; left = runner.run(J, agents)
    if left: return _open("round " + os.path.relpath(d, ROOT), left)
    for r in C.finish(d): print("%s, %s %s: %s%s" % (r["owner"], r["skill"], r["version"] or "", "ACCEPTED" if r["accepted"] else "not accepted", " (%d of %d, was %d) %s" % (r["right"], r["of"], r["was"], "; ".join(r["why"])) if r["version"] else ": " + r["why"][0]))


def _learn(a):
    from homes.learn import loop as O
    if not a.goal:
        for n in sorted(os.listdir(O.HOME)) if os.path.isdir(O.HOME) else []:
            f = os.path.join(O.HOME, n, "state.json")
            if os.path.exists(f): s = json.load(open(f)); print("%-50s %-9s %d runs, %.2f of %.2f $%s" % (n, s["step"], len(s["runs"]), s["spent"], s["dollars"], "  " + str(s["stopped"])[:160] if s["stopped"] else ""))
        return
    d = O.start(a.goal, a.task, a.video, a.dollars, a.name); print("learning/" + os.path.relpath(d, O.HOME), flush=True); x = O.Learn(d, a.agents, say=lambda *t: print(*t, flush=True)).go(); print(x if x == "done" else "stopped: " + x)


def _plan(a):
    from homes.learn import plan as PL
    if os.path.isdir(os.path.join(ROOT, "tasks", a.what)): p = PL.convert(a.what); print("\n".join(PL.lines(p))); return print("tasks/%s/plan.json. Its checks are words: a plan to read, the robot cannot run it yet" % a.what)
    if not a.task: raise ValueError("say --task: a plan is checked against the world it is for")
    from homes import shelf as SH
    from homes.bench import scene as S
    p = json.load(open(os.path.join(os.environ.get("G1_FROM", "."), a.what))); p = p.get("plan", p); E = PL.check(p, S.concrete("bench:%s:1" % a.task), {n: SH.SHELF.card(n) for n in SH.SHELF.names()}); print("\n".join("- " + e for e in E) if E else "a good plan:\n" + "\n".join(PL.lines(p)))


def main(a=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="c", required=True); s.add_parser("help"); s.add_parser("skills"); q = s.add_parser("history"); q.add_argument("skill")
    q = s.add_parser("rollback"); q.add_argument("skill"); q.add_argument("--to"); q.add_argument("--why", default=""); q.add_argument("--together", action="store_true")
    q = s.add_parser("test"); q.add_argument("step"); q.add_argument("--rooms", type=int); q.add_argument("--use", action="append", default=[]); q.add_argument("--all", action="store_true", help="show the report of every failure")
    q = s.add_parser("watch"); q.add_argument("task"); q.add_argument("video"); q.add_argument("--about", default="")
    q = s.add_parser("rewatch"); q.add_argument("task"); q.add_argument("--round")
    q = s.add_parser("use"); q.add_argument("task"); q.add_argument("number", type=int); q = s.add_parser("go"); q.add_argument("what"); q = s.add_parser("improve"); q.add_argument("step"); q.add_argument("--rooms", type=int)
    q = s.add_parser("try"); q.add_argument("folder"); q.add_argument("--rooms")
    q = s.add_parser("learn"); q.add_argument("goal", nargs="?"); q.add_argument("--task"); q.add_argument("--video"); q.add_argument("--dollars", type=float); q.add_argument("--name"); q = s.add_parser("plan"); q.add_argument("what"); q.add_argument("--task"); q = s.add_parser("replay"); q.add_argument("folder"); q.add_argument("--whole", action="store_true"); s.add_parser("rounds"); q = s.add_parser("giveup"); q.add_argument("folder"); q.add_argument("--why", required=True)
    for n in ("learn", "watch", "rewatch", "go", "improve"): s.choices[n].add_argument("--agents", choices=("desk", "claude"), default="desk")
    a = p.parse_args(a); L = Library()
    if a.c == "help": print(__doc__)
    elif a.c == "learn": _learn(a)
    elif a.c == "plan": _plan(a)
    elif a.c == "replay": from homes.learn import loop as O; print(O.replay(os.path.join(os.environ.get("G1_FROM", "."), a.folder), a.whole))
    elif a.c == "rounds": from . import coordinator as C; print("\n".join(os.path.relpath(d, ROOT) for d in C.open_rounds()) or "no open round")
    elif a.c == "giveup": from . import coordinator as C; [print("%s, %s: %s" % (r["owner"], r["skill"], r["why"][0])) for r in C.give_up(os.path.abspath(os.path.join(os.environ.get("G1_FROM", "."), a.folder)), a.why)]
    elif a.c == "skills":
        for n in L.names(): b = L.book(n); print("%-11s %-5s %s of %d%s  %s" % (n, b["owner"], b["stable"], len(b["versions"]), "  protected" if b["protected"] else "", b["about"]))
    elif a.c == "history":
        for e in L.book(a.skill)["versions"]:
            print("%s  %-11s %s  %s%s" % (e["id"], e["status"], e["saved"][:10], e["note"], "  needs " + ", ".join("%s %s" % x for x in e["needs"].items()) if e["needs"] else ""))
            for t in e["proof"]: print("      %s against %s: %s" % ("passed" if t.get("passed") else "not passed", t.get("against"), t.get("note")))
    elif a.c == "rollback": print("%s is back at %s" % (a.skill, L.rollback(a.skill, a.to, a.why, a.together)))
    elif a.c == "test":
        from . import bench, coordinator as C; from .report import Report
        R = bench.run(L, a.step, [dict(u.split("=") for u in a.use)], bench.rooms(a.step, a.rooms))[0]; print("%d of %d right.  %s" % (sum(r["right"] for r in R), len(R), "  ".join("%s %d/%d" % (c, sum(v), len(v)) for c, v in C.by_case(R).items())))
        for r in [r for r in R if not r["right"]][:None if a.all else 3]: print("\n%s, room %d\n%s" % (r["part"], r["room"], Report(**r["report"]).text()))
    elif a.c == "watch": from . import watch; _watch(watch.start(a.task, a.video, a.about), a.agents)
    elif a.c == "rewatch":
        from . import watch; from .report import Report
        W = sorted(glob.glob(os.path.join(watch.TASKS, a.task, "watch[0-9]*"))); w = json.load(open(os.path.join(W[-1], "watch.json"))); f = None
        if a.round: f = "\n\n".join(Report(**r["report"]).text() for r in json.load(open(os.path.join(a.round, "stable.json"))) if not r["right"])[:9000]
        _watch(watch.start(a.task, os.path.join(ROOT, w["video"]), w["about"], failures=f), a.agents)
    elif a.c == "use": from . import watch; watch.use(a.task, a.number); print("%s now follows watching %d" % (a.task, a.number))
    elif a.c == "go":
        from . import watch
        if os.path.exists(os.path.join(a.what, "round.json")): _round(os.path.abspath(a.what), a.agents)
        else: _watch(sorted(glob.glob(os.path.join(watch.TASKS, a.what, "watch[0-9]*")))[-1], a.agents)
    elif a.c == "try": from . import coordinator as C; print(C.attempt(os.path.join(os.environ.get("G1_FROM", "."), a.folder), a.rooms, L))
    elif a.c == "improve": from . import coordinator as C; _round(C.begin(a.step, L, take=a.rooms), a.agents)


if __name__ == "__main__":
    try: main()
    except (KeyError, ValueError, PermissionError, RuntimeError, FileNotFoundError) as x: sys.exit("not done: %s" % (x.args[0] if x.args else x))
