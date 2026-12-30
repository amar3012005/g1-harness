"""The whole loop with stand-ins: made-up agents, a made-up robot, no model, no simulator, everything in a temporary folder.  python -m homes.learn.test_loop"""
import json, os, shutil, sys, tempfile
D = tempfile.mkdtemp(); os.environ.update(G1_LEARNING=os.path.join(D, "learning"), G1_PLANS=os.path.join(D, "plans"), G1_EXPLORE=os.path.join(D, "explore"), G1_BRAIN_BOOK=os.path.join(D, "brain.jsonl"), G1_BRAIN_STORE=os.path.join(D, "store"))
import brain as B
from .. import shelf as SH
from ..bench import scene as S
from ..explore import explorer as X
from . import loop as L, plan as P, play as PY
X.GOOD = os.path.join(D, "accepted"); S.FOLDERS = (S.FOLDERS[0], X.GOOD); BAD = []
def say(what, ok): print("%-4s %s" % ("ok" if ok else "BAD", what), flush=True); ok or BAD.append(what)
shutil.copytree(SH.SHELF.root, os.path.join(D, "skills"), ignore=shutil.ignore_patterns("__pycache__")); REAL = SH.Shelf(os.path.join(D, "skills")); GOAL = "Bring the mug to the other table."
MIND = B.Brain(icarus=False); SEEN = []; ASKED = []; RUNS = []
WORLD = {k: v for k, v in S.load("from-table-to-table").items() if k not in ("group", "uses", "limit_s")} | dict(name="mug-to-the-other-table", goal=GOAL, limit_s=110)
from .test_plan import GOOD
WORLD["world"]["put"][2]["at"] = [0.1, {"between": [-2.0, -1.8]}]      # not the twin of a known world


def write(f, **a): json.dump(a, open(os.path.join(f, "answer.json"), "w"))
def fix(f, code=None, file="run.py", not_mine=""):
    if code: open(os.path.join(f, "skill", file), "a").write(code)
    write(f, cause="the numbers", changed="something" if code else "", result="true twice", not_mine=not_mine, lesson="A lesson about %s." % os.path.basename(f))


def agent(f, model, dollars):
    """answers by the kind of job; every second one is wrong at first, as with real ones"""
    n = os.path.basename(f); k = n[3:]; ASKED.append((k, model)); SEEN.append(open(os.path.join(f, "BRIEF.md")).read()); again = sum(a[0] == k for a in ASKED)
    json.dump(dict(usd=.1), open(f + ".cost.json", "w"))
    if k == "coordinator_world": write(f, challenge=WORLD | (dict(goal="Something easier.") if again == 1 else {}), thought="x")
    elif k == "coordinator_plan": write(f, plan=GOOD if again > 1 else dict(GOOD, stages=GOOD["stages"][:2], new={}), thought="x")
    elif k == "hand_fix":
        s = SEEN[-1]
        if "skill `put-down`" in s: fix(f, "\n# put %d\n" % again) if again < 4 else fix(f, None, not_mine="the legs stop too far away")
        else: fix(f, "\n# firmer\n", "take.py")
    else: raise AssertionError(k)


def robot(jobs):
    """loses the mug while walking with take 001; puts it beside the place with the first put-down; everything works from the second on"""
    for j in jobs:
        sh = SH.Shelf(j["shelf"]); v = j["versions"]; F = P.facts(j["plan"]); N = 1500; T = [(0, 400), (400, 800), (800, 1200)]; code = lambda n, x: open(os.path.join(sh.folder(n, v.get(n)), x)).read(); put = "put-down" in sh.names(); firm = "# firmer" in code("take", "take.py"); ok = firm and put and "# put 3" in code("put-down", "run.py"); RUNS.append((j["world"], dict(v)))
        logs = [bytes(int(200 <= t < (1100 if firm else 600)) for t in range(N)), bytes(int(t >= 700) for t in range(N)), bytes(int(200 <= t < (1100 if firm else 600)) for t in range(N)), bytes(int(ok and t >= 1150) for t in range(N))]
        M = [dict(stage=i, start=a, end=b, ok=True, why="felt right") for i, (a, b) in enumerate(T[:3 if firm else 2])]
        if firm and not put: M[2].update(end=800, ok=False, why="I have no such skill yet", no_skill=True)
        verdict = dict(ok=ok, why="solved" if ok else "not true"); x = P.fault(j["plan"], F, M, logs, [], verdict); os.makedirs(j["out"], exist_ok=True); mo = {}
        for m in M: f = os.path.join(j["out"], "stage%d.bin" % (m["stage"] + 1)); open(f, "w").write("x"); mo[m["stage"]] = dict(file=f, sha="x")
        r = dict(ok=ok, why=verdict["why"], broke=False, fault=x, marks=M, begin=0, checks=[], facts=[], moments=mo, seconds=30., fell=False); open(os.path.join(j["out"], "calls.txt"), "w").write("0 s  NOTE hello\n"); json.dump(r, open(os.path.join(j["out"], "run.json"), "w")); yield r


