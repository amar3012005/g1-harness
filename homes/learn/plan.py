"""The plan of a task: its form, the checker in front of it, old TASK.md files as plans, and whose fault it was when a run fails.  No simulator, no model in this file.
check(plan, challenge, cards) -> [what is wrong]; an empty list is a good plan.      PLAN.md says the same for people and agents.
fault(plan, facts, marks, logs, bad, verdict) -> the first broken check in time and the part it belongs to."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); DT = .02
STAGE = {"name", "owner", "skill", "to", "inputs", "start", "check", "until", "fail"}; NEW = {"owner", "does", "needs", "leaves", "sense"}; SENSES = ("holding", "empty", "said"); MOST = 12; LEAD = "coordinator"
SETTLE = .4      # seconds a check must hold after a stage; LOST: seconds a kept check may be untrue before I call it lost
LOST = .5


def owners(): return json.load(open(os.path.join(ROOT, "owners", "owners.json")))
def owner_of(skill, plan=None):
    n = ((plan or {}).get("new") or {}).get(skill)
    return n.get("owner") if n else next((o for o, d in owners().items() if skill in d.get("habits", [])), None)


def card_of(plan, name):
    """the card of a skill that the plan asks for and nobody has written yet"""
    d = plan["new"][name]; far = any(s["skill"] == name and "to" in s for s in plan["stages"]); A = [dict(name=n, type="number", unit="m", meaning=m) for n, m in (("ahead", "the place, ahead of me"), ("left", "the same, to my left (minus: to my right)"), ("up", "the same, above the floor"))] if far else []
    return dict(name=name, does=d["does"], call=dict(file="versions/001/run.py", function="run", how="closed", args=A) | (dict(ok_when=d["sense"])), needs=d["needs"], leaves=d["leaves"], uses=[], tested="", proof=[], limits=[], origin="own, written by an agent", licence="own", owner=d["owner"], test=dict(kind="plan"))


def fail(text):
    """("stop", 0) | ("again", times) | ("back", stage name)"""
    t = str(text or "stop").strip(); m = re.fullmatch(r"again(?: ([1-3]))?", t)
    if t == "stop": return "stop", 0
    if m: return "again", int(m.group(1) or 1)
    if t.startswith("back to "): return "back", t[8:].strip()
    raise ValueError("fail is stop, again, again 2, or back to STAGE NAME")


def _same(a, b):
    """does a stage's check cover this fact of the goal?"""
    return a.get("fact") == b.get("fact") and all(a.get(k) == b.get(k) for k in ("thing", "to", "on", "inside", "near", "kind") if k in b)


