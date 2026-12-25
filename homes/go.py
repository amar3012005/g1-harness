"""First habit: GO THERE.  One flowing walk to a place: 50 times a second it steers, about 3 times a second it looks, remembers what it saw and finds the way anew.
It never stops in between.  It knows only what the two cameras saw and its own counted steps."""
import numpy as np
from scipy import ndimage as N, sparse as SP
from scipy.sparse.csgraph import dijkstra
from journey import body as JB
from alone.robot import DT, wrap
C = .05; HALF = 16.; SIZE = int(2 * HALF / C); BODY, ROOM = .25, .50      # closer than BODY to a thing I do not fit; I like to keep ROOM


class Memory:
    """what I saw so far, seen from above: + something stands there, - free floor, 0 never seen.  Counted from where I began"""
    def __init__(self): self.E = np.zeros((SIZE, SIZE), np.float32); self.bump = np.zeros((SIZE, SIZE), bool); self.tall = np.zeros((SIZE, SIZE), np.float32); self.end = None
    def cell(self, p): return np.clip(((np.asarray(p) + HALF) / C).astype(int), 0, SIZE - 1)
    def add(self, P, me):
        P = P.reshape(-1, 3); P = P[np.isfinite(P[:, 0])]; r = np.hypot(P[:, 0], P[:, 1]); P, r = P[(r > .22) & (r < 4.5)], r[(r > .22) & (r < 4.5)]; c, s = np.cos(me[2]), np.sin(me[2]); X = np.stack([me[0] + c * P[:, 0] - s * P[:, 1], me[1] + s * P[:, 0] + c * P[:, 1]], 1); I = self.cell(X); k = I[:, 0] * SIZE + I[:, 1]; z = P[:, 2]; low = .06 + .02 * r
        up = np.bincount(k[(z > low) & (z < 1.40)], minlength=SIZE * SIZE); fl = np.bincount(k[abs(z) <= low], minlength=SIZE * SIZE); up, fl = up.reshape(SIZE, SIZE), fl.reshape(SIZE, SIZE); thing = up >= 3; free = (fl >= 2) & ~thing; hi = np.bincount(k[(z > 1.45) & (z < 2.1)], minlength=SIZE * SIZE).reshape(SIZE, SIZE) >= 2; self.tall = np.clip(self.tall + hi - .2 * (free & ~hi), 0, 4); self.E = np.clip(self.E + 1. * thing - .5 * free, -2, 4)

    def way(self, me, goal, near=0., tall=False):
        """the best way to the goal, or to the nearest place I can stand at: points in the room, the room to spare along it, and how far the end is from the goal"""
        seen = np.argwhere(abs(self.E) > .4); a, b = self.cell(me[:2]), self.cell(goal); lo = np.minimum(np.minimum(a, b), seen.min(0) if len(seen) else a) - 20; hi = np.maximum(np.maximum(a, b), seen.max(0) if len(seen) else a) + 21; lo, hi = np.clip(lo, 0, SIZE), np.clip(hi, 0, SIZE); hi = lo + (hi - lo) // 2 * 2
        E = self.E[lo[0]:hi[0], lo[1]:hi[1]]; T = (E > .8) | self.bump[lo[0]:hi[0], lo[1]:hi[1]]; D = N.distance_transform_edt(~T) * C if T.any() else np.full(E.shape, 9.); D = np.minimum(np.minimum(D[::2, ::2], D[1::2, ::2]), np.minimum(D[::2, 1::2], D[1::2, 1::2])); U = abs(E)[::2, ::2] < .4; n, m = D.shape; X = -HALF + (lo[0] + 2 * np.arange(n) + 1) * C; Y = -HALF + (lo[1] + 2 * np.arange(m) + 1) * C; XX, YY = np.meshgrid(X, Y, indexing="ij")
        W = 1 + 7 * np.clip((ROOM - D) / (ROOM - BODY), 0, 1) ** 2 + .7 * U; mine = np.hypot(XX - me[0], YY - me[1]) < .35; W = np.where(D < BODY, np.where(mine | (D > .19), 40., np.inf), W); idx = np.arange(n * m).reshape(n, m); I, J, L = [], [], []
        for dx, dy, l in ((1, 0, 1.), (0, 1, 1.), (1, 1, 1.4142), (1, -1, 1.4142)):
            p = (slice(0, n - dx), slice(max(0, -dy), m - max(0, dy))); q = (slice(dx, n), slice(max(0, dy), m + min(0, dy))); w = .1 * l * (W[p] + W[q]) / 2; ok = np.isfinite(w); I.append(idx[p][ok]); J.append(idx[q][ok]); L.append(w[ok])
        G = SP.csr_matrix((np.concatenate(L), (np.concatenate(I), np.concatenate(J))), shape=(n * m, n * m)); s = np.clip(((np.asarray(me[:2]) + HALF) / C - lo) // 2, 0, [n - 1, m - 1]).astype(int); dist, pre = dijkstra(G, directed=False, indices=int(s[0] * m + s[1]), return_predecessors=True); dist = dist.reshape(n, m)
        e = np.hypot(XX - goal[0], YY - goal[1]); ok = np.isfinite(dist) & (D >= BODY)
        if not ok.any(): return None
        k = max(near, .1) if e[ok].min() < .1 else max(near, e[ok].min() + .6); score = np.where(ok & (e <= k), dist + 1.5 * e, np.inf).ravel(); order = np.argsort(score)[:1500]; j = None; T2 = self.tall > .9

        def wall(c):      # is a wall between that place and the goal?  (a tall thing, like a fridge, is not a wall itself)
            p = np.array([XX.ravel()[c], YY.ravel()[c]]); l = np.hypot(*(goal - p)); n = int(max(0., l - (.5 if tall else .15)) / .04)
            if n < 1: return False
            I = self.cell(p + (goal - p) * (np.arange(1, n + 1) * .04 / l)[:, None]); return T2[I[:, 0], I[:, 1]].any()
        for c in order[::6]:
            if np.isfinite(score[c]) and not wall(c): j = int(c); break
        if j is None: e2 = np.where(ok, e, np.inf); j = int(np.argmin(np.where(e2 <= e2.min() + .08, dist, np.inf)))
        if self.end is not None and self.end[1] == tuple(np.round(goal, 3)):      # I keep the place I chose, unless another one is clearly better
            o = np.clip(((self.end[0] + HALF) / C - lo) // 2, 0, [n - 1, m - 1]).astype(int); o = int(o[0] * m + o[1])
            if np.isfinite(score[o]) and score[o] < score[j] + .6 and not wall(o): j = o
        self.end = (np.array([XX.ravel()[j], YY.ravel()[j]]), tuple(np.round(goal, 3))); path = [j]
        while pre[path[-1]] >= 0: path.append(int(pre[path[-1]]))
        path = np.array(path[::-1]); P = np.stack([XX.ravel()[path], YY.ravel()[path]], 1); return P, D.ravel()[path], float(e.ravel()[j])


def reached(M, me, goal, near, tall):
    """honest: do I stand at the place, or at the free side of the thing that is there?"""
    r = float(np.hypot(*(np.asarray(me[:2]) - goal)))
    if r <= max(near, .3): return True
    T = (M.E > .8) & ((M.tall <= .9) | tall); lab, _ = N.label(T, np.ones((3, 3))); g = M.cell(goal); a, b = np.maximum(g - 10, 0), g + 11; box = lab[a[0]:b[0], a[1]:b[1]]; yy = np.hypot(*(np.indices(box.shape) + (a - g)[:, None, None])) * C <= .45; ids = set(np.unique(box[yy])) - {0}
    if r <= .9 and M.E[tuple(g)] > -.4: return True
    if not ids or M.E[tuple(g)] < -.4: return False      # free floor there, and I am not on it
    X = np.argwhere(np.isin(lab, list(ids))) * C - HALF + C / 2; return bool(np.hypot(*(X - np.asarray(me[:2])).T).min() < .7 and r < 2.2)


def others(w, P):
    """leave out what I see of myself: hands, knees, feet"""
    k = w._fk(w.encoders()); B = w.level(); fl = min((B @ k.geom_xpos[g])[2] for g in w.feet) - .005; own = w.__dict__.setdefault("own", [a for a, b in w.kin.body if any(x in w.m.body(a).name for x in ("hand", "wrist", "elbow", "knee", "ankle", "hip"))]); X = k.xpos[own] @ B.T - [0, 0, fl]; X = np.concatenate([X, X + (k.xmat[own].reshape(-1, 3, 3) @ [0, 0, -.12]) @ B.T, X + (k.xmat[own].reshape(-1, 3, 3) @ [.1, 0, 0]) @ B.T]); Q = P.reshape(-1, 3); Q = Q[np.isfinite(Q[:, 0])]; near = np.hypot(Q[:, 0], Q[:, 1]) < .8
    bad = np.zeros(len(Q), bool); q = Q[near]; bad[near] = (np.linalg.norm(q[:, None] - X[None], axis=2) < .11).any(1) if len(q) else False; return Q[~bad]


def go(w, goal, near=0., face=None, turn=None, limit=90., stand=True, fast=.55, tall=False):
    """goal: a place in the room (my counted steps).  turn: the direction to look in at the end (rad, in the room).  face: a place to look at when I arrive (the goal, if I cannot stand on it).  tall: the thing is taller than my eyes (fridge, cupboard, door)"""
    M = w.__dict__.setdefault("memory", Memory()); B = JB.Body(w); w.calm(); w.hands_.clear(); t0 = w.steps; e = w.place(); goal = np.asarray(goal, float); w.walk = True; plan = None; bumps = 0; cmd = np.zeros(3); meant = 0.; last = (w.steps, e[:2].copy()); done = 0; back = 0; end = 9.; trace = w.__dict__.setdefault("go_trace", []); why = "my time was over"
    while (w.steps - t0) * DT < limit:
        k = w.steps - t0; p = w.place(); e = np.array([*(e[:2] * .7 + p[:2] * .3), e[2] + .4 * wrap(p[2] - e[2])])
        if k % 15 == 0: M.add(others(w, B._depth(None, w.eyez if (k // 15) % 3 else w.dep, "eyes" if (k // 15) % 3 else "head")[1][::3, ::3]), e)
        if k % 15 == 0:
            r = M.way(e, goal, near, tall)
            if r is None: why = "I see no way"; break
            plan, room, end = r; w.go_plan = plan
        d = np.hypot(*(plan - e[:2]).T); i = int(np.argmin(d)); s = np.r_[0, np.cumsum(np.hypot(*np.diff(plan, axis=0).T))]; left = s[-1] - s[i] + (d[i] if i == len(plan) - 1 else 0.); tight = room[i:i + 6].min(); ahead = .35 + .5 * np.clip((tight - BODY) / (ROOM - BODY), 0, 1); q = plan[min(len(plan) - 1, int(np.searchsorted(s, s[i] + ahead)))]; b = q - e[:2]; look = face if face is not None else goal if end > .25 else None
        far = left > .45; aim = np.arctan2(b[1], b[0]) if far else turn if turn is not None else (np.arctan2(*(np.asarray(look) - e[:2])[::-1]) if look is not None else e[2]); a = wrap(aim - e[2]); c, n = np.cos(e[2]), np.sin(e[2]); f = np.array([c * b[0] + n * b[1], -n * b[0] + c * b[1]])
        if far:
            v = min(fast, .28 + 1.5 * max(0., tight - BODY), .15 + .7 * left) * np.clip(1.25 - abs(a), 0, 1); r = np.clip(1.5 * a, -.6, .6); u = np.array([min(v, fast - .45 * abs(r)), 0., r])      # slower in a curve, never sideways at speed
        else: l = np.hypot(*f); u = np.array([*(f / max(l, 1e-6) * (np.clip(1.2 * l, .22, .4) if l > .09 else 0.)), np.clip(1.5 * a, -.6, .6)]); u[1] = np.clip(u[1], -.3, .3)
        meant += float(np.hypot(*w.__dict__.get("soft", cmd)[:2])) * DT
        if w.steps - last[0] >= 80:      # 1.6 s: did my steps bring me where they should have?
            if meant > .28 and np.hypot(*(e[:2] - last[1])) < .2 * meant: bumps += 1; h = np.arctan2(cmd[1], cmd[0]) + e[2]; I = M.cell(e[:2] + .34 * np.array([np.cos(h), np.sin(h)])); M.bump[I[0] - 2:I[0] + 3, I[1] - 2:I[1] + 3] = True; back = 35
            meant = 0.
            last = (w.steps, e[:2].copy())
            if bumps > 5: why = "something I do not see blocks me"; break
        if back: back -= 1; u = np.array([-.3, 0, 0])
        L = w.lean if np.isfinite(w.lean) else 0.; u[:2] *= np.clip(1.6 - abs(w.tilt() - 0.) / 12, .3, 1)      # leaning: slower
        cmd = cmd + np.clip(u - cmd, [-.03, -.02, -.025], [.012, .02, .025]); w.v = cmd.copy(); w.up_goal[0] = np.clip(.3 * a, -.15, .15) if far else 0.; w.tick(); trace.append((w.steps * DT, *e, *cmd, left))
        if w.fell: raise RuntimeError("fell")
        done = done + 1 if left < .13 and ((look is None and turn is None) or abs(a) < .1) else 0
        if done > 4: why = ""; break
    w.v = np.zeros(3); w.up_goal[0] = 0.
    if not why and not reached(M, w.place(), goal, near, tall): why = "I stand as near as I found a way, but I am not there: what I see in between is closed or narrower than I am"
    if stand: w.still(.2)
    return dict(arrived=not why, why=why, from_goal=round(float(np.hypot(*(w.place()[:2] - goal))), 2), seconds=round((w.steps - t0) * DT, 1), bumps=bumps)
