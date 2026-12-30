"""One goal in plain words in, a proven skill out.  This file only leads: agents write plans and skills, the simulator and the referee say what is true.

    ./g1 learn "GOAL" [--task NAME] [--agents desk|claude] [--dollars 5]        the same line again goes on where it stopped

Steps: world -> plan -> practice -> (first fault -> its part, with the saved moment -> practice) ... -> prove -> keep.
Everything stands in learning/NAME/state.json after every step, so it can be stopped at any time.  A video is not needed; what was learned from one (./g1 watch) goes into the plan with --video NAME.
Agents: "desk" leaves every job as a folder with BRIEF.md for whoever is there; "claude" starts Claude Code; a function(folder, model, dollars) -> what went wrong or None stands in for them in tests."""
import hashlib, json, os, re, shutil, time, numpy as np
import brain as B
from g1harness import runner
from . import plan as PL, play as PY
from .. import practice as P, shelf as SH
from ..bench import referee as F, scene as S
ROOT = PL.ROOT; HOME = os.environ.get("G1_LEARNING", os.path.join(ROOT, "learning")); PLANS = os.environ.get("G1_PLANS", os.path.join(ROOT, "homes", "plans")); HERE = os.path.dirname(os.path.abspath(__file__))
PART = "claude-haiku-5-5"; TURNS = 3; REPLAYS = 20; PRACTICE = (1, 2, 3); CHECKS, ENOUGH = 5, 4; FIXES = 8; TWICE = 2      # a part gets the same fault twice, then the coordinator looks at it
JOB = dict(coordinator=1.5, part=1.)      # most dollars for one job
WHO = dict(hand="hands", arm="arms", legs="legs", eyes="eyes")


def slug(t): return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", t.lower())).strip("-")[:48].strip("-")
def digest(o): return hashlib.sha1(json.dumps(o, sort_keys=True).encode()).hexdigest()[:12]
class Stop(Exception): """nothing more can be done now; the reason is for people"""


