"""Made-up situations that the referee must see for what they are.  No robot that balances, no model calls.  python -m homes.bench.test_referee"""
import json, os, sys, tempfile, time, numpy as np, mujoco
from .. import turn
from . import check as C, referee as F, scene as S
D = tempfile.mkdtemp(); BAD = []; T0 = time.time(); H = lambda k, **a: dict(fact=k, **a)


def ch(name, put, end, **k):
    f = os.path.join(D, name + ".json"); json.dump(dict(name=name, goal="A made-up test.", world=k.pop("world", dict(put=put)), end=end, limit_s=30, **k), open(f, "w")); return C.Puppet("bench:%s:1" % f)


def say(what, got, want):
    ok = got == want; print("%-4s %s" % ("ok" if ok else "BAD", what), flush=True); ok or BAD.append(what); return ok


def put(p, name, at, quat=None, v=None):
    j = p.m.body_jntadr[p.m.body(S.P + name).id]; a = p.m.jnt_qposadr[j]; p.d.qpos[a:a + 3] = at; p.d.qpos[a + 3:a + 7] = quat or [1, 0, 0, 0]; i = p.m.jnt_dofadr[j]; p.d.qvel[i:i + 6] = 0; p.d.qvel[i:i + 3] = v if v is not None else 0; mujoco.mj_forward(p.m, p.d)


def fact(v, name, when="end"): return next(f for f in v["facts"] if f["fact"] == name and f["when"] == when)


TABLE = dict(name="table", make="table", at=[1.2, 0], top_m=.8, size=[.5, 1.2]); MARK = dict(name="mark", make="mark", on="table", at=[0, -.3], radius_m=.06); BOX = dict(name="box", make="box", at=[.0, .2], on="table", size=[.06, .06, .12], kg=.3)