def learn(d, agents=agent, **k): return L.Learn(d, agents, play=robot, checker=lambda f: dict(verdict="accepted", why=[], notes=[]), say=lambda t: None, memory=MIND, shelf=REAL)


def main():
    MIND.remember("hand", "carry a mug to another table", "Mugs slip when the thumb is not behind them.", "lesson"); real = SH.P.digest(REAL.root); d = L.start(GOAL, dollars=3, shelf=REAL)
    x = learn(d, "desk").go(); say("desk: the job waits as a folder: %s" % x, x.startswith("open job") and os.path.exists(os.path.join(d, "jobs", "01_coordinator_world", "FORMAT.md")))
    steps = []
    for _ in range(60):      # everything is read anew from the disk after every single step: stopping anywhere costs nothing
        steps.append(learn(d).go(once=True))
        if steps[-1] == "done" or learn(d).s["stopped"] and steps[-1] not in ("world", "plan", "practice", "prove", "keep"): break
    s = learn(d).s; K = [a[0] for a in ASKED]; say("it went through every step, one at a time: %s" % " ".join(dict.fromkeys(steps)), s["step"] == "done" and {"world", "plan", "practice", "prove", "keep"} <= set(steps) | {"world"})
    say("an easier goal was refused, the right one taken", K.count("coordinator_world") == 2 and s["task"] == "mug-to-the-other-table" and "unchanged" in SEEN[1]); say("a plan that misses the goal was refused, with the reason", K.count("coordinator_plan") == 2 and "no stage checks what the goal needs" in SEEN[3])
    F = [j for j in s["jobs"] if j["kind"] == "fix"]; say("the faults went out in this order: %s" % [(j["owner"], j["skill"]) for j in F], [(j["owner"], j["skill"]) for j in F] == [("hand", "take"), ("hand", "put-down"), ("hand", "put-down")]); say("the lost mug came with the moment before the grip, not before the walk", F[0]["stage"] == 0 and F[0]["during"] == 1 and F[0]["moment"]["file"].endswith("stage1.bin"))
    say("the person's words stand unchanged in every brief", all(GOAL in t for t in SEEN)); say("every brief holds what is remembered", all(B.HEAD in t for t in SEEN) and "thumb is not behind" in SEEN[0]); say("a later brief holds what was measured before", "First fault" in SEEN[-1])
    say("parts use the small model, the coordinator the big one", all((m == L.PART) == (k == "hand_fix") for k, m in ASKED)); say("money: %.2f $ for %d jobs" % (s["spent"], len(ASKED)), abs(s["spent"] - .1 * len(ASKED)) < 1e-6)
    say("proof only at places nobody practised at", s["proof"]["passed"] == 5 and all(100 <= r["place"] < 1000 for r in s["runs"] if r["what"] == "check")); say("three practice places with the final skills first", len({r["place"] for r in s["runs"] if r["ok"] and r["what"] == "practice" and r["versions"] == s["versions"]}) == 3)
    say("the new skill is on the shelf, with proof and owner", REAL.card("put-down")["owner"] == "hand" and "5 of 5" in REAL.card("put-down")["tested"]); say("the changed old one is only a draft: %s stays in use" % REAL.stable("take"), REAL.stable("take") == "001" and REAL.book("take")["status"]["002"] == "draft"); k = json.load(open(os.path.join(L.PLANS, "mug-to-the-other-table.json"))); say("the plan names the exact versions: %s" % k["versions"], k["versions"] == {"take": "002", "go": "001", "put-down": "001"})
    E = MIND.all(); say("measured by the harness: %d, believed: %d" % (sum(e["truth"] == "proven" for e in E), sum(e["truth"] != "proven" for e in E)), sum(e["truth"] == "proven" for e in E) == len(s["runs"])); say("no old moments are left lying about", not any(f.endswith(".bin") for _, _, F in os.walk(os.path.join(d, "runs")) for f in F))

    # the same goal a second time
    n, r = len(ASKED), len(RUNS); d2 = L.start(GOAL, shelf=REAL); x = learn(d2).go(); s2 = learn(d2).s; say("a known goal: %s, %d agents asked, %d run" % (x, len(ASKED) - n, len(RUNS) - r), x == "done" and d2 != d and len(ASKED) == n and len(RUNS) == r + 1 and RUNS[-1][1] == k["versions"])
    # when the known plan fails, learning takes over
    global robot; whole = robot
    def slips(jobs):
        for j in jobs: yield next(whole([j | dict(versions=dict(j["versions"], take="001"))]))
    robot = slips; d3 = L.start(GOAL, shelf=REAL, dollars=.0); x = learn(d3).go(); s3 = learn(d3).s; say("the known plan fails: it goes to the hand; without money it stops there: %s" % x[:40], s3["jobs"][-1]["owner"] == "hand" and "money is used up" in x and not s3.get("known")); robot = whole
    L.start(GOAL, dollars=2., shelf=REAL); x = learn(d3).go(); say("with more money the same folder goes on: %s" % x[:60], learn(d3).s["dollars"] == 2. and learn(d3).s["spent"] > 0)

    f = os.path.join(D, "calls.txt"); open(f, "w").write("## stage 1, a\n" + "   0.0 s  where() -> 1\n" * 9 + "   0.1 s  NOTE old\n\n## stage 2, b\n" + "".join("   1.%d s  reach(1) -> %d\n" % (i, i) for i in range(8)) + "   2.0 s  NOTE mine\n"); t = L.calls(f, 1); say("the record of a run is short and begins at the stage", "NOTE mine" in t and "old" not in t and "6 more" in t and "-> 0" in t and "-> 7" in t and "old" in L.calls(f))
    say("a part reads what its check means", "nearest spot" in L.means([dict(fact="robot_near", to="other")]) and all("What the referee measures" in t for t in SEEN if "# My stage" in t)); say("writing a new skill is not counted as a repair", [j.get("first") for j in F] == [False, True, False])
    shutil.copytree(SH.SHELF.root, os.path.join(D, "fresh"), ignore=shutil.ignore_patterns("__pycache__")); FRESH = SH.Shelf(os.path.join(D, "fresh")); ASKED.clear(); d6 = L.start("Take the mug and put it on the other table.", dollars=9, shelf=FRESH, name="one-repair", fixes=1); x = learn(d6).go(); J = [j["skill"] for j in learn(d6).s["jobs"] if j["kind"] == "fix"]; say("with one repair a new skill is still written, then it ends: %s, %s" % (J, x[:32]), J == ["take", "put-down"] and "1 repairs were not enough" in x)
    # stopped while an agent worked
    d5 = L.start("Take the mug and put it on the other table.", dollars=9, shelf=REAL, name="interrupted")
    def dies(f, m, usd): raise KeyboardInterrupt
    try: learn(d5, dies).go()
    except KeyboardInterrupt: pass
    a = learn(d5).s["spent"]; learn(d5).go(); b = learn(d5).s["spent"]; say("an interrupted agent is counted with the most it could cost: %.2f then %.2f" % (a, b), a == 0 and b >= L.JOB["coordinator"]); ASKED.clear()

    # a part that says it is not its fault, and one that never manages
    ASKED.clear(); d4 = L.start("Take the mug and put it on the other table.", dollars=9, shelf=REAL, name="stubborn")
    def stubborn(f, m, usd):
        ASKED.append(os.path.basename(f)[3:]); SEEN.append(open(os.path.join(f, "BRIEF.md")).read())
        if "plan" in f.rsplit("_", 1)[1]: write(f, plan=GOOD if "put-down" not in REAL.names() else dict(stages=GOOD["stages"]), thought="x")
        else: fix(f, None, not_mine="the legs shake") if len(ASKED) < 3 else fix(f, "\n# %d\n" % len(ASKED), "take.py")
    robot = slips; x = learn(d4, stubborn).go(); robot = whole; s4 = learn(d4).s; say("an existing world for the goal is found: %s" % s4["task"], s4["task"] == "from-table-to-table"); say("not my fault: the coordinator hears it", ASKED[2] == "coordinator_plan" and any("the legs shake" in t for t in SEEN)); say("twice in vain: the coordinator looks again: %s" % " ".join(ASKED[:8]), "worked on this 2 times" in "".join(SEEN)); say("and it ends: %s" % x[:70], "repairs were not enough" in x)
    try: L.start("Dance.", name="stubborn"); say("a folder of another goal is not used", False)
    except ValueError: say("a folder of another goal is not used", True)
    say("nothing touched the real shelf, plans or memory", real != SH.P.digest(REAL.root) and not os.path.exists(os.path.join(P.ROOT, "homes", "plans", "mug-to-the-other-table.json"))); shutil.rmtree(D, ignore_errors=True); print("%d wrong" % len(BAD)); return len(BAD)


if __name__ == "__main__": sys.exit(bool(main()))