class Learn:
    def __init__(self, d, agents="desk", play=PY.play, checker=None, say=print, memory=None, shelf=None):
        self.d, self.agents, self.play, self.checker, self.say, self.shelf = d, agents, play, checker, say, shelf or SH.SHELF; self.b = memory if memory is not None else B.Brain() if B.on() else None; self.own = memory is None
        self.s = json.load(open(self.at("state.json"))); self.mine = SH.Shelf(self.at("shelf"))

    def at(self, *x): return os.path.join(self.d, *x)
    def keep(self): json.dump(self.s, open(self.at("state.json.new"), "w"), indent=1, default=str); os.replace(self.at("state.json.new"), self.at("state.json"))
    def note(self, text): self.s["diary"].append([time.strftime("%Y-%m-%d %H:%M:%S"), text]); self.say(text); self.keep()
    def cards(self): return {n: self.mine.card(n, self.s["versions"].get(n)) for n in self.mine.names()}
    def world(self, n): return "bench:%s:%d" % (self.s["task"], n)
    def challenge(self): return S.concrete(self.world(1))
    def left(self): return self.s["dollars"] - self.s["spent"]

    # ------------------------------------------------------------ work for agents
    def job(self, kind, owner, brief, needs, files=None, about="", more=None):
        """lays a job out; the loop stops at it until answer.json is there"""
        n = len(self.s["jobs"]) + 1; f = self.at("jobs", "%02d_%s_%s" % (n, owner, kind)); memory = B.section("%s %s" % (self.s["goal"], about), b=self.b) if self.b else ""
        runner.job(f, brief + memory, needs, files); self.s["jobs"].append(dict(folder=os.path.relpath(f, self.d), kind=kind, owner=owner, open=True, usd=None) | (more or {})); self.keep(); return f

    def ask(self):
        """the open job: its answer, or Stop"""
        j = self.s["jobs"][-1]; f = self.at(j["folder"]); a = self._answer(f)
        if a is None and self.agents != "desk":
            if j.get("running"): j["usd"] = (j["usd"] or 0.) + j["running"]; self.s["spent"] = round(self.s["spent"] + j.pop("running"), 4); self.note("this agent was interrupted; nobody knows what it cost, so I count the most it could have been")
            lead = j["owner"] == PL.LEAD; most = min(self.left(), JOB["coordinator" if lead else "part"])
            if most < .05: raise Stop("the money is used up: %.2f $ of %.2f $. Go on with a higher --dollars" % (self.s["spent"], self.s["dollars"]))
            j["running"] = round(most, 2); self.keep()
            bad = (claude if self.agents == "claude" else self.agents)(f, None if lead else PART, round(most, 2)); c = f + ".cost.json"; usd = json.load(open(c))["usd"] if os.path.exists(c) else 0. if callable(self.agents) else None
            if os.path.exists(c): os.remove(c)
            j.pop("running"); j["usd"] = (j["usd"] or 0.) + (most if usd is None else usd); self.s["spent"] = round(self.s["spent"] + (most if usd is None else usd), 4); self.keep()      # it did not say what it cost: count the most it could have been
            a = self._answer(f)
            if a is None: raise Stop("the %s gave no answer%s: %s" % (j["owner"], " (%s)" % bad if bad else "", j["folder"]))
        if a is None: raise Stop("open job: %s" % os.path.join(os.path.relpath(f, ROOT), "BRIEF.md"))
        j["open"] = False; self.keep(); return j, f, a

    def _answer(self, f):
        try: return runner.answer(f)
        except ValueError as x:      # it wrote something that cannot be read: put aside, asked again once more by the next run
            os.replace(os.path.join(f, "answer.json"), os.path.join(f, "answer.bad.json")); self.note("an answer could not be read and was put aside: %s" % str(x).replace(self.d + "/", "")); return None

    def turns(self, kind): return sum(j["kind"] == kind for j in self.s["jobs"][self.s["since"]:])
    def pending(self): return bool(self.s["jobs"]) and self.s["jobs"][-1]["open"]

    # ------------------------------------------------------------ step 1: a world to rehearse in
    def do_world(self):
        from ..explore import explorer as X
        s = self.s
        if not s["task"]:
            for d in S.FOLDERS:
                for t in S.tasks(d):
                    if _plain(S.load(t)["goal"]) == _plain(s["goal"]): s["task"] = t
            if s["task"]: self.note("there is a world for this goal already: %s" % s["task"])
        if s["task"]: S.concrete(self.world(1)); s["step"] = "plan"; s["since"] = len(s["jobs"]); self.keep(); return
        if not self.pending():
            if self.turns("world") >= TURNS: raise Stop("no fair world after %d proposals; the reasons are in state.json" % TURNS)
            f = self.job("world", PL.LEAD, WORLD % (s["goal"], self.said("world")), dict(challenge=("object", "one challenge as in FORMAT.md, with `name`, `goal` (the person's words, unchanged), `world`, `told`, `end`, `possible`"), thought=("text", "why this world is a fair rehearsal of the goal")), {"FORMAT.md": os.path.join(S.HERE, "FORMAT.md"), "body.json": os.path.join(S.HERE, "body.json")})
            for n, x in (("shelf", X.shelf(self.mine.root)), ("rooms", X.rooms()), ("known", X.known())): json.dump(x, open(os.path.join(f, n + ".json"), "w"), indent=1)
        j, f, a = self.ask(); c = a["challenge"]
        r = dict(accepted=False, name=c.get("name"), why=["the goal must be the person's words, unchanged"]) if _plain(str(c.get("goal"))) != _plain(s["goal"]) else X.decide(c, f, *([self.checker] if self.checker else []))
        if r["accepted"]: s["task"] = r["name"]; self.note("a new world to rehearse in: %s" % r["name"])
        else: s["said"]["world"] = r["why"]; self.note("this world was refused: " + "; ".join(r["why"]))

    def said(self, kind): return "\n# What the checker said to my last answer\n" + "\n".join("- " + x for x in self.s["said"][kind]) + "\n" if self.s["said"].get(kind) else ""

    # ------------------------------------------------------------ step 2: the plan
    def do_plan(self):
        s = self.s; c = self.challenge()
        if not self.pending():
            if not s["plan"] and self.known_plan(): return
            if self.turns("plan") >= TURNS: raise Stop("no usable plan after %d answers; the reasons are in state.json" % TURNS)
            now = "\n# The plan until now, and what happened\n%s\n\n%s\n" % ("```json\n%s\n```" % json.dumps(s["plan"], indent=1), s["why_again"]) if s["plan"] else ""
            shown = {k: c[k] for k in ("goal", "world", "told", "order", "end", "always", "limit_s") if k in c}; cards = "\n".join("- " + SH.Shelf.line(self.mine, n) for n in self.mine.names())
            self.job("plan", PL.LEAD, PLAN % (s["goal"], "\n".join("- **%s**: %s" % (o, d["about"]) for o, d in PL.owners().items()), cards, json.dumps(shown, indent=1), self.video(), now, self.said("plan")), dict(plan=("object", "the plan as in PLAN.md"), thought=("text", "why these stages, and where I expect it to fail first")), {"PLAN.md": os.path.join(HERE, "PLAN.md"), "FORMAT.md": os.path.join(S.HERE, "FORMAT.md")}, "how to plan it")
        j, f, a = self.ask()
        if isinstance(a["plan"].get("new"), dict): a["plan"]["new"] = {k: v for k, v in a["plan"]["new"].items() if k not in s["versions"]}      # written in the meantime: no longer new
        E = PL.check(a["plan"], c, self.cards())
        if E: s["said"]["plan"] = E; self.note("the plan was refused: " + "; ".join(E)); return
        self.take_plan(a["plan"]); self.note("the plan:\n" + "\n".join(PL.lines(s["plan"])))
        if self.b: self.b.remember(PL.LEAD, s["goal"], "Plan: " + " -> ".join("%s (%s, %s)" % (x["name"], x["owner"], x["skill"]) for x in s["plan"]["stages"]), "plan", proof=os.path.relpath(f, ROOT))

    def take_plan(self, p): s = self.s; s["plan"] = {k: p[k] for k in ("stages", "new") if p.get(k)}; s["said"].pop("plan", None); s["step"] = "practice"; s["since"] = len(s["jobs"]); s["done"] = {}; self.keep()

    def known_plan(self):
        """a plan that was proven for this task runs first, without any agent"""
        f = os.path.join(PLANS, os.path.basename(self.s["task"]).replace(".json", "") + ".json")
        if not os.path.exists(f): return False
        k = json.load(open(f))
        if any(P.digest(self.shelf.folder(n, v)) != k["digests"].get(n) for n, v in k["versions"].items()) or PL.check(k["plan"], self.challenge(), self.cards()): self.note("there is a proven plan, but its skills have changed; it does not count any more"); return False
        self.s["versions"] = dict(k["versions"]); self.take_plan(k["plan"]); self.s["known"] = True; self.s["places"] = [int(np.random.default_rng([307, int(time.time())]).integers(4, 100))]; self.note("I know this: a plan that worked %d of %d times. I try it first, without any agent" % (k["proof"]["passed"], k["proof"]["tried"])); return True

    def video(self):
        v = self.s.get("video")
        if not v: return ""
        d = os.path.join(ROOT, "tasks", v); return "\n# What we saw in a video of it\nIt shows somebody else's body; the order of things may help, the numbers do not count for us.\n" + "\n\n".join(open(os.path.join(d, n)).read()[:5000] for n in ("TASK.md", "DONT.md") if os.path.exists(os.path.join(d, n))) + "\n"

    # ------------------------------------------------------------ step 3: practice, and whose fault it was
    def key(self): return digest([self.s["plan"], self.s["versions"]])

    def run(self, places, noise=3, what="practice"):
        s = self.s; out = []
        for n in places:
            k = len(s["runs"]) + 1; r = next(iter(self.play([dict(plan=s["plan"], world=self.world(n), shelf=self.mine.root, versions=s["versions"], noise=noise, label="Learning: %s, %s place %d" % (s["name"], what, n), out=self.at("runs", "%03d" % k), pictures=what == "practice")])))
            r["out"] = self.at("runs", "%03d" % k); r["moments"] = {int(x): m for x, m in r["moments"].items()}
            s["runs"].append(dict(n=k, place=n, what=what, ok=r["ok"], why=r["why"], broke=r["broke"], key=self.key(), versions=dict(s["versions"]), seconds=r["seconds"], fault={x: r["fault"].get(x) for x in ("owner", "kind", "stage", "during", "at_s", "says")} if r["fault"] else None)); self.keep(); self.say("%s place %d: %s" % (what, n, "THE GOAL IS REACHED, %.0f s" % r["seconds"] if r["ok"] else r["why"])); r["fault"] and self.say("  first fault, at %.1f s, the %s: %s" % (r["fault"]["at_s"], r["fault"]["owner"], r["fault"]["says"]))
            if self.b and not r["broke"] and r["marks"]: self.remember(r, k)
            out.append(r); keep = {m["file"] for m in r["moments"].values()} if not r["ok"] else set()
            for d, _, F in os.walk(self.at("runs")): [os.remove(os.path.join(d, x)) for x in F if x.endswith(".bin") and os.path.join(d, x) not in keep]      # only the moments of the last failure are needed
            if not r["ok"] and what == "practice": break
        return out

    def remember(self, r, k):
        s = self.s; ST = s["plan"]["stages"]; used = list(dict.fromkeys(ST[m["stage"]]["skill"] for m in r["marks"] if not m.get("no_skill"))); v = {n: s["versions"].get(n) or (self.mine.stable(n) if n in self.mine.names() else "?") for n in used}; x = r["fault"]
        self.b.remember("coordinator", s["goal"], ("Reached the goal in %.0f s: %s." % (r["seconds"], ", then ".join(ST[m["stage"]]["name"] for m in r["marks"]))) if r["ok"] else "Not reached. First fault at %.1f s, the %s: %s" % (x["at_s"], x["owner"], x["says"]), "happened", " + ".join(used) or None, " + ".join(v.values()) or None, r["ok"], os.path.relpath(self.at("runs", "%03d" % k, "run.json"), ROOT), harness=True)

    def do_practice(self):
        s = self.s; key = self.key()
        if self.pending(): return self.repaired()
        for n in s["places"]:
            if s["done"].get(str(n)) == key: continue
            r = self.run([n])[0]
            if r["broke"]:
                if s["runs"][-2:] and all(x["broke"] for x in s["runs"][-2:]) and len(s["runs"]) > 1: raise Stop("the robot's run broke twice, that is the harness's fault: " + r["why"])
                return
            if r["ok"]: s["done"][str(n)] = key; self.keep(); continue
            return self.hand_out(r)
        s["step"] = "prove"; self.keep()

    def hand_out(self, r):
        """the fault goes to its part, with the moment from which it can try again"""
        s = self.s; x = r["fault"]
        if s.pop("known", None): s["places"] += [n for n in PRACTICE if n not in s["places"]]; self.note("the known plan does not work here: learning goes on from this fault")
        fixes = sum(j["kind"] == "fix" and not j.get("first") for j in s["jobs"])      # writing a skill for the first time is not a repair; the money ends that
        if fixes >= s["fixes"] and x["kind"] != "no skill": raise Stop("%d repairs were not enough. The last fault: the %s, %s" % (fixes, x["owner"], x["says"]))
        same = [j for j in s["jobs"] if j["kind"] == "fix" and (j["owner"], j["stage"], j["plan"]) == (x["owner"], x["stage"], digest(s["plan"]))]; mine = x["owner"] != PL.LEAD and x["stage"] in r["moments"]
        if not mine or len(same) >= TWICE: return self.plan_again(r, len(same))
        st = s["plan"]["stages"][x["stage"]]; k = st["skill"]; code = self.mine.folder(k, s["versions"].get(k)) if k in self.mine.names() else None; words = _what(s["plan"], r)
        if code is None: code = self.at("empty", k); os.makedirs(code, exist_ok=True); A = "bot" + "".join(", " + a["name"] for a in PL.card_of(s["plan"], k)["call"]["args"]); open(os.path.join(code, "run.py"), "w").write('"""%s"""\nimport numpy as np\n\n\ndef run(%s):\n    raise NotImplementedError("nobody has written this yet")\n' % (s["plan"]["new"][k]["does"], A))
        card = PY.card(self.mine, s["plan"], k); how = dict(holding="at the end I must feel something in my hands", empty="at the end my hands must be empty", said="my code returns True or False, or dict(ok=..., why=...): what I feel about it").get(card["call"].get("ok_when"), "it counts as done when my code runs to its end"); out = r["out"]
        f = self.job("fix", x["owner"], FIX % dict(who=WHO[x["owner"]], about=PL.owners()[x["owner"]]["about"], goal=s["goal"], plan="\n".join(PL.lines(s["plan"])), n=x["stage"] + 1, skill=k, new="Nobody has written it yet; I write it now." if x["kind"] == "no skill" else "It exists; I repair it.", file=os.path.basename(card["call"]["file"]), args=", ".join(["bot"] + ["%s (%s, %s)" % (a["name"], a["meaning"], a["unit"]) for a in card["call"]["args"]]), does=card["does"], needs=card["needs"], leaves=card["leaves"], how=how, means=means(st["check"]), what=words, g1=os.path.join(ROOT, "g1"), replays=REPLAYS, during="" if x["during"] == x["stage"] else " It plays on until the end of stage %d, where I lost it." % (x["during"] + 1)),
            dict(cause=("text", "what made it fail, with the numbers that show it"), changed=("text", "what I changed; empty if nothing"), result=("text", "what the last replay showed"), not_mine=("text", "empty, or which part's fault it is and why"), lesson=("text", "one sentence worth remembering, true beyond this one place")),
            {"skill": code, "BODY.md": os.path.join(ROOT, "homes", "hold", "BODY.md")}, "%s %s: %s" % (st["name"], k, x["says"]), dict(stage=x["stage"], during=x["during"], skill=k, first=x["kind"] == "no skill", plan=digest(s["plan"]), run=s["runs"][-1]["n"], place=s["runs"][-1]["place"], moment=r["moments"][x["stage"]], base=P.digest(code), replays=0, card=card))
        if os.path.exists(os.path.join(out, "calls.txt")): open(os.path.join(f, "calls.txt"), "w").write(calls(os.path.join(out, "calls.txt")))
        if os.path.exists(os.path.join(out, "pictures.jpg")): shutil.copy(os.path.join(out, "pictures.jpg"), f)
        for n in self.mine.names():
            if n != k: shutil.copytree(self.mine.folder(n, s["versions"].get(n)), os.path.join(f, "others", n), ignore=shutil.ignore_patterns("__pycache__"))
        self.keep()

    def repaired(self):
        """an answer to a fault: a new version of that skill on this task's own shelf; the real shelf is not touched"""
        s = self.s; j, f, a = self.ask(); k = j.get("skill"); self.b and B.keep_answer(self.b, j["owner"], s["goal"], {x: a.get(x) for x in ("cause", "changed", "result", "lesson")}, os.path.relpath(f, ROOT))
        code = os.path.join(f, "skill"); shutil.rmtree(os.path.join(code, "__pycache__"), ignore_errors=True)
        if P.digest(code) == j["base"]:
            self.note("the %s changed nothing: %s" % (j["owner"], a["not_mine"].strip() or "no reason given")); return self.plan_again(self.last(), 0)
        new = k not in self.mine.names()
        try: v = self.mine.add(k, code, (a["changed"] or "changed")[:300], dict(j["card"], uses=[]) if new else None)
        except (SyntaxError, ValueError) as x: self.note("the %s left code that cannot be used: %s" % (j["owner"], x)); return self.plan_again(self.last(), 0)
        s["versions"][k] = v; self.note("the %s %s: %s %s. %s" % (j["owner"], "wrote it" if new else "repaired it", k, v, a["changed"][:300]))

    def last(self): d = self.at("runs", "%03d" % self.s["runs"][-1]["n"]); return json.load(open(os.path.join(d, "run.json"))) | dict(out=d)

    def plan_again(self, r, tried):
        s = self.s; s["plan"]["new"] = {k: v for k, v in s["plan"].get("new", {}).items() if k not in self.mine.names()}; s["why_again"] = _what(s["plan"], r) + ("\n\nThe %s worked on this %d times and it still fails." % (r["fault"]["owner"], tried) if tried >= TWICE else ""); last = s["jobs"][-1] if s["jobs"] else None
        if last and last["kind"] == "fix":
            a = self._answer(self.at(last["folder"])) or {}
            if a.get("not_mine"): s["why_again"] += "\n\nThe %s says it is not its fault: %s" % (last["owner"], a["not_mine"])
        s["step"] = "plan"; s["since"] = len(s["jobs"]); self.note("the coordinator looks at the plan again"); s["fixes"] -= 1; self.keep()      # a new plan costs one repair

    # ------------------------------------------------------------ step 4 and 5: proof, and what stays
    def do_prove(self):
        s = self.s
        if not s["checks"]: s["checks"] = [int(x) for x in np.random.default_rng([211, len(s["runs"]), *s["name"].encode()]).choice(np.arange(100, 1000), CHECKS, replace=False)]; self.keep()
        done = [x for x in s["runs"] if x["what"] == "check" and x["key"] == self.key() and x["place"] in s["checks"] and not x["broke"]]
        for n in [n for n in s["checks"] if n not in {x["place"] for x in done}]:
            r = self.run([n], what="check")[0]
            if r["broke"]: raise Stop("a proof run broke, that is the harness's fault; go on to repeat it: " + r["why"])
            done.append(s["runs"][-1])
        ok = sum(x["ok"] for x in done); self.note("proof at %d places nobody practised at: %d worked" % (len(done), ok)); s["proof"] = dict(passed=ok, tried=len(done), date=time.strftime("%Y-%m-%d"), places=" ".join(self.world(x["place"]) for x in done), need=ENOUGH)
        if ok >= ENOUGH: s["step"] = "keep"; return self.keep()
        s["checks"] = []; s["places"] += [max(s["places"]) + i for i in (1, 2, 3)]      # the check places stay closed: more practice places instead
        if len(s["places"]) > 9: raise Stop("it works where I practised, but only %d of %d elsewhere" % (ok, len(done)))
        s["step"] = "practice"; self.keep()

    def do_keep(self):
        """only now the real shelf: a new skill is stored with its proof; a changed old one as a draft, its own gate decides whether everybody uses it"""
        s = self.s; V = {}; D = {}
        for k in dict.fromkeys(x["skill"] for x in s["plan"]["stages"]):
            v = s["versions"].get(k) or self.mine.stable(k); f = self.mine.folder(k, v); c = self.mine.card(k, v); new = k not in self.shelf.names()
            if not new and P.digest(f) == self.shelf.card(k)["digest"]: V[k] = self.shelf.stable(k); D[k] = P.digest(f); continue
            card = {x: c[x] for x in ("does", "call", "needs", "leaves", "tested", "limits", "origin", "licence", "test") if x in c} | (dict(owner=PL.owner_of(k, s["plan"]), uses=[], proof=[], tested="As a stage of \"%s\": %d of %d places nobody practised at." % (s["goal"], s["proof"]["passed"], s["proof"]["tried"]), limits=["Only tried inside this one plan."], test=dict(kind="plan", plan=os.path.basename(s["task"]).replace(".json", ""))) if new else {})
            V[k] = self.shelf.add(k, f, "learned for: %s" % s["goal"], card); D[k] = P.digest(self.shelf.folder(k, V[k])); self.note("%s %s is on the shelf%s" % (k, V[k], "" if new else " as a draft; `python -m homes.shelf gate %s %s` decides whether everybody gets it" % (k, V[k])))
        os.makedirs(PLANS, exist_ok=True); n = os.path.basename(s["task"]).replace(".json", ""); json.dump(dict(goal=s["goal"], task=n, plan=dict(stages=s["plan"]["stages"]), versions=V, digests=D, body=P.body(), proof=s["proof"], spent_usd=s["spent"]), open(os.path.join(PLANS, n + ".json"), "w"), indent=1, ensure_ascii=False); s["step"] = "done"; self.keep()
        self.note("done: %d of %d at new places, %.2f $, %d runs of the robot. The plan: homes/plans/%s.json" % (s["proof"]["passed"], s["proof"]["tried"], s["spent"], len(s["runs"]), n))

    # ------------------------------------------------------------ all of it
    def go(self, once=False):
        """until it is done, or until somebody is needed.  -> "done" or the reason why it stopped"""
        try:
            while self.s["step"] != "done":
                if self.s.get("known") and self.s["step"] == "prove": self.s["step"] = "done"; self.note("the known plan works; nothing to learn, no agent needed"); break
                getattr(self, "do_" + self.s["step"])()
                if once: return self.s["step"]
            self.s["stopped"] = None; self.keep(); return "done"
        except Stop as x: self.s["stopped"] = str(x); self.keep(); return str(x)
        finally:
            if self.b and self.own: self.b.close(engine=True)


