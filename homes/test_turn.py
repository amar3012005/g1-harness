"""python -m homes.test_turn      no robot: a second start waits, a crash frees the turn, one number raises the limit"""
import os, subprocess, sys, tempfile, time
P = "import os,sys,time\nfrom homes import turn\nturn.take('robot '+sys.argv[1]); turn.take(); turn.give(); print(time.time(),flush=True); time.sleep(float(sys.argv[2]))\nif sys.argv[1]=='crash': os._exit(9)\nturn.give(); time.sleep(float(sys.argv[3]))"
def go(name, s, after=0, slots=1): return subprocess.Popen([sys.executable, "-c", P, name, str(s), str(after)], env=os.environ | dict(G1_TURNS=D, G1_SLOTS=str(slots)), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
if __name__ == "__main__":
    D = tempfile.mkdtemp(prefix="turns"); T = []
    for first in ("still there afterwards", "crash"):
        a = go(first, 1.5, 3); ta = float(a.stdout.readline()); b = go("second", 0); tb = float(b.stdout.readline()); word = b.stderr.read(); assert 1.4 < tb - ta < 2.8, tb - ta; assert first in word, word; T.append(tb - ta); a.wait(); b.wait()
    a = go("one", 1.5, 0, 2); ta = float(a.stdout.readline()); b = go("two", 0, 0, 2); tb = float(b.stdout.readline()); assert tb - ta < 1.2, tb - ta; a.wait(); b.wait()
    print("ok: a second start waited %.1f s for a robot of 1.5 s, %.1f s for one that crashed; with 2 turns it waited %.1f s" % (*T, tb - ta))
