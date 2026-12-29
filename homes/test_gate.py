"""python -m homes.test_gate      one robot, under a minute: a copy of the real shelf, where "go" is broken on purpose (it says it arrived after half the way).  The gate must refuse it and the old version must stay"""
import os, shutil, tempfile, time
from . import shelf as S


def main():
    d = tempfile.mkdtemp(prefix="gate"); shutil.copytree(S.SHELF.root, os.path.join(d, "skills")); s = S.Shelf(os.path.join(d, "skills"), out=os.path.join(d, "out")); s.say = lambda *x: print(*x, flush=True); t = time.time(); f = os.path.join(d, "broken"); shutil.copytree(s.folder("go"), f); r = os.path.join(f, "run.py"); x = open(r).read(); y = x.replace("bot.go_to(ahead, left,", "bot.go_to(ahead / 2, left / 2,"); assert x != y; open(r, "w").write(y); v = s.add("go", f, "broken on purpose")
    g = s.gate("go", v, plan=[(p, S.USUAL) for p in ("bedroom-301", "kitchen-1", "living-212", "home-47")]); assert not g["accepted"] and g["lost"] and s.stable("go") == "001" and s.book("go")["status"][v] == "refused", g; print("ok  refused: %s\n    not seen: %s\n    %d robot runs, %.0f s real" % (g["why"], "; ".join(g["blind"]), g["runs"], time.time() - t)); shutil.rmtree(d)


if __name__ == "__main__":
    from homes import test_gate; test_gate.main()
