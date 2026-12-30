"""The coordinator's bookkeeping.  Deciding what is good is not left to any agent: rooms and gate do that.
One round:  run the stable skills -> reports -> each failure goes to the owner of its first fault -> owners work side by side, each in a copy of its own skill -> every new version alone against the stable one -> gate -> stable or kept as a draft with its result."""
import os, json, shutil, time
from . import ROOT, bench, runner
from .events import Usual
from .gate import decide
from .library import Library, digest
from .memory import Memory
from .report import Report
import brain

OWNERS = json.load(open(os.path.join(ROOT, "owners", "owners.json")))
NEEDS = {"cause": ("text", "the one cause, with the numbers that show it"), "changed": ("text", "what you changed and why that removes the cause; empty if you changed nothing"), "not_mine": ("text", "empty, or whose fault it is and why"), "lesson": ("text", "one sentence worth remembering, true beyond this one room")}
USES = {"pick-up": ["see", "arm-motion"], "set-down": ["see", "pick-up", "arm-motion"]}          # what a skill calls; walk is in the body
STEPS = {"pick up": ["see", "arm-motion", "pick-up"], "set down": ["see", "arm-motion", "pick-up", "set-down"]}      # what runs in a step: a change to any of these is tested in it
REFEREES = [os.path.join(ROOT, "g1harness"), os.path.join(ROOT, "owners")]


def owner_of(skill): return next(o for o, d in OWNERS.items() if skill in d["skills"])
def by_case(R): 
    out = {}
    for r in R: out.setdefault(r["part"], []).append(r["right"])
    return out


def learn_usual(step, results):
    """remember what good runs of this step feel like"""
    f = os.path.join(ROOT, "memory", "usual.json"); T = json.load(open(f)) if os.path.exists(f) else {}; T[step] = Usual.learn([r["report"]["events"] for r in results if r["right"]]).table; json.dump(T, open(f, "w"), indent=1); return T[step]


