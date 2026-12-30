"""One errand in plain words, in a world I may never have seen.  A quick model only picks: one finished skill from the shelf (homes/shelf.py), or "finished", or "nothing fits".  It never writes movement code.
    r = act.run("Go to the table and take the cup.", "table-cup-7")
r: what the robot believes (end), every step, and the times.  Whether the errand truly worked is for a referee outside: run(..., referee=...).
While the body walks, the next step is thought out already, from a picture taken on the way.  It is used only if I really arrive and still see the thing where that picture showed it; "finished" always needs a new look.
The world does not wait: while the model thinks, the robot stands and balances for just as long as the model took.
python -m homes.act "INSTRUCTION" WORLD [--model NAME]      costs model calls;  without a model: python -m homes.test_act
Ideas: an agent that only picks finished skills, one look and one skill at a time, from WBC-Agent (arXiv 2612.32725, CC BY 4.0, no code published); an answer counts only for the picture it was based on, from Unitree RobotSkills (Apache-2.0).  Written anew."""
import base64, json, math, os, re, subprocess, sys, threading, time
import numpy as np
import brain as B
from . import shelf as SH, table as T
HERE = os.path.dirname(os.path.abspath(__file__)); DT = .02; EARLY = 1.8      # metres before the end of a walk at which I begin to think about the next step
MODEL = "claude-haiku-5-5"
WHO = """I am a Unitree G1, a robot with two legs, two arms and two hands. These are my skills. I pick one, my body does the rest:
%s

I see two pictures: "front" (%d x %d, what is ahead of me) and "wide" (%d x %d, everything round me: the middle is ahead, the left part is to my left, both ends are behind me).
I answer with one line of JSON, nothing else:
{"see": "what I see, a few words", "do": "NAME OF A SKILL", "picture": "front", "x": 240, "y": 180, "inputs": {}}
picture, x, y: the pixel of the thing or place I mean; my eyes turn it into ahead, left and up. "inputs" are the others, or ahead, left and up themselves instead of a pixel.
{"see": "...", "do": "finished"} when my goal is reached.
{"see": "...", "do": "nothing fits", "why": "..."} when none of my skills can help."""
SIZE = dict(front=(480, 360), wide=(720, 180))


# ---------------------------------------------------------------- the one who picks
class Answer:
    def __init__(self): self.ready = threading.Event(); self.text = None; self.took = 0.; self.error = None
    def give(self, text, took, error=None): self.text, self.took, self.error = text, took, error; self.ready.set()


