"""The Explorer's round with written-out answers instead of a model.  No model calls, no robot.  python -m homes.explore.test_explorer"""
import copy, json, os, sys, tempfile
D = tempfile.mkdtemp(); os.environ["G1_EXPLORE"] = os.path.join(D, "explore"); 
from .. import table as T, world as W
from ..bench import scene as S, run as RUN
from . import explorer as X
BAD = []; GOOD = os.path.join(D, "accepted"); X.GOOD = GOOD; S.FOLDERS = (S.FOLDERS[0], GOOD); RUN.RUNS = os.path.join(D, "runs")
def say(what, ok): print("%-4s %s" % ("ok" if ok else "BAD", what), flush=True); ok or BAD.append(what)


def main():
    r = dict(broke=False, skill="take", version="x", held_8s=None); os.makedirs(os.path.join(RUN.RUNS, "one")); json.dump([r | dict(world="bench:take-the-mug:1", ok=False, why="REASON-PRACTICE"), r | dict(world="bench:take-the-mug:200", ok=False, why="REASON-CHECK"), r | dict(world="bench:take-the-mug:1001", ok=False, why="REASON-EXAM"), r | dict(world="bench:hand-it-over:1001", ok=True, why="solved")], open(os.path.join(RUN.RUNS, "one", "results.json"), "w"))
    tab = dict(name="table", make="table", at=[{"between": [1., 1.2]}, 0], top_m=.8, size=[.5, 1.2]); cup = dict(name="cup", thing="cup", on="table", at=[-.13, .05]); held = [dict(fact="held", thing="cup"), dict(fact="standing")]
    good = dict(name="cup-near-a-box", goal="Take the cup beside the box.", world=dict(put=[tab, cup, dict(name="block", make="box", on="table", at=[.05, .3], size=[.1, .1, .1], kg=.5)]), told=["cup"], end=held, always=[dict(fact="unmoved", things=["block"])], possible=dict(believe="maybe", why="x"), why="x"); no = copy.deepcopy(good) | dict(name="stand", end=[dict(fact="standing")]); exam = copy.deepcopy(good) | dict(name="exam-thing"); exam["world"]["put"][1] = dict(name="cup", thing="bottle", on="table", at=[-.13, .05]); high = copy.deepcopy(good) | dict(name="too-heavy"); high["world"]["put"][1]["kg"] = 15; cheat = copy.deepcopy(high) | dict(name="marked-impossible", possible=dict(believe="no", why="x"))
    seen = []; steps = [lambda f: open(os.path.join(f, "answer.json"), "w").write("{not json"), lambda f: json.dump(dict(challenges=[no, exam, high], thought="x"), open(os.path.join(f, "answer.json"), "w")), lambda f: json.dump(dict(challenges=[cheat, good | dict(name="../../out"), "text"], thought="x"), open(os.path.join(f, "answer.json"), "w")), lambda f: json.dump(dict(challenges=[good, good | dict(name="twin")], thought="x"), open(os.path.join(f, "answer.json"), "w"))]

    def ask(f): seen.append({n: open(os.path.join(f, n)).read() for n in os.listdir(f)}); steps[len(seen) - 1](f)
    Q = X.round_(ask, want=3, turns=4); R = {str(d["name"]): d for d in Q}
    say("an answer that is no JSON goes back as a fact", "Nothing could be read" in seen[1]["BRIEF.md"]); say("solved by standing still: refused, and told", not R["stand"]["accepted"] and "already solved at the start" in seen[2]["BRIEF.md"]); say("an exam thing: refused (%s)" % R["exam-thing"]["why"][0][:80], not R["exam-thing"]["accepted"]); say("too heavy: refused (%s)" % R["too-heavy"]["why"][0][:80], not R["too-heavy"]["accepted"]); say("marked as impossible does not get it in", not R["marked-impossible"]["accepted"]); say("a name that is a path is refused", not R["../../out"]["accepted"]); say("text instead of a challenge is refused", not R["text"]["accepted"] if "text" in R else not R["None"]["accepted"])
    say("a fair one is accepted", R["cup-near-a-box"]["accepted"] and os.listdir(GOOD) == ["cup-near-a-box.json"]); say("its twin is not", not R["twin"]["accepted"]); say("an accepted one can be run: " + S.concrete("bench:cup-near-a-box:1")["goal"], True)
    a = json.dumps(seen[0]); say("practice reasons are shown", "REASON-PRACTICE" in a); say("check reasons and anything about the exam are not", "REASON-CHECK" not in a and "REASON-EXAM" not in a and "hand-it-over\", \"skill" not in a and all(x["challenge"] != "hand-it-over" for x in json.loads(seen[0]["results.json"]))); from_ = json.loads(seen[0]["rooms.json"]); say("exam things are in no list it reads", not any(k in from_[n] for n in from_ for k, b in W.things(n) if b in T.exam_things(n)))
    say("the shelf is read: " + ", ".join(c["name"] for c in json.loads(seen[0]["shelf.json"])), True); say("no shelf is an empty shelf", X.shelf(os.path.join(D, "nothing")) == []); print("%d wrong" % len(BAD)); return len(BAD)


if __name__ == "__main__": sys.exit(bool(main()))