def sort_out(results):
    """rooms that failed, the most stubborn first, grouped by who looks at them first (the owner most of their runs point at).  Rooms that failed only once in several runs are left out as long as there are others"""
    R = {}
    for r in results: R.setdefault((r["part"], r["room"]), []).append(r)
    n = max(map(len, R.values())); bad = [(k, [x for x in v if not x["right"]], v) for k, v in R.items()]; firm = [b for b in bad if len(b[1]) >= max(1, (n + 1) // 2)] or [b for b in bad if b[1]]; out = {}
    for k, f, v in sorted(firm, key=lambda b: -len(b[1])): O = [x["report"]["owner"] for x in f]; out.setdefault(max(OWNERS, key=O.count) if any(o in OWNERS for o in O) else "hand", []).append(dict(part=k[0], room=k[1], failed=f, good=[x for x in v if x["right"]], runs=len(v)))
    return out


def _trace(r, n=16): return ["```"] + [t[:420] for t in r["trace"] if "sense()" not in t and "capture(" not in t][-n:] + ["```"]


def brief(owner, step, skill, failed, results, lib, mem):
    good, C = sum(r["right"] for r in results), by_case(results); L = ["# You are the %s of a Unitree G1" % owner, OWNERS[owner]["about"], "Read RULES.md first. Your skill `%s` is in `skill/`; everything it uses from others is in `others/` (read only)." % skill, "",
        "# How it stands", "Step '%s': %d of %d right (every room several times with other sensor noise). %s" % (step, good, len(results), ", ".join("%s %d of %d" % (c, sum(v), len(v)) for c, v in C.items())), "", "# The rooms that keep failing", "Behind `|| part really` stands what the part truly did. You may use it to find the cause; your skill never gets it.", ""]
    for g in failed[:4]:
        r = g["failed"][0]; L += ["## %s, %s shelf, room %d: failed %d of %d" % (g["part"], r["report"]["where"]["shelf"], g["room"], len(g["failed"]), g["runs"]), Report(**r["report"]).text(), "", "What my body did:"] + _trace(r) + (["Pictures of the end: `%s`" % r["picture"]] if r.get("picture") else [])
        ok = g["good"][0] if g["good"] else next((x for x in results if x["right"] and x["part"] == g["part"] and x["shelf"] == r["shelf"]), None)
        if ok: L += ["", "For comparison, %s, which went well:" % ("the same room with other noise" if g["good"] else "the same part in room %d" % ok["room"])] + _trace(ok)
        L.append("")
    once = sorted({(r["part"], r["room"]) for r in results if not r["right"]} - {(g["part"], g["room"]) for g in failed}); cases = {g["part"] for g in failed}; M = {m["id"]: m for m in mem.recall(6, step=step) + [m for c in sorted(cases) for m in mem.recall(3, step=step, part=c)]}
    L += ["# Failed now and then (do not chase one by one)", ", ".join("%s %d" % k for k in once) or "none", "", "# What was tried before", mem.tell(list(M.values())), "", "# Earlier versions of this skill (all in the library, also the refused ones)"] + ["- %s (%s): %s %s" % (e["id"], e["status"], e["note"][:300], "; ".join(p.get("note") or "" for p in e["proof"])) for e in lib.book(skill)["versions"]]
    return "\n".join(L + ["", "# What to do", "1. Find a cause that explains more than one failure. 2. Change your skill. 3. Try it: `%s try .` run in this folder. It plays the rooms above with your version and with the stable one and shows what happened; you have %d tries. `--rooms shock` or `--rooms 65000,55009` chooses others. 4. Read the result, improve, try again. 5. Before you finish, try rooms you did not work on: a trick for a few rooms will be refused. Leave your best version in `skill/`, then write your answer. If nothing helped, put `skill/` back as it was and say what you learned." % (os.path.join(ROOT, "g1"), TRIES)])


NOISES, TRIES = (0, 1, 2), 8


def begin(step, lib=None, mem=None, take=None, folder=None, parts=None, noises=NOISES):
    """run the stable skills and hand out the failures.  Returns the folder of the round"""
    lib, mem = lib or Library(), mem or Memory(); lib_ok(lib); F = bench.rooms(step, take, parts, folder); R = [r for k in noises for r in bench.run(lib, step, [{}], F, shake=k, inside=True)[0]]; d = os.path.join(ROOT, "runs", time.strftime("%Y%m%d_%H%M%S_") + step.replace(" ", "_")); os.makedirs(d); J = {}; G = sort_out(R)
    for o, failed in G.items():
        S = [s for s in OWNERS[o]["skills"] if s in lib.names() and not lib.book(s)["protected"]]
        s = next((s for s in S if s.replace("-", " ") == step), S[0] if S else None)
        if s is None: continue                                           # protected (legs) or unknown: a person decides
        w = os.path.join(d, o); runner.job(w, brief(o, step, s, failed, R, lib, mem) + brain.section("%s %s %s: %s" % (step, s, o, "; ".join(sorted({x["report"]["outcome"] for g in failed[:4] for x in g["failed"][:1]})))), NEEDS, {"skill": lib.path(s), "RULES.md": os.path.join(ROOT, "owners", "RULES.md")}); J[o] = dict(folder=w, skill=s, base=lib.stable(s), rooms=[g["room"] for g in failed])
        for n in lib.names():
            if n != s and lib.stable(n): shutil.copytree(lib.path(n), os.path.join(w, "others", n), dirs_exist_ok=True)
    json.dump(dict(step=step, files=F, noises=list(noises), jobs=J, referees=[digest(p) for p in REFEREES], right=sum(r["right"] for r in R), of=len(R), left_over=[o for o in G if o not in J]), open(os.path.join(d, "round.json"), "w"), indent=1); json.dump(R, open(os.path.join(d, "stable.json"), "w")); return d


def attempt(folder, which=None, lib=None):
    """an agent tries the skill in its job folder.  Counted.  Returns the text it reads"""
    lib = lib or Library(); folder = os.path.abspath(folder); d, o = os.path.split(folder); r = json.load(open(os.path.join(d, "round.json"))); j = r["jobs"][o]; f = os.path.join(d, "tries_%s.json" % o); T = json.load(open(f)) if os.path.exists(f) else []
    if len(T) >= TRIES: return "No tries left (%d of %d used). Write your answer." % (len(T), TRIES)
    name = lambda p: os.path.basename(p)[:-4].split("_"); want = which.split(",") if which else [str(x) for x in j["rooms"][:6]]; F = [p for p in r["files"] if set(name(p)) & set(want)][:12]
    if not F: return "No such rooms. There are: " + ", ".join("_".join(name(p)) for p in r["files"])
    K = r["noises"] if len(F) <= 8 else r["noises"][:2]; O, N = [], []
    for k in K: a, b = bench.run(lib, r["step"], [{}, {j["skill"]: os.path.join(folder, "skill")}], F, shake=k, inside=True); O += a; N += b
    T.append(dict(rooms=want, right=sum(x["right"] for x in N), was=sum(x["right"] for x in O), of=len(N), code=digest(os.path.join(folder, "skill")))); json.dump(T, open(f, "w"), indent=1); shutil.copytree(os.path.join(folder, "skill"), os.path.join(d, "tried_%s" % o, "%02d" % len(T)), dirs_exist_ok=True)
    L = ["Try %d of %d: %d of %d right, the stable version %d." % (len(T), TRIES, T[-1]["right"], len(N), T[-1]["was"])] + ["  %-8s %d noise %d: %-9s (stable: %s)" % (y["part"], y["room"], y["shake"], y["why"], x["why"]) for x, y in zip(O, N)]
    for y in [y for y in N if not y["right"]][:4]: L += ["", "## %s, room %d, noise %d: %s" % (y["part"], y["room"], y["shake"], y["report"]["outcome"])] + ["First unusual: %s" % y["report"]["diverged"]] + _trace(y, 14) + (["Pictures: " + y["picture"]] if y.get("picture") else [])
    return "\n".join(L)


def lib_ok(lib):
    for n in lib.names(): lib.check(n)


def compare(lib, skill, v, step, files, log=None, noises=NOISES):
    """v against the stable version, pair by pair: first in the step it is meant for, then in every other step that uses the skill.  Returns (accepted, reasons, right, was, of)"""
    O, N, D = {}, {}, []
    for st in [step] + [x for x, S in STEPS.items() if skill in S and x != step]:
        F = files if st == step else bench.rooms(st, 15 if st == "pick up" else None); mine = st == step
        for k in noises:
            for x, y in zip(*bench.run(lib, st, [{}, {skill: v}], F, shake=k, inside=mine)): c = "%s, %s" % (st, x["part"]); O.setdefault(c, []).append(x["right"]); N.setdefault(c, []).append(y["right"]); D.append(dict(step=st, noise=k, part=x["part"], room=x["room"], old=x["why"], new=y["why"]))
            if log: json.dump(D, open(log, "w"), indent=1)
            if sum(map(sum, O.values())) - sum(map(sum, N.values())) >= 6: break      # hopeless: no need to go on
        ok, why = decide(O, N)
        if not ok: break                                                 # lost already: the other steps need not run
    t = lambda T: sum(map(sum, T.values())); return ok, why, t(N), t(O), sum(map(len, N.values()))


def finish(d, lib=None, mem=None, accept=True):
    """all answers are there: test every new version, one after the other, each against what is stable at that moment"""
    lib, mem = lib or Library(), mem or Memory(); r = json.load(open(os.path.join(d, "round.json"))); still = runner.open_jobs([j["folder"] for j in r["jobs"].values()])
    if os.path.exists(os.path.join(d, "result.json")): raise RuntimeError("this round is finished already")
    b = brain.Brain() if brain.on() else None; file = os.path.relpath(os.path.join(d, "result.json"), ROOT)
    if still: raise RuntimeError("still open: " + ", ".join(still))
    if [digest(p) for p in REFEREES] != r["referees"]: raise RuntimeError("the harness itself was changed during the round; nothing is accepted")
    lib_ok(lib); out = []
    for o, j in r["jobs"].items():
        a = runner.answer(j["folder"]); s = j["skill"]; b and brain.keep_answer(b, o, "%s: %s" % (r["step"], s), a, file); w = os.path.join(j["folder"], "skill"); seen = "failures in rooms %s" % j["rooms"]; when = dict(step=r["step"])
        if digest(w) == lib.version(s, j["base"])["sha256"]:
            mem.save(seen, "nothing", a["not_mine"] or "no change proposed", when, a["cause"], o, False); out.append(dict(owner=o, skill=s, version=None, accepted=False, why=[a["not_mine"] or "no change"])); continue
        v = lib.save(s, w, a["changed"], o, {n: lib.stable(n) for n in USES.get(s, [])}); now = lib.stable(s); ok, why, right, was, of = compare(lib, s, v, r["step"], r["files"], os.path.join(d, "gate_%s_%s.json" % (s, v)), r.get("noises", NOISES))
        lib.prove(s, v, dict(kind="gate", passed=ok, against=now, right=right, was=was, of=of, note="%d of %d right, stable had %d. %s" % (right, of, was, "; ".join(why))))
        if ok and accept: lib.promote(s, v)
        b and b.remember("coordinator", "%s: %s" % (r["step"], s), "%s %s against the stable one: %d of %d right, before %d: %s" % (s, v, right, of, was, "accepted" if ok else "refused, " + "; ".join(why)), "happened", s, v, ok, file, harness=True)
        mem.save(seen, a["changed"], "%d of %d right, before %d: %s" % (right, of, was, "accepted" if ok else "refused, " + "; ".join(why)), when, a["cause"], o, ok, proof="%s %s" % (s, v)); out.append(dict(owner=o, skill=s, version=v, accepted=ok, right=right, was=was, of=of, why=why, lesson=a["lesson"]))
    json.dump(out, open(os.path.join(d, "result.json"), "w"), indent=1); b and b.close(engine=True); return out


def open_rounds():
    """rounds without a result.  While there is one, g1harness/ and owners/ must not be changed"""
    R = os.path.join(ROOT, "runs"); return [os.path.join(R, n) for n in sorted(os.listdir(R)) if os.path.exists(os.path.join(R, n, "round.json")) and not os.path.exists(os.path.join(R, n, "result.json"))] if os.path.isdir(R) else []


def give_up(d, why):
    """closes a round without testing anything.  Nothing is accepted; every draft stays where it is"""
    if os.path.exists(os.path.join(d, "result.json")): raise RuntimeError("this round is finished already")
    if not str(why).strip(): raise ValueError("say why")
    r = json.load(open(os.path.join(d, "round.json"))); out = [dict(owner=o, skill=j["skill"], version=None, accepted=False, given_up=True, why=["given up: " + why]) for o, j in r["jobs"].items()]; json.dump(out, open(os.path.join(d, "result.json"), "w"), indent=1); return out
