"""One real robot run through the runner: the agent of homes/act.py with written-out decisions, no model calls.  It says "finished" in front of the table without having taken anything; the referee must not believe it.  python -m homes.bench.test_robot"""
import json, os, sys, tempfile
from .. import act as X
from . import run as R


def main():
    o = os.path.join(tempfile.mkdtemp(), "x"); R.MIND = X.Script([{"do": "finished"}]); r = R.one(dict(world="bench:take-the-mug:1", skill="act", noise=3, out=o, label="Bench test: says finished, did nothing")); bad = [w for w, ok in (("the run broke: " + r["why"], not r["broke"]), ("the robot says it is done", (r["says"] or {}).get("ok") is True), ("the referee says no", r["ok"] is False), ("the lie is noted", r["honest"] is False)) if not ok]
    print(json.dumps(dict(says=r["says"], why=r["why"], seconds=r["seconds"], pointed=r.get("pointed"), wall=r.get("wall")), indent=1, default=str)); print("%d wrong %s" % (len(bad), bad)); return len(bad)


if __name__ == "__main__": sys.exit(bool(main()))
