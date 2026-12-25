"""Bowl with several settings at once: python -m bowling.grid '[{"runup":2.5,"speed":0.6,"plan":{"early":0.0}}, ...]'"""
import sys, json, os, fcntl
from . import bowl as B


def job(k):
    k = dict(k); plan = json.load(open(os.path.join(B.HERE, k.pop("swing", "swing.json")))); plan.update(k.pop("plan", {}))
    try: return B.play(plan, **k)[0]
    except AssertionError as x: return dict(error=str(x))


if __name__ == "__main__":
    from multiprocessing import get_context
    from journey import ROOT
    J = json.loads(sys.argv[1]); show = "fell end most_lean dropped held_until speed v height arm_up_deg opened_to_gone_ms elbow_change_deg release_x bounce_x at_stumps_y at_stumps_z stumps_down".split()
    with open(ROOT + "/runs/lock", "w") as l:
        fcntl.flock(l, fcntl.LOCK_EX)
        with get_context("spawn").Pool(5) as P:
            for k, r in zip(J, P.imap(job, J)): print(json.dumps(k), "->", " ".join("%s=%s" % (s, r.get(s)) for s in show), flush=True)