def means(facts):
    """what a check measures, in the words of FORMAT.md: a part that only reads "facing it" has to guess facing what"""
    T = [[c.strip() for c in l.strip().strip("|").split("|")] for l in open(os.path.join(S.HERE, "FORMAT.md")) if l.startswith("| `")]; D = {c[0].strip("`"): c for c in T if len(c) == 3}
    return "\n".join("- `%s`: %s" % (json.dumps(f), D[f["fact"]][2] if f["fact"] in D else F.words(f)) for f in facts)


def calls(file, stage=0):
    """the record of a run from this stage on, short enough to read: the same order many times in a row is told once, with its first and last answer"""
    out = []; at = 0; run = []
    def close():
        out.extend(run if len(run) < 4 else [run[0], "          ... the same order %d more times ..." % (len(run) - 2), run[-1]]); run.clear()
    for l in open(file).read().split("\n"):
        m = re.match(r"## stage (\d+), ", l)
        if m: close(); at = int(m.group(1)) - 1
        if at < stage: continue
        k = l.split("s  ", 1)[-1].split(" -> ")[0] if " -> " in l else None
        if run and k != run_key: close()
        if k is None: out.append(l)
        else: run.append(l); run_key = k
    close(); return "\n".join(out)


def _plain(t): return " ".join(re.findall(r"[a-z0-9]+", t.lower()))
def _what(plan, r): return PY.tell(plan, r)


