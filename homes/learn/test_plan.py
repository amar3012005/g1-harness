"""Plans without a robot and without a model: what is refused, old tasks as plans, and seven made-up faults that must go to the right part.  python -m homes.learn.test_plan"""
import copy, sys
from ..bench import scene as S
from .. import shelf as SH
from . import plan as P
BAD = []
def say(what, ok): print("%-4s %s" % ("ok" if ok else "BAD", what), flush=True); ok or BAD.append(what)
C = S.concrete("bench:from-table-to-table:1"); CARDS = {n: SH.SHELF.card(n) for n in SH.SHELF.names()}
GOOD = dict(stages=[
    dict(name="take the mug", owner="hand", skill="take", to="mug", check=[dict(fact="held", thing="mug")], until="put it down", fail="again"),
    dict(name="walk over", owner="legs", skill="go", to="other", inputs=dict(near=.4), check=[dict(fact="robot_near", to="other", within_m=.6)], fail="stop"),
    dict(name="put it down", owner="hand", skill="put-down", to="other", start=[dict(fact="held", thing="mug")], check=[dict(fact="resting", thing="mug", on="other")], fail="stop")],
    new={"put-down": dict(owner="hand", does="Set down what I hold.", needs="I hold one thing.", leaves="Empty hands.", sense="empty")})


def refused():
    say("a good plan passes: %s" % P.check(GOOD, C, CARDS), P.check(GOOD, C, CARDS) == [])
    import json, os; X = json.loads(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "PLAN.md")).read().split("```json")[1].split("```")[0]); E = [e for e in P.check(X, C, CARDS) if not any(k in e for k in ("nobody pointed", "must name things", "what the goal needs"))]; say("the example in PLAN.md is a good plan, but for another world: %s" % E, E == [])
    def wrong(what, word, do): p = copy.deepcopy(GOOD); q = do(p) or p; E = P.check(q, C, CARDS); say("%s: %s" % (what, E[:1]), any(word in e for e in E))
    st = lambda i, **k: lambda p: p["stages"][i].update(k)
    wrong("no object", "JSON object", lambda p: "text"); wrong("no stages", "1 to 12", lambda p: dict(stages=[])); wrong("an unknown skill", "no skill 'fly'", st(1, skill="fly")); wrong("the wrong part", "belongs to the legs", st(1, owner="hand"))
    wrong("nobody pointed there", "nobody pointed", st(0, to="fridge")); wrong("a place is missing", "needs ahead", lambda p: p["stages"][0].pop("to") and None); wrong("an unknown fact", "no fact", st(1, check=[dict(fact="happy")])); wrong("no check", "1 to 3 facts", st(1, check=[]))
    wrong("a fact about an unknown thing", "must name things", st(0, check=[dict(fact="held", thing="cat")])); wrong("until an earlier stage", "later stage", st(1, until="take the mug")); wrong("back to a later stage", "earlier stage", st(0, fail="back to walk over")); wrong("fail in own words", "fail is", st(0, fail="try harder"))
    wrong("the goal is checked by nobody", "what the goal needs", st(2, check=[dict(fact="hands_empty")])); wrong("a new skill nobody uses", "used by no stage", lambda p: p["new"].update({"hop": dict(p["new"]["put-down"])})); wrong("a new skill without a sense", "needs exactly", lambda p: p["new"]["put-down"].pop("sense") and None); wrong("two stages of one name", "name of its own", st(1, name="take the mug"))
    wrong("an input the skill does not have", "no free input", st(1, inputs=dict(speed=3))); wrong("a new skill that is there already", "on the shelf already", lambda p: p["new"].update(go=dict(p["new"]["put-down"])))


