"""The whole repair loop with real physics, but with scripted owners instead of agents, on a copy of the library (about 5 minutes).
The old filter grip is made stable; the scripted hand first hands in a grip that never closes (must be refused), then the good one we know (must be accepted and pass set-down too)."""
import os, sys, json, shutil, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from g1harness import ROOT, coordinator as C
from g1harness.library import Library
from g1harness.memory import Memory

if __name__ == "__main__":
    T = tempfile.mkdtemp(); shutil.copytree(os.path.join(ROOT, "library"), os.path.join(T, "library")); lib, mem = Library(os.path.join(T, "library")), Memory(os.path.join(T, "m.jsonl")); good = open(os.path.join(lib.path("pick-up"), "grasp.py")).read(); lib.rollback("pick-up", "v002", "test"); rounds = []
    try:
        for name, code, want in (("never closes", good.replace("def pick(", "def _unused(") + "\n\ndef pick(bot, name, tries=6, start=False, only=None): return False, 'I did nothing'\n", False), ("good grip", good + "\n# handed in by the test\n", True)):
            t = time.time(); d = C.begin("pick up", lib, mem, take=15); rounds.append(d); r = json.load(open(os.path.join(d, "round.json"))); print("%s: stable %d of %d, jobs for %s" % (name, r["right"], r["of"], {o: j["rooms"] for o, j in r["jobs"].items()}), flush=True)
            assert "hand" in r["jobs"], "no failure pointed at the hand"
            for o, j in r["jobs"].items():
                if o == "hand": open(os.path.join(j["folder"], "skill", "grasp.py"), "w").write(code)
                json.dump(dict(cause="scripted", changed=name if o == "hand" else "", not_mine="" if o == "hand" else "scripted: nothing changed", lesson=""), open(os.path.join(j["folder"], "answer.json"), "w"))
            out = C.finish(d, lib, mem); h = next(x for x in out if x["owner"] == "hand"); print("   ", h, "%.0f s" % (time.time() - t), flush=True); assert h["accepted"] == want; assert (lib.stable("pick-up") == h["version"]) == want
        print("rolled back to", lib.rollback("pick-up", why="test")); print(mem.tell(mem.recall(5, step="pick up"))); print("LOOP OK")
    finally:
        shutil.rmtree(T); [shutil.rmtree(d) for d in rounds]
