"""Many tries at once: one process per robot, kept alive so that nothing is loaded twice; one balance network for all of them.
A robot whose process dies costs only its own try (idea: ASPIRE, src/cap_harness/batch.py, Apache-2.0).  All robots on this computer together never run more than SLOTS (homes/turn.py).
Every robot computes its balance itself (shared=False), so that it gets the same digits alone and among others.  shared=True, one network on the graphics chip for all, is for many robots later; its digits differ a little and are not proven the same.
python -m homes.fan FOLDER_WITH_take.py WORKERS apple-1 cup-2 ... [--shared]      (from Python: Fan(n).run([(folder, thing, label), ...]))"""
import os, signal, subprocess, sys, time
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(k, "1")      # one core per robot, or they slow each other down
from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED
from concurrent.futures.process import BrokenProcessPool
import multiprocessing as mp
from homes.turn import SLOTS, now, slot      # one lock for every robot on this Mac: homes/turn.py
BROKE = "THE RUN BROKE: "


def warm(net):
    """runs once in every new process.  What MuJoCo and others print there goes to out/worker.log"""
    from homes import turn; sys.stdout.flush(); turn.OUT = os.fdopen(os.dup(2), "w"); f = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "worker.log"), "w"); os.dup2(f.fileno(), 1); os.dup2(f.fileno(), 2)
    import homes.taking
    if net: from homes.fast import server; server.join(net)


def ready(): return os.getpid()


def lost(job, why): return dict(world="table-" + job[1], ok=False, why=BROKE + why, seconds=0., held=0, fell=False, error=None, trace=[], strip=None, broke=True, wall=0., folder=job[0], label=job[2])


def go(job):
    folder, thing, label = job
    from homes import taking as K
    with slot(label):
        t = time.time()
        try: r = K.one(folder, "table-" + thing, label, "strip")
        except Exception as x: return lost(job, repr(x)[:300])
        return r | dict(wall=round(time.time() - t, 1), folder=folder, label=label)


def stop(pid):
    """a process and the skill process it started"""
    for p in subprocess.run(["pgrep", "-P", str(pid)], capture_output=True, text=True).stdout.split() + [pid]:
        try: os.kill(int(p), signal.SIGKILL)
        except OSError: pass


class Fan:
    def __init__(self, n=10, shared=False):
        """shared: one balance network for all robots instead of one each"""
        from homes.fast import server
        self.net = server.start() if shared else None; self.P = [self.one() for _ in range(max(1, min(n, SLOTS)))]; [f.result() for f in [p.submit(ready) for p in self.P]]
    def one(self): return ProcessPoolExecutor(1, mp_context=mp.get_context("spawn"), initializer=warm, initargs=(self.net,))
    def run(self, jobs, do=go, lost=lost, limit=900):
        """results as they finish.  do: what one robot does with one job (a function at the top of a module).  A robot that dies, or runs longer than `limit` seconds, costs only its own job: lost(job, why) stands in for it"""
        jobs = list(jobs); free = list(range(len(self.P))); on = {}; hung = set()
        while jobs or on:
            while jobs and free: i, j = free.pop(0), jobs.pop(0); on[self.P[i].submit(do, j)] = i, j
            done = wait(on, timeout=5, return_when=FIRST_COMPLETED)[0]
            for f in done:
                i, j = on.pop(f)
                try: r = f.result()
                except BrokenProcessPool: self.P[i].shutdown(wait=False); self.P[i] = self.one(); r = lost(j, "it hung for %d s and was stopped" % limit if i in hung else "its process died"); hung.discard(i)
                free.append(i); yield r
            if not done:
                since = {p: t for p, t, _ in now()}
                for i, _ in on.values():
                    for p in list(self.P[i]._processes or {}):
                        if time.time() - since.get(p, 9e18) > limit: hung.add(i); stop(p)
    def close(self): [p.shutdown() for p in self.P]


if __name__ == "__main__":
    A = [a for a in sys.argv[3:] if a != "--shared"]; folder, n = os.path.abspath(sys.argv[1]), int(sys.argv[2]); t = time.time(); F = Fan(n, "--shared" in sys.argv); t1 = time.time(); R = []
    for r in F.run([(folder, a, "Many at once: %s" % a) for a in A]): R.append(r); print("%-22s %-55s %5.1f robot s %5.1f s real%s" % (r["world"], r["why"][:200], r["seconds"], r["wall"], " | code: " + r["error"][-400:].replace("\n", " / ") if r["error"] else ""), flush=True)
    T = time.time() - t1; print("%d of %d taken | start %.0f s, runs %.0f s | %.1f robot seconds per second" % (sum(r["ok"] for r in R), len(R), t1 - t, T, sum(r["seconds"] for r in R) / T)); F.close()
