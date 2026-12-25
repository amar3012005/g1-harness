"""Touch in both hands, like the real Dex3-1 with tactile arrays: 33 pressure cells per hand in 9 arrays, 10 g to 2.5 kg each (unitree.com/Dex3-1).
From the maker: how many arrays, their cells, their range.  My assumption: where exactly they sit, how far the skin spreads a force (6 mm), noise 3 %, 20 ms late.
Only pressure, no sideways pull, and nothing between the arrays: the real hand does not feel that either."""
import numpy as np, mujoco
G9 = .00981; LOW, HIGH = 10 * G9, 2500 * G9      # newton per cell
SPREAD, EDGE = .006, .012
FINGERS = ("thumb", "index", "middle"); NAMES = [f + "_tip" for f in FINGERS] + [f + "_pad" for f in FINGERS] + ["palm_index", "palm_middle", "palm_heel"]


def cells(side):
    """name -> (body, cell places in the body's own frame, direction the array faces)"""
    s = 1. if side == "left" else -1.; C = {}
    for f in FINGERS:
        b = "%s_hand_%s_link" % (side, "thumb_2" if f == "thumb" else f + "_1")
        if f == "thumb": at, out = (lambda along, across: [.009, -s * along, across]), [1., 0, 0]      # my thumb faces the fingers
        else: at, out = (lambda along, across: [along, -s * .009, across]), [0, -s, 0]
        C[f + "_tip"] = (b, [at(x, 0.) for x in (.034, .041, .048)], out); C[f + "_pad"] = (b, [at(x, z) for x in (.012, .023) for z in (-.006, .006)], out)
    for n, x, z in (("palm_index", .108, .026), ("palm_middle", .108, -.026), ("palm_heel", .082, 0.)): C[n] = (side + "_wrist_yaw_link", [[x + a, -s * .017, z + b] for a in (-.007, .007) for b in (-.007, .007)], [0, -s, 0])
    return C


class Touch:
    def __init__(s, w, seed=11):
        s.w = w; m = w.m; s.rng = np.random.default_rng(seed); s.A = []; s.by = {}; s.root = m.body_rootid[w.pel]
        for side in ("left", "right"):
            for n, (b, P, out) in cells(side).items(): i = m.body(b).id; s.by.setdefault(i, []).append(len(s.A)); s.A.append((side, n, np.array(P), np.array(out)))
        s.now = [np.zeros(len(a[2])) for a in s.A]; s.late = s.now; s.log = []; s.true = np.zeros(2)

    def tick(s):
        """after every 20 ms of physics"""
        m, d = s.w.m, s.w.d; F = [np.zeros(len(a[2])) for a in s.A]; f = np.zeros(6); s.true = np.zeros(2)
        for k in range(d.ncon):
            c = d.contact[k]; b1, b2 = m.geom_bodyid[c.geom1], m.geom_bodyid[c.geom2]
            for b, o, sign in ((b1, b2, -1.), (b2, b1, 1.)):
                if b not in s.by or c.efc_address < 0: continue
                mujoco.mj_contactForce(m, d, k, f); R = d.xmat[b].reshape(3, 3); p = R.T @ (c.pos - d.xpos[b]); push = R.T @ (sign * c.frame[:3])      # the direction in which I am pushed
                if m.body_rootid[o] != s.root: s.true[0 if s.A[s.by[b][0]][0] == "left" else 1] += f[0]
                best = None
                for a in s.by[b]:
                    P, out = s.A[a][2], s.A[a][3]; press = -float(push @ out)
                    if press < .3: continue                                                      # comes from behind or from the side
                    v = P - p; v = v - np.outer(v @ out, out); r = np.linalg.norm(v, axis=1)
                    if r.min() < EDGE and (best is None or r.min() < best[0]): best = (r.min(), a, r, press)
                if best: g = np.exp(-.5 * (best[2] / SPREAD) ** 2); F[best[1]] += f[0] * best[3] * g / g.sum() * min(1., 2 * np.exp(-.5 * (best[0] / SPREAD) ** 2))
        x = [np.where(v < LOW, 0., np.minimum(v * (1 + s.rng.normal(0, .03, len(v))), HIGH)) for v in F]; s.late, s.now = s.now, x; s.log = s.log[-499:] + [[s.w.steps] + [round(float(v.sum()), 2) for v in s.late]]

    def sum(s, side): return sum(float(v.sum()) for v, a in zip(s.late, s.A) if a[0] == side)

    def read(s):
        """newton per cell; `history`: one row per 20 ms since I asked last (10 s at most), so I also feel what happened while I moved"""
        r = {h: {a[1]: v.round(2).tolist() for v, a in zip(s.late, s.A) if a[0] == h} | dict(total=round(s.sum(h), 2)) for h in ("left", "right")}; r["history"] = dict(columns=["step"] + ["%s %s" % a[:2] for a in s.A], rows=s.log); s.log = []; return r
