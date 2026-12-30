"""The shelf: finished skills with their proof and limits, and the gate in front of it.  Nothing on it may get worse.

    from homes import shelf;  shelf.run(bot, "take", dict(ahead=1.0, left=0.1, up=0.9))  ->  dict(ok, why, measured)

homes/skills/NAME/skill.json is the version that counts (the format: homes/skills/README.md); versions/NNN/ holds the code of every version, versions/NNN.json its card, book.json what happened to them.
Every robot, place, noise and fingerprint comes from homes/practice.py, homes/table.py and homes/turn.py.
python -m homes.shelf [list | show NAME | versions NAME | links | add NAME FOLDER "what is new" | test NAME [PLACE ...] | gate NAME VERSION | back NAME [VERSION] | numbers]
Ideas: a change is accepted only when everything that depends on it still works, from WBC-Agent (arXiv 2612.32725, CC BY 4.0; there is no code of it); status by recorded runs from RAX (skill library format, Apache-2.0); the SKILL.md format is the open one that Unitree's RobotSkills (Apache-2.0) uses too.  Written anew, no code copied."""
import ast, contextlib, fcntl, functools, importlib.util, json, math, os, shutil, sys, time
from . import practice as P, table as T
from g1harness.gate import luck
HERE = os.path.dirname(os.path.abspath(__file__)); ROOMS = ("bedroom-301", "home-47", "kitchen-1", "living-212", "living-203", "home-25", "kitchen-10", "home-68", "home-3", "home-12")      # short ways first
FIELDS = ("name", "does", "call", "needs", "leaves", "uses", "tested", "proof", "limits", "version", "origin", "licence"); LUCK = .1; USUAL = 3


# ---------------------------------------------------------------- running a skill
def _load(file):
    """a module from a version's folder.  The same content is loaded once"""
    name = "homes_shelf_%s_%s" % (os.path.basename(file)[:-3], P.hashlib.sha1(open(file, "rb").read()).hexdigest()[:12])
    if name not in sys.modules:
        s = importlib.util.spec_from_file_location(name, file); m = importlib.util.module_from_spec(s); sys.modules[name] = m
        try: s.loader.exec_module(m)
        except BaseException: sys.modules.pop(name); raise
    return sys.modules[name]


@contextlib.contextmanager
def _orders(folders):
    """the body's orders that are skills themselves (go_to) are done by these versions.  folders: {skill: folder}"""
    from . import serve as S
    old = S.G; f = folders.get("go"); f = f and os.path.join(f, "go.py")
    if f and os.path.exists(f) and open(f, "rb").read() != open(old.__file__, "rb").read(): S.G = _load(f)
    try: yield
    finally: S.G = old


def _holding(w):
    w.v[:] = 0; w.run(1.); h = [s for s in ("left", "right") if w.holding(s)]; two = bool(w.between()); return bool(h or two), "I feel it in my hand" if h else "I feel it between my hands" if two else "my hands are empty", dict(hands=h or (["left", "right"] if two else []))


def _closed(w, folder, module, function, args, ok_when):
    """code an agent wrote: runs in the closed process (journey.body.drive) and reaches only its body.  Whether it worked is what I feel afterwards"""
    from journey import body as JB
    from . import serve as S
    old, opened = JB.Body, set(JB.OPEN); JB.Body = S.Hands; JB.OPEN |= S.MORE; w.t0 = w.steps
    said = "\nif r is False or isinstance(r, dict) and not r.get('ok', True): raise RuntimeError('I say it did not work: %s' % (r.get('why', '') if isinstance(r, dict) else ''))" if ok_when == "said" else ""      # skills whose own code answers
    try: err, trace = JB.drive(w, folder, "import %s\nr = %s.%s(bot, **%r)%s\n" % (module, module, function, args, said), wall=100)
    finally: JB.Body = old; JB.OPEN.clear(); JB.OPEN |= opened; w.v[:] = 0
    w.__dict__.setdefault("skill_trace", []).append((module, trace))      # for the record of the errand
    if w.fell: raise RuntimeError("fell")
    ok, why, felt = _holding(w) if ok_when in ("holding", "empty") else (not err, "my code ran to its end" if not err else "my code did not get to its end", {})
    if ok_when == "empty": ok = not ok and not err
    if err: felt["code_stopped"] = err[-300:]; why = next((l.split("RuntimeError: ")[1] for l in err.splitlines() if "I say it did not work" in l and "RuntimeError: " in l), why)
    return dict(ok=bool(ok), why=why, measured=felt)


