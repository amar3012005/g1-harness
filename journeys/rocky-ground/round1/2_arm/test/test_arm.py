import sys, time, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "skill"))
import arm
class Bot:
    def __init__(s): s.log = []; s.notes = []
    def arms(s, left, right):
        assert len(left) == len(right) == 7 and np.isfinite(left + right).all()
        assert left[1] == -right[1] and left[0] == right[0] == 0.2
        s.log.append(left[1])
    def note(s, t): s.notes.append(t)
def S(t, **k):
    d = dict(seconds=t, me=[2., 0., 0.], map_kind=np.ones((201, 121), np.int8), pole_xy=[7., 0.],
             pole_sure="guess", lean=[1., 1.], tipping=[5., 5.]); d.update(k); return d
def run(b, m, t, secs, **k):
    for _ in range(round(secs / .1)): t += .1; arm.act(b, S(t, **k), m)
    return t
b, m = Bot(), {}
t = run(b, m, 0, 3); assert b.log == [.35]
t = run(b, m, t, .1, tipping=[0., -50.]); assert b.log[-1] == .7
t = run(b, m, t, .8); assert b.log[-1] == .7
t = run(b, m, t, 2.5); assert b.log[-1] == .35 and max(-np.diff(b.log)) < .04
n = len(b.log); t = run(b, m, t, 2); assert len(b.log) == n
k = np.ones((201, 121), np.int8); k[70, 60] = 5            # tall at (2.5, 0)
t = run(b, m, t, 1, map_kind=k); assert b.log[-1] == .2
m["legs"] = {"mode": "recover"}; t = run(b, m, t, 1, map_kind=k); assert b.log[-1] == .2
t = run(b, m, t, .1, map_kind=k, lean=[12., 0.]); assert b.log[-1] == .7
t = run(b, m, t, 4, map_kind=k); assert b.log[-1] == .2
t = run(b, m, t, .1); assert b.log[-1] == .7                # recover, nothing near
m["legs"] = {"mode": "arrive"}; t = run(b, m, t, 4); assert b.log[-1] == .2
m["legs"] = {"mode": "cross"}; t = run(b, m, t, 2); assert b.log[-1] == .35
t = run(b, m, t, 1, pole_xy=[2.5, 0.], pole_sure="measured"); assert b.log[-1] == .2
nan = float("nan")
for key in S(0):
    for bad in (None, nan, [], [nan, nan, nan], "x", np.full((3, 3), nan)):
        b2, m2 = Bot(), {}
        for i in range(5): arm.act(b2, S(i * .1, **{key: bad}), m2)
        assert b2.log[0] == .35
    d = S(0); del d[key]; arm.act(Bot(), d, {})
arm.act(Bot(), {}, {}); arm.act(Bot(), None, {"legs": None})
for me in ([-9., -9., 0.], [50., 50., 0.], [-1., 3., 0.]): arm.act(Bot(), S(0, me=me, map_kind=k), {})
class Over(Bot):
    def arms(s, **k): raise RuntimeError("over")
try: arm.act(Over(), S(0), {}); raise SystemExit("swallowed")
except RuntimeError: pass
q = time.perf_counter(); run(Bot(), {}, 0, 100, map_kind=k); print("ok, ms per call", time.perf_counter() - q)
