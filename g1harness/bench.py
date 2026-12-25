"""Runs chosen skill versions on the G1 in the simulator and brings back, for every room: right or not (true physics) and a failure report (own senses only).
As a program it runs inside the sandbox's Python:   python bench.py ORDER.json RESULT.json"""
import os, sys, json, glob, shutil, tempfile, subprocess, hashlib, fcntl
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from g1harness import SANDBOX, ROOT

ROOMS = {"pick up": ("beside",), "set down": ("gate", "gate_low")}       # start moments per step: hand beside the part / part in the hand at the rack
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
    F = [f for d in ((folder,) if folder else ROOMS[step]) for f in sorted(glob.glob(os.path.join(SANDBOX, "teach", "out", "restack", "explore", d, "*.pkl")))]
    if step == "set down" and not folder: F = [f for f in F if not os.path.basename(f).startswith("filter_")] + rooms("pick up", 10)      # the stored filters hang in an old grip: the filter starts beside my hand and I pick it up first
    return [f for f in F if (not parts or os.path.basename(f).split("_")[0] in parts)][:take]


def run(lib, step, versions, files, workers=5, shake=0, inside=False):
    """inside: also what really happened to the part, and a picture strip of failures (for finding causes, never for the running skill).  Runs already made are not made again.
    shake: the same rooms with other sensor noise (0: exactly as stored, which always ends the same way).
    versions: list of {skill: version}; every one runs in the same rooms.  Returns one list of results per entry"""
    O = [dict(step=step, moment=f, shake=shake, inside=inside, skill=compose(lib, v), body=lib.path("arm-motion", v.get("arm-motion")), versions={n: v.get(n) or lib.stable(n) for n in lib.names()}) for v in versions for f in files]
    from .library import digest
    cache = os.path.join(ROOT, "runs", "cache"); os.makedirs(cache, exist_ok=True); me = digest(os.path.join(ROOT, "g1harness")); usual = os.path.join(ROOT, "memory", "usual.json"); me += hashlib.sha256(open(usual, "rb").read()).hexdigest() if os.path.exists(usual) else ""; print_ = {p: digest(p) for p in {o["skill"] for o in O} | {o["body"] for o in O}}
    for o in O: o["key"] = os.path.join(cache, hashlib.sha256(json.dumps([me, print_[o["skill"]], print_[o["body"]], o["moment"], o["step"], shake, inside]).encode()).hexdigest() + ".json")
    todo = list({o["key"]: o for o in O if not os.path.exists(o["key"])}.values()); lock = open(os.path.join(ROOT, "runs", "lock"), "w")
    d = tempfile.mkdtemp(prefix="bench_", dir=_tmp()); a, b = os.path.join(d, "order.json"), os.path.join(d, "result.json"); json.dump(dict(jobs=todo, workers=min(5, workers)), open(a, "w"))
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)                                 # one batch at a time on this computer
        r = None if not todo else subprocess.run([os.path.join(SANDBOX, ".venv", "bin", "python"), os.path.abspath(__file__), a, b], cwd=SANDBOX, env=dict(os.environ, PYTHONPATH=SANDBOX + ":" + ROOT, OMP_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1"), capture_output=True, text=True)
        if todo and not os.path.exists(b): raise RuntimeError("the bench stopped: " + r.stderr[-1500:])
        for o, x in zip(todo, json.load(open(b)) if todo else []): json.dump(x, open(o["key"] + ".tmp", "w")); os.replace(o["key"] + ".tmp", o["key"])
        R = [dict(json.load(open(o["key"])), shake=shake) for o in O]
    finally:
        lock.close(); shutil.rmtree(d, ignore_errors=True)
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
        "pick and place": PRE + """import grasp, see, putdown, setdown, math
n, sl = bot.memory['part'], bot.memory['slot']; h = sl // 3; r = grasp.pick(bot, n, tries=4, start=True)
if not r[0]: raise RuntimeError('pick up: ' + str(r[1])[:200])
for _ in range(3):
    off, _w = grasp.walk_up(bot, [see.COLS[sl % 3], putdown.AIM_Y[h], see.TOP[h]], h, putdown.RIGHT, -1)
    if off < .11: break
out = setdown.main(bot)""",
        "pick up": PRE + "import grasp\n_r = grasp.pick(bot, bot.memory['part'], tries=4, start=True)\nout = _r\nif not _r[0]: raise RuntimeError('pick up: ' + str(_r[1])[:200])"}


class Truth(list):
    """the robot's own trace, and behind every move what the part really did meanwhile"""
    def __init__(self, w, i, place): self.w, self.i, self.p, self.S, self.Q = w, i, place, [], []
    def sample(self):
        import numpy as np
        d = self.w.d; q = d.xpos[self.i]; self.S.append((1000 * (q[0] - self.p[0]), 1000 * (q[1] + self.p[1]), 1000 * (q[2] - self.p[2]), float(np.degrees(np.arccos(min(1, max(-1, d.xmat[self.i][8]))))))); self.Q.append(d.qpos.copy())
    def append(self, s):
        if self.S and not s.startswith("          ") and "sense()" not in s and "capture(" not in s:
            a, b = self.S[0], self.S[-1]; s += "   || part really: %+.0f %+.0f mm beside, %.0f mm above its place, leaning %.0f deg (most %.0f); moved %.0f mm sideways in this step" % (*b, max(x[3] for x in self.S), ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5); self.S = self.S[-1:]
        super().append(s)
    def strip(self, file, back=16., n=12):
        import mujoco, numpy as np, cv2
        Q = self.Q[-int(back / .1):]; m = self.w.m; d = mujoco.MjData(m); r = mujoco.Renderer(m, 260, 340); c = mujoco.MjvCamera(); c.lookat[:] = [self.p[0], -self.p[1], self.p[2] + .05]; c.distance, c.azimuth, c.elevation = .75, -60, -12; T = []
        for k in np.linspace(0, len(Q) - 1, n).astype(int): d.qpos[:] = Q[k]; mujoco.mj_forward(m, d); r.update_scene(d, c); im = r.render()[:, :, ::-1].copy(); cv2.putText(im, "%.1f s before the end" % ((len(Q) - 1 - k) * .1), (6, 16), cv2.FONT_HERSHEY_SIMPLEX, .45, (255, 255, 255), 1, cv2.LINE_AA); T.append(im)
        r.close(); os.makedirs(os.path.dirname(file), exist_ok=True); cv2.imwrite(file, np.vstack([np.hstack(T[i:i + 4]) for i in range(0, n, 4)]))


def room(o):
    overlay(o["body"])
    import copy, pickle, numpy as np
    from teach.restack import robot as B
    from teach.restack.arms import Hands
    from teach.restack.moments_names import N
    from teach.restack.explore import body as E
    from g1harness.body.recorder import Recorder
    from g1harness.report import make
    from g1harness.events import Usual
    step = o["step"]; s = pickle.load(open(o["moment"], "rb")); act = "pick and place" if step == "set down" and os.path.basename(os.path.dirname(o["moment"])) == "beside" else step; w = Hands(); w.reset(s["seed"], "bench", publish=False); bot = B.Bot(w, "bench"); mem = B.restore(w, copy.deepcopy(s)); bot._t0 = w.steps * B.DT
    if o["shake"]: w.rng = np.random.default_rng([int(s["seed"]), 1000 + o["shake"]])
    start = w.steps; w.limit = w.steps + int(dict([("set down", 150), ("pick up", 240)]).get(act, 330) / B.DT); bot.note = lambda t: None
    if act == "set down": mem = dict(held=mem["held"])
    f = os.path.join(ROOT, "memory", "grip_tries.jsonl"); mem = dict(mem, part=s["part"], slot=s["slot"], _lessons=[json.loads(l) for l in open(f)] if os.path.exists(f) else [])
    rec = Recorder(bot); k = E.Skill(o["skill"], mem); trace = []
    if o["inside"]:
        from teach.restack import room as RM
        trace = Truth(w, w.pid[N.index(s["part"])], RM.place(s["slot"])); tick = w.tick
        def look():
            tick()
            if w.steps % 5 == 0: trace.sample()
        w.tick = look
    try: r = k.do(CODE[act], bot, trace, wall=600)
    finally: k.close()
    now, ev = rec.now(), rec.events(start * B.DT); rec.close()
    if o["step"] == "set down": v = E.verdict(w, s)
    else:                                                                # picked up: 3 s later the part still hangs in the hand, clear of the shelf it stood on
        i = w.pid[N.index(s["part"])]; low = float(s["q"][w.pqa[N.index(s["part"])] + 2])
        try: w.run(3.)
        except RuntimeError: pass
        near = float(((w.d.xpos[i] - w.hand("right", w.d)[0]) ** 2).sum() ** .5); good = near < .2 and not w.fell and not r["error"]; v = dict(right=bool(good), why="right" if good else "fell" if w.fell else "not in my hand")
    pic = None
    if o["inside"] and not v["right"]: pic = o["key"][:-5] + ".jpg"; trace.strip(pic)
    say = {"right": "it worked", "tipped": "the part fell over", "leaning": "the part does not stand straight", "off": "the part stands beside its place", "dropped": "the part fell down", "held": "the part is still in my hand", "touching": "my hand still touches the part"}.get(v["why"], v["why"])
    if r["error"]: say += "; my code stopped: " + r["error"].strip().split("\n")[-1][:200]
    u = os.path.join(ROOT, "memory", "usual.json"); u = json.load(open(u)).get(o["step"]) if os.path.exists(u) else None
    rep = make("restack the rack", o["step"], v["right"], say, ev, now, Usual(u), where=dict(part=s["part"], shelf="lower" if s["slot"] < 3 else "upper", room=int(s["seed"])), skill_versions=o["versions"])
    return dict(part=s["part"], room=int(s["seed"]), shelf=int(s["slot"] // 3), right=v["right"], why=v["why"], samples=len(ev), report=json.loads(rep.json()), trace=list(trace)[-60:], where={k: v.get(k) for k in ("x", "y", "z")}, picture=pic)


if __name__ == "__main__":
    from multiprocessing import get_context
    O = json.load(open(sys.argv[1]))
    with get_context("spawn").Pool(O["workers"], maxtasksperchild=1) as P: A = P.map(room, O["jobs"], 1)
    json.dump(A, open(sys.argv[2] + ".tmp", "w")); os.replace(sys.argv[2] + ".tmp", sys.argv[2])
