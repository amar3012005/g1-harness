"""The agent's own practice orders, ./try ...   What stands behind them: homes/practice.py"""
import argparse, os, sys, time
from . import practice as P, table as T
F = os.environ.get("G1_TEAM", "hold"); MOST = 999 if F == "hold" else int(os.environ.get("G1_TRIES", 5))
MOVES = {"joint_rows", "hand_to", "go_to", "step_to", "small_step", "walk", "stand", "bend", "move_joints", "hands", "arms", "waist", "steps", "foot_height", "moment", "smooth_move", "grip"}


def telling(r):
    """the lines around the moment it was decided; the whole of it is in the folder"""
    L = []; E = list(r["events"])      # L: [first second, last second, order, line, how often]
    for x in r["trace"]:
        t, _, y = x.partition(" s  "); t = float(t); f = y.split("(")[0].split(" ")[0]
        while E and E[0][0] <= t: L.append([E[0][0], E[0][0], "", "-- %s" % E.pop(0)[1], 1])
        if f == "NOTE": continue
        if f not in MOVES and "REFUSED:" not in y and "STOPPED:" not in y: continue
        if L and L[-1][2] == f and f in MOVES: L[-1][1:] = [t, f, y, L[-1][4] + 1]
        else: L.append([t, t, f, y, 1])
    E = [t for t, w in r["events"] if not w.startswith("highest")]; key = E[-1] if E and not r["ok"] else E[0] if E else 1e9
    i = max([k for k, l in enumerate(L) if l[0] <= key] + [0]); show = sorted({*range(max(0, i - 6), min(len(L), i + 7)), *range(max(0, len(L) - 3), len(L))}); out = []; last = -1
    for k in show: a, b, f, y, n = L[k]; out += ["         ..."] * (k > last + 1) + ["%6.1f s  %s%s" % (a, "to %.1f s, %d times, the last: " % (b, n) if n > 1 else "", y[:200])]; last = k
    return out + [x[:300] for x in [x for x in r["trace"] if "  NOTE " in x][-6:]]


def show(thing, version, noise, r, known=False):
    if r is None: return print("\n## %s: not run, no tries left" % thing)
    if r.get("broke"): return print("\n## %s: %s. It does not count" % (thing, r["why"]), flush=True)
    print("\n## %s%s: %s (%.0f s)%s" % (thing, "" if noise == 3 else " with noise %d" % noise, "TAKEN" if r["ok"] else "NOT TAKEN: " + r["why"], r["seconds"], "; my code stopped: " + r["error"][-500:] if r.get("error") else ""))
    print("version %s, try %s%s. Held after 2 s: %s, after 8 s: %s" % (version, r.get("try") or r["job"]["try"], " (known already, not run again)" if known else "", "yes" if r["held_2s"] else "no", "yes" if r["held_8s"] else "no" + (", lost after %.1f s" % r["held_for"] if r["ok"] else "")))
    if known or not r["events"]: print("what happened: " + ("; ".join("%.1f s %s" % tuple(e) for e in r["events"]) or "the thing was not touched and did not move"))
    if not known: print("\n".join(telling(r)))
    sys.stdout.flush()


def facts(p, v):
    L = p.all(); C = P.ends(L, lambda x: x["version"]); c = C.get(int(v))
    if c: print("\nVersion %s so far, %d places: %s." % (v, sum(c.values()), P.words(c)))


def all_ends(p):
    L = p.all(); print("Where tries ended; the same version at the same place counts once.\n\nby version (the last 15):")
    for v, c in sorted(P.ends(L, lambda x: x["version"]).items())[-15:]: print("  %03d: %s" % (v, P.words(c)))
    print("\nby thing, all versions:"); [print("  %s: %s" % (t, P.words(c))) for t, c in sorted(P.ends(L, lambda x: x["world"].split("-")[1]).items())]