def check(plan, challenge, cards):
    """challenge: a decided challenge (bench/scene.concrete).  cards: {skill: card} of the shelf"""
    from ..bench import check as C
    E = []
    if not isinstance(plan, dict): return ["the plan must be one JSON object"]
    if set(plan) - {"goal", "stages", "new"}: E.append("unknown entries: " + ", ".join(sorted(set(plan) - {"goal", "stages", "new"})))
    S, N = plan.get("stages"), plan.get("new") or {}; O = owners()
    if not isinstance(S, list) or not 1 <= len(S) <= MOST or not all(isinstance(s, dict) for s in S): return E + ["stages: a list of 1 to %d stages" % MOST]
    if not isinstance(N, dict): return E + ["new: an object, {name: what it does}"]
    for n, d in N.items():
        if not re.fullmatch(r"[a-z][a-z0-9]*(-[a-z0-9]+){0,4}", n): E.append("new: %r: small letters, digits and single hyphens" % n)
        if n in cards: E.append("new: %s is on the shelf already; use it, its owner can improve it" % n)
        if not isinstance(d, dict) or set(d) != NEW or not all(isinstance(v, str) and v.strip() for v in d.values()): E.append("new: %s needs exactly: %s, each a text" % (n, ", ".join(sorted(NEW)))); continue
        if d["owner"] not in O: E.append("new: %s: owner is one of %s" % (n, ", ".join(O)))
        if d["sense"] not in SENSES: E.append("new: %s: sense is one of %s" % (n, ", ".join(SENSES)))
        if not any(s.get("skill") == n for s in S): E.append("new: %s is used by no stage" % n)
    names = [s.get("name") for s in S]; told = challenge.get("told", [])
    for i, s in enumerate(S):
        w = "stage %d" % (i + 1); n = s.get("name")
        if not isinstance(n, str) or not n.strip() or len(n) > 60 or names.count(n) > 1: E.append(w + ": needs a short name of its own")
        else: w = "stage %d (%s)" % (i + 1, n)
        if set(s) - STAGE: E.append("%s: unknown entries: %s" % (w, ", ".join(sorted(set(s) - STAGE))))
        k = s.get("skill"); mine = isinstance(k, str) and (owner_of(k, plan) or cards.get(k, {}).get("owner"))
        if not isinstance(k, str) or k not in cards and k not in N: E.append("%s: there is no skill %r. On the shelf: %s. A missing one is described under new" % (w, k, ", ".join(sorted(cards))))
        elif s.get("owner") not in O: E.append("%s: owner is one of %s" % (w, ", ".join(O)))
        elif mine and s["owner"] != mine: E.append("%s: %s belongs to the %s, not to the %s" % (w, k, mine, s["owner"]))
        if "to" in s and s["to"] not in told: E.append("%s: to: nobody pointed at %r. Pointed at: %s" % (w, s["to"], ", ".join(told) or "nothing"))
        given = s.get("inputs") or {}
        if not isinstance(given, dict): E.append(w + ": inputs is an object"); given = {}
        if k in cards:
            A = {a["name"]: a for a in cards[k]["call"]["args"]}; have = set(given) | ({"ahead", "left", "up"} if "to" in s else set()); bad = [x for x in given if x not in A or x in ("ahead", "left", "up")]; miss = [x for x, a in A.items() if x not in have and "default" not in a]
            if bad: E.append("%s: %s has no free input %s" % (w, k, ", ".join(bad)))
            if miss: E.append("%s: %s needs %s%s" % (w, k, ", ".join(miss), "; say with `to` where" if set(miss) & {"ahead", "left", "up"} else ""))
        elif k in N and given: E.append("%s: a new skill gets only the place, no inputs" % w)
        if not isinstance(s.get("check"), list) or not 1 <= len(s["check"]) <= 3: E.append(w + ": check: 1 to 3 facts, so that everybody can see whether it worked")
        for what in ("check", "start"):
            F = s.get(what) or []
            if not isinstance(F, list) or not all(isinstance(f, dict) for f in F): E.append("%s: %s is a list of facts" % (w, what)); continue
            if F: E += ["%s: %s: %s" % (w, what, x) for x in C.form(challenge | dict(end=F, order=[], always=[]))]
        if "until" in s and s["until"] not in names[i + 1:]: E.append("%s: until names a later stage" % w)
        try:
            f, x = fail(s.get("fail"))
            if f == "back" and x not in names[:i]: E.append("%s: fail: back to an earlier stage, not %r" % (w, x))
        except ValueError as x: E.append("%s: %s" % (w, x))
    have = [f for s in S for f in (s.get("check") if isinstance(s.get("check"), list) else []) if isinstance(f, dict)]
    for f in challenge["end"] + challenge.get("order", []):
        if f["fact"] not in ("standing", "hands_empty") and not any(_same(a, f) for a in have): E.append("no stage checks what the goal needs: %s" % json.dumps({k: v for k, v in f.items() if k != "for_s"}))
    return E


def facts(plan):
    """every fact of a plan as one list for the referee: [(stage, "check" | "start", fact)]"""
    return [(i, w, f) for i, s in enumerate(plan["stages"]) for w in ("start", "check") for f in s.get(w) or []]


def lines(plan):
    """the plan in words, one line per stage"""
    from ..bench.referee import words
    out = []
    for i, s in enumerate(plan["stages"]):
        c = [f.get("says") or words(f) for f in s["check"]]; out.append("%d. **%s** (%s, `%s`%s%s). Check: %s%s. If I feel it failed: %s." % (i + 1, s["name"], s["owner"], s["skill"], ", to %s" % s["to"] if "to" in s else "", ", %s" % json.dumps(s["inputs"]) if s.get("inputs") else "", "; ".join(c), ", until \"%s\"" % s["until"] if "until" in s else "", s.get("fail", "stop")))
    return out


# ---------------------------------------------------------------- whose fault
def _held(L, end, seconds):
    n = int(round(seconds / DT)); x = L[max(0, end - n):end]; return len(x) >= n and sum(x) >= .95 * n


