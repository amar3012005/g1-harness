"""python -m homes.test_act          no robot, no model, seconds: how it reads answers, and the open session, against a small program that talks like claude
python -m homes.test_act robot    one robot, a stand-in for the model: walk to a table, think on the way, take the thing.  robot 0: it walks right up to the table first"""
import json, math, os, stat, sys, tempfile, time, types, functools
import numpy as np
from . import act as A, shelf as S
print = functools.partial(print, flush=True)
FAKE = """#!%s
import sys, json, time
n = 0
for l in sys.stdin:
    m = json.loads(l)["message"]["content"]; n += 1; time.sleep(.3)
    print(json.dumps(dict(type="assistant", message=dict(content=[dict(type="text", text=json.dumps(dict(do="finished", see="%%d pictures, question %%d" %% (len([b for b in m if b["type"] == "image"]), n))))]))), flush=True); print(json.dumps(dict(type="result", total_cost_usd=.001 * n, usage=dict(output_tokens=5))), flush=True)
""" % sys.executable


class Still:
    """a robot that only counts time, in front of a wall 2 m ahead"""
    name = "nowhere"; fell = False
    def __init__(s): s.steps = 0; s.limit = 10 ** 6; s.reel = [np.zeros(3)]; s.v = np.zeros(3); s.x = 0.
    def tick(s): s.steps += 1
    def run(s, t): [s.tick() for _ in range(round(t / .02))]
    def pose(s): return np.array([s.x, 0., 0.])
    def holding(s, side): return False
    def between(s): return False
    def see(s, cam): h, l = (180, 720) if cam == "around" else (720, 960); y, z = np.meshgrid(np.linspace(1, -1, l), np.linspace(1.5, 0, h)); P = np.stack([np.full((h, l), 2. - s.x), y, z], -1); P[:, :l // 8] = np.nan; return np.zeros((h, l, 3), np.uint8), P


class Shelf(S.Shelf):
    """the real cards, but nothing moves for real: walking takes 4 s and brings me to the place"""
    ok = True
    def run(s, bot, name, args=None, version=None):
        w = bot._w; s.done = getattr(s, "done", []) + [(name, args)]; tr = w.__dict__.setdefault("go_trace", [])
        for i in range(200): tr.append((0, 4 - i * .02)); w.tick()
        if name == "go" and s.ok: w.x += args["ahead"] - .8
        return dict(ok=s.ok, why="made up", measured={})


def quick():
    A.BOT = lambda w: types.SimpleNamespace(_w=w); go = lambda steps, took=2., ok=True, **k: (setattr(sh := Shelf(), "ok", ok), m := A.Script(steps, took), A.run("Take it.", robot=Still(), mind=m, shelf=sh, record=False, exam=True, **k), sh, m)[2:]
    P = dict(do="go", see="a wall", picture="front", x=240, y=180); Q = P | dict(do="take")
    r, s, m = go([P, Q, dict(do="finished")]); assert r["end"] == "finished" and [x[0] for x in s.done] == ["go", "take"] and r["thought_early"] == 1 and r["decisions"] == 3; g, t = s.done[0][1], s.done[1][1]; assert abs(g["ahead"] - 2) < .01 and abs(t["ahead"] - .8) < .01 and abs(t["up"] - .75) < .02, (g, t); assert abs(r["waiting_s"] - 4.2) < .1 and r["thinking_s"] == 6. and r["moving_s"] == 8., r; print("ok  a pixel becomes a place, and stays that place while I walk; thinking 6 s, waiting only 4.2 s, because one step was thought out on the way")
    a, _, _ = go([P, Q, dict(do="finished")], early=False); assert a["waiting_s"] == 6. and a["decisions"] == 3; b, _, _ = go([P, Q, dict(do="finished")], took=5.); assert abs(b["waiting_s"] - (10 + 5 - 1.78)) < .1, b["waiting_s"]; print("ok  without that it waits 6 s; an answer that needs longer than the walk is waited for")
    r, s, m = go([P, Q, dict(do="nothing fits", why="no way")], ok=False); assert [x[0] for x in s.done] == ["go"] and "does not count" in m.asked[2] and "did not work" in m.asked[2] and r["end"] == "nothing fits"; print("ok  not arrived: the step thought out on the way is dropped, and it hears what happened")
    r, s, m = go([P, dict(do="finished"), dict(do="finished")]); assert r["decisions"] == 3 and r["end"] == "finished" and len(s.done) == 1; print("ok  'finished' from on the way is not enough: it looks again")
    r, s, m = go(["I think...", dict(do="fly"), P | dict(x=9999)]); assert r["end"] == "no usable answer" and not hasattr(s, "done") and "no skill called fly" in m.asked[2]; r, s, m = go([Q | dict(x=5), dict(do="go", inputs=dict(ahead=1, left=0)), dict(do="finished"), dict(do="finished")]); assert "cannot measure" in m.asked[1] and s.done[0][1]["ahead"] == 1; print("ok  answers that make no sense move nothing; a place can also be told in metres")
    r, s, m = go([P] * 20, early=False, most=3); assert r["end"] == "too many steps"; seen = []; r, s, m = go([dict(do="finished")], referee=lambda w: (lambda: seen.append(w.steps), lambda: dict(ticks=len(seen)))); assert r["referee"]["ticks"] == 200, r["referee"]; print("ok  it ends by itself; a referee sees every tick and speaks only at the end")
    f = os.path.join(tempfile.mkdtemp(prefix="act"), "claude"); open(f, "w").write(FAKE); os.chmod(f, 0o700); c = A.Claude("x", program=f); r = A.run("Take it.", robot=Still(), mind=c, record=False, exam=True); assert r["end"] == "finished" and "2 pictures, question 1" in r["why"] and r["cost_usd"] == .001 and .3 < r["thinking_s"] < 5, r; c = A.Claude("x", program=f); c.start("-"); a, b = c.ask("1"), c.ask("2"); b.ready.wait(5); c.close(); assert "question 1" in a.text and "question 2" in b.text and c.p.wait(5) == 0; print("ok  the open session (a stand-in program): pictures go in, answers come back in order, it closes")
    f = "/usr/bin/false"; r = A.run("Take it.", robot=Still(), mind=A.Claude("x", program=f), record=False, exam=True); assert r["end"] == "the model failed"; print("ok  a model that is gone ends the errand")


def at(name, before=None, **more):
    """the pixel where the thing of this world really is: what a model that sees well would answer"""
    def f(text, look, w):
        i = w.target[0]; q = w.d.qpos; y = math.atan2(2 * (q[3] * q[6] + q[4] * q[5]), 1 - 2 * (q[5] ** 2 + q[6] ** 2)); g = [k for k in range(w.m.ngeom) if w.m.body_rootid[w.m.geom_bodyid[k]] == i]; p = A.to_me((q[0], q[1], y), np.mean([w.d.geom_xpos[k] for k in g], 0)); best = None
        if before: k = 1 - before / math.hypot(p[0], p[1]); return dict(see="free floor before the table", do=name, inputs=dict(ahead=round(float(p[0] * k), 2), left=round(float(p[1] * k), 2)))
        for n in ("front", "wide"):
            D = np.linalg.norm(look.P[n] - p, axis=2); D = np.where(np.isfinite(D), D, 9.); v, u = np.unravel_index(np.argmin(D), D.shape)
            if D[v, u] < .12: best = n, int(u), int(v); break
        return dict(see="the thing", do=name, picture=best[0], x=best[1], y=best[2], inputs=more) if best else dict(see="I do not see it", do="nothing fits")
    return f


def robot(before):
    m = A.Script([dict(do="go", inputs=dict(ahead=-1.2, left=.5)), dict(do="finished"), at("go", before), at("take"), dict(do="finished"), dict(do="finished")], 3.); held = []
    def referee(w): i = w.target[0]; z = w.d.xpos[i][2]; return None, lambda: dict(thing_up_cm=round(100 * float(w.d.xpos[i][2] - z)), fell=bool(w.fell))
    r = A.run("Step back, then go to the table and take the apple.", "table-apple-61", mind=m, referee=referee, label="Errand with a stand-in for the model: take the apple", say=lambda x: print("  ", json.dumps(x, default=str)[:260])); print(A.tell(r)); print("referee:", r["referee"], "| real time %.0f s" % r["real_s"], "|", r["record"]); [print("  ", {k: v for k, v in s.items() if k != "answer"}) for s in r["steps"]]


if __name__ == "__main__": robot(float(sys.argv[2]) if len(sys.argv) > 2 else 1.) if "robot" in sys.argv else quick()
