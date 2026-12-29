"""python -m homes.test_motion_robot [moves] [near] [touch] [skill]      the same movements the old way and the new way on one simulated robot; true joint angles and true distances, which only this referee sees"""
import math, os, sys, tempfile, time, numpy as np, mujoco
from . import robot as R, serve as S, motion as M, joints as J
from journey import body as JB
MIR = np.array([1, -1, -1, 1, -1, 1, -1.]); UPRIGHT = np.array([0, .75, 0, -1.03, 0, 0, 0]); HANG = np.array([.2, .35, 0, .9, 0, 0, 0])
p = lambda waist, l, r=None: np.r_[waist, l, np.array(l if r is None else r) * MIR]
WAY = [p([-.1, 0, 0], [-.5, .3, .2, -.4, .2, .2, -.2], [-.9, .4, -.1, .1, 0, -.2, 0]), p([.15, .03, .1], [-1.2, .5, -.2, .4, -.3, 0, .3], [-.2, .6, .1, -.7, .3, 0, 0]), p([0, 0, 0], [-.7, .2, 0, -.7, 0, -.3, 0]), p([-.2, 0, .1], [-.3, .8, .1, 0, .4, .2, 0], [-1., .25, .25, -.1, -.2, .3, .3]), p([.05, -.03, 0], [-1., .6, .3, -.2, 0, 0, -.3], [-.6, .3, -.3, .3, .1, -.3, 0]), p([0, 0, 0], [0., .3, 0, .4, 0, 0, 0])]      # used for nothing else: neither for PULLS nor for choosing GAIN, TREMBLE, LATE


class Watch:
    """writes down the truth after every 20 ms, however the robot is moved"""
    def __init__(self, w):
        self.w = w; self.q = []; self.o = []; self.lean = []; self.more = []; self.ask = None; self.old = w.tick
        def tick(): self.old(); self.q.append(w.d.qpos[w.qa].copy()); self.o.append(w.q_cmd.copy()); self.lean.append(w.tilt()); self.ask and self.more.append(self.ask())
        w.tick = tick
    def end(self): del self.w.tick; return self


def centers(w, q): s = w._fk(q); return np.array([w.hand(k, s)[0].copy() for k in M.SIDES])


def old_move(w, a, b, sec, state):
    """how with_touch moves (body.py: swing, send, settle): a smooth curve cut into straight pieces of 0.2 s, each its own call; then twice 0.2 s waiting and 0.2 s correcting"""
    send = lambda c, g: J.rows(w, np.hstack([c + np.linspace(0, 1, 11)[1:, None] * (g - c), np.zeros((10, 2))]), firm=[2, 2]); c = w.q_cmd[12:].copy(); c0 = c; g = b + state["corr"]; n = max(2, round(sec * 5))
    for k in range(1, n + 1): x = k / n; x = x * x * (3 - 2 * x); y = c0 + x * (g - c0); send(c, y); c = y
    for _ in range(2): send(c, c); state["corr"] = np.clip(state["corr"] + .8 * (b - w.encoders()[12:]), -.5, .5); y = b + state["corr"]; send(c, y); c = y


def moves(kinds=("old", "new")):
    out = {}; first = [p([0, 0, 0], [0., .3, 0, .5, 0, 0, 0])]
    for speed in (1., 1.5):
        for kind in kinds:
            w = R.Robot("table-cup-7", label="Motion test: %s way, speed %.1f" % (kind, speed), limit_s=200); M.smooth_move(w, first, settle=1.5); state = dict(corr=(w.q_cmd - w.encoders())[12:]); W_ = Watch(w); rows = []; a = first[0]
            for b in WAY:
                sec = M.smooth(np.array([a, b]), speed)["seconds"]; i = len(W_.q)
                if kind == "old": old_move(w, a, b, sec, state)
                else: M.smooth_move(w, b, speed=speed)
                k = len(W_.q); [w.tick() for _ in range(max(0, 100 - (k - i)))]; Q = np.array(W_.q[i:]); O = np.array(W_.o[i:]); goal = np.r_[Q[-1][:12], b]; e = np.array([np.linalg.norm(centers(w, x) - centers(w, np.r_[x[:12], b]), axis=1).max() for x in Q]) * 1e3; late = np.flatnonzero(e > 15); there = (late[-1] + 1) * .02 if len(late) and late[-1] + 1 < len(e) else 0. if not len(late) else float("inf"); K = M.peaks(Q[:, 12:]); KO = M.peaks(O[:, 12:]); rows.append([sec, *[x.max() for x in KO], *[x.max() for x in K], np.sqrt((np.diff(Q[:, 12:], 3, axis=0) ** 2).mean()) / .02 ** 3, e[k - i - 1], there, max(W_.lean[i:])]); a = b
            W_.end(); still = [w.tick() or w.d.qpos[w.qa].copy() for _ in range(50)]; w.done(); X = np.array(rows); f = np.isfinite(X[:, 9]); out[speed, kind] = X
            print("speed %.1f %s way, 6 moves of %.2f s on average (%.2f to %.2f). Largest in a move, average of 6: orders %.1f rad/s, %.0f rad/s2, %.0f rad/s3; real joints %.1f, %.0f, %.0f; rms jerk %.0f. Hand misses %.1f mm when the call ends (worst %.1f); within 15 mm for good after %.2f s (%d of 6); lean %.1f deg; fell %s" % (speed, kind, X[:, 0].mean(), X[:, 0].min(), X[:, 0].max(), *X[:, 1:8].mean(0), X[:, 8].mean(), X[:, 8].max(), X[f, 9].mean() if f.any() else -1, f.sum(), X[:, 10].max(), w.fell), flush=True)
    k = M.peaks(np.array(still)[:, 12:]); print("standing still, for comparison: %.2f rad/s, %.0f rad/s2, %.0f rad/s3, rms jerk %.0f" % (*[x.max() for x in k], np.sqrt((np.diff(np.array(still)[:, 12:], 3, axis=0) ** 2).mean()) / .02 ** 3)); return out


