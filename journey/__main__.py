"""python -m journey plan NAME "the person's words" [VIDEO-TASK]      the coordinator's job
python -m journey parts NAME ROUND                                    the four parts' jobs
python -m journey check NAME ROUND                                    does the code run at all?  Flat empty ground, no verdict about the way
python -m journey go NAME ROUND SEED,SEED,..                          the real try, with reports
python -m journey try FOLDER SEED,SEED                                 a part practises its new code with the others' old code, only on known ground
python -m journey live NAME ROUND SEED                                one run at real speed in the live window (python -m journey.viewer)
python -m journey film NPZ MP4 [TITLE]"""
import sys, os, json
from . import plan as P, run as R


def main(a):
    J = os.path.join(P.HOME, a[1]) if len(a) > 1 else ""
    if a[:1] == ["plan"]: print(P.start(a[1], a[2], *(a[3:4])) + "/round1/1_plan/BRIEF.md")
    elif a[:1] == ["parts"]: print("\n".join(x + "/BRIEF.md" for x in P.owners(J, int(a[2]))))
    elif a[:1] == ["check"]:
        for r in R.many(P.assemble(J, int(a[2])), [1, 2], hard=0.): print(r["seed"], r["why"], R.facts(r)); print("\n".join(R.squeeze(r["trace"], 12, 12)) if r["error"] or not r["right"] else "")
    elif a[:1] == ["go"]: n = int(a[2]); K = P.assemble(J, n, keep=tuple(a[4].split(",")) if len(a) > 4 else ("hand",)); print(R.report(J, n, R.many(K, [int(s) for s in a[3].split(",")], out=os.path.join(J, "round%d" % n, "reports"), live="Round %d, ground %s" % (n, a[3].split(",")[0]))))
    elif a[:1] == ["try"]:
        import shutil, tempfile; f = os.path.abspath(a[1]); K = os.path.join(f, "try", "skill"); out = os.path.join(f, "try", "reports"); shutil.copytree(os.path.join(f, "before"), K, dirs_exist_ok=True); shutil.copytree(os.path.join(f, "skill"), K, dirs_exist_ok=True); seeds = [int(s) for s in a[2].split(",")]
        if not set(seeds) <= set([11, 12, 13, 14, 15, 107] + list(range(1011, 1021))): raise SystemExit("practice only on the grounds where we have already been: 11 to 15, 107, 1011 to 1020")
        for r in R.many(K, seeds, out=out): print("Ground %d: %s. %s" % (r["seed"], r["why"], R.facts(r)))
        print("Details: " + out)
    elif a[:1] == ["live"]: n = int(a[2]); r = R.job((P.assemble(J, n), int(a[3]), 0, 1., None, "Round %d, ground %s" % (n, a[3]))); print(r["why"], R.facts(r))
    elif a[:1] == ["film"]: print(R.film(a[1], a[2], *(a[3:4])))
    else: print(__doc__)


if __name__ == "__main__": main(sys.argv[1:])
