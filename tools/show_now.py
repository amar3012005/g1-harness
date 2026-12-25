"""While the harness tests its stable skills: plays the same rooms in the live window (http://localhost:8792), one after the other, until the agents start.
.venv python tools/show_now.py "pick up" [ROOMS]"""
import os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
import live
from g1harness import bench

step = sys.argv[1]; F = bench.rooms(step, int(sys.argv[2]) if len(sys.argv) > 2 else 15); begin = time.time(); i = 0
started = lambda: any(os.path.exists(os.path.join(ROOT, "runs", n)) for n in (".round_now", ".round_done"))
while not started() and time.time() - begin < 1800:
    f = F[i % len(F)]; live.play(f, "Harness, step 1, present %s skill: %s, room %s" % ((step,) + tuple(os.path.basename(f)[:-4].split("_")))); i += 1; time.sleep(1)
