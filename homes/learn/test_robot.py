"""One plan on the real simulated robot, no model: take the mug, carry it over, and stop where a skill is missing; then go on from the saved moment.  About two minutes.  python -m homes.learn.test_robot [PLACE]"""
import json, os, sys, tempfile, time
from .test_plan import GOOD
from . import plan as P, play as PY
from ..bench import scene as S


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1; D = os.path.join(S.OUT, "learn_test"); job = dict(plan=GOOD, world="bench:from-table-to-table:%d" % n, noise=3, label="Test of a plan: from table to table, place %d" % n, out=os.path.join(D, "first")); t = time.time()
    r = next(iter(PY.play([job]))); print(PY.tell(GOOD, r)); print("%.0f s real; moments: %s" % (time.time() - t, {k + 1: "%.1f MB" % (os.path.getsize(m["file"]) / 1e6) for k, m in r["moments"].items()})); x = r["fault"]
    if r["broke"]: sys.exit("the run broke: " + r["why"])
    k = x["stage"]; t = time.time(); part = dict(start=r["moments"][k], keep=False, **{"from": k, "to": x["during"]})
    if x["kind"] == "no skill":      # stand still instead of the missing skill
        f = os.path.join(D, "still"); os.makedirs(f, exist_ok=True); open(os.path.join(f, "run.py"), "w").write("def run(bot, ahead, left, up):\n    bot.note('the place is %.2f ahead, %.2f left, %.2f up' % (ahead, left, up)); bot.wait(1.)\n"); part["folders"] = {GOOD["stages"][k]["skill"]: f}
    q = next(iter(PY.play([job | part | dict(out=os.path.join(D, "again"), label="Test of a saved moment")]))); print("\nfrom the saved moment before stage %d (%.0f s real):\n%s" % (k + 1, time.time() - t, PY.tell(GOOD, q, all_=False)))
    a, b = r["marks"][x["during"]], q["marks"][q["begin"]:][-1]; same = x["kind"] == "no skill" or (a["ok"], a["why"], a["end"]) == (b["ok"], b["why"], b["end"]); print("ok   the moment goes on where it was" if same else "BAD  the same code went on differently: %s / %s" % (a, b)); sys.exit(not same)


if __name__ == "__main__": main()