# ---------------------------------------------------------------- trying a skill at a place, inside the robot's process
def _try(job):
    """job: dict(name, folder, module, uses {skill: folder}, kind, place, noise, label, code, body, out)"""
    os.makedirs(job["out"], exist_ok=True)
    try:
        same = lambda: P.body() == job["body"]; early = same()
        with _orders(job["uses"]): r = dict(table=_table, room=_room, plan=_plan)[job["kind"]](job)
        if not (early and same()): r = r | dict(ok=False, why="THE RUN BROKE: somebody changed the body code while it ran", broke=True)      # nobody could say what was tested
    except Exception as x: r = dict(ok=False, why="THE RUN BROKE: %s: %s" % (type(x).__name__, str(x)[:300]), broke=True)
    r = dict(seconds=0., calls=[], fingerprint=None, broke=False) | r; json.dump(r, open(os.path.join(job["out"], "result.json"), "w"), indent=1); return r | dict(job=job)


def _table(job):
    r = P.one(dict(folder=job["folder"], thing=job["place"], noise=job["noise"], label=job["label"], out=job["out"], version=job["version"], code=job["code"], body=job["body"])); f = os.path.join(job["out"], "calls.jsonl")
    if r["ok"]: shutil.rmtree(os.path.join(job["out"], "moments"), ignore_errors=True)
    return {k: r.get(k) for k in ("ok", "why", "seconds", "fingerprint", "broke", "held_8s")} | dict(calls=sorted({json.loads(l).get("f") for l in open(f)} - {None}) if os.path.exists(f) else [])


def _room(job):
    """go: to the thing the room's sentence is about.  The place is given; what truly happened is read from the physics"""
    import numpy as np
    from . import robot as R, serve as S, try_go, world as W
    T.refuse(job["place"]); w = R.Robot(job["place"], label=job["label"], limit_s=200, noise=job["noise"]); m, d = w.m, w.d
    try:
        g = min((d.xpos[b][:2].copy() for b in w.target), key=lambda p: np.hypot(*p)); p = w.pose(); c, s = np.cos(p[2]), np.sin(p[2]); v = g - p[:2]; w.t0 = w.steps
        try: r = _load(os.path.join(job["folder"], job["file"])).run(S.Hands(w), ahead=float(c * v[0] + s * v[1]), left=float(-s * v[0] + c * v[1]), tall="fridge" in W.WORLDS[job["place"]][1].lower()); end = w.steps; w.run(2.)
        except RuntimeError as x: r, end = dict(ok=False, why=str(x)), w.steps
        Q = np.array(w.reel); j = S.Server.__new__(S.Server); j.w = w; gap = j.gap(w.target); between = try_go.wall(w, w.reel[-1]); blocked = bool(between and any(x in between.lower() for x in ("wall", "door")) and "refrigerator" not in between.lower()); ok = bool(r["ok"] and not w.fell and gap <= 1. and not blocked)
        way = float(np.hypot(*np.diff(Q[::5, :2], axis=0).T).sum()); np.savez_compressed(os.path.join(job["out"], "motion.npz"), q=Q, world=job["place"]); return dict(ok=ok, why="there" if ok else "I fell" if w.fell else "says it is there, but stands %.2f m away%s" % (gap, ", behind " + between if blocked else "") if r["ok"] else r["why"], seconds=round((end - w.t0) * .02, 1), calls=["go_to"], fingerprint=P.hashlib.sha1(Q.tobytes()).hexdigest()[:16], facts=dict(says=bool(r["ok"]), gap_m=gap, between=between, fell=bool(w.fell), way_m=round(way, 1)))
    finally: w.done()


def _plan(job):
    """a skill that was learned as a stage of a plan is tried inside that plan (homes/learn); place: bench:TASK:NUMBER"""
    from .learn import play as PY, loop as LO
    from .bench import scene as BS
    t, n = BS.split(job["place"])
    if BS.purpose(n) == "exam": raise PermissionError(job["place"] + " is an exam place")
    r = PY.one(dict(plan=json.load(open(os.path.join(LO.PLANS, t + ".json")))["plan"], world=job["place"], shelf=None, versions={}, folders=job["uses"], noise=job["noise"], label=job["label"], out=job["out"], keep=False)); return dict(ok=r["ok"], why=r["why"], seconds=r["seconds"], calls=[], fingerprint=P.hashlib.sha1(json.dumps([r["marks"], r["facts"]], sort_keys=True, default=str).encode()).hexdigest()[:16], broke=r["broke"])


def _lost(job, why): return dict(ok=False, why="THE RUN BROKE: " + why, broke=True, seconds=0., calls=[], fingerprint=None, job=job)


def robots(jobs):
    """results one after the other; one robot at a time (homes/turn.py)"""
    from . import fan
    F = fan.Fan(1)
    try: yield from F.run(jobs, _try, _lost)
    finally: F.close()


