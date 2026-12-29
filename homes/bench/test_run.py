"""The runner's bookkeeping with made-up results, and the closed exam.  No robot, no model calls, nothing written to the real records.  python -m homes.bench.test_run"""
import json, os, subprocess, sys, tempfile
D = tempfile.mkdtemp(); os.environ["G1_BENCH"] = D; os.environ.pop("G1_BENCH_EXAM", None)
from . import run as R, scene as S
BAD = []
def say(what, ok): print("%-4s %s" % ("ok" if ok else "BAD", what), flush=True); ok or BAD.append(what)
def no(what, do, kind):
    try: do(); say(what, False)
    except kind as x: say("%s: %s" % (what, str(x)[:90]), True)


def main():
    no("an exam place is closed", lambda: S.concrete("bench:take-the-mug:1000"), PermissionError); K = [S.open_exam("test", ["bench:take-the-mug:1000", "bench:take-the-mug:1001"]) for _ in range(2)]; say("every opening is counted: %s" % K, [k["take-the-mug"] for k in K] == [1, 2]); a = S.concrete("bench:take-the-mug:1000"); say("then it can be built", bool(a["goal"])); say("its secret number is readable for this user only", oct(os.stat(os.path.join(D, "exam.salt")).st_mode)[-3:] == "600")
    e = dict(os.environ); e.pop("G1_BENCH_EXAM"); p = subprocess.run([sys.executable, "-W", "ignore", "-B", "-c", "from homes.bench import scene as S; S.concrete('bench:take-the-mug:1000')"], env=e, capture_output=True, text=True, cwd=os.path.dirname(S.HOMES)); say("another process still finds it closed", "PermissionError" in p.stderr)
    x, y = (json.dumps(S.concrete("bench:take-the-mug:%d" % n)["world"]) for n in (1, 2)); S.concrete.cache_clear(); say("a number always means the same place, two numbers differ", x != y and x == json.dumps(S.concrete("bench:take-the-mug:1")["world"]))
    r = lambda n, ok, **k: dict(world="bench:take-the-mug:%d" % n, ok=ok, why="solved" if ok else "it slipped", broke=False, noise=3, task="t", judge="j", body="b", skill="s", version="v") | k
    for n, L in (("a", [r(1, True), r(2, False), r(3, False), r(4, True), r(5, True, broke=True)]), ("b", [r(1, True), r(2, True), r(3, False, judge="other"), r(4, False), r(5, False)])): os.makedirs(os.path.join(R.RUNS, n)); json.dump(L, open(os.path.join(R.RUNS, n, "results.json"), "w"))
    c = R.compare("a", "b"); say("compared place by place: " + c[-1], c[-1] == "now solved 1, no longer solved 1, by both 1, by neither 0"); say("a changed referee makes a place not comparable", any("not comparable" in l for l in c)); s = R.score(R.results("a")); say("a broken run does not count: " + s[-1], "2 of 4" in s[-1] and "1 runs broke" in s[0]); say("9 of 10 is a range of %d to %d %%" % R.range95(9, 10), R.range95(9, 10) == (60, 98))
    say("the places of a task fit the skills' inputs by name", R.arguments("take", dict(mug=[1., .1, .9]), ["mug"]) == dict(ahead=1., left=.1, up=.9)); no("a skill that needs a place on a task without one", lambda: R.arguments("take", {}, []), ValueError); T = S.tasks(); say("24 tasks, each with a belief and its reason", len(T) == 24 and all(S.load(t)["possible"]["why"] and S.load(t)["name"] == t for t in T)); print("%d wrong" % len(BAD)); return len(BAD)


if __name__ == "__main__": sys.exit(bool(main()))