def fault(plan, F, marks, logs, bad, verdict):
    """the first thing that went wrong, in time, and the part it belongs to.  None: the goal was reached.
    F: facts(plan).  marks: what I did, in order: dict(stage, start, end, ok, why, no_skill?, refused?), start and end in ticks of the referee.  logs: for every fact of F one truth value per tick.
    bad: [(tick, words, measured)] rules that were broken.  verdict: the referee's on the whole task.
    Only the last go at a stage counts; what was lost and won back is no fault.  A kept check that breaks belongs to the part that made it, whoever moves at that moment."""
    if verdict["ok"]: return None
    S = plan["stages"]; last = {m["stage"]: m for m in marks}; X = []
    def add(tick, kind, i, says, during=None, **k): X.append(dict(tick=int(tick), at_s=round(tick * DT, 1), kind=kind, stage=i, owner=S[i]["owner"] if kind in ("check", "lost", "rule", "no skill") else LEAD, says=says, during=i if during is None else during, **k))
    running = lambda t: next((m["stage"] for m in marks if m["start"] <= t <= m["end"]), marks[-1]["stage"] if marks else 0)
    for t, says, v in bad: add(t, "rule", running(t), "this must never happen, and it did: not true that " + says, measured=v)
    for i, m in last.items():
        if m.get("no_skill"): add(m["start"], "no skill", i, "nobody has written `%s` yet" % S[i]["skill"]); continue
        if m.get("refused"): add(m["start"], "refused", i, "`%s` could not start: %s" % (S[i]["skill"], m["why"])); continue
        gone = max((x["start"] for x in marks if x["stage"] < i), default=0)      # an earlier stage was done again afterwards: this go does not count any more
        if gone > m["end"]: continue
        for (j, what, f), L in zip(F, logs):
            if j != i: continue
            if what == "start" and not any(L[max(0, m["start"] - 1):m["start"] + 5]): add(m["start"], "start", i, "when \"%s\" began, this was not true: %s" % (S[i]["name"], _w(f)))
            if what == "check":
                if not _held(L, m["end"], SETTLE): add(m["end"], "check", i, "after \"%s\" this was not true: %s" % (S[i]["name"], _w(f)), robot_says=m["ok"], robot_why=m["why"]); continue
                if "until" not in S[i]: continue
                stop = next((x["start"] for x in marks if x["start"] >= m["end"] and x["stage"] == [s["name"] for s in S].index(S[i]["until"])), len(L)); n = int(LOST / DT); run = 0
                for t in range(m["end"], min(stop, len(L))):
                    run = 0 if L[t] else run + 1
                    if run == n: add(t - n + 1, "lost", i, "it was true after \"%s\", but no longer during \"%s\": %s" % (S[i]["name"], S[running(t - n + 1)]["name"], _w(f)), during=running(t - n + 1)); break
    if X: return min(X, key=lambda x: (x["tick"], ("rule", "lost", "check", "start", "refused", "no skill").index(x["kind"])))
    m = marks[-1] if marks else None
    if m and not m["ok"] and not m.get("no_skill"): return dict(tick=m["end"], at_s=round(m["end"] * DT, 1), kind="sense", stage=m["stage"], during=m["stage"], owner=S[m["stage"]]["owner"], says="\"%s\" had worked, but I said it had not: %s" % (S[m["stage"]]["name"], m["why"]))
    return dict(tick=marks[-1]["end"] if marks else 0, at_s=round((marks[-1]["end"] if marks else 0) * DT, 1), kind="plan", stage=len(S) - 1, during=len(S) - 1, owner=LEAD, says="every check of the plan was true, and still the goal was not reached: " + verdict["why"])


def _w(f):
    from ..bench.referee import words
    return words(f)


# ---------------------------------------------------------------- old tasks
def from_task(text):
    """a TASK.md written from a video as stages.  Its checks are words, so it is a plan to read and to plan from, not one the robot can run"""
    O = list(owners()); goal = re.search(r"^Goal:\s*(.+)$", text, re.M); S = []; body = re.split(r"^## ", text, flags=re.M)[0]
    for m in re.finditer(r"^\d+\.\s+(.+?)(?=^\d+\.\s|\Z|^\s*$)", body, re.M | re.S):
        t = " ".join(m.group(1).split()); b = re.match(r"\*\*(.+?)\*\*\s*", t); name = b.group(1) if b else None; t = t[b.end():] if b else t; p = re.match(r"\(([^)]*)\)\.?\s*", t)
        if not p: raise ValueError("stage %d names no part of the body" % (len(S) + 1))
        who = [o for o in O if o in re.findall(r"[a-z]+", p.group(1).split("`")[0])]; k = re.search(r"`([^`]+)`", p.group(1)); t = t[p.end():]
        if not who: raise ValueError("stage %d: %r is no part of the body" % (len(S) + 1, p.group(1)))
        c = re.search(r"\b(?:Check|Done)(?: when)?:?\s+(.*?)(?=\s*(?:\b(?:Done when|Seen at|Check:)|$))", t); do = t[:c.start()].strip() if c else t; first = min(who, key=lambda o: re.search(r"\b%s\b" % o, p.group(1)).start())
        S.append(dict(name=(name or re.split(r"[.:;]", do)[0])[:60], owner=first, skill=k.group(1) if k else (owners()[first]["skills"] or ["?"])[0], does=do, check=[dict(says=(c.group(1) if c else "nobody has said how to see it").rstrip(". "))], fail="stop") | (dict(helps=[o for o in who if o != first]) if len(who) > 1 else {}))
    if not goal or not S: raise ValueError("this is no task: it needs a line 'Goal:' and numbered stages")
    return dict(goal=goal.group(1).strip(), checks="words", stages=S)


def convert(task):
    """tasks/NAME/TASK.md -> tasks/NAME/plan.json"""
    d = os.path.join(ROOT, "tasks", task); p = from_task(open(os.path.join(d, "TASK.md")).read()); json.dump(p, open(os.path.join(d, "plan.json"), "w"), indent=1, ensure_ascii=False); return p