# ---------------------------------------------------------------- the shelf
class Shelf:
    def __init__(self, root=None, tryer=robots, out=None): self.root = root or os.path.join(HERE, "skills"); self.tryer = tryer; self.out = out or os.path.join(HERE, "out", "shelf"); self.instead = {}; self.say = lambda *x: None
    def at(self, *x): return os.path.join(self.root, *x)
    def names(self): return sorted(n for n in os.listdir(self.root) if os.path.exists(self.at(n, "skill.json")))
    def card(self, name, version=None):
        f = self.at(name, "versions", version + ".json") if version else self.at(name, "skill.json")
        if not os.path.exists(f): raise KeyError("there is no skill %s%s on the shelf" % (name, " " + version if version else ""))
        return json.load(open(f))
    def stable(self, name): return self.card(name)["version"]
    def folder(self, name, version=None):
        """the code of a version; refused when somebody changed it after it was stored"""
        v = version or self.instead.get(name) or self.stable(name); f = self.at(name, "versions", v); c = self.card(name, v)
        if P.digest(f) != c["digest"]: raise ValueError("%s %s was changed after it was stored" % (name, v))
        return f

    def book(self, name): f = self.at(name, "book.json"); return json.load(open(f)) if os.path.exists(f) else dict(status={v: "stable" if v == self.stable(name) else "draft" for v in self.versions(name)}, parent={}, works_with={}, gates=[], log=[])
    def versions(self, name): return sorted(x for x in os.listdir(self.at(name, "versions")) if x.isdigit())
    def _keep(self, name, file, x): f = self.at(name, file); json.dump(x, open(f + ".new", "w"), indent=1); os.replace(f + ".new", f)
    @contextlib.contextmanager
    def alone(self):
        with open(self.at(".lock"), "w") as f:
            try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError: raise RuntimeError("somebody else is changing the shelf right now")
            yield

    # -- what depends on what
    def orders(self): return {o: n for n in self.names() for o in self.card(n).get("orders", [])}
    def written(self, name, version=None):
        """skills this one can call, read from its code: a body order that is a skill, or run(bot, "NAME")"""
        O = self.orders(); out = set(); d = self.at(name, "versions", version or self.instead.get(name) or self.stable(name))
        for r, _, F in os.walk(d):
            for f in F:
                if not f.endswith(".py"): continue
                try: tree = ast.parse(open(os.path.join(r, f)).read())
                except SyntaxError: continue
                for x in ast.walk(tree):
                    if isinstance(x, ast.Attribute) and x.attr in O: out.add(O[x.attr])
                    if isinstance(x, ast.Call) and (getattr(x.func, "attr", None) or getattr(x.func, "id", None)) == "run" and len(x.args) > 1 and isinstance(x.args[1], ast.Constant) and x.args[1].value in self.names(): out.add(x.args[1].value)
        return out - {name}
    def called(self, r): O = self.orders(); return {O.get(c, c) for c in r["calls"]} & set(self.names())
    def needs(self, name):
        """all it uses, also through others: from the code and from what really was called in recorded runs of this code"""
        out, todo = set(), [name]
        while todo:
            n = todo.pop(); c = P.digest(self.at(n, "versions", self.instead.get(n) or self.stable(n))); D = self.written(n)
            for r in self.results(n): D |= self.called(r) if r["code"] == c else set()
            todo += [d for d in D if d not in out and d != name]; out |= D - {name}
        return out
    def dependents(self, name): return [n for n in self.names() if n != name and name in self.needs(n)]

    # -- recorded runs
    def results(self, name): f = self.at(name, "results.jsonl"); return [json.loads(l) for l in open(f)] if os.path.exists(f) else []
    def _key(self, name): U = {n: P.digest(self.folder(n)) for n in sorted(self.needs(name))}; return dict(code=P.digest(self.folder(name)), uses=U, body=self.body())
    def body(self): return P.body() if self.tryer is robots else "made up"
    def known(self, name, place=None, noise=None): k = self._key(name); return [r for r in self.results(name) if all(r[a] == b for a, b in k.items()) and (place is None or (r["place"], r["noise"]) == (place, noise))]

    def tries(self, name, plan, again=False):
        """plan: [(place, noise)] -> results, one after the other.  Same code, same used skills, same body, same place and noise: the recorded result is used again, as in homes/practice.py"""
        c = self.card(name, self.instead.get(name)); v = c["version"]
        for place, noise in plan:
            k = self._key(name)
            if T.purpose(place) == "exam": raise PermissionError(place + " is an exam place")
            old = [] if again else self.known(name, place, noise)
            if old: yield old[-1] | dict(known=True); continue
            job = dict(name=name, version=v, folder=self.folder(name), file=os.path.relpath(self.at(name, c["call"]["file"]), self.at(name, "versions", v)), uses={n: self.folder(n) for n in (*k["uses"], name)}, kind=c["test"]["kind"], place=place, noise=noise, label="Shelf: %s %s%s, %s" % (name, v, " with " + ", ".join("%s %s" % x for x in sorted(self.instead.items()) if x[0] != name) if set(self.instead) - {name} else "", place), code=k["code"], body=k["body"], out=os.path.join(self.out, "%s_%s_%s_%d_%d" % (name, v, place, noise, time.time() * 1000)))
            for _ in range(2):      # a run that broke is the harness's fault: once more, and never counted
                job["body"] = k["body"] = self.body()
                r = next(iter(self.tryer([job])))
                if not r["broke"]: break
            if r["broke"]: yield r | dict(place=place, noise=noise); continue
            before = self.known(name, place, noise); r = {x: r.get(x) for x in ("ok", "why", "seconds", "calls", "fingerprint", "facts", "held_8s")} | k | dict(place=place, noise=noise, version=v, at=time.strftime("%Y-%m-%d %H:%M:%S"), broke=False, record=job["out"])
            if before and before[-1]["fingerprint"] != r["fingerprint"]: r["differs"] = True      # the same run ended differently: a fault to look for
            with open(self.at(name, "results.jsonl"), "a") as f: f.write(json.dumps(r) + "\n")
            yield r

    @contextlib.contextmanager
    def trying(self, **versions):
        """as if these versions were on the shelf"""
        old = self.instead; self.instead = old | versions
        try: yield self
        finally: self.instead = old

    # -- run
    def run(self, bot, name, args=None, version=None):
        """the one entry point.  Never raises for the robot's failures"""
        t = time.time(); w = bot._w; s = w.steps; args = dict(args or {})
        try: c = self.card(name, version or self.instead.get(name)); full = self.fit(c, args)
        except (KeyError, ValueError, TypeError) as x: return dict(ok=False, why="not started: " + str(x.args[0]), measured={})
        with self.trying(**({name: version} if version else {})):
            f = os.path.join(self.root, name, c["call"]["file"])
            with _orders({n: self.folder(n) for n in (*self.needs(name), name)}):
                try: r = _closed(w, os.path.dirname(f), os.path.basename(f)[:-3], c["call"]["function"], full, c["call"].get("ok_when")) if c["call"].get("how") != "body" else getattr(_load(f), c["call"]["function"])(bot, **full)
                except RuntimeError as x: r = dict(ok=False, why="I fell" if w.fell else "stopped: " + str(x), measured={})
        r["measured"] = dict(r.get("measured") or {}, seconds=round((w.steps - s) * .02, 1)); w.think_wall = time.time() - t; return dict(ok=bool(r["ok"]), why=r["why"], measured=r["measured"])

    def fit(self, c, args):
        """the arguments as the card asks for them"""
        A = {a["name"]: a for a in c["call"]["args"]}; out = {}
        for k in args:
            if k not in A: raise ValueError("%s has no input %s" % (c["name"], k))
        for n, a in A.items():
            v = args.get(n, a.get("default"))
            if v is None:
                if "default" in a: continue
                raise ValueError("%s needs %s (%s)" % (c["name"], n, a["meaning"]))
            if a["type"] == "bool": v = v if isinstance(v, bool) else str(v).lower() in ("true", "1", "yes")
            elif a["type"] == "number":
                try: v = float(v)
                except (TypeError, ValueError): raise ValueError("%s of %s is not a number" % (n, c["name"]))
                if not math.isfinite(v): raise ValueError("%s of %s is not a finite number" % (n, c["name"]))
            else: v = str(v)
            out[n] = v
        return out

    def line(self, name):
        """the card in one line, for the one who picks"""
        c = self.card(name); a = ", ".join("%s%s%s" % (x["name"], " (%s)" % x["unit"] if x["unit"] else "", "" if "default" not in x else " if wanted: " + x["meaning"]) for x in c["call"]["args"]); p = [q for q in c["proof"] if q["tried"]]
        return "%s [%s]: %s Needs: %s Afterwards: %s Record: %s. Limits: %s" % (name, a, c["does"], c["needs"], c["leaves"], "; ".join("%d of %d (%s)" % (q["passed"], q["tried"], q["place_kind"]) for q in p) or "none", " ".join(c["limits"]))

    # -- changes
    def add(self, name, folder, note, card=None):
        """store a folder as the next version.  It is a draft: only the gate puts it in use.  card: fields that differ from the version in use (a new skill gives all)"""
        with self.alone():
            for r, _, F in os.walk(folder):
                for f in F:
                    if f.endswith(".py"): compile(open(os.path.join(r, f)).read(), f, "exec")
            new = not os.path.exists(self.at(name, "skill.json")); V = self.versions(name) if os.path.isdir(self.at(name, "versions")) else []; d = P.digest(folder)
            for v in V:
                if self.card(name, v)["digest"] == d: return v
            v = "%03d" % (int(V[-1]) + 1 if V else 1); base = {} if new else self.card(name); c = base | (card or {}); c.update(name=name, version=v, digest=d, proof=[], note=note, call=dict(c.get("call") or {})); lack = [f for f in (*FIELDS, "test") if f not in c and f != "uses"]
            if lack: raise ValueError("the card of %s lacks %s" % (name, ", ".join(lack)))
            c["call"]["file"] = "versions/%s/%s" % (v, c["call"]["file"].split("/", 2)[-1] if c["call"]["file"].startswith("versions/") else c["call"]["file"]); b = None if new else self.book(name)
            if not os.path.exists(os.path.join(folder, c["call"]["file"].split("/", 2)[-1])): raise ValueError("there is no %s in that folder" % c["call"]["file"].split("/", 2)[-1])
            shutil.copytree(folder, self.at(name, "versions", v), ignore=shutil.ignore_patterns("__pycache__")); c["uses"] = sorted(self.written(name, v)) if not new else []; self._keep(name, "versions/%s.json" % v, c)
            if new: self._keep(name, "skill.json", c); c["uses"] = sorted(self.written(name, v)); self._keep(name, "versions/%s.json" % v, c); self._show(name, c); b = dict(status={}, parent={}, works_with={}, gates=[], log=[])
            b["status"][v] = "stable" if new else "draft"; b["parent"][v] = None if new else base["version"]; b["log"].append([time.strftime("%Y-%m-%d %H:%M:%S"), v, "stored: " + note]); self._keep(name, "book.json", b); return v

    def prove(self, name, plan=None, again=False):
        """run the version in use at places and write what came out on its card"""
        plan = plan or self.places(name); R = []
        for r in self.tries(name, plan, again): R.append(r); self.say("  %-14s noise %d  %-60s %5.1f s%s" % (r["place"], r["noise"], "worked" if r["ok"] else r["why"][:200], r["seconds"], "  (known)" if r.get("known") else ""))
        with self.alone(): c = self._count(name, self.stable(name)); self._show(name, c)
        return R

    def describe(self, name, **words):
        """correct the words on the card of the version in use: what is known about it, not the code and not the counts"""
        if set(words) - {"does", "needs", "leaves", "tested", "limits", "call", "origin", "licence"}: raise ValueError("only words can be changed here")
        with self.alone():
            v = self.stable(name); c = self.card(name) | words; b = self.book(name); b["log"].append([time.strftime("%Y-%m-%d %H:%M:%S"), v, "card corrected: " + ", ".join(sorted(words))]); self._keep(name, "book.json", b); self._keep(name, "versions/%s.json" % v, c); self._show(name, c)

    def _count(self, name, v):
        """the proof on a card, counted from the recorded runs; what was there from before the shelf stays as it is"""
        c = self.card(name, v); G = {}
        for r in {(r["place"], r["noise"], r["body"], json.dumps(r["uses"])): r for r in self.results(name) if r["code"] == c["digest"]}.values(): G.setdefault((kind(r), r["noise"] if r["noise"] == USUAL else "other", r["body"], json.dumps(r["uses"])), []).append(r)
        c["proof"] = [p for p in c["proof"] if not p.get("counted")] + [dict(place_kind=k, passed=sum(r["ok"] for r in L), tried=len(L), noise=n, digest=c["digest"], body=b, uses=json.loads(u), date=max(r["at"] for r in L)[:10], places=" ".join(sorted({r["place"] for r in L})), failed=["%s, noise %d: %s" % (r["place"], r["noise"], r["why"][:120]) for r in L if not r["ok"]], counted=True) for (k, n, b, u), L in sorted(G.items(), key=str)]
        self._keep(name, "versions/%s.json" % v, c); return c

    def _show(self, name, c): self._keep(name, "skill.json", c); open(self.at(name, "SKILL.md.new"), "w").write(page(c)); os.replace(self.at(name, "SKILL.md.new"), self.at(name, "SKILL.md"))

    def places(self, name, n=None): k = self.card(name)["test"]; return [tuple(p) if isinstance(p, list) else (p, USUAL) for p in k.get("places") or (T.SET if k["kind"] == "table" else ["bench:%s:%d" % (k["plan"], i) for i in range(1, 11)] if k["kind"] == "plan" else ROOMS)][:n]

    def fresh(self, name, n):
        """places for one comparison that nobody could practise on: other ones every time"""
        import numpy as np
        k = self.card(name)["test"]; b = self.book(name); g = np.random.default_rng([200, len(b["gates"])]); out = []
        while len(out) < n:
            if k["kind"] == "plan": out += [("bench:%s:%d" % (k["plan"], i), USUAL) for i in g.choice(range(100, 1000), n, replace=False)]
            elif k["kind"] == "table": out += [("%s-%d" % (t, g.integers(100, 1000)), USUAL) for t in g.permutation(T.PRACTICE)]
            else: out += [(p, int(g.integers(100, 100000))) for p, _ in self.places(name)]
        return out[:n]

    # -- the gate
    def gate(self, name, new, n=12, plan=None):
        """may this version replace the one in use?  Returns dict(accepted, why, ...); an accepted one is in use from then on.
        1. Everything that depends on it keeps the successes it has on record.  Runs whose record shows that they never used this skill cannot change and are not run.  A failure counts only when it comes twice: the second time with other noise, where the old version must succeed side by side.
           If two or more fail at first, all these places are run in pairs with other noise and the sums are compared too: many small losses.
        2. Better at the same fresh places, old and new in pairs, so clearly that luck alone would do it in at most one of ten cases, shared by all attempts: the 2nd version offered against the same old one gets 1 in 20, the 3rd 1 in 30.
        The part that costs less robot time goes first, fragile places first; it ends as soon as the rest cannot change the answer."""
        with self.alone():
            old = self.stable(name); b = self.book(name)
            if new == old: raise ValueError("%s %s is the version in use" % (name, new))
            if b["status"].get(new) not in ("draft", "refused", "earlier"): raise KeyError("%s has no version %s" % (name, new))
            tried = {g["version"] for g in b["gates"] if g["against"] == old and not g["accepted"]}; attempt = len(tried | {new}) + sum(g["version"] == new and g["against"] == old for g in b["gates"]); level = LUCK / attempt; plan = list(plan or self.fresh(name, n)); g = dict(version=new, against=old, at=time.strftime("%Y-%m-%d %H:%M:%S"), attempt=attempt, level=round(level, 4), broken=[], uncertain=[], lost=[], won=[], blind=[], runs=0, seconds=0.)
            if .5 ** len(plan) > level: raise ValueError("%d places can never be enough: attempt %d needs at least %d won in a row" % (len(plan), attempt, math.ceil(-math.log2(level))))
            D = [];      # (dependent, its recorded successes that used this skill)
            for d in self.dependents(name):
                K = {(r["place"], r["noise"]): r for r in self.known(d) if r["ok"]}; U = [r for r in K.values() if name in self.called(r)]
                if not U: g["blind"].append("%s uses %s, but none of its %d recorded successes with the present version and body did: a break would not be seen here" % (d, name, len(K)))
                else: D.append((d, sorted(U, key=lambda r: self._fragile(d, r))))
            cost = sum(r["seconds"] for _, U in D for r in U); mine = [r["seconds"] for r in self.results(name)]; versus = 2 * len(plan) * (sum(mine) / len(mine) if mine else 30.); parts = [lambda: self._keeps(name, new, D, g), lambda: self._better(name, new, plan, level, g)]
            if cost > versus: parts.reverse()
            g["accepted"], g["why"] = True, ""
            for part in parts:
                why = part()
                if why: g["accepted"], g["why"] = False, why; break
            b["gates"].append(g); b["status"][new] = "stable" if g["accepted"] else "refused"; b["log"].append([g["at"], new, ("accepted" if g["accepted"] else "refused: " + g["why"])]); c = self._count(name, new)
            if g["accepted"]:
                g["why"] = "better at the same places (%d won, %d lost), and nothing that depends on it broke%s" % (len(g["won"]), len(g["lost"]), "" if not g["blind"] else ", as far as the records can show"); b["status"][old] = "earlier"; c["limits"] = c["limits"] + ["Lost against version %s at %s." % (old, ", ".join(g["lost"]))] * bool(g["lost"]) + ["Fails now and then: " + ", ".join(g["uncertain"]) + "."] * bool(g["uncertain"])
                self._keep(name, "versions/%s.json" % new, c); self._keep(name, "book.json", b)
                for d, _ in D: B = self.book(d); B["works_with"].setdefault(self.stable(d), {}).setdefault(name, [old]).append(new); self._keep(d, "book.json", B)
                self._show(name, c)      # the one moment in which the new version comes into use
            else: self._keep(name, "book.json", b)
            return g

    def _fragile(self, name, r):
        """most likely to break per second first"""
        H = [x for x in self.results(name) if x["place"] == r["place"]]; return -(sum(not x["ok"] for x in H) + 1) / (len(H) + 2) / max(1., r["seconds"])

    def _go(self, name, place, noise, g, **versions):
        with self.trying(**versions):
            r = next(iter(self.tries(name, [(place, noise)])))
            if not r.get("known"): g["runs"] += 1; g["seconds"] = round(g["seconds"] + r["seconds"], 1)
        self.say("  %s %s at %s, noise %d: %s" % (name, versions or "", place, noise, "worked" if r["ok"] else r["why"][:120])); return None if r["broke"] else bool(r["ok"])

    def _keeps(self, name, new, D, g):
        for d, U in D:
            first = 0; W = []; L = []; pairs = {}
            def pair(r):
                k = r["noise"] + 1000; a, b = self._go(d, r["place"], k, g), self._go(d, r["place"], k, g, **{name: new}); pairs[r["place"], r["noise"]] = a, b
                if a and b is False: L.append(r["place"])
                if b and a is False: W.append(r["place"])
                return a, b
            for r in U:
                x = self._go(d, r["place"], r["noise"], g, **{name: new})
                if x is None: g["uncertain"].append("%s at %s (the run broke)" % (d, r["place"])); continue
                if x: continue
                first += 1; a, b = pair(r)
                if a and b is False: g["broken"].append("%s at %s" % (d, r["place"])); return "%s fails twice at %s, where it works with %s %s" % (d, r["place"], name, self.stable(name))
                g["uncertain"].append("%s at %s" % (d, r["place"]))
            if first >= 2:
                rest = [r for r in U if (r["place"], r["noise"]) not in pairs]
                for i, r in enumerate(rest):
                    pair(r); left = len(rest) - i - 1
                    if len(L) > len(W) and luck(len(L), len(W) + left) <= LUCK: break
                    if luck(len(L) + left, len(W)) > LUCK: break
                if len(L) > len(W) and luck(len(L), len(W)) <= LUCK: g["broken"] += ["%s at %s" % (d, p) for p in L]; return "%s loses more than luck explains: %d places lost, %d won (%s)" % (d, len(L), len(W), ", ".join(L))

    def _better(self, name, new, plan, level, g):
        for i, (p, k) in enumerate(plan):
            a, b = self._go(name, p, k, g), self._go(name, p, k, g, **{name: new}); left = len(plan) - i - 1; where = p if k == USUAL else "%s (noise %d)" % (p, k)
            if a is not None and b is not None and a != b: g["won" if b else "lost"].append(where)
            w, l = len(g["won"]), len(g["lost"])
            if w > l + left and luck(w, l + left) <= level: return      # certain already
            if luck(w + left, l) > level: break
        w, l = len(g["won"]), len(g["lost"]); return ("not better: %d won, %d lost of %d places" % (w, l, i + 1) if w <= l else "better, but it could be luck: %d won, %d lost of %d places (chance %.3f, allowed %.3f at attempt %d)" % (w, l, i + 1, luck(w, l), level, g["attempt"])) + (". Lost at: " + ", ".join(g["lost"]) if g["lost"] else "")

    def back(self, name, to=None, together=False, why=""):
        """the version before (or a named one that was in use once) counts again.  together: skills that were only shown to work with the newer one go back too"""
        with self.alone(): return self._back(name, to, together, why)
    def _back(self, name, to, together, why):
        now = self.stable(name); b = self.book(name); to = to or b["parent"].get(now)
        if not to: raise ValueError("%s has no earlier version" % name)
        if b["status"].get(to) not in ("earlier", "stable", "rolled back"): raise PermissionError("%s %s was never in use" % (name, to))
        self.folder(name, to); plan = []
        for d in self.dependents(name):
            B = self.book(d); v = self.stable(d); fine = lambda x: to in B["works_with"].get(x, {}).get(name, [to] if name not in B["works_with"].get(x, {}) else [])
            if fine(v): continue
            e = B["parent"].get(v)
            while e and not fine(e): e = B["parent"].get(e)
            if not e or not together: raise PermissionError("%s %s was only shown to work with %s %s, not with %s%s" % (d, v, name, ", ".join(B["works_with"][v][name]), to, "; it can go back too, with together" if e else ""))
            plan.append((d, e))
        for d, e in plan: self._back(d, e, True, "%s went back to %s" % (name, to))
        b["status"][now] = "rolled back"; b["status"][to] = "stable"; b["log"].append([time.strftime("%Y-%m-%d %H:%M:%S"), to, "back from %s. %s" % (now, why)]); self._keep(name, "book.json", b); self._show(name, self.card(name, to)); return to


