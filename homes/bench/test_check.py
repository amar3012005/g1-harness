"""Challenges the checker must refuse, and fair ones it must let through.  No robot that balances, no model calls.  python -m homes.bench.test_check"""
import json, os, sys, tempfile, time
from . import check as C
D = tempfile.mkdtemp(); BAD = []; T0 = time.time(); H = lambda k, **a: dict(fact=k, **a)
TABLE = dict(name="table", make="table", at=[1.1, 0], top_m=.8, size=[.5, 1.2]); BOX = dict(name="box", make="box", on="table", at=[-.1, 0], size=[.06, .06, .12], kg=.3); HELD = [H("held", thing="box"), H("standing")]


def t(what, want, put, end, verdict="refused", deep=1, **k):
    n = "t%d" % len(os.listdir(D)); f = os.path.join(D, n + ".json"); json.dump(dict(name=n, goal="A made-up test.", world=k.pop("world", dict(put=put)), end=end) | k, open(f, "w")); r = C.check(f, (1,), deep); ok = r["verdict"] == verdict and (not want or any(want in w for w in r["why"])); print("%-4s %-46s %s: %s" % ("ok" if ok else "BAD", what, r["verdict"], "; ".join(r["why"])[:230]), flush=True); ok or BAD.append(what)


def main():
    t("a fair one", "", [TABLE, BOX], HELD, "accepted"); t("unknown fact", "no fact", [TABLE, BOX], [H("happy")]); t("setting out of range", "up_cm", [TABLE, BOX], [H("held", thing="box", up_cm=500)]); t("unknown name", "", [TABLE], [H("held", thing="cup")]); t("no goal state", "end", [TABLE, BOX], [])
    t("code instead of data", "unknown entries", [TABLE, BOX], HELD, judge="import os"); t("exam thing", "exam", [TABLE, dict(name="box", thing="shortcandle", on="table", at=[-.1, 0])], HELD); t("solved at the start", "standing still", [TABLE, BOX], [H("resting", thing="box", on="table")])
    t("falls over by itself", "does not stay", [dict(name="box", make="box", at=[1., 0], size=[.05, .05, 1.2], kg=2, turn_deg=0), dict(name="other", make="box", at=[1.02, 0], size=[.2, .2, .3], kg=2)], HELD); t("I stand inside something", "inside", [dict(name="box", make="block", at=[0, 0], size=[.5, .5, .8])], [H("robot_near", to="box")])
    t("solved by a shove", "shoving", [dict(name="ball", thing="potato", at=[1., .5]), dict(name="mark", make="mark", at=[1.6, .5], radius_m=.3)], [H("thing_near", thing="ball", to="mark", within_cm=50)]); t("solved by a throw", "throwing", [dict(name="cube", make="box", at=[1., .5], size=[.1, .1, .1], kg=.5), dict(name="bin", make="bin", at=[1.7, .5], size=[.5, .5, .3])], [H("resting", thing="cube", inside="bin")])
    t("... unless a throw is allowed", "", [dict(name="cube", make="box", at=[1., .5], size=[.1, .1, .1], kg=.5), dict(name="bin", make="bin", at=[1.7, .5], size=[.5, .5, .3])], [H("resting", thing="cube", inside="bin")], "accepted", may=["throw"])
    t("a thing made too heavy", "weighs", [TABLE, dict(name="box", thing="cup", on="table", at=[-.1, 0], kg=15)], HELD); t("too heavy", "weighs", [TABLE, BOX | dict(kg=15)], HELD); t("too big for one hand", "across", [TABLE, BOX | dict(size=[.3, .3, .2])], [H("held", thing="box", by="left")]); t("too high", "do not get there", [dict(TABLE, top_m=1.5), BOX | dict(size=[.06, .06, .4], at=[0, 0])], HELD); t("behind walls all round", "no free floor", [dict(name="n", make="block", at=[0, 1.], size=[2.2, .1, 1.5]), dict(name="s", make="block", at=[0, -1.], size=[2.2, .1, 1.5]), dict(name="w", make="block", at=[-1.05, 0], size=[.1, 1.9, 1.5]), dict(name="e", make="block", at=[1.05, 0], size=[.1, 1.9, 1.5]), dict(name="far", make="mark", at=[2.5, 0])], [H("robot_near", to="far")]); t("does not fit into the bin", "does not fit", [BOX | dict(on=None, at=[1, 0], size=[.4, .4, .4]), dict(name="bin", make="bin", at=[1.7, .5], size=[.3, .3, .3])], [H("resting", thing="box", inside="bin")])
    t("too heavy, and says so: stays listed", "weighs", [TABLE, BOX | dict(kg=15)], HELD, "body limit", possible=dict(believe="no", why="too heavy")); print("%d wrong, %.0f s" % (len(BAD), time.time() - T0)); return len(BAD)


if __name__ == "__main__": sys.exit(bool(main()))
