"""Runs chosen skill versions on the G1 in the simulator and brings back, for every room: right or not (true physics) and a failure report (own senses only).
As a program it runs inside the sandbox's Python:   python bench.py ORDER.json RESULT.json"""
import os, sys, json, glob, shutil, tempfile, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from g1harness import SANDBOX, ROOT

ROOMS = {"pick up": "beside", "set down": "gate"}       # start moments per step: hand beside the part / part in the hand at the rack
BODY = {"teach.restack.arms": "arms.py", "teach.restack.robot": "robot.py"}


def compose(lib, versions):
    """one folder with the files of all skills that run in the closed process"""
    to = tempfile.mkdtemp(prefix="skill_", dir=_tmp())
    for n in ("see", "pick-up", "set-down"):
        d = lib.path(n, versions.get(n))
        for f in os.listdir(d):
            if f.endswith(".py"): shutil.copy(os.path.join(d, f), to)
    return to


def _tmp(): d = os.path.join(ROOT, "runs", "tmp"); os.makedirs(d, exist_ok=True); return d


def rooms(step, take=None, parts=None, folder=None):
    F = sorted(glob.glob(os.path.join(SANDBOX, "teach", "out", "restack", "explore", folder or ROOMS[step], "*.pkl")))
    return [f for f in F if (not parts or os.path.basename(f).split("_")[0] in parts)][:take]


def run(lib, step, versions, files, workers=5):
    """versions: list of {skill: version}; every one runs in the same rooms.  Returns one list of results per entry"""
    O = [dict(step=step, moment=f, skill=compose(lib, v), body=lib.path("arm-motion", v.get("arm-motion")), versions={n: v.get(n) or lib.stable(n) for n in lib.names()}) for v in versions for f in files]
    d = tempfile.mkdtemp(prefix="bench_", dir=_tmp()); a, b = os.path.join(d, "order.json"), os.path.join(d, "result.json"); json.dump(dict(jobs=O, workers=min(5, workers)), open(a, "w"))
    try:
        r = subprocess.run([os.path.join(SANDBOX, ".venv", "bin", "python"), os.path.abspath(__file__), a, b], cwd=SANDBOX, env=dict(os.environ, PYTHONPATH=SANDBOX + ":" + ROOT, OMP_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1"), capture_output=True, text=True)
        if not os.path.exists(b): raise RuntimeError("the bench stopped: " + r.stderr[-1500:])
        R = json.load(open(b))
    finally:
        shutil.rmtree(d, ignore_errors=True)
        for o in {o["skill"] for o in O}: shutil.rmtree(o, ignore_errors=True)
    return [R[i * len(files):(i + 1) * len(files)] for i in range(len(versions))]


# ------------------------------------------------------------------ below: inside the sandbox, one room
def overlay(folder):
    """take the arm code from the library instead of the sandbox"""
    import types, teach.restack as pack
    for name, f in BODY.items():
        src = os.path.join(folder, f); short = name.split(".")[-1]
        if not os.path.exists(src): continue
        m = types.ModuleType(name); m.__file__ = os.path.join(SANDBOX, "teach", "restack", f); m.__package__ = "teach.restack"; sys.modules[name] = m; setattr(pack, short, m); exec(compile(open(src).read(), src, "exec"), m.__dict__)


PRE = """
_L = bot.memory.pop('_lessons', [])
bot.recall = lambda about: [r for r in _L if r['about'] == about]
bot.remember = lambda *a, **k: None
"""
CODE = {"set down": PRE + "import setdown\nout = setdown.main(bot)",
        "pick up": PRE + "import grasp\n_r = grasp.pick(bot, bot.memory['part'], tries=4, start=True)\nout = _r\nif not _r[0]: raise RuntimeError('pick up: ' + str(_r[1])[:200])"}


def room(o):
    overlay(o["body"])
    import copy, pickle
    from teach.restack import robot as B
    from teach.restack.arms import Hands
    from teach.restack.moments_names import N
    from teach.restack.explore import body as E
    from g1harness.body.recorder import Recorder
    from g1harness.report import make
    from g1harness.events import Usual
    s = pickle.load(open(o["moment"], "rb")); w = Hands(); w.reset(s["seed"], "bench", publish=False); bot = B.Bot(w, "bench"); mem = B.restore(w, copy.deepcopy(s)); bot._t0 = w.steps * B.DT; start = w.steps; w.limit = w.steps + int((150 if o["step"] == "set down" else 240) / B.DT); bot.note = lambda t: None
    if o["step"] == "set down": mem = dict(held=mem["held"])
    f = os.path.join(ROOT, "memory", "grip_tries.jsonl"); mem = dict(mem, part=s["part"], slot=s["slot"], _lessons=[json.loads(l) for l in open(f)] if os.path.exists(f) else [])
    rec = Recorder(bot); k = E.Skill(o["skill"], mem); trace = []
    try: r = k.do(CODE[o["step"]], bot, trace)
    finally: k.close()
    now, ev = rec.now(), rec.events(start * B.DT); rec.close()
    if o["step"] == "set down": v = E.verdict(w, s)
    else:                                                                # picked up: 3 s later the part still hangs in the hand, clear of the shelf it stood on
        i = w.pid[N.index(s["part"])]; low = float(s["q"][w.pqa[N.index(s["part"])] + 2])
        try: w.run(3.)
        except RuntimeError: pass
        near = float(((w.d.xpos[i] - w.hand("right", w.d)[0]) ** 2).sum() ** .5); good = near < .2 and not w.fell and not r["error"]; v = dict(right=bool(good), why="right" if good else "fell" if w.fell else "not in my hand")
    say = {"right": "it worked", "tipped": "the part fell over", "leaning": "the part does not stand straight", "off": "the part stands beside its place", "dropped": "the part fell down", "held": "the part is still in my hand", "touching": "my hand still touches the part"}.get(v["why"], v["why"])
    if r["error"]: say += "; my code stopped: " + r["error"].strip().split("\n")[-1][:200]
    u = os.path.join(ROOT, "memory", "usual.json"); u = json.load(open(u)).get(o["step"]) if os.path.exists(u) else None
    rep = make("restack the rack", o["step"], v["right"], say, ev, now, Usual(u), where=dict(part=s["part"], shelf="lower" if s["slot"] < 3 else "upper", room=int(s["seed"])), skill_versions=o["versions"])
    return dict(part=s["part"], room=int(s["seed"]), shelf=int(s["slot"] // 3), right=v["right"], why=v["why"], samples=len(ev), report=json.loads(rep.json()), trace=trace[-60:])


if __name__ == "__main__":
    from multiprocessing import get_context
    O = json.load(open(sys.argv[1]))
    with get_context("spawn").Pool(O["workers"], maxtasksperchild=1) as P: A = P.map(room, O["jobs"], 1)
    json.dump(A, open(sys.argv[2] + ".tmp", "w")); os.replace(sys.argv[2] + ".tmp", sys.argv[2])