def owners():
    """made-up runs: ticks of 20 ms, one truth value per tick for every fact of the plan"""
    F = P.facts(GOOD); N = 1500; no = dict(ok=False, why="the mug does not rest on the other table"); T = {0: (0, 400), 1: (400, 800), 2: (800, 1200)}      # facts: held (check 1), near (check 2), held (start 3), resting (check 3)
    good = lambda: [bytearray(int(200 <= t < 1100) for t in range(N)), bytearray(int(t >= 700) for t in range(N)), bytearray(int(200 <= t < 1100) for t in range(N)), bytearray(int(t >= 1150) for t in range(N))]
    marks = lambda n=3, **k: [dict(stage=i, start=T[i][0], end=T[i][1], ok=True, why="felt right") | k.get("m%d" % i, {}) for i in range(n)]
    def goes(what, owner, kind, stage, logs=None, M=None, bad=(), verdict=no, plan=GOOD): x = P.fault(plan, F, M or marks(), logs or good(), list(bad), verdict); say("%-58s -> %s (%s, stage %s, %.1f s)" % (what, x["owner"], x["kind"], x["stage"] + 1, x["at_s"]), (x["owner"], x["kind"], x["stage"]) == (owner, kind, stage)); return x
    def cut(i, a, b=N): L = good(); L[i][a:b] = bytes(len(L[i][a:b])); return L
    say("a run that reached the goal has no fault", P.fault(GOOD, F, marks(), good(), [], dict(ok=True, why="solved")) is None)
    goes("1. it never held the mug", "hand", "check", 0, cut(0, 0), marks(1, m0=dict(ok=False)))
    goes("2. it stopped too far from the other table", "legs", "check", 1, cut(1, 0))
    L = cut(0, 600); L[2][600:] = bytes(N - 600); L[3][:] = bytes(N); x = goes("3. the mug slipped out while the legs walked", "hand", "lost", 0, L); say("   and the report says during which stage: %s" % x["during"], x["during"] == 1 and x["at_s"] == 12.0)
    goes("4. nobody has written the last skill", "hand", "no skill", 2, cut(3, 0), marks(m2=dict(ok=False, no_skill=True, end=800)))
    goes("5. it fell while walking", "legs", "rule", 1, cut(1, 0), marks(2, m1=dict(ok=False)), bad=[(650, "I never fall", dict(leaning_deg=80))])
    goes("6. all checks true, the goal still not reached", "coordinator", "plan", 2)
    goes("7. a skill could not start with what the plan gave it", "coordinator", "refused", 1, cut(1, 0), marks(2, m1=dict(ok=False, refused=True, why="go needs left", end=400)))
    L = good(); L[2][:900] = bytes(900); goes("8. the state a stage needs was never made", "coordinator", "start", 2, L)
    M = marks(); M[0]["ok"] = False; M = [dict(stage=0, start=0, end=100, ok=False, why="slipped")] + [m | dict(start=m["start"] + 100, end=m["end"] + 100) for m in M]; L = [bytearray(100) + l[:-100] for l in good()]; L[3][:] = bytes(N)
    goes("9. slipped, taken again; the end fails: the end counts", "hand", "check", 2, L, M)
    eyes = copy.deepcopy(GOOD); eyes["stages"][1].update(owner="eyes", check=[dict(fact="looking_at", thing="mug")]); F2 = P.facts(eyes); x = P.fault(eyes, F2, marks(), cut(1, 0), [], no); say("10. looked past the thing -> %s" % x["owner"], x["owner"] == "eyes")
    arm = copy.deepcopy(GOOD); arm["new"]["put-down"]["owner"] = arm["stages"][2]["owner"] = "arm"; x = P.fault(arm, P.facts(arm), marks(), cut(3, 0), [], no); say("11. set down beside the place -> %s" % x["owner"], x["owner"] == "arm")


def tasks():
    a, b = P.convert("cross-rough-ground"), P.convert("restack-like-atlas"); say("both old tasks convert: %d and %d stages" % (len(a["stages"]), len(b["stages"])), (len(a["stages"]), len(b["stages"])) == (6, 9)); say("every stage has a part, a skill and a check", all(s["owner"] in P.owners() and s["skill"] and s["check"][0]["says"] for p in (a, b) for s in p["stages"]))
    say("the plan can be read: " + P.lines(b)[7][:90], "set-down" in P.lines(b)[7])
    try: P.from_task("Goal: nothing\n"); say("a text without stages is refused", False)
    except ValueError: say("a text without stages is refused", True)


if __name__ == "__main__": refused(); owners(); tasks(); print("%d wrong" % len(BAD)); sys.exit(bool(BAD))