def start(goal, task=None, video=None, dollars=None, name=None, fixes=FIXES, shelf=None):
    """a new folder in learning/, or the one that is there for this goal"""
    if not str(goal).strip(): raise ValueError("say what the robot shall do")
    n = base = name or slug(goal); d = os.path.join(HOME, n); i = 1
    while os.path.exists(os.path.join(d, "state.json")):
        s = json.load(open(os.path.join(d, "state.json")))
        if s["step"] == "done" and _plain(s["goal"]) == _plain(goal): i += 1; n = "%s-%d" % (base, i); d = os.path.join(HOME, n); task = task or s["task"]; continue      # learned already: a new folder, which finds the proven plan and tries that first
        if _plain(s["goal"]) != _plain(goal): raise ValueError("learning/%s is for another goal: %s" % (n, s["goal"]))
        if dollars is not None and dollars != s["dollars"]: s["dollars"] = dollars; json.dump(s, open(os.path.join(d, "state.json"), "w"), indent=1)
        return d
    if task: S.load(task)
    if video and not os.path.exists(os.path.join(ROOT, "tasks", video, "TASK.md")): raise ValueError("nothing was learned from a video called %s yet: ./g1 watch %s VIDEO" % (video, video))
    os.makedirs(d); shutil.copytree((shelf or SH.SHELF).root, os.path.join(d, "shelf"), ignore=shutil.ignore_patterns("__pycache__", ".lock", "results.jsonl"))
    json.dump(dict(goal=goal.strip(), name=n, task=task, video=video, step="world", dollars=5. if dollars is None else dollars, spent=0., fixes=fixes, plan=None, versions={}, places=list(PRACTICE), checks=[], done={}, proof=None, jobs=[], since=0, said={}, runs=[], diary=[], why_again="", stopped=None), open(os.path.join(d, "state.json"), "w"), indent=1); return d