def kind(r):
    p = T.purpose(r["place"]) if not r["place"].startswith("bench:") else "practice" if int(r["place"].split(":")[2]) < 100 else "check"; return p if p else "practice" if r["noise"] < 100 else "check"


def page(c):
    """SKILL.md, written from the card so that the two never disagree"""
    p = "\n".join("- %d of %d, %s places, noise %s, %s: %s%s" % (q["passed"], q["tried"], q["place_kind"], q["noise"], q["date"], q.get("places", ""), "".join("\n  - failed: " + f for f in q.get("failed", [])) + ("\n  - " + q["note"] if q.get("note") else "")) for q in c["proof"]) or "- nothing yet"
    return """---
name: %s
description: %s
metadata:
  version: "%s"
---

# %s

**Needs:** %s
**Afterwards:** %s
**Uses:** %s

## Call
`homes.shelf.run(bot, "%s", {...})` answers `{ok, why, measured}`; `ok` is what I sense myself, not a referee.

| Input | Unit | Meaning |
|---|---|---|
%s

## Tested
%s

%s

## Limits
%s

Origin: %s. Licence: %s. The code: `%s`.
""" % (c["name"], json.dumps(c["does"]), c["version"], c["name"], c["needs"], c["leaves"], ", ".join(c["uses"]) or "nothing else on the shelf", c["name"], "\n".join("| `%s`%s | %s | %s |" % (a["name"], "" if "default" not in a else " (may be left out)", a["unit"], a["meaning"]) for a in c["call"]["args"]), c["tested"], p, "\n".join("- " + l for l in c["limits"]) or "- none known", c["origin"], c["licence"], c["call"]["file"])