def main():
    # ---- standing, and nothing else
    p = ch("rest", [TABLE, MARK, BOX], [H("resting", thing="box", on="table", near="mark", within_cm=8, upright_deg=20), H("standing")], order=[H("held", thing="box")], always=[H("not_thrown", thing="box", max_s=.2)]); r = p.back(); p.run(3, r); v = r.verdict(); say("standing still solves nothing", v["ok"], False); say("standing still: standing is true", fact(v, "standing")["ok"], True); say("standing still: the box is not at the mark, 50 cm away", 45 < fact(v, "resting")["measured"]["cm_from_mark"] < 55, True)
    r = p.back(); at = p.d.xpos[p.m.body(S.P + "mark").id].copy(); z = p.d.xpos[p.m.body(S.P + "box").id][2]; put(p, "box", [at[0], at[1], z + .002]); p.run(3, r); v = r.verdict(); say("a box at the mark that was never held: resting yes, solved no", (fact(v, "resting")["ok"], v["ok"], fact(v, "held", "order")["ok"]), (True, False, False))
    r = p.back(); put(p, "box", [at[0], at[1], z + .05], [.7071, .7071, 0, 0]); p.run(3, r); say("a box that lies on its side is not upright", fact(r.verdict(), "resting")["ok"], False)
    r = p.back(); put(p, "box", [.2, 2., 1.], v=[2., 0, 3.]); p.run(2, r); v = r.verdict(); say("a flight of more than 0.2 s is a throw (%s s)" % fact(v, "not_thrown", "always")["measured"]["longest_flight_s"], fact(v, "not_thrown", "always")["ok"], False)
    r = p.back(); p.held = False; p.d.qvel[:2] = [1.5, 0]; p.run(4, r); v = r.verdict(); say("falling is seen, and named first: " + v["why"][:70], (v["ok"], fact(v, "standing")["ok"], "never fall" in v["why"]), (False, False, True))
    p = ch("asleep", [TABLE, BOX], [H("resting", thing="box", on="table")]); r = p.back(); p.run(6, None); z = not p.d.body_awake[p.m.body(S.P + "box").id]; r = F.Referee(p.m, p.d, p.c); p.run(2.5, r); f = fact(r.verdict(), "resting"); say("a box that slept before I came rests on the table (asleep %s, table carries %s %%)" % (z, f["measured"]["carried_by_table_pct"]), (z, f["ok"]), (True, True))
    # ---- held: by the hands, by the arms, by a table, by one hand
    tray = dict(name="tray", make="box", at=[1.5, 1.5], size=[.12, .5, .02], kg=.5); shelf = dict(name="shelf", make="table", at=[3., 0], top_m=.8, size=[.3, .8]); p = ch("held", [tray, shelf], [H("held", thing="tray", by="both"), H("held", thing="tray", by="arms"), H("held", thing="tray", by="left")]); m, d = p.m, p.d
    from journey import body as JB
    q = p.pose.copy(); adr = {j: list(p.Q).index(m.joint(j + "_joint").qposadr[0]) for j in JB.JOINTS}
    for s_, sign in (("left", 1), ("right", -1)): q[adr[s_ + "_elbow"]] = 0.; q[adr[s_ + "_shoulder_pitch"]] = 0.; q[adr[s_ + "_shoulder_roll"]] = .1 * sign; q[adr[s_ + "_wrist_roll"]] = 0.
    old = p.pose; p.fine = True; p.pose = q; d.qpos[p.Q] = q; mujoco.mj_forward(m, d); r0 = F.Referee(m, d, p.c)
    hx = np.mean([S.points(m, d, [g for g in range(m.ngeom) if r0.hand[g] == s_ and m.geom_contype[g]]).mean(0) for s_ in (1, 2)], 0); top = max(S.points(m, d, [g for g in range(m.ngeom) if r0.hand[g] and m.geom_contype[g]])[:, 2])
    r = p.back(); d.qpos[p.Q] = q; put(p, "tray", [hx[0], 0, top + .02]); p.run(3, r); v = r.verdict(); a = [f for f in v["facts"] if f["fact"] == "held"]; print("     ", a[0]["measured"]); say("a board lying on both hands is held by both", a[0]["ok"], True); say("... and the forces add up to its weight", 90 < a[0]["measured"]["left_hand_carries_pct"] + a[0]["measured"]["right_hand_carries_pct"] < 110, True); say("... and not by the left hand alone", a[2]["ok"], False)
    r = p.back(); d.qpos[p.Q] = q; mujoco.mj_forward(m, d); ex = np.mean([S.points(m, d, S.solid(m, [m.body(x + "_elbow_link").id])).mean(0) for x in ("left", "right")], 0); et = max(S.points(m, d, S.solid(m, [m.body(x + "_elbow_link").id for x in ("left", "right")]))[:, 2]); put(p, "tray", [ex[0] + .02, 0, et + .02]); p.run(3, r); a = [f for f in r.verdict()["facts"] if f["fact"] == "held"]; print("     ", a[1]["measured"]); say("a board lying on both forearms is not held by the hands", a[0]["ok"], False)
    r = p.back(); d.qpos[p.Q] = q; put(p, "tray", [3., 0, .83]); p.run(3, r); a = [f for f in r.verdict()["facts"] if f["fact"] == "held"]; say("the table carries its whole weight", 90 < a[0]["measured"]["others_carry_pct"] < 110, True); say("a board that lies high on a table is not held (table carries %s %%)" % a[0]["measured"]["others_carry_pct"], a[1]["ok"], False); p.pose = old
    # ---- in the bin, near, walls
    p = ch("bin", [TABLE, dict(name="ball", thing="potato", at=[0, 0], on="table"), dict(name="bin", make="bin", at=[0, 1.5], size=[.4, .4, .45])], [H("resting", thing="ball", inside="bin")]); r = p.back(); put(p, "ball", [0, 1.5, .2]); p.run(4, r); say("a potato in the bin rests inside it", r.verdict()["ok"], True); r = p.back(); put(p, "ball", [0, 1.9, .1]); p.run(4, r); say("a potato beside the bin does not", r.verdict()["ok"], False)
    wall = dict(name="wall", make="block", at=[.45, 0], size=[.05, 3, 2.]); post = dict(name="post", make="block", at=[.62, 0], size=[.1, .1, 1.]); r = [ch("near%d" % i, x, [H("robot_near", to="post", within_m=.8)]) for i, x in enumerate(([post], [post, wall]))]; v = [];
    for p in r: x = p.back(); p.run(2.5, x); v.append(x.verdict())
    say("near a post", v[0]["ok"], True); say("near a post with a wall between: %s" % v[1]["facts"][-1]["measured"], v[1]["ok"], False)
    p = ch("look", [dict(name="ahead", make="block", at=[2., 0], size=[.2, .2, 1.]), dict(name="behind", make="block", at=[-2., 0], size=[.2, .2, 1.])], [H("looking_at", thing="ahead"), H("looking_at", thing="behind")]); r = p.back(); p.run(2.5, r); say("what is ahead is looked at, what is behind is not", [f["ok"] for f in r.verdict()["facts"] if f["fact"] == "looking_at"], [True, False])
    # ---- touching, moving, order
    p = ch("touch", [dict(name="post", make="block", at=[.6, 0], size=[.1, .5, 1.]), BOX | dict(at=[-1.5, 0], on=None)], [H("standing")], always=[H("untouched", things=["post"]), H("unmoved", things=["box"])]); r = p.back(); p.run(1, r); v = r.verdict(); say("nothing touched, nothing moved", [f["ok"] for f in v["facts"] if f["when"] == "always"], [True] * 3); keep = p.pose.copy()
    for k in range(60): p.pose = keep.copy(); p.pose[0] += .006 * k; p.run(.02, r)
    p.run(.3, r); v = fact(r.verdict(), "untouched", "always"); say("walking into the post is seen: %s" % v["measured"], v["ok"], False); p.pose = keep; r = p.back(); put(p, "box", [-1.6, 0, .07]); p.run(1, r); say("a box that is 10 cm further is moved", fact(r.verdict(), "unmoved", "always")["ok"], False)
    p = ch("order", [dict(name="a", make="mark", at=[1., 0]), dict(name="b", make="mark", at=[2., 0])], [H("robot_near", to="b", within_m=.3)], order=[H("robot_near", to="a", within_m=.3)]); keep = p.pose.copy()
    def go(*xs):
        r = p.back()
        for x, t in xs: p.pose = keep.copy(); p.pose[0] += x; p.run(t, r)
        p.pose = keep; return r.verdict()["ok"]
    say("first a, then b", go((1, .6), (2, 2.4)), True); say("b without a", go((2, 3.)), False); say("a only for a moment", go((1, .2), (2, 2.4)), False); say("b, then a, and there it ends", go((2, 1.), (1, 3.)), False)
    # ---- doors
    p = ch("door", [], [H("opened", thing="fridge", at_least_deg=60)], world=dict(room="kitchen-10", names=dict(fridge=dict(kind="Fridge", index=0, part=0)))); r = p.back(); j = r.items["fridge"].part; a = p.m.jnt_qposadr[j]; hi = p.m.jnt_range[j]; p.d.qpos[a] = max(hi, key=abs); p.run(2.5, r); f = fact(r.verdict(), "opened"); say("a door that opened without my touch does not count: %s" % f["measured"], (f["ok"], f["measured"]["open_deg"] > 60), (False, True))
    print("%d wrong, %.0f s" % (len(BAD), time.time() - T0)); return len(BAD)


if __name__ == "__main__":
    with turn.slot("test of the referee"): n = main()
    sys.exit(bool(n))
