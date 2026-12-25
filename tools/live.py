"""Shows in the live window (http://localhost:8792) what the agents of the newest round are trying, at real speed.
.venv python tools/live.py [minutes]          follows the round until it is finished
.venv python tools/live.py one MOMENT LABEL [SKILL=FOLDER ...]   plays one room"""
import os, sys, json, glob, time, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from g1harness import bench, SANDBOX
from g1harness.library import Library


def one(moment, label, versions):
    import copy, pickle, shutil
    L = Library(); folder = bench.compose(L, versions); bench.overlay(L.path("arm-motion", versions.get("arm-motion")))
    from teach.restack import robot as B
    from teach.restack.arms import Hands
    from teach.restack.show import say
    from teach.restack.explore import body as E
    from g1harness.body.recorder import Recorder
    from g1harness.events import Usual, as_dict
    s = pickle.load(open(moment, "rb")); w = Hands(); w.reset(s["seed"], "x", publish=False); bot = B.Bot(w, "live"); mem = B.restore(w, copy.deepcopy(s)); bot._t0 = w.steps * B.DT; w.limit = w.steps + 16000; bot.note = lambda t: None; long = os.path.basename(os.path.dirname(moment)) == "beside"; U = Usual(json.load(open(os.path.join(ROOT, "memory", "usual.json")))["set down"])
    f = os.path.join(ROOT, "memory", "grip_tries.jsonl"); mem = dict(mem if long else dict(held=mem["held"]), part=s["part"], slot=s["slot"], _lessons=[json.loads(l) for l in open(f)] if os.path.exists(f) else [])
    say(label, kind="see"); w.live = B.Live("restack", label, w.m.nq, seed=int(s["seed"])); rec = Recorder(bot); tick = w.tick; t0 = time.time(); n0 = w.steps; told = [0]
    def slow():
        tick()
        for e in rec.watch.events[told[0]:]:
            if U.strange(as_dict(e)) or not e.bad: say(e.text, False if e.bad else None, kind="note")
        told[0] = len(rec.watch.events); d = (w.steps - n0) * .02 - (time.time() - t0)
        if d > 0: time.sleep(d)
    w.tick = slow; k = E.Skill(folder, mem)
    try: k.do(bench.CODE["pick and place" if long else "set down"], bot, [], wall=600)
    finally: k.close(); shutil.rmtree(folder, ignore_errors=True)
    w.tick = tick; v = E.verdict(w, s); w.live = None; rec.close(); say("%s, room %d: %s" % (s["part"], s["seed"], "stands right" if v["right"] else v["why"]), v["right"], "result")


def play(moment, label, **v):
    subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "one", moment, label] + ["%s=%s" % x for x in v.items()], cwd=SANDBOX, env=dict(os.environ, PYTHONPATH=SANDBOX, OMP_NUM_THREADS="1"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)


def follow(minutes):
    begin = time.time(); shown = set(); i = 0; hard = [f for x in ("gear_55006", "shock_65000", "bracket_65006", "filter_130000") for f in bench.rooms("set down") if x in f]
    while time.time() - begin < 60 * minutes:
        D = [d for d in sorted(glob.glob(os.path.join(ROOT, "runs", "2*"))) if os.path.exists(os.path.join(d, "round.json")) and not os.path.exists(os.path.join(d, "result.json"))]
        r = json.load(open(os.path.join(D[-1], "round.json"))) if D else None; new = [t for t in sorted(glob.glob(os.path.join(D[-1], "tried_*", "[0-9]*")), key=os.path.getmtime) if t not in shown] if D else []
        name = lambda f: "%s, room %s" % tuple(os.path.basename(f)[:-4].split("_"))
        if new:                                                          # always the newest try; the room rotates so that you see different parts
            t = new[-1]; shown.update(new); o = os.path.basename(os.path.dirname(t))[6:]; j = r["jobs"][o]; T = json.load(open(os.path.join(D[-1], "tries_%s.json" % o)))[int(os.path.basename(t)) - 1]; F = [f for f in r["files"] if set(os.path.basename(f)[:-4].split("_")) & set(T["rooms"])]; f = F[i % len(F)]
            play(f, "The %s's try %d (%d of %d right, stable %d): %s" % (o, int(os.path.basename(t)), T["right"], T["of"], T["was"], name(f)), **{j["skill"]: t})
        else:
            F = [f for f in r["files"] if any(int(os.path.basename(f)[:-4].split("_")[1]) in j["rooms"] for j in r["jobs"].values())] if r and r["jobs"] else hard; f = F[i % len(F)]; play(f, "Difficult room, present skill: " + name(f))
        i += 1; time.sleep(2)


if __name__ == "__main__":
    if sys.argv[1:2] == ["one"]: one(sys.argv[2], sys.argv[3], dict(x.split("=", 1) for x in sys.argv[4:]))
    else: follow(float(sys.argv[1]) if len(sys.argv) > 1 else 60)