# ---------------------------------------------------------------- what the gate can see
def chance(n, win, lose, level=LUCK):
    """how often a version is accepted at n places when it wins a place with chance `win` and loses one with `lose`"""
    f = math.factorial; return sum(f(n) / f(w) / f(l) / f(n - w - l) * win ** w * lose ** l * (1 - win - lose) ** (n - w - l) for w in range(n + 1) for l in range(n + 1 - w) if w > l and luck(w, l) <= level)
def seen(n, share, old=1.): """a break in this share of runs, by chance and not by place: how often one of n places fails twice while the old one works"""; return 1 - (1 - share * share * old) ** n


def numbers():
    print("Chance that a version is accepted, by its true rate; the old one works in 60 % of places, and the two fail independently")
    print("  places   " + "".join("%8s" % x for x in ("60 %", "70 %", "80 %", "90 %", "100 %")))
    for a in (1, 2, 3):
        for n in (8, 12, 16, 24): print("  %2d, attempt %d" % (n, a) + "".join("%6.0f %%" % (100 * chance(n, p * .4, (1 - p) * .6, LUCK / a)) for p in (.6, .7, .8, .9, 1.)))
    print("Chance to notice that a dependent skill broke in a share of its runs (by chance, twice in a row)\n  places   " + "".join("%8s" % x for x in ("5 %", "10 %", "20 %", "50 %", "100 %")))
    for n in (5, 10, 15, 30): print("  %2d        " % n + "".join("%6.0f %%" % (100 * seen(n, s)) for s in (.05, .1, .2, .5, 1.)))