def claude(folder, model, dollars):
    import sys
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import agents_live as A
    old = runner.MODEL; runner.MODEL = model or old
    try: return A.work(folder, dollars=dollars, minutes=30, more=("Bash(%s replay:*)" % os.path.join(ROOT, "g1"),), lessons=False)
    finally: runner.MODEL = old


def replay(folder, whole=False, play=PY.play):
    """a part goes on from the moment before its stage, with the files in its folder.  -> the text it reads"""
    f = os.path.abspath(folder); d = os.path.dirname(os.path.dirname(f)); s = json.load(open(os.path.join(d, "state.json"))); j = next((j for j in s["jobs"] if os.path.abspath(os.path.join(d, j["folder"])) == f), None)
    if j is None or j["kind"] != "fix": raise ValueError("this is not the folder of a repair")
    book = f + ".replays.json"; L = json.load(open(book)) if os.path.exists(book) else []
    if len(L) >= REPLAYS: return "No replays left (%d used). Write your answer." % len(L)
    for r, _, F in os.walk(os.path.join(f, "skill")):
        for n in F:
            if n.endswith(".py"):
                try: compile(open(os.path.join(r, n)).read(), n, "exec")
                except SyntaxError as x: return "NOT RUN: %s line %s: %s" % (n, x.lineno, x.msg)
    code = f + ".code"; shutil.rmtree(code, ignore_errors=True); shutil.copytree(os.path.join(f, "skill"), code, ignore=shutil.ignore_patterns("__pycache__")); out = f + ".replay"; shutil.rmtree(out, ignore_errors=True)
    job = dict(plan=s["plan"], world="bench:%s:%d" % (s["task"], j["place"]), shelf=os.path.join(d, "shelf"), versions=s["versions"], folders={j["skill"]: code}, noise=3, label="Practice: the %s, %s" % (WHO[j["owner"]], s["plan"]["stages"][j["stage"]]["name"]), out=out, start=j["moment"], keep=False) | {"from": j["stage"]} | ({} if whole else {"to": j["during"]})
    r = next(iter(play([job]))); L.append(dict(ok=[c["ok"] for c in r["checks"] if c["stage"] == j["stage"]], why=r["why"], broke=r["broke"], whole=whole, code=P.digest(code))); json.dump(L, open(book, "w"), indent=1); last = os.path.join(f, "last"); shutil.rmtree(last, ignore_errors=True); os.makedirs(last)
    if os.path.exists(os.path.join(out, "calls.txt")): open(os.path.join(last, "calls.txt"), "w").write(calls(os.path.join(out, "calls.txt"), j["stage"]))
    if os.path.exists(os.path.join(out, "pictures.jpg")): shutil.copy(os.path.join(out, "pictures.jpg"), last)
    if r["broke"]: return "The run broke, that is not my fault: %s" % r["why"]
    notes = [l for l in open(os.path.join(last, "calls.txt")) if "  NOTE " in l][-14:] if os.path.exists(os.path.join(last, "calls.txt")) else []; text = PY.tell(s["plan"], r | dict(marks=r["marks"][r["begin"]:], begin=0, checks=[c for c in r["checks"] if c["stage"] >= j["stage"]]))
    if not whole: text = re.sub(r"\nThe goal: .*", "", text)
    code_err = [m["measured"]["code_stopped"] for m in r["marks"][r["begin"]:] if m.get("measured", {}).get("code_stopped")]
    return "Replay %d of %d.\n%s%s%s\nlast/ holds every call and pictures of this replay." % (len(L), REPLAYS, text, "\nMy code stopped: " + code_err[-1] if code_err else "", "\nMy notes:\n" + "".join(notes) if notes else "")


