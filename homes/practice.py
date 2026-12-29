"""Practice with a true and complete record.  The agent's order ./try comes in through homes/try_take.py; this is what stands behind it.
- a folder for every try: every call with its time and full answer, what the robot saw, its joints, the moments to go on from, the referee's facts
- the skill always runs from the frozen copy of its version
- the same 16 places for every version; a result is used again when code, body, place and noise are the same and this code has shown that it repeats exactly
- going on from a moment of an earlier try (homes/moment.py): the skill starts anew and gets the recorded answers, without simulation, until it has asked everything it had asked by then; from there it moves the real simulated body
- places: 1 to 99 practice, 100 to 999 checks drawn by the harness, 1000 and up and the exam things: exam (homes/table.py)
Ideas: a record per call and results by code fingerprint from ASPIRE (src/cap_harness/artifacts.py, .claude/skills/evosearch/scripts/evosearch_eval.py), counts of where runs end from RAX (agent_skills/method/prioritize-by-funnel), both Apache-2.0; written anew, no code copied.  Moments and answers from the record: own."""
import ast, base64, collections, contextlib, fcntl, hashlib, json, os, re, shutil, time, zipfile
from . import fan, table as T, turn
HERE = os.path.dirname(os.path.abspath(__file__)); EVERY = 50      # steps between two saved moments: 1 s
SEALS = os.path.join(HERE, "out", "moments.sha1")      # which saved moments are truly ours: loading one runs what is in it, and the agent can write in the folder where they lie
GIVEN = {("soap-5", 3), ("potato-11", 10), ("apple-20", 11), ("soap-22", 11), ("bigroll-23", 11), ("spray-14", 16), ("papertowel-16", 16), ("soap-22", 18), ("pepper-25", 19)}      # old tries of "hold" that a fault of the world spoiled


# ---------------------------------------------------------------- the record
def pack(o, arrays, name=None):
    """anything a sense can answer -> JSON, exactly; arrays go into `arrays`"""
    import numpy as np
    if type(o) in (bool, int, float, str, type(None)): return o
    if type(o) is list: return [pack(x, arrays) for x in o]
    if type(o) is dict and all(type(k) is str and k[:1] != "$" for k in o): return {k: pack(v, arrays, k) for k, v in o.items()}
    if type(o) is np.ndarray and o.dtype != object: n = name if name and name not in arrays else "a%d" % len(arrays); arrays[n] = o; return {"$array": n}
    if type(o) is tuple: return {"$tuple": [pack(x, arrays) for x in o]}
    if type(o) is dict: return {"$dict": [[pack(k, arrays), pack(v, arrays)] for k, v in o.items()]}
    if isinstance(o, np.generic) and o.dtype != object: return {"$number": [o.dtype.str, base64.b64encode(o.tobytes()).decode()]}
    return {"$unknown": repr(o)[:300]}      # nobody can go on past such an answer.  No pickles here: the agent can write in this folder


def unpack(o, arrays):
    if type(o) is list: return [unpack(x, arrays) for x in o]
    if type(o) is dict:
        if "$array" in o: return arrays[o["$array"]]
        if "$tuple" in o: return tuple(unpack(x, arrays) for x in o["$tuple"])
        if "$dict" in o: return {unpack(k, arrays): unpack(v, arrays) for k, v in o["$dict"]}
        if "$number" in o: import numpy as np; return np.frombuffer(base64.b64decode(o["$number"][1]), o["$number"][0])[0]
        if "$unknown" in o: raise Gone("going on is not possible: the record does not hold " + o["$unknown"])
        return {k: unpack(v, arrays) for k, v in o.items()}
    return o


