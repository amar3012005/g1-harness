"""Whose turn it is: never more than SLOTS robot processes on this Mac at once, whichever way they are started.
homes/robot.py asks for the turn when a robot is made, so no path can forget it.  A process keeps one turn however many robots it holds, gives it back with the last of them, and loses it when it ends, also when it crashes.
SLOTS is the one number to raise later (or G1_SLOTS=4 in the environment of every command)."""
import atexit, fcntl, os, sys, threading, time, weakref
SLOTS = int(os.environ.get("G1_SLOTS", 1)); HERE = os.path.dirname(os.path.abspath(__file__)); DIR = os.environ.get("G1_TURNS", os.path.join(HERE, "out", "slots"))
OUT = None      # where to say that I wait (homes/fan.py: the terminal of the one who ordered)
_f, _n, _pid, _in = None, 0, None, threading.RLock()


def take(who="", say=True):
    """waits until a turn is free.  Taking it again in the same process only counts"""
    global _f, _n, _pid
    with _in:
        if _pid != os.getpid(): _f, _n, _pid = None, 0, os.getpid()      # a forked child has no turn of its own yet
        if _f is None:
            os.makedirs(DIR, exist_ok=True); told = False
            while _f is None:
                for i in range(SLOTS):
                    f = open(os.path.join(DIR, str(i)), "a+")
                    try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    except OSError: f.close(); continue
                    f.truncate(0); f.write("%d %.1f %s" % (os.getpid(), time.time(), who)); f.flush(); _f = f; break
                else:
                    if say and not told: told = True; print("I wait for my turn: a robot is running already (%s)." % "; ".join(x[2] or "process %d" % x[0] for x in now()), file=OUT or sys.stderr, flush=True)
                    time.sleep(.2)
        _n += 1


def give():
    global _f, _n
    with _in:
        if _pid != os.getpid() or not _n: return
        _n -= 1
        if _n == 0: _f.truncate(0); _f.close(); _f = None


def hold(robot, who=""):
    """a turn for as long as this robot exists; robot.done() gives it back earlier"""
    take(who); robot.done = weakref.finalize(robot, give)


def now():
    """[(process, since, who)] of the turns that are taken"""
    L = []
    for i in range(SLOTS):
        try: p, t, *w = open(os.path.join(DIR, str(i))).read().split(" ", 2); L.append((int(p), float(t), " ".join(w)))
        except (OSError, ValueError): pass
    return L


class slot:
    def __init__(self, who=""): self.who = who
    def __enter__(self): take(self.who); return self
    def __exit__(self, *_): give()
