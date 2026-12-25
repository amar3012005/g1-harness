"""Find a fair starting place in every room: free floor, and a way at least 60 cm wide from there to the thing the sentence is about.  python -m homes.starts"""
import json, sys, time, numpy as np, mujoco
from scipy import ndimage as N
from . import world as W
C = .1; RAYS = 24; NEED = .30


def find(name):
    t0 = time.time()
    if name == "course": return name, dict(start=[-.8, 0., 0.], note="one step before the start line")
    m = mujoco.MjSpec.from_file(W.path(name)).compile(); d = mujoco.MjData(m); mujoco.mj_forward(m, d); hit = [g for g in range(m.ngeom) if m.geom_contype[g] or m.geom_conaffinity[g]]; free = {g for g in hit if m.body_weldid[m.geom_bodyid[g]] and m.body_mass[m.body_rootid[m.geom_bodyid[g]]] < .5}
    for g in range(m.ngeom): m.geom_group[g] = 5
    for g in hit:
        if g not in free: m.geom_group[g] = 0
    mujoco.mj_forward(m, d); grp = np.array([1, 0, 0, 0, 0, 0], np.uint8); T = [m.body(b).id for k, b in W.things(name) if k == W.WORLDS[name][2]]; P = d.xpos[T]
    solid = [g for g in hit if m.geom_type[g] != mujoco.mjtGeom.mjGEOM_PLANE and m.geom_rbound[g] < 30]; lo, hi = d.geom_xpos[solid, :2].min(0) - .5, d.geom_xpos[solid, :2].max(0) + .5; nx, ny = np.ceil((hi - lo) / C).astype(int); F = np.zeros((nx, ny)); gid = np.zeros(1, np.int32); a = np.arange(RAYS) * 2 * np.pi / RAYS; D = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    for i in range(nx):
        for j in range(ny):
            p = np.array([lo[0] + (i + .5) * C, lo[1] + (j + .5) * C, .9]); z = mujoco.mj_ray(m, d, p, np.array([0, 0, -1.]), grp, 1, -1, gid)
            if z < 0 or abs(p[2] - z) > .04: continue      # something stands here, or there is no floor
            e = 9.
            for h in (.12, .45, .9):
                p[2] = h
                for v in D:
                    r = mujoco.mj_ray(m, d, p, v, grp, 1, -1, gid); e = min(e, r if r >= 0 else 9.)
                if e < .15: break
            p[2] = .9; F[i, j] = e if sum(mujoco.mj_ray(m, d, p, v, grp, 1, -1, gid) < 0 for v in D[::2]) <= 3 else 0      # seen from outside the house most directions are empty
    lab, n = N.label(F > NEED); X, Y = np.meshgrid(lo[0] + (np.arange(nx) + .5) * C, lo[1] + (np.arange(ny) + .5) * C, indexing="ij"); near = {}
    for i in range(1, n + 1): M = lab == i; near[i] = min(np.hypot(X[M] - p[0], Y[M] - p[1]).min() for p in P)
    good = [i for i in near if near[i] < 1.1]; size = {i: int((lab == i).sum()) for i in near}
    if not good: good = [min(near, key=near.get)]
    k = max(good, key=size.get); M = (lab == k) & (F > .55); M = M if M.any() else (lab == k) & (F > .4)
    seed = [np.hypot(X - p[0], Y - p[1]) < near[k] + .3 for p in P]; dist = np.full(F.shape, np.inf); cur = (lab == k) & np.any(seed, 0); s = 0      # length of the way, not the straight line
    while cur.any(): dist[cur] = s * C; s += 1; cur = N.binary_dilation(cur) & (lab == k) & np.isinf(dist)
    q = np.where(M, dist, -1); i, j = np.unravel_index(np.argmax(q), q.shape); x, y = X[i, j], Y[i, j]; best = max(a, key=lambda b: (lambda r: r if r >= 0 else 9.)(mujoco.mj_ray(m, d, np.array([x, y, .9]), np.array([np.cos(b), np.sin(b), 0]), grp, 1, -1, gid)))
    return name, dict(start=[round(float(x), 2), round(float(y), 2), round(float(best), 3)], way_m=round(float(q[i, j]), 1), nearest_m=round(float(near[k]), 2), free_m2=round(size[k] * C * C, 1), target=np.round(P, 2).tolist(), clear=round(float(F[i, j]), 2), seconds=round(time.time() - t0, 1))


if __name__ == "__main__":
    from multiprocessing import get_context
    with get_context("spawn").Pool(5) as P: R = dict(P.imap_unordered(find, sys.argv[1:] or list(W.WORLDS)))
    try: old = json.load(open(W.STARTS))
    except OSError: old = {}
    old.update(R); json.dump(old, open(W.STARTS, "w"), indent=1); [print(k, v) for k, v in R.items()]