def main():
    a = argparse.ArgumentParser(prog="./try", description="Things are written cup-7: the number (1 to 99) decides place, turn and table height. There are: " + ", ".join(T.PRACTICE))
    a.add_argument("things", nargs="*"); a.add_argument("--set", action="store_true", help="the 16 fixed places: " + " ".join(T.SET)); a.add_argument("--version", help="an earlier version instead of skill/"); a.add_argument("--against", help="this earlier version at the same places too, and what changed"); a.add_argument("--noise", type=int, nargs="+", default=[3], help="other trembling in my senses, a number each (usual: 3)"); a.add_argument("--again", action="store_true", help="run it even if the result is known")
    a.add_argument("--from", dest="start", nargs="+", metavar=("TRY", "SECOND"), help="go on from a moment of an earlier try; without a second: which moments there are"); a.add_argument("--check", type=int, metavar="N", help="N new places that the harness draws; I only learn how each ended"); a.add_argument("--ends", action="store_true", help="where all tries ended"); o = a.parse_args(); p = P.Practice(F); t0 = time.time()
    if o.ends: return all_ends(p)
    if o.start and len(o.start) == 1:
        J, M, _ = p.go_on(o.start[0]); print("try %s: %s, version %s, %s. Moments (seconds): %s" % (o.start[0], J["thing"], J["version"], J["why"], ", ".join("%.1f%s" % (m["t"], " " + m["name"] if m["name"] else "") for m in M))); return
    A = list(dict.fromkeys((list(T.SET) if o.set else []) + o.things)); bad = [x for x in A if T.purpose(x) != "practice"]
    if bad: print("not run, these are no practice places: %s. There are: %s, each with a number from 1 to 99" % (", ".join(bad), ", ".join(T.PRACTICE))); A = [x for x in A if x not in bad]
    if not A and not o.start and not o.check: sys.exit("Which things? ./try cup-7 apple-3 ... or ./try --set    (./try -h: all orders)")
    if not o.version:      # code that cannot load costs no try
        s = os.path.join(p.dir, "skill")
        for c in sorted(x for x in os.listdir(s) if x.endswith(".py")):
            try: compile(open(os.path.join(s, c)).read(), c, "exec")
            except SyntaxError as x: sys.exit("NOT RUN, no try used: my code does not load: %s line %s: %s" % (c, x.lineno, x.msg))
    V = p.version(o.version) if o.version else p.freeze()
    if o.start:
        J, M, r = p.go_on(o.start[0], " ".join(o.start[1:]), V); m = r["m"]
        if r["broke"]: return print(r["why"])
        if r["off"]: return print("NOT RUN: %s.\nUp to the chosen moment my code must ask and order the same as in the recorded try. With a function go_on(bot, name, kept) in take.py it starts at a moment I named with bot.moment(name, kept)." % r["off"])
        print("Went on with version %s from %.1f s%s of try %s (%s, version %s: %s). %s. This is no whole try and counts nowhere." % (V[0], m["t"], " (%s)" % m["name"] if m["name"] else "", o.start[0], J["thing"], J["version"], J["why"], "Started in go_on" if r["how"] == "go_on" else "My code got the recorded answers up to there")); show(J["thing"], V[0], J["noise"], r); return print("\neverything: tries/%s/   (%.0f s)" % (r["job"]["try"], time.time() - t0))
    if o.check:
        R = []
        for r in p.check(min(o.check, 64), *V): R.append(r); print("%-15s %s" % (r["job"]["thing"], r["why"] + ("" if r["broke"] else " (%.0f s)%s" % (r["seconds"], ", held after 8 s: %s" % ("yes" if r["held_8s"] else "no") if r["ok"] else ""))), flush=True)
        n = [r for r in R if not r["broke"]]; return print("\ncheck of version %s: %d of %d taken, %d of %d still held after 8 s" % (V[0], sum(r["ok"] for r in n), len(n), sum(r["held_8s"] for r in n), len(n)))
    W = [p.version(o.against)] if o.against else []; plan = [(*v, x, n) for x in A for n in o.noise for v in (*W, V)]
    short = len(plan) > 8
    def tell(i, r):
        v, _, x, n = plan[i]
        if not short: return show(x, v, n, r, r.get("known"))
        r = r or dict(why="not run, no tries left", ok=False, seconds=0, broke=True, job={"try": "-"}); print("%-14s %s version %s: %s%s   [%s]" % (x, "" if n == 3 else "noise %d" % n, v, r["why"] if r.get("broke") or not r["ok"] else "taken" + ("" if r["held_8s"] else ", lost after %.1f s" % r["held_for"]), " (%.0f s%s)" % (r["seconds"], ", known already" if r.get("known") else ""), r.get("try") or r["job"]["try"]), flush=True)
    R = p.run(plan, o.again, MOST, tell)
    if W and V[0] != W[0][0]:
        print("\n%-20s %-40s %-40s" % ("same places", "version " + W[0][0], "version " + V[0])); n = [0, 0, 0, 0]
        for i in range(0, len(plan), 2):
            a_, b_ = R[i], R[i + 1]
            if not a_ or not b_ or a_.get("broke") or b_.get("broke"): continue
            n[2 * a_["ok"] + b_["ok"]] += 1; print("%-20s %-40s %-40s %s" % (plan[i][2] + ("" if plan[i][3] == 3 else " noise %d" % plan[i][3]), a_["why"], b_["why"], "same" if a_["why"] == b_["why"] else "NOW TAKEN" if b_["ok"] else "NO LONGER TAKEN" if a_["ok"] else "other end"))
        print("now taken %d, no longer taken %d, taken by both %d, by neither %d" % (n[1], n[2], n[3], n[0]))
    facts(p, V[0]); print("everything about a try: tries/NUMBER/. %d of %d tries used. (%.0f s)" % (p.used(), MOST, time.time() - t0))


if __name__ == "__main__":
    try: main()
    except ValueError as x: sys.exit("NOT RUN: %s" % x)