class Claude:
    """one session that stays open: the program starts before the errand, not at every question"""
    def __init__(self, model=MODEL, dollars=.5, program="claude"): self.model, self.dollars, self.program = model, dollars, program; self.p = None; self.cost = 0.; self.tokens = {}
    def start(self, who):
        env = {k: v for k, v in os.environ.items() if k not in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT")} | dict(MAX_THINKING_TOKENS="0"); os.makedirs(os.path.join(HERE, "out", "errands"), exist_ok=True)
        self.p = subprocess.Popen([self.program, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--model", self.model, "--tools", "", "--system-prompt", who, "--setting-sources", "", "--strict-mcp-config", "--no-session-persistence", "--max-budget-usd", str(self.dollars)], cwd=os.path.join(HERE, "out", "errands"), env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1); self.open = []; threading.Thread(target=self._listen, daemon=True).start()

    def ask(self, text, pictures=()):
        a = Answer(); a.at = time.time(); self.open.append(a); c = [dict(type="image", source=dict(type="base64", media_type="image/jpeg", data=base64.b64encode(p).decode())) for p in pictures] + [dict(type="text", text=text)]
        try: self.p.stdin.write(json.dumps(dict(type="user", message=dict(role="user", content=c))) + "\n"); self.p.stdin.flush()
        except OSError: a.give(None, 0., "the model's session is closed")
        return a

    def _listen(self):
        said = ""
        for l in self.p.stdout:
            try: e = json.loads(l)
            except ValueError: continue
            if e.get("type") == "assistant": said += "".join(b.get("text", "") for b in e["message"].get("content", []) if b.get("type") == "text")
            if e.get("type") == "result":      # one per question, in the order I asked
                self.cost = max(self.cost, e.get("total_cost_usd") or 0.); [self.tokens.__setitem__(k, self.tokens.get(k, 0) + v) for k, v in (e.get("usage") or {}).items() if isinstance(v, int)]; a = self.open.pop(0) if self.open else None
                if a: a.give(said or e.get("result"), time.time() - a.at, str(e.get("result") or e.get("subtype"))[:200] if e.get("is_error") else None)
                said = ""
        for a in self.open: a.give(None, time.time() - a.at, "the model's session ended")

    def close(self):
        if self.p is None: return
        try: self.p.stdin.close(); self.p.wait(timeout=5)
        except (OSError, subprocess.TimeoutExpired): self.p.terminate()


class Script:
    """a stand-in for the model, for tests.  steps: what it answers, one after the other: a dict, a text, or a function (text, look, robot) -> either.  took: seconds each answer takes"""
    def __init__(self, steps, took=2.): self.steps, self.took = list(steps), took; self.cost = 0.; self.tokens = {}; self.asked = []; self.look = self.w = None
    def start(self, who): self.who = who
    def ask(self, text, pictures=()): self.asked.append(text); s = self.steps.pop(0) if self.steps else {"do": "finished"}; s = s(text, self.look, self.w) if callable(s) else s; a = Answer(); a.give(s if isinstance(s, str) else json.dumps(s), self.took); return a
    def close(self): pass


# ---------------------------------------------------------------- my eyes
class Look:
    """what I see now, and for every pixel where that is in the room"""
    def __init__(self, w):
        import cv2
        self.steps = w.steps; self.me = w.pose(); a, A = w.see("eyes"); b, B = w.see("around"); self.im = dict(front=a[::2, ::2], wide=b); self.P = dict(front=A[::2, ::2], wide=B); self.jpg = [cv2.imencode(".jpg", self.im[k][..., ::-1], [1, 80])[1].tobytes() for k in ("front", "wide")]

    def place(self, picture, x, y):
        """(ahead, left, up) of a pixel as it was when I looked, and whether I could measure it"""
        P = self.P[picture]; h, l = P.shape[:2]; x, y = int(round(float(x))), int(round(float(y)))
        if not (0 <= x < l and 0 <= y < h): raise ValueError("there is no pixel %d, %d in %s" % (x, y, picture))
        for r in (2, 5):
            Q = P[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1].reshape(-1, 3); Q = Q[np.isfinite(Q[:, 0])]
            if len(Q) > 4: Q = Q[np.argsort(np.hypot(Q[:, 0], Q[:, 1]))]; n = Q[:max(3, len(Q) // 2)]; return np.median(n, 0), True      # the nearer half: a pixel at an edge means the thing, not the wall behind it
        t = math.radians(180 - (x + .5) / 2) if picture == "wide" else math.atan2((l / 2 - x - .5), .5 * h / math.tan(math.radians(75) / 2)); return np.array([4 * math.cos(t), 4 * math.sin(t), 0.]), False


def to_room(me, p): c, s = math.cos(me[2]), math.sin(me[2]); return np.array([me[0] + c * p[0] - s * p[1], me[1] + s * p[0] + c * p[1], p[2]])
def to_me(me, q): c, s = math.cos(me[2]), math.sin(me[2]); x, y = q[0] - me[0], q[1] - me[1]; return np.array([c * x + s * y, -s * x + c * y, q[2]])


def still_there(w, q):
    """do my eyes measure something at this place of the room now?"""
    me = w.pose()
    for cam in ("eyes", "head"):
        P = w.see(cam)[1][::4, ::4].reshape(-1, 3); P = P[np.isfinite(P[:, 0])]
        if (np.linalg.norm(P - to_me(me, q), axis=1) < .08).sum() > 5: return True
    return False


# ---------------------------------------------------------------- the errand
def read(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m: raise ValueError("there was no JSON in my answer")
    try: d = json.loads(m.group(0))
    except ValueError:
        try: d = json.JSONDecoder().raw_decode(m.group(0))[0]
        except ValueError: raise ValueError("my answer was not one line of JSON")
    if not isinstance(d, dict) or not isinstance(d.get("do"), str): raise ValueError('my answer had no "do"')
    return d


class Errand:
    def __init__(self, w, goal, mind, shelf, early, most, say, exam): self.w, self.goal, self.mind, self.shelf, self.early, self.most, self.say, self.exam = w, goal, mind, shelf, early, most, say, exam; self.remembered = ""; self.steps = []; self.think = self.pause = self.move = 0.; self.asked = self.early_used = 0; self.looks = []; self.log = open(os.path.join(HERE, "out", "e.log"), "a")
    def hands(self): h = [s for s in ("left", "right") if self.w.holding(s)]; return "I feel something in my %s hand." % " and ".join(h) if h else "I feel something between my hands." if self.w.between() else "My hands are empty."

    def ask(self, text):
        k = Look(self.w); self.looks.append(k); self.asked += 1
        if hasattr(self.mind, "look"): self.mind.look, self.mind.w = k, self.w
        a = self.mind.ask(text, k.jpg); a.look = k; a.wall = time.time(); a.steps = self.w.steps; return a

    def wait(self, a):
        """the world goes on for as long as the answer took; what passed while I was walking counts already"""
        s = self.w.steps
        while True:
            gone = (self.w.steps - a.steps) * DT
            if a.ready.is_set():
                if gone >= a.took - 1e-6: break
                self.w.tick()
            elif time.time() - a.wall > 60: a.give(None, 60., "the model did not answer for 60 s"); break
            elif gone < time.time() - a.wall: self.w.tick()
            else: time.sleep(.005)
        self.think += a.took; p = (self.w.steps - s) * DT; self.pause += p; return p

    def inputs(self, c, d, look):
        """what the answer means in metres, from where I stand now.  Returns (args, place in the room, a word about it)"""
        A = dict(d.get("inputs") or {}); names = [a["name"] for a in c["call"]["args"]]; q = None; word = ""
        if d.get("x") is not None and d.get("y") is not None:
            pic = d.get("picture") or "front"
            if pic not in look.P: raise ValueError("I have no picture called %s" % pic)
            p, seen = look.place(pic, d["x"], d["y"])
            if not seen:
                word = "That is farther away than I can measure (5 m); I went 4 m in its direction."
                if "up" in names: raise ValueError("I cannot measure where that is")
            q = to_room(look.me, p); r = to_me(self.w.pose(), q); A |= {k: round(float(v), 3) for k, v in zip(("ahead", "left", "up"), r) if k in names}
        self.shelf.fit(c, A); return A, q, word

    def walk_early(self, name):
        """while a walk comes to its end: look and think about what comes next"""
        w, tick, box, n = self.w, self.w.tick, [], len(self.w.__dict__.get("go_trace", []))
        def hooked():
            tick(); t = w.__dict__.get("go_trace", ())
            if not box and len(t) > n and t[-1][-1] < EARLY: box.append(self.ask("I am on my way and will be there soon. Suppose I arrive: what do I do then? %s" % self.hands()))
        w.tick = hooked; return box

    def go(self):
        text = "My goal: %s\n%s%s" % (self.goal, self.hands(), self.remembered); ready = None; bad = 0
        while len(self.steps) < self.most:
            early = ready is not None; a = ready or self.ask(text); ready = None; paused = self.wait(a); step = dict(early=early, think_s=round(a.took, 2), pause_s=round(paused, 2), at_s=round((self.w.steps - self.w.t_errand) * DT, 1))
            if a.error: return "the model failed", a.error
            try:
                d = read(a.text); do = d["do"].strip().lower()
                if do in ("finished", "nothing fits"):
                    if early: text = "I arrived. %s" % self.hands(); self.steps.append(step | dict(answer=d, result="thought on the way, so I look again")); continue
                    self.steps.append(step | dict(answer=d)); self.say(d); return do, d.get("why") or d.get("see") or ""
                name = next((n for n in self.shelf.names() if n == d["do"].strip()), None)
                if name is None: raise ValueError("I have no skill called %s" % d["do"])
                c = self.shelf.card(name); A, q, word = self.inputs(c, d, a.look)
                if early and q is not None and "up" in A and not still_there(self.w, q): self.steps.append(step | dict(answer=d, result="no longer seen there, so I look again")); text = "I arrived. What I had planned on the way was no longer where I saw it. %s" % self.hands(); continue
                bad = 0
            except (ValueError, TypeError, AttributeError) as x:
                bad += 1; self.steps.append(step | dict(answer=(a.text or "")[:500], result="no use: %s" % x)); text = "Nothing happened: %s. %s" % (x, self.hands())
                if bad == 3: return "no usable answer", str(x)
                continue
            if {"ahead", "left", "up"} <= set(A) and not self.exam: self.refuse(A)
            self.early_used += early; self.say(d); self.log.write(json.dumps(dict(order=[name] + ["%s %s" % x for x in A.items()], world=self.w.name)) + "\n"); self.log.flush(); s = self.w.steps
            box = self.walk_early(name) if self.early and "go_to" in c.get("orders", []) else []
            try: r = self.shelf.run(BOT(self.w), name, A)
            finally: self.w.__dict__.pop("tick", None)
            m = (self.w.steps - s) * DT; self.move += m; self.steps.append(step | dict(answer=d, skill=name, version=c["version"], args=A, result=r, move_s=round(m, 1))); self.say(r)
            if self.w.fell: return "I fell", r["why"]
            if self.w.steps >= self.w.limit: return "my time is over", r["why"]
            told = "%s: %s, %s. %s%s" % (name, "worked" if r["ok"] else "did not work", r["why"], json.dumps(r["measured"]), " " + word if word else "")
            if r["ok"] and box: ready = box[0]; text = told
            else:
                if box: self.wait(box[0]); told += " What I planned on the way does not count."
                text = told + " " + self.hands()
        return "too many steps", ""

    def refuse(self, A):
        """the ban on exam things needs the truth, so it is the harness that looks, and the agent never hears of it"""
        d, m = self.w.d, self.w.m; q = d.qpos[3:7]; y = math.atan2(2 * (q[0] * q[3] + q[1] * q[2]), 1 - 2 * (q[2] ** 2 + q[3] ** 2)); p = to_room((d.qpos[0], d.qpos[1], y), (A["ahead"], A["left"], A["up"]))
        for b, kind in T.exam_things(self.w.name).items():
            import mujoco
            i = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "room/" + b)
            if i >= 0 and np.linalg.norm(d.xpos[i] - p) < .15: raise PermissionError("the %s in %s is an exam thing" % (kind, self.w.name))


def recalled(b, goal, shelf):
    """what I remember about goals like this: which skills did it, and how often that was measured"""
    P = b.playbook(goal, {n: shelf.stable(n) for n in shelf.names()}); L = ["- `%s`: %s" % (p["skill"], ", ".join(x for x in ("worked %d of %d times, measured" % (p["worked"], p["of"]) if p["of"] else "", "%d more with an earlier version" % p["older"] if p["older"] else "", "%d more that I only believe" % p["believed"] if p["believed"] else "") if x)) for p in P[:3]]
    return "\nWhat I did before for goals like this:\n" + "\n".join(L) if L else ""


def experience(b, r):
    """an errand becomes one memory.  Measured only if a referee said ok or not ok; what I believe about it stays a belief"""
    S = [s for s in r["steps"] if s.get("skill")]; names = list(dict.fromkeys(s["skill"] for s in S)); v = {s["skill"]: s["version"] for s in S}; j = r["referee"].get("ok") if isinstance(r["referee"], dict) else None; m = isinstance(j, bool) and bool(r.get("record"))
    t = "%s It ended: %s%s." % (" Then ".join("%s: %s, %s." % (s["skill"], "worked" if s["result"]["ok"] else "did not work", s["result"]["why"]) for s in S) or "I used no skill.", r["end"], " (%s)" % str(r["why"])[:200] if r["why"] else "")
    return b.remember("executor", r["instruction"], t, "happened", " + ".join(names) or None, " + ".join(v[n] for n in names) or None, j if m else r["end"] == "finished", os.path.relpath(r["record"], os.path.dirname(HERE)) if r.get("record") else None, harness=m)


def BOT(w): from .serve import Hands; return Hands(w)


def run(instruction, world=None, robot=None, model=MODEL, mind=None, referee=None, shelf=None, label=None, noise=3, limit_s=240, most=12, early=True, exam=False, say=lambda x: None, record=True, memory=None):
    """robot: a ready robot, or a function that makes one (it is asked for only when the model is ready); otherwise one is made in `world` and given back at the end.
    referee: function(robot) -> (after every 20 ms, at the end); both may be None; what the second one answers comes back as r["referee"], and the agent never sees it.
    exam: exam things are allowed (only for the one who holds the exam)
    memory: the shared memory (brain.Brain).  Usually on; off in an exam, without a record, and with G1_BRAIN=0"""
    mine = memory is None and record and not exam and B.on(); memory = B.Brain() if mine else memory
    shelf = shelf or SH.SHELF; mind = mind or Claude(model); own = robot is None or callable(robot); w = None; t0 = time.time()
    if own and robot is None and not exam: T.refuse(world)
    try:
        told = recalled(memory, instruction, shelf) if memory else ""      # before the robot's time starts
        mind.start(WHO % ("\n".join("- " + shelf.line(n) for n in shelf.names()), *SIZE["front"], *SIZE["wide"])); from . import robot as R
        w = R.Robot(world, label=label or "Errand: " + instruction, limit_s=limit_s, noise=noise) if robot is None else robot() if own else robot
        w.t0 = w.t_errand = w.steps; w.limit = w.steps + int(limit_s / DT); E = Errand(w, instruction, mind, shelf, early, most, say, exam); E.remembered = told; every, at_end = referee(w) if referee else (None, None); real = type(w).tick
        if every:
            class Watched(type(w)):
                def tick(s): real(s); every()
            w.__class__ = Watched
        try: end, why = E.go()
        except RuntimeError as x: end, why = ("I fell" if w.fell else "my time is over"), str(x)
        finally: E.log.close(); w.__dict__.pop("tick", None)
        if at_end and not w.fell:      # it stands 2 s before anybody judges
            w.limit = max(w.limit, w.steps + 150); w.v[:] = 0
            try: w.run(2.)
            except RuntimeError: pass
        r = dict(instruction=instruction, world=w.name, end=end, why=why, steps=E.steps, decisions=E.asked, thought_early=E.early_used, thinking_s=round(E.think, 1), waiting_s=round(E.pause, 1), moving_s=round(E.move, 1), robot_s=round((w.steps - w.t_errand) * DT, 1), real_s=round(time.time() - t0, 1), cost_usd=round(mind.cost, 4), tokens=mind.tokens, model=getattr(mind, "model", "stand-in"), skills={n: shelf.stable(n) for n in shelf.names()}, referee=at_end() if at_end else None)
        if record: r["record"] = keep(r, E, w)
        if memory: r["memory"] = experience(memory, r)
        return r
    finally:
        mind.close()
        if mine: memory.close(engine=True)
        if own and w is not None and hasattr(w, "done"): w.done()


def keep(r, E, w):
    d = os.path.join(HERE, "out", "errands", time.strftime("%Y%m%d_%H%M%S_") + re.sub(r"\W+", "-", r["instruction"].lower())[:40]); os.makedirs(d, exist_ok=True)
    for i, k in enumerate(E.looks): [open(os.path.join(d, "%02d_%s.jpg" % (i + 1, n)), "wb").write(j) for n, j in zip(("front", "wide"), k.jpg)]
    json.dump(r, open(os.path.join(d, "errand.json"), "w"), indent=1, default=str); open(os.path.join(d, "calls.txt"), "w").write("\n\n".join("## %s\n%s" % (n, "\n".join(t)) for n, t in w.__dict__.get("skill_trace", []))); np.savez_compressed(os.path.join(d, "motion.npz"), q=np.array(w.reel), world=w.name); return d


def tell(r): return "%s: %s%s\n%d decisions, %d of them used from thinking on the way. Thinking %.1f s, of which my body waited %.1f s; moving %.1f s; %.1f s in all. %.3f $" % (r["instruction"], r["end"], " (%s)" % r["why"] if r["why"] else "", r["decisions"], r["thought_early"], r["thinking_s"], r["waiting_s"], r["moving_s"], r["robot_s"], r["cost_usd"])


if __name__ == "__main__":
    a = sys.argv[1:]; m = MODEL
    if "--model" in a: i = a.index("--model"); m = a[i + 1]; del a[i:i + 2]
    if len(a) != 2: sys.exit(__doc__)
    print(tell(run(a[0], a[1], model=m, say=lambda x: print(json.dumps(x, default=str)[:300], flush=True))))
