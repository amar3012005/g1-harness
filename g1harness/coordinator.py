"""The coordinator's bookkeeping.  Deciding what is good is not left to any agent: rooms and gate do that.
One round:  run the stable skills -> reports -> each failure goes to the owner of its first fault -> owners work side by side, each in a copy of its own skill -> every new version alone against the stable one -> gate -> stable or kept as a draft with its result."""
import os, json, shutil, time
from . import ROOT, bench, runner
from .events import Usual
from .gate import decide
from .library import Library, digest
from .memory import Memory
from .report import Report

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
    """failed runs, grouped by who looks at them first"""
    out = {}
    for r in results:
        if not r["right"]: out.setdefault(r["report"]["owner"], []).append(r)
    return out


def brief(owner, step, skill, failed, results, lib, mem):
    good, C = sum(r["right"] for r in results), by_case(results); L = ["# You are the %s of a Unitree G1" % owner, OWNERS[owner]["about"], "Read RULES.md first. Your skill `%s` is in `skill/`; everything it uses from others is in `others/` (read only)." % skill, "",
        "# How it stands", "Step '%s': %d of %d right. %s" % (step, good, len(results), ", ".join("%s %d of %d" % (c, sum(v), len(v)) for c, v in C.items())), "", "# The failures that point at you", ""]
    for r in failed[:4]: L += ["## %s, %s shelf, room %d" % (r["part"], r["report"]["where"]["shelf"], r["room"]), Report(**r["report"]).text(), "", "What my body did at the end:", "```"] + [t[:240] for t in r["trace"] if "sense()" not in t][-14:] + ["```", ""]
    cases = {r["part"] for r in failed}; M = [m for c in sorted(cases) for m in mem.recall(3, step=step, part=c)]; T = [e for e in lib.book(skill)["versions"]]
    L += ["# What I lived through before", mem.tell(M), "", "# Earlier versions of this skill"] + ["- %s (%s): %s. %s" % (e["id"], e["status"], e["note"], "; ".join(p.get("note") or "" for p in e["proof"])) for e in T]
    return "\n".join(L + ["", "# What to do", "Find the one cause, change your skill, and write your answer. If you change nothing, leave `skill/` as it is and say why."])


def begin(step, lib=None, mem=None, take=None, folder=None, parts=None):
    """run the stable skills and hand out the failures.  Returns the folder of the round"""
    lib, mem = lib or Library(), mem or Memory(); lib_ok(lib); F = bench.rooms(step, take, parts, folder); R = bench.run(lib, step, [{}], F)[0]; d = os.path.join(ROOT, "runs", time.strftime("%Y%m%d_%H%M%S_") + step.replace(" ", "_")); os.makedirs(d); J = {}
    for o, failed in sort_out(R).items():
        S = [s for s in OWNERS.get(o, {}).get("skills", []) if s in lib.names() and not lib.book(s)["protected"]]
        s = next((s for s in S if s.replace("-", " ") == step), S[0] if S else None)
        if s is None: continue                                           # protected (legs) or unknown: a person decides
        w = os.path.join(d, o); runner.job(w, brief(o, step, s, failed, R, lib, mem), NEEDS, {"skill": lib.path(s), "RULES.md": os.path.join(ROOT, "owners", "RULES.md")}); J[o] = dict(folder=w, skill=s, base=lib.stable(s), rooms=[r["room"] for r in failed])
        for n in lib.names():
            if n != s and lib.stable(n): shutil.copytree(lib.path(n), os.path.join(w, "others", n), dirs_exist_ok=True)
    json.dump(dict(step=step, files=F, jobs=J, referees=[digest(p) for p in REFEREES], right=sum(r["right"] for r in R), of=len(R), left_over=[o for o in sort_out(R) if o not in J]), open(os.path.join(d, "round.json"), "w"), indent=1); json.dump(R, open(os.path.join(d, "stable.json"), "w")); return d


def lib_ok(lib):
    for n in lib.names(): lib.check(n)


def compare(lib, skill, v, step, files):
    """v against the stable version: first in the step it is meant for, then in every other step that uses the skill.  Returns (accepted, reasons, right, was, of)"""
    O, N = {}, {}
    for st in [step] + [x for x, S in STEPS.items() if skill in S and x != step]:
        F = files if st == step else bench.rooms(st, 15 if st == "pick up" else None); case = lambda R: {"%s, %s" % (st, c): x for c, x in by_case(R).items()}; o, n = [case(R) for R in bench.run(lib, st, [{}, {skill: v}], F)]
        worse = [c for c in o if sum(n[c]) < sum(o[c])]
        if worse:                                                        # one unlucky run must not decide: both once more in these rooms
            again = [f for f in F if "%s, %s" % (st, os.path.basename(f).split("_")[0]) in worse]
            for T, R in zip((o, n), bench.run(lib, st, [{}, {skill: v}], again)):
                for c, x in case(R).items(): T[c] += x
        O.update(o); N.update(n); ok, why = decide(O, N)
        if not ok: break                                                 # lost already: the other steps need not run
    t = lambda T: sum(map(sum, T.values())); return ok, why, t(N), t(O), sum(map(len, N.values()))


def finish(d, lib=None, mem=None, accept=True):
    """all answers are there: test every new version, one after the other, each against what is stable at that moment"""
    lib, mem = lib or Library(), mem or Memory(); r = json.load(open(os.path.join(d, "round.json"))); still = runner.open_jobs([j["folder"] for j in r["jobs"].values()])
    if os.path.exists(os.path.join(d, "result.json")): raise RuntimeError("this round is finished already")
    if still: raise RuntimeError("still open: " + ", ".join(still))
    if [digest(p) for p in REFEREES] != r["referees"]: raise RuntimeError("the harness itself was changed during the round; nothing is accepted")
    lib_ok(lib); out = []
    for o, j in r["jobs"].items():
        a = runner.answer(j["folder"]); s = j["skill"]; w = os.path.join(j["folder"], "skill"); seen = "failures in rooms %s" % j["rooms"]; when = dict(step=r["step"])
        if digest(w) == lib.version(s, j["base"])["sha256"]:
            mem.save(seen, "nothing", a["not_mine"] or "no change proposed", when, a["cause"], o, False); out.append(dict(owner=o, skill=s, version=None, accepted=False, why=[a["not_mine"] or "no change"])); continue
        v = lib.save(s, w, a["changed"], o, {n: lib.stable(n) for n in USES.get(s, [])}); now = lib.stable(s); ok, why, right, was, of = compare(lib, s, v, r["step"], r["files"])
        lib.prove(s, v, dict(kind="gate", passed=ok, against=now, right=right, was=was, of=of, note="%d of %d right, stable had %d. %s" % (right, of, was, "; ".join(why))))
        if ok and accept: lib.promote(s, v)
        mem.save(seen, a["changed"], "%d of %d right, before %d: %s" % (right, of, was, "accepted" if ok else "refused, " + "; ".join(why)), when, a["cause"], o, ok, proof="%s %s" % (s, v)); out.append(dict(owner=o, skill=s, version=v, accepted=ok, right=right, was=was, of=of, why=why, lesson=a["lesson"]))
    json.dump(out, open(os.path.join(d, "result.json"), "w"), indent=1); return out