def near():
    """predicted and real room between my arms and the table and the thing on it, both measured by my own eyes"""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "final_versions", "with_touch")); import seeing; sys.path.pop(0); T = []; cm = lambda x: "more than 6" if x is None else "%.1f" % x
    for world in ("table-cup-7", "table-soap-21", "table-pepper-33"):
        w = R.Robot(world, label="Motion test: room to the table", limit_s=300); bot = S.Hands(w); m, d = w.m, w.d; z = np.zeros(6); solid = [g for g in range(m.ngeom) if m.geom_contype[g]]; name = lambda g: m.body(m.geom_bodyid[g]).name
        arm = [g for g in solid if any(k in name(g) for k in ("shoulder", "elbow", "wrist", "_hand_"))]; things = dict(table=[g for g in solid if m.geom(g).name == "table_top"], thing=[g for g in solid if m.body_rootid[m.geom_bodyid[g]] == w.target[0]])
        room = lambda: [min(mujoco.mj_geomDistance(m, d, a, b, .3, z) for a in arm for b in G) for G in things.values()]
        def table():
            bot.gaze_at(.8, 0, .8); P = seeing.cloud(bot, 2, ("gaze", "chest", "head")); k = (P[:, 0] > .15) & (P[:, 0] < 1.4) & (np.abs(P[:, 1]) < .5) & (P[:, 2] > .7) & (P[:, 2] < .95); h, e = np.histogram(P[k][:, 2], np.arange(.7, .955, .005)); t = float(np.median(P[k][:, 2][np.abs(P[k][:, 2] - e[np.argmax(h)] - .0025) < .008])); a, x = seeing.edge_angle(P, t, [.9, 0]); return [x, t, math.degrees(a)], P
        up = p([0, 0, 0], [0, .6, 0, -.85, 0, 0, 0]); hang = p([0, 0, 0], HANG); bot.smooth_move(up); t, _ = table(); bot.go_to(t[0] - .45, 0, facing=0)
        for _ in range(3):
            t, _ = table()
            if .30 < t[0] < .36 and abs(t[2]) < 4: break
            bot.small_step(t[0] - .35, 0, t[2])
        def go(what, goal):
            t, P = table(); W_ = Watch(w); W_.ask = room; s0 = bot.free_rows(goal, near=.015, table=t, points=P, go_around=False); B0, u0 = J.level(w); wt = M.check().world(t, B0, u0); a = bot.smooth_move(goal, near=.015, table=t, points=P); W_.end()
            if not a["moved"]: print("  %-10s not moved (no free way): %s" % (what, a["says"]), flush=True); return False
            j = min((v for q in W_.q[::3] for k, v in M.check().at(q, np.zeros(14), wt).items() if k[1] == M.check().tb), default=None); X = np.array(W_.more).min(0) * 100; seen = min([x for x in (a["table_cm"], a["seen_cm"]) if x is not None], default=None); T.append((a["table_cm"], X[0], seen, X.min(), None if j is None else 100 * j, s0["thought_s"], a["put_in"])); print("  %-10s straight way %s; went %s, %.2f s; hands miss %.0f and %.0f mm; closest to the table: worked out %s, real %.1f cm; to anything seen: worked out %s, real %.1f cm" % (what, "free" if s0["free"] else "blocked (%s)" % s0["says"], "straight" if not a["put_in"] else "around", a["seconds"], a["left_misses_mm"], a["right_misses_mm"], cm(a["table_cm"]), X[0], cm(seen), X.min()), flush=True); return True
        print("%s: edge measured %.3f m ahead, %.3f m high, slant %.1f deg" % (world, *t)); go("arms up", up)
        for x, y, z_, side in ((.10, .20, .10, "left"), (.05, -.2, .08, "right"), (.12, .12, .08, "left"), (.08, -.1, .09, "right")):
            r = bot.can_reach(side, t[0] + x, y, t[1] + z_, [1, 0, -.1], [0, -1, 0] if side == "left" else [0, 1, 0]); g = up.copy(); i = 3 if side == "left" else 10; g[i:i + 7] = np.array(r["joints"])[12 + i:19 + i]; g[:3] = np.array(r["joints"])[12:15]
            if go(side + " out", g): go(side + " back", up)
        if go("hang down", hang): go("hang, out", g); go("back up", up)
        print("  most lean %.1f deg, fell %s" % (w.lean, w.fell), flush=True); w.done()
    for k, n in ((0, "table"), (2, "anything seen")): A = np.array([(x[k], x[k + 1]) for x in T if x[k] is not None], float); e = 10 * (A[:, 0] - A[:, 1]); print("%s, worked out minus real, %d movements nearer than 6 cm: average %.0f mm, from %.0f to %.0f mm" % (n, len(A), e.mean(), e.min(), e.max()))
    A = np.array([(x[0], x[4], x[1]) for x in T if x[0] is not None and x[4] is not None], float); print("of that: my joints went another way than worked out %.0f mm on average (at most %.0f), my body leaned and the table was measured wrong %.0f mm (at most %.0f)" % (10 * np.abs(A[:, 0] - A[:, 1]).mean(), 10 * np.abs(A[:, 0] - A[:, 1]).max(), 10 * np.abs(A[:, 1] - A[:, 2]).mean(), 10 * np.abs(A[:, 1] - A[:, 2]).max())); print("checking a straight way with the points of three eyes: %.2f s of computing on average" % np.mean([x[5] for x in T]))
    print("real contact of an arm with table or thing in %d of %d movements that were called free, %d of them went around" % (sum(x[3] <= 0 for x in T), len(T), sum(x[6] > 0 for x in T)))