SHELF = Shelf()
def run(bot, name, args=None, version=None): return SHELF.run(bot, name, args, version)


def main(a):
    s = SHELF; s.say = lambda *x: print(*x, flush=True); c = a[0] if a else "list"
    if c == "list": [print("%s %s  %s" % (n, s.stable(n), s.line(n)[len(n) + 1:])) for n in s.names()]
    elif c == "show": print(open(s.at(a[1], "SKILL.md")).read())
    elif c == "versions": b = s.book(a[1]); [print(v, b["status"].get(v), s.card(a[1], v).get("note", "")) for v in s.versions(a[1])]; [print("  ", *l) for l in b["log"]]
    elif c == "links": [print("%s uses %s" % (n, ", ".join(sorted(s.needs(n))) or "nothing on the shelf")) for n in s.names()]
    elif c == "add": print("stored as", s.add(a[1], os.path.abspath(a[2]), a[3]))
    elif c == "test": R = s.prove(a[1], [(p, USUAL) for p in a[2:]] or None); R = [r for r in R if not r["broke"]]; print("%d of %d worked" % (sum(r["ok"] for r in R), len(R)))
    elif c == "gate": g = s.gate(a[1], a[2]); print("ACCEPTED" if g["accepted"] else "REFUSED, version %s stays" % g["against"], g["why"]); [print("not seen:", x) for x in g["blind"]]; [print("fails now and then:", x) for x in g["uncertain"]]
    elif c == "back": print("in use now:", s.back(a[1], a[2] if len(a) > 2 else None))
    elif c == "numbers": numbers()
    else: sys.exit(__doc__)


if __name__ == "__main__":
    from homes import shelf      # so that a robot's process finds _try under its real name
    try: shelf.main(sys.argv[1:])
    except (KeyError, ValueError, PermissionError, RuntimeError) as x: sys.exit("NOT DONE: %s" % x.args[0])