def store(file, arrays):
    import numpy as np
    with zipfile.ZipFile(file, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for n, a in arrays.items():
            with z.open(n + ".npy", "w", force_zip64=True) as f: np.lib.format.write_array(f, a, allow_pickle=False)


class Gone(RuntimeError): pass


class Book:
    """writes every call down while the skill runs.  old: the folder of an earlier try whose first `upto` calls are answered from the record"""
    def __init__(self, folder, old=None, upto=0):
        self.dir = folder; self.n = 0; self.said = ""; self.off = None; self.saved = -10 ** 9; self.moments = []; self.old = []; self.from_ = old
        for x in ("seen", "moments"): os.makedirs(os.path.join(folder, x), exist_ok=True)
        if old and upto:
            for l in open(os.path.join(old, "calls.jsonl")):
                e = json.loads(l)
                if "f" in e: self.old.append(e)
                if len(self.old) == upto: break
            if len(self.old) < upto: raise ValueError("the record of that try is incomplete")
            self.moments = [m | dict(file=self.rel(m["file"])) for m in json.load(open(os.path.join(old, "moments.json"))) if m["call"] <= upto]
        self.file = open(os.path.join(folder, "calls.jsonl"), "w")

    def rel(self, f): return os.path.relpath(os.path.join(self.from_, f), self.dir)
    def time(self, bot): return self.old[self.n]["t"] if self.n < len(self.old) else bot._t()
    def write(self, e): self.file.write(json.dumps(e) + "\n"); self.file.flush()
    def note(self, bot, text): self.write(dict(t=round(self.time(bot), 2), note=text[:20000]))

    def call(self, bot, f, a, k):
        import numpy as np
        if self.off: raise Gone(self.off)
        n = self.n
        if n < len(self.old):
            e = self.old[n]
            if json.dumps([f, a, k]) != json.dumps([e["f"], e["a"], e["k"]]):
                self.off = "going on is not possible: call %d (at %.1f s) is now %s, in the recorded try it was %s" % (n, e["t"], _short(f, a, k), _short(e["f"], e["a"], e["k"])); raise Gone(self.off)
            self.n += 1; X = {}
            if "file" in e:
                p = os.path.join(self.from_, e["file"]); e = e | dict(file=self.rel(e["file"]))
                if not os.path.exists(p): self.off = "going on is not possible: the pictures of that old try have been cleared away"; raise Gone(self.off)
                with np.load(p) as z: X = {q: z[q] for q in z.files}
            self.write(e)
            if "error" in e: raise type(e["error"][0], (Exception,), {})(e["error"][1])
            return unpack(e["r"], X)
        w = bot._w; s = w.steps; name = str(a[0] if a else k.get("name", ""))[:60] if f == "moment" else None
        if name is not None or s - self.saved >= EVERY: self.keep(w, n, bot._t(), name, (a[1] if len(a) > 1 else k.get("kept")) if name is not None else None)
        self.n += 1; e = dict(n=n, t=round(bot._t(), 2), f=f, a=a, k=k); c = time.perf_counter()
        try: r = getattr(bot, f)(*a, **k)
        except BaseException as x: self.write(e | dict(error=[type(x).__name__, str(x)[:2000]], lasted=round((w.steps - s) * .02, 2))); raise
        X = {}; e["r"] = pack(r, X)
        if X:
            q = "seen/%05d_%s" % (n, str(a[0]) if f == "camera" and a else f); q = re.sub(r"[^\w/]", "_", q); store(os.path.join(self.dir, q + ".npz"), X); e["file"] = q + ".npz"
            if "picture" in X: import cv2; cv2.imwrite(os.path.join(self.dir, q + ".jpg"), X["picture"][..., ::-1])
        self.write(e | dict(lasted=round((w.steps - s) * .02, 2), real_ms=round((time.perf_counter() - c) * 1e3, 1))); return r

    def keep(self, w, n, t, name, kept):
        from . import moment
        f = "moments/%05d.bin" % n; b = moment.save(w); open(os.path.join(self.dir, f), "wb").write(b); open(SEALS, "a").write(hashlib.sha1(b).hexdigest() + "\n"); self.saved = w.steps; self.moments.append(dict(call=n, t=round(t, 2), name=name, kept=kept, file=f)); json.dump(self.moments, open(os.path.join(self.dir, "moments.json"), "w"))


def _short(f, a, k): x = "%s(%s)" % (f, ", ".join([json.dumps(v) for v in a] + ["%s=%s" % (q, json.dumps(v)) for q, v in k.items()])); return x if len(x) < 160 else x[:157] + "..."


# ---------------------------------------------------------------- one try, inside the robot's process
def one(job):
    """job: dict(folder of the frozen skill, thing, label, noise, out: folder of the try, start: (old folder, moment) or None)"""
    import cv2, numpy as np
    from . import taking as K
    from teach.rax_pick.env import HANDJ
    with turn.slot(job["label"]):
        t = time.time(); out = job["out"]; call = start = None
        try:
            T.refuse("table-" + job["thing"]); old, upto = None, 0
            if job.get("start"):
                past, m = job["start"]; start = open(os.path.join(past, m["file"]), "rb").read(); assert hashlib.sha1(start).hexdigest() in open(SEALS).read().split(), "this moment was changed after it was saved"; direct = m["name"] is not None and _has(job["folder"], "go_on")
                if direct: call = "import json; take.go_on(bot, %r, json.loads(%r))" % (m["name"], json.dumps(m["kept"]))
                else: old, upto = past, m["call"]
            book = Book(out, old, upto)
            r = K.one(job["folder"], "table-" + job["thing"], job["label"], "strip", noise=job["noise"], book=book, start=start, call=call)
        except Exception as x: return lost(job, "%s: %s" % (type(x).__name__, str(x)[:300]))
        book.file.close(); open(os.path.join(out, "calls.txt"), "w").write("\n".join(r["trace"]) + "\n")
        if book.said: open(os.path.join(out, "prints.txt"), "w").write(book.said)
        cv2.imwrite(os.path.join(out, "pictures.jpg"), r["strip"][..., ::-1]); Q, A, F = r.pop("reel"), r.pop("acts"), r.pop("referee"); r.pop("strip"); n = min(len(Q), len(A)); at = r.pop("at")
        store(os.path.join(out, "motion.npz"), dict(seconds=np.round((np.arange(n) + 1) * .04 - r["t0"] * .02, 2), joint_names=np.array(K.JB.JOINTS), joints=Q[:n, at["body"]], ordered=A[:n, :29], finger_names=np.array(HANDJ), fingers=Q[:n, at["hand"]], fingers_ordered=A[:n, 29:43], felt_left_right=A[:n, 43:45], lean_deg=A[:n, 45], my_place_and_turn=Q[:n, :7], thing_seconds=np.round(F[:, 0] - r["t0"] * .02, 2), thing_place=F[:, 4:7], thing_touched=F[:, 7] > 0))
        r.update(fingerprint=hashlib.sha1(Q.tobytes() + "\n".join(r["trace"]).encode()).hexdigest()[:16], off=book.off, how=None if not job.get("start") else "go_on" if call else "record", broke=False, wall=round(time.time() - t, 1), calls=book.n, moments=[[m["t"], m["name"]] for m in book.moments])
        json.dump({k: v for k, v in r.items() if k != "trace"} | {k: job[k] for k in ("thing", "noise", "version", "code", "body")}, open(os.path.join(out, "try.json"), "w"), indent=1); return r | dict(job=job)


def _has(folder, name): return any(isinstance(x, ast.FunctionDef) and x.name == name for x in ast.parse(open(os.path.join(folder, "take.py")).read()).body)
def lost(job, why): return dict(world="table-" + job["thing"], ok=False, why=fan.BROKE + why, seconds=0., error=None, trace=[], events=[], broke=True, off=None, job=job)


# ---------------------------------------------------------------- versions and results
def digest(folder):
    h = hashlib.sha1()
    for d, D, N in sorted(os.walk(folder)):
        D[:] = [x for x in D if x != "__pycache__"]
        for n in sorted(N): h.update(os.path.relpath(os.path.join(d, n), folder).encode() + b"\0" + open(os.path.join(d, n), "rb").read() + b"\0")
    return h.hexdigest()[:16]


def body():
    """fingerprint of everything between the skill and the physics: with another body an old result says nothing"""
    import mujoco, numpy
    from journey import ROOT, SANDBOX; F = [os.path.join(HERE, x + ".py") for x in ("robot", "serve", "sight", "touch", "joints", "go", "table", "taking", "world", "motion")] + [os.path.join(ROOT, x) for x in ("journey/body.py", "alone/robot.py", "alone/serve.py")] + [os.path.join(SANDBOX, "teach", x) for x in ("sonic.py", "pm_tracker.py", "restack/worker.py", "restack/gait.py", "rax_pick/env.py", "restack/explore/workspace/front.py")]
    return hashlib.sha1(b"".join(open(f, "rb").read() for f in F if os.path.exists(f)) + ("%s %s onnx" % (mujoco.__version__, numpy.__version__)).encode()).hexdigest()[:16]


class Practice:
    def __init__(self, name="hold", home=HERE): self.name = name; self.dir = os.path.join(home, name); self.versions = os.path.join(home, name + "_versions"); self.tries = os.path.join(self.dir, "tries"); self.file = os.path.join(self.dir, "tries.json"); [os.makedirs(d, exist_ok=True) for d in (self.versions, self.tries)]

    @contextlib.contextmanager
    def alone(self):
        with open(os.path.join(self.dir, ".tries.lock"), "w") as f: fcntl.flock(f, fcntl.LOCK_EX); yield
    def all(self): return json.load(open(self.file)) if os.path.exists(self.file) else []
    def add(self, e):
        with self.alone(): L = self.all() + [e]; json.dump(L, open(self.file + ".new", "w"), indent=1); os.replace(self.file + ".new", self.file)
    def used(self): return sum(self.name != "hold" or x["version"] != 14 and (x["world"][6:], x["version"]) not in GIVEN for x in self.all())

    def freeze(self):
        """the number of the skill as it is now; unchanged code keeps its number"""
        with self.alone():
            c = digest(os.path.join(self.dir, "skill")); D = sorted((x for x in os.listdir(self.versions) if x.isdigit()), key=int)
            for v in D[::-1]:
                if digest(os.path.join(self.versions, v)) == c: return v, c
            v = "%03d" % (int(D[-1]) + 1 if D else 1); shutil.copytree(os.path.join(self.dir, "skill"), os.path.join(self.versions, v), ignore=shutil.ignore_patterns("__pycache__")); return v, digest(os.path.join(self.versions, v))
    def version(self, v):
        v = "%03d" % int(v); d = os.path.join(self.versions, v)
        if not os.path.isdir(d): raise ValueError("there is no version " + v)
        return v, digest(d)

    def number(self, again=False):
        """a fresh folder.  again: for tries that went on from a moment"""
        with self.alone():
            D = [int(x.lstrip("r")) for x in os.listdir(self.tries) if x.startswith("r") == again and x.lstrip("r").isdigit()]; n = max(D + [0 if again else len(self.all())]) + 1; n = ("r%d" if again else "%04d") % n; os.makedirs(os.path.join(self.tries, n)); return n

    def same(self, code, body, thing=None, noise=None): return [x for x in self.all() if x.get("code") == code and x.get("body") == body and (thing is None or (x["world"][6:], x["noise"]) == (thing, noise))]
    def steady(self, code, body):
        """has this code shown that it repeats exactly?  True, False, or None: not known yet"""
        G = collections.defaultdict(list); [G[x["world"], x["noise"]].append(x["fingerprint"]) for x in self.same(code, body)]
        return False if any(len(set(v)) > 1 for v in G.values()) else True if any(len(v) > 1 for v in G.values()) else None

    def job(self, version, code, body, thing, noise, start=None):
        n = self.number(bool(start)); return {"folder": os.path.join(self.versions, version), "thing": thing, "noise": noise, "version": version, "code": code, "body": body, "out": os.path.join(self.tries, n), "try": n, "start": start, "label": "%s: %s %s: %s the %s (version %s)" % (self.name.capitalize(), "again" if start else "try", n, "go on with" if start else "take", thing, version)}

    def run(self, plan, again=False, most=10 ** 9, tell=lambda i, r: None):
        """plan: [(version, code, thing, noise)] -> results in that order.  tell(i, result) comes in that order too, each as soon as all before it are known"""
        b = body(); R = {}; told = 0; old = {}
        if not again:
            for v, c in sorted({p[:2] for p in plan}):
                I = [i for i, p in enumerate(plan) if p[0] == v and self.same(c, b, *p[2:])]; s = self.steady(c, b)
                if s is False: continue
                old |= {i: self.same(c, b, *plan[i][2:])[-1] for i in (I if s else I[1:])}      # not known yet: the first one runs again and shows it
        todo = [i for i in range(len(plan)) if i not in old]; F = None

        def tell_ready():
            nonlocal told
            while told < len(plan):
                i = told; v, c = plan[i][:2]
                if i in R: tell(i, R[i])
                elif i in old and (again or self.steady(c, b)): R[i] = old[i] | dict(known=True, trace=[]); tell(i, R[i])
                else: return
                told += 1
        try:
            while todo:
                todo = todo[:max(0, most - self.used())]; jobs = [self.job(*plan[i][:2], b, *plan[i][2:]) | dict(i=i) for i in todo]
                if not jobs: break
                F = F or fan.Fan(min(len(jobs), turn.SLOTS))
                tell_ready()
                for r in F.run(jobs, one, lost):
                    j = r["job"]; R[j["i"]] = r
                    if r["broke"]: shutil.rmtree(j["out"], ignore_errors=True)
                    else: self.add({k: r[k] for k in ("world", "ok", "why", "seconds", "held_2s", "held_8s", "held_for", "fingerprint", "events")} | {"version": int(j["version"]), "at": time.time(), "try": j["try"], "code": j["code"], "body": b, "noise": j["noise"], "fell": r["fell"], "error": (r["error"] or "")[-500:]})
                    tell_ready()
                todo = [i for i in old if i not in R and not self.steady(plan[i][1], b)]      # it did not repeat: nothing old counts, all of it runs
                for i in todo: old.pop(i)
            tell_ready()
        finally:
            if F: F.close()
            self.tidy()
        return [R.get(i) for i in range(len(plan))]

    def go_on(self, n, when=None, version=None):
        """from the last moment of try n at or before `when` (seconds) or called `when`"""
        n = n if n.startswith("r") else "%04d" % int(n); old = os.path.join(self.tries, n)
        if not os.path.exists(os.path.join(old, "try.json")): raise ValueError("there is no record of try " + n)
        J = json.load(open(os.path.join(old, "try.json"))); M = json.load(open(os.path.join(old, "moments.json")))
        if when is None: return J, M, None
        try: s = float(when); C = [m for m in M if m["t"] <= s + 1e-6]
        except ValueError: C = [m for m in M if m["name"] == when]
        if not C: raise ValueError("try %s has no moment %s" % (n, when))
        m = C[-1]
        if J["body"] != body(): raise ValueError("my body has changed since try %s: its moments no longer fit" % n)
        if not os.path.exists(os.path.join(old, m["file"])): raise ValueError("the moments of try %s have been cleared away to make room" % n)
        v, c = version or self.freeze(); F = fan.Fan(1)
        try: r = next(iter(F.run([self.job(v, c, J["body"], J["thing"], J["noise"], (old, m))], one, lost)))
        finally: F.close()
        if r["broke"]: shutil.rmtree(r["job"]["out"], ignore_errors=True)
        return J, M, r | dict(m=m)

    def check(self, n, v, c):
        """places the harness draws; every check gets new ones"""
        import numpy as np
        f = os.path.join(HERE, "out", "checks", self.name + ".json"); os.makedirs(os.path.dirname(f), exist_ok=True); L = json.load(open(f)) if os.path.exists(f) else []; g = np.random.default_rng([100, len(L)]); G = []
        while len(G) < n: G += ["%s-%d" % (t, g.integers(100, 1000)) for t in g.permutation(T.PRACTICE)]
        b = body(); d = os.path.join(HERE, "out", "checks", "%s_%03d" % (self.name, len(L) + 1)); L.append(dict(version=v, code=c, body=b, at=time.time(), results=[])); json.dump(L, open(f, "w"), indent=1); F = fan.Fan(min(n, turn.SLOTS)); J = []
        for t in G[:n]: o = os.path.join(d, t); os.makedirs(o, exist_ok=True); J.append(dict(folder=os.path.join(self.versions, v), thing=t, noise=3, version=v, code=c, body=b, out=o, label="%s: check of version %s: take the %s" % (self.name.capitalize(), v, t)))
        try:
            for r in F.run(J, one, lost): L[-1]["results"].append({k: r.get(k) for k in ("world", "ok", "why", "seconds", "held_8s", "broke")}); json.dump(L, open(f, "w"), indent=1); yield r
        finally: F.close()

    def tidy(self, gb=float(os.environ.get("G1_TRIES_GB", 6))):
        """the heavy parts (answers of the cameras, moments) of the oldest tries go when all of them together need more room than this"""
        D = sorted((os.path.join(self.tries, x) for x in os.listdir(self.tries)), key=os.path.getmtime); heavy = {d: [os.path.join(d, s, f) for s in ("seen", "moments") if os.path.isdir(os.path.join(d, s)) for f in os.listdir(os.path.join(d, s)) if not f.endswith(".jpg")] for d in D}; size = {d: sum(os.path.getsize(f) for f in F) for d, F in heavy.items()}; all_ = sum(size.values())
        for d in D:
            if all_ <= gb * 1e9: break
            [os.remove(f) for f in heavy[d]]; all_ -= size[d]


# ---------------------------------------------------------------- facts over all tries
KINDS = ("taken", "lifted, then lost", "touched, never lifted", "knocked over or moved", "fell off the table", "never touched", "I fell")
def kind(why): return "taken" if why == "taken" else KINDS[1] if why.startswith("lifted it") else KINDS[6] if why == "I fell" else KINDS[5] if why.startswith("never") else KINDS[4] if "fell off" in why else KINDS[3] if "knocked" in why else KINDS[2]


def ends(L, by):
    """{by(x): counts}; the same code at the same place counts once"""
    seen = {}; [seen.__setitem__((x["version"], x["world"], x.get("noise", 3)), x) for x in L]; C = collections.OrderedDict()
    for x in seen.values(): C.setdefault(by(x), collections.Counter())[kind(x["why"])] += 1
    return C


def words(c): return ", ".join("%s %d" % (k, c[k]) for k in KINDS if c[k])