WORLD = """# I am the coordinator of a Unitree G1
It has two legs, two arms and two hands of three fingers. It rehearses in a simulated world before it acts.

# The goal, in the person's words
%s

# What I do now
There is no world yet in which this can be rehearsed. I write one challenge for it: the world, how the start varies, and the physical facts that are true when the goal is reached. The goal keeps the person's words.
- `FORMAT.md`: how a challenge is written, what can be built and measured
- `rooms.json`, `body.json`, `shelf.json`, `known.json`: the furnished rooms, how far the hands reach, the finished skills, the challenges that exist
A checker builds it and tries to cheat: standing still, falling, shoving, throwing. If that is enough to reach the goal, it is refused.
%s"""

PLAN = """# I am the coordinator of a Unitree G1
I lead; the parts of my body do the work. I decide the stages, who owns each, and how everybody sees that it worked. I write no movement code.

# The goal, in the person's words
%s

# The parts of my body
%s

# The skills on the shelf
%s

# Where it is rehearsed
```json
%s
```
This is one place of many: positions, heights and turns differ each time. The robot gets only the places of what stands in `told`.
%s%s
# What I do now
I write the plan as in `PLAN.md`; the facts for the checks are in `FORMAT.md`. A skill that nobody has yet I describe under `new`; its part writes it. Few stages, each with one clear check.
%s"""