def touch():
    """both hands swing together in one long call; stop_at must still freeze them"""
    for lim in (None, 3.):
        w = R.Robot("table-cup-7", label="Motion test: stop when felt %s" % lim, limit_s=60); bot = S.Hands(w); apart = p([0, 0, 0], [-.7, .6, -.2, -.3, 0, 0, 0]); bot.smooth_move(apart); W_ = Watch(w); W_.ask = lambda: (w.skin.sum("left"), w.skin.sum("right"))
        r = bot.smooth_move(p([0, 0, 0], [-.7, -.25, -.2, -.3, 0, 0, 0]), stop_at=None if lim is None else [lim, lim], settle=.6); [w.tick() for _ in range(25)]; W_.end(); X = np.array(W_.more); print("hands together, stop at %s N: %s; most felt: left %.1f N, right %.1f N, half a second later %.1f and %.1f" % (lim, {k: r.get(k) for k in ("seconds", "planned_s", "felt", "stopped_in_row")}, X[:, 0].max(), X[:, 1].max(), *X[-1])); w.done()


def skill():
    """the new orders as a skill calls them: in the closed process, through the pipe"""
    d = tempfile.mkdtemp(prefix="motion_skill"); open(os.path.join(d, "go.py"), "w").write('''
import numpy as np
def run(bot):
    a = np.array([0, 0, 0, -.6, .4, 0, -.5, 0, 0, 0, -.6, -.4, 0, -.5, 0, 0, 0]); b = a.copy(); b[3] = -1.0; b[6] = .1
    q = bot.smooth_rows([a, b, a]); bot.note("smooth_rows %d rows %.2f s %s" % (len(q["rows"]), q["seconds"], q["passes"]))
    P = bot.camera("gaze", step=4)["points"]; bot.note("path_gap " + bot.path_gap(q["rows"], points=P, table=[.8, .8], orders=True)["says"])
    r = bot.free_rows([b], near=.02, points="gaze"); bot.note("free_rows %s %s" % (r["found"], r["says"]))
    m = bot.smooth_move([a, b, a], near=.02, points=P); bot.note("smooth_move %s %s" % (m["moved"], m["left_misses_mm"])); bot.note("movement %s" % bot.movement())
    k = np.array(bot.joint_sense()["joints"]); bot.smooth_move(k); bot.arms(left=[-1.1, .15, -.3, -.6, 0, 0, 0]); bot.wait(.5)
    try: bot.joint_rows([[0.] * 19] * 101)
    except ValueError as x: bot.note("old limit still there: %s" % x)
'''); w = R.Robot("table-cup-7", label="Motion test: a skill calls it", limit_s=60); old, opened = JB.Body, set(JB.OPEN); JB.Body = S.Hands; JB.OPEN |= S.MORE; w.t0 = w.steps
    try: err, T = JB.drive(w, d, "import go\ngo.run(bot)\n")
    finally: JB.Body = old; JB.OPEN.clear(); JB.OPEN |= opened; w.done()
    print("\n".join(x[:420] for x in T if "NOTE" in x)); assert not err, err; from . import moment; moment.save(w); print("a saved moment still works after it")


if __name__ == "__main__":
    t = time.time(); D = dict(moves=moves, near=near, touch=touch, skill=skill)
    for n in sys.argv[1:] or D: print("##", n, flush=True); D[n]()
    print("(%.0f s)" % (time.time() - t))