FIX = """# I am the %(who)s of a Unitree G1
%(about)s I think as that part: what I feel, what I want, what I do next.

# The goal of the whole body, in the person's words
%(goal)s

# The plan
%(plan)s

# My stage is number %(n)d
The skill `%(skill)s`. %(new)s
- It is `skill/%(file)s`, called with: %(args)s. I may add files beside it.
- What it does: %(does)s
- Needs: %(needs)s
- Leaves: %(leaves)s
- How I notice that it worked: %(how)s

What the referee measures at the end of my stage:
%(means)s

# What happened
%(what)s

`calls.txt` holds every order of that run and the answer, `pictures.jpg` eight moments seen from the side (if it is there), `others/` the code of the other skills (to read), `BODY.md` everything my body can sense and do. My code runs alone with numpy and `bot`; `bot.note("...")` writes a line I can read afterwards.

# Trying
`%(g1)s replay .` in this folder puts the robot back to the moment before my stage and goes on with my present files.%(during)s It says what I felt and what was really true. `%(g1)s replay . --whole` plays the plan on to its end. I have %(replays)d of them; each takes under a minute and costs nearly nothing. One simple command at a time.

I change only files in `skill/`. I keep it general: things, heights and turns will be others. I find one cause in the numbers before I change something. If the fault is not mine, I change nothing and say whose it is. I am finished when the check of my stage is true in two replays, or when I cannot get further."""
