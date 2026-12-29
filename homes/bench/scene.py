"""From a challenge file to a world.  A challenge is data, never code: homes/bench/FORMAT.md.
World names: bench:TASK:NUMBER.  TASK is a file in homes/bench/tasks or homes/explore/accepted, or the path of a .json file; the number decides everything that varies, and says what the place is for (homes/table.py): 1 to 99 practice, 100 to 999 checks, 1000 and up exam.
Exam places depend on a secret number of this computer and can only be built after open_exam(), which counts every opening.  Exam things are refused, and taken out of the rooms."""
import functools, json, os, secrets, time, numpy as np, mujoco
from .. import world as W, table as T
G = mujoco.mjtGeom; HERE = os.path.dirname(os.path.abspath(__file__)); HOMES = os.path.dirname(HERE); OUT = os.environ.get("G1_BENCH", os.path.join(HOMES, "out", "bench")); P = W.P
FOLDERS = (os.path.join(HERE, "tasks"), os.path.join(HOMES, "explore", "accepted")); ROOMS = tuple(n for n in W.ROOMS if n != "course")
MAKE = {"table": {"at", "size", "top_m", "turn_deg"}, "bin": {"at", "size", "turn_deg"}, "box": {"at", "on", "size", "kg", "turn_deg"}, "block": {"at", "size", "turn_deg"}, "gap": {"at", "width_m", "turn_deg"}, "bar": {"at", "height_m", "turn_deg"}, "mark": {"at", "on", "radius_m"}}


class Wrong(ValueError): """the challenge file cannot be used as it is"""


# ---------------------------------------------------------------- files and numbers
def file(task):
    if task.endswith(".json"): return task
    for d in FOLDERS:
        f = os.path.join(d, task + ".json")
        if os.path.exists(f): return f
    raise KeyError("there is no task " + task)


def load(task): return json.load(open(file(task)))
def tasks(folder=FOLDERS[0]): return sorted(f[:-5] for f in os.listdir(folder) if f.endswith(".json")) if os.path.isdir(folder) else []
def split(world): _, t, n = world.split(":"); return t, int(n)
def purpose(n): return "exam" if n >= 1000 else "check" if n >= 100 else "practice" if n >= 1 else None


def _salt():
    f = os.path.join(OUT, "exam.salt"); os.makedirs(OUT, exist_ok=True)
    if not os.path.exists(f):
        with open(os.open(f, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as g: g.write(str(secrets.randbits(62)))
    return int(open(f).read())


def openings(): f = os.path.join(OUT, "exam_openings.jsonl"); return [json.loads(l) for l in open(f)] if os.path.exists(f) else []


def open_exam(who, worlds):
    """from here on this process and its children may build exam places.  Written down before anything is seen.  -> how often each task was opened, this time included"""
    os.makedirs(OUT, exist_ok=True); e = dict(id=secrets.token_hex(8), at=time.time(), who=who, worlds=sorted(worlds)); open(os.path.join(OUT, "exam_openings.jsonl"), "a").write(json.dumps(e) + "\n"); os.environ["G1_BENCH_EXAM"] = e["id"]; seen = [split(w)[0] for x in openings() for w in {split(w)[0]: w for w in x["worlds"]}.values()]; return {t: seen.count(t) for t in sorted({split(w)[0] for w in worlds})}


def _draw(o, r):
    if isinstance(o, dict):
        if set(o) == {"between"}: a, b = o["between"]; return round(float(r.uniform(a, b)), 4)
        if set(o) == {"one_of"}: return o["one_of"][int(r.integers(len(o["one_of"])))]
        return {k: _draw(v, r) for k, v in o.items()}
    return [_draw(x, r) for x in o] if isinstance(o, list) else o


@functools.lru_cache(64)
def concrete(world):
    """the challenge with every "between" and "one_of" decided by the number, and the robot's start as [x, y, turn] in the world of the file"""
    t, n = split(world); what = purpose(n)
    if what is None: raise KeyError("places are numbered from 1")
    if what == "exam" and os.environ.get("G1_BENCH_EXAM", "-") not in {e["id"] for e in openings()}: raise PermissionError("exam places are closed")
    r = np.random.default_rng([n, 4177] + ([_salt()] if what == "exam" else [])); c = _draw(load(t), r); c["world"].setdefault("names", {}); c["world"].setdefault("put", []); c["world"].setdefault("begin", []); room = c["world"].get("room"); s = c.get("start") or {}
    if room is not None and room not in ROOMS: raise Wrong("there is no room %r.  There are: %s" % (room, ", ".join(ROOMS)))
    if "at" in s: c["start"] = [float(s["at"][0]), float(s["at"][1]), np.radians(float(s["at"][2]))]
    elif "to" in s: c["start"] = _start(c, s, r)
    else: c["start"] = json.load(open(W.STARTS))[room]["start"] if room else [0., 0., 0.]
    return c


# ---------------------------------------------------------------- names in a room
def body_in(room, sel, name="?"):
    """the body a name stands for: {"kind": "Fridge", "index": 0}"""
    L = [b for k, b in W.things(room) if k == sel.get("kind")]; i = sel.get("index", 0)
    if not L: raise Wrong("%s: there is no %r in %s" % (name, sel.get("kind"), room))
    if not isinstance(i, int) or not 0 <= i < len(L): raise Wrong("%s: %s has %d %s, index %r does not exist" % (name, room, len(L), sel["kind"], i))
    if L[i] in T.exam_things(room): raise PermissionError("%s (%s in %s) is an exam thing: it is never used" % (name, sel["kind"], room))
    return L[i]


def _thing(t, name):
    """a thing to put somewhere: a practice name from homes/table.py or [room, kind, index]"""
    if isinstance(t, str):
        if t not in T.THINGS: raise Wrong("%s: there is no thing %r.  There are: %s" % (name, t, ", ".join(T.PRACTICE)))
        if t not in T.PRACTICE: raise PermissionError("%s: %s is an exam thing: it is never used" % (name, t))
        t = T.THINGS[t]
    if not (isinstance(t, (list, tuple)) and len(t) == 3 and t[0] in ROOMS): raise Wrong("%s: a thing is a name or [room, kind, index]" % name)
    b = body_in(t[0], dict(kind=t[1], index=t[2]), name)
    if T.is_exam(T.models(*t)): raise PermissionError("%s: %s is an exam thing: it is never used" % (name, t))
    return t[0], b


# ---------------------------------------------------------------- shapes
def corners(m, g):
    a = m.geom_dataid[g]
    if m.geom_type[g] == G.mjGEOM_MESH and a >= 0: return m.mesh_vert[m.mesh_vertadr[a]:m.mesh_vertadr[a] + m.mesh_vertnum[a]]
    e = m.geom_aabb[g]; return e[:3] + np.array(np.meshgrid([-1, 1], [-1, 1], [-1, 1])).T.reshape(-1, 3) * e[3:]


def solid(m, bodies): B = set(bodies); return [g for g in range(m.ngeom) if (m.geom_contype[g] or m.geom_conaffinity[g]) and int(m.geom_bodyid[g]) in B]
def under(m, b):
    """a body and everything that hangs on it"""
    out = {b}
    for i in range(b + 1, m.nbody):
        if int(m.body_parentid[i]) in out: out.add(i)
    return sorted(out)


def points(m, d, geoms): V = [corners(m, g) @ d.geom_xmat[g].reshape(3, 3).T + d.geom_xpos[g] for g in geoms]; return np.concatenate(V) if V else np.zeros((0, 3))


# ---------------------------------------------------------------- building
def _q(a): return [float(np.cos(a / 2)), 0, 0, float(np.sin(a / 2))]


def build(world):
    c = concrete(world); w = c["world"]; x0, y0, a0 = c["start"]; cs, sn = np.cos(a0), np.sin(a0); tables = {p["name"]: p for p in w["put"] if p.get("make") == "table"}; lay = [(i, p) for i, p in enumerate(w["put"]) if "thing" in p or p.get("on")]

    def T2(x, y): x, y = x - x0, y - y0; return [float(cs * x + sn * y), float(-sn * x + cs * y)]      # the robot starts at (0, 0) looking along x
    def place(p, at=None):      # where in the file's world a thing stands, and its turn
        at = p["at"] if at is None else at
        if p.get("on") in tables: t = tables[p["on"]]; h = np.radians(t.get("turn_deg", 0.)); return t["at"][0] + np.cos(h) * at[0] - np.sin(h) * at[1], t["at"][1] + np.sin(h) * at[0] + np.cos(h) * at[1], h + np.radians(p.get("turn_deg", 0.))
        if p.get("on") in w["names"]: q = _support(w["room"], w["names"][p["on"]], p["on"])[1]; return q[0] + at[0], q[1] + at[1], np.radians(p.get("turn_deg", 0.))
        return at[0], at[1], np.radians(p.get("turn_deg", 0.))
    known = {}
    for go in (0, 1) if lay else (1,):
        s = W.spec(w["room"], c["start"], drop=T.exam_things(w["room"])) if w.get("room") else W.empty(); wb = s.worldbody; bodies = {b.name: b for b in s.bodies} if w["begin"] else {}

        def body(p, h=0., free=False, z=0.):
            x, y, a = place(p); b = wb.add_body(name=P + p["name"], pos=[*T2(x, y), z], quat=_q(a - a0))
            if free: b.add_freejoint(name=P + p["name"] + "_free")
            return b
        for i, p in enumerate(w["put"]):
            k, n = p.get("make"), P + p["name"]; z = known.get(i, 20. + 3 * i) if (i, p) in lay else 0.
            if "thing" in p:
                room, b = _thing(p["thing"], p["name"]); R = T._room(room).copy(); b = R.body(b); up = np.array(b.quat); o = wb.add_frame().attach_body(b, "", "_%d" % i); o.name = n; x, y, a = place(p); q = np.zeros(4); mujoco.mju_mulQuat(q, np.array(_q(a - a0)), up); o.quat = q; o.pos = [*T2(x, y), z]
            elif k == "table":
                b = body(p); D, B = p.get("size", [.5, 1.2]); t = p["top_m"]; b.add_geom(name=n + "_top", type=G.mjGEOM_BOX, size=[D / 2, B / 2, .015], pos=[0, 0, t - .015], rgba=[.55, .40, .27, 1], friction=[.8, .005, .0001])
                for y in (-1, 1): b.add_geom(name=n + "_leg%d" % y, type=G.mjGEOM_BOX, size=[.02, .02, (t - .03) / 2], pos=[D / 2 - .05, y * (B / 2 - .05), (t - .03) / 2], rgba=[.3, .3, .32, 1])
            elif k == "box": l, b_, h = p["size"]; b = body(p, free=True, z=z if (i, p) in lay else h / 2 + .001); b.add_geom(name=n, type=G.mjGEOM_BOX, size=[l / 2, b_ / 2, h / 2], mass=p.get("kg", .5), rgba=[.72, .55, .36, 1], friction=[.8, .005, .0001])
            elif k == "bin":
                l, b_, h = p["size"]; b = body(p, free=True, z=.001); e = .006
                for sz, ps in (([l / 2, b_ / 2, e], [0, 0, e]), ([e, b_ / 2, h / 2], [l / 2 - e, 0, h / 2]), ([e, b_ / 2, h / 2], [e - l / 2, 0, h / 2]), ([l / 2, e, h / 2], [0, b_ / 2 - e, h / 2]), ([l / 2, e, h / 2], [0, e - b_ / 2, h / 2])): b.add_geom(type=G.mjGEOM_BOX, size=sz, pos=ps, mass=.6, rgba=[.35, .42, .46, 1])
            elif k == "block": l, b_, h = p["size"]; body(p).add_geom(name=n, type=G.mjGEOM_BOX, size=[l / 2, b_ / 2, h / 2], pos=[0, 0, h / 2], rgba=[.62, .60, .66, 1])
            elif k == "gap":      # two walls; one goes through along the thing's own x axis
                b = body(p)
                for y in (-1, 1): b.add_geom(name=n + "_%d" % y, type=G.mjGEOM_BOX, size=[.06, .75, .9], pos=[0, y * (p["width_m"] / 2 + .75), .9], rgba=[.80, .78, .72, 1])
            elif k == "bar":
                b = body(p); h = p["height_m"]; b.add_geom(name=n + "_bar", type=G.mjGEOM_BOX, size=[.02, .7, .02], pos=[0, 0, h + .02], rgba=[.85, .30, .20, 1])
                for y in (-1, 1): b.add_geom(name=n + "_%d" % y, type=G.mjGEOM_BOX, size=[.03, .03, h / 2 + .02], pos=[0, y * .73, h / 2 + .02], rgba=[.3, .3, .32, 1])
            elif k == "mark": b = body(p, z=z if (i, p) in lay else 0.); b.add_geom(name=n, type=G.mjGEOM_CYLINDER, size=[p.get("radius_m", .1), .001, 0], pos=[0, 0, .001], contype=0, conaffinity=0, rgba=[.10, .55, .85, 1])
        for e in w["begin"]: _begin(s, bodies, w, e)
        m = W.finish(s)
        for p in w["put"]:
            if "thing" in p and "kg" in p: B = under(m, m.body(P + p["name"]).id); f = p["kg"] / m.body_mass[B].sum(); m.body_mass[B] *= f; m.body_inertia[B] *= f; mujoco.mj_setConst(m, mujoco.MjData(m))
        if go == 0:      # how far below its middle each thing ends, and how high the place is where it shall stand
            d = mujoco.MjData(m); mujoco.mj_kinematics(m, d); own = [m.body(P + p["name"]).id for _, p in lay]
            for (i, p), b in zip(lay, own):
                V = points(m, d, solid(m, under(m, b))); low = V[:, 2].min() - d.xpos[b][2] if len(V) else 0.; known[i] = _top(m, d, w, p, T2(*place(p)[:2])) + (.002 if len(V) else 0.) - low
    return m


def _support(room, sel, name):
    """a thing of the room something stands on or in: its body and the middle of it, in the room's axes"""
    b = body_in(room, sel, name)
    if "part" in sel:
        L = parts(room, b)
        if not 0 <= sel["part"] < len(L): raise Wrong("%s has %d moving parts" % (name, len(L)))
        b = L[sel["part"]][0]
    m, d = _still(room); V = points(m, d, solid(m, under(m, m.body(b).id))); return b, (V.min(0) + V.max(0)) / 2


def _top(m, d, w, p, xy):
    if not p.get("on"): return 0.
    try: b = m.body(P + (_support(w["room"], w["names"][p["on"]], p["on"])[0] if p["on"] in w["names"] else p["on"])).id
    except KeyError: raise Wrong("%s stands on %r, which is not in this world" % (p["name"], p["on"]))
    G_ = solid(m, under(m, b)); H = []; z = np.zeros(1, np.int32)
    for g in G_:      # only this support counts, whatever hangs above it
        if m.geom_type[g] == G.mjGEOM_MESH: h = mujoco.mj_rayMesh(m, d, g, np.array([*xy, 3.]), np.array([0, 0, -1.]), None)
        else: h = mujoco.mju_rayGeom(d.geom_xpos[g], d.geom_xmat[g], m.geom_size[g], np.array([*xy, 3.]), np.array([0, 0, -1.]), m.geom_type[g], None)
        if h >= 0: H.append(3. - h)
    if not H: raise Wrong("%s: its place is not above %s" % (p["name"], p["on"]))
    return min(H) if "part" in w["names"].get(p["on"], {}) else max(H)      # into a drawer, not onto its edge


def parts(room, name):
    """the moving parts of a thing in a room, in the order of the model: [(body, joint)]"""
    s = T._room(room); out, todo = [], [s.body(name)]
    while todo:
        b = todo.pop(0); out += [(b.name, j.name, "door" if j.type == mujoco.mjtJoint.mjJNT_HINGE else "drawer") for j in b.joints if j.type in (mujoco.mjtJoint.mjJNT_HINGE, mujoco.mjtJoint.mjJNT_SLIDE)]; todo += list(b.bodies)
    return out


def _begin(s, bodies, w, e):
    """a door or drawer that stands open when it begins: its body is moved and its joint counts from there, so that 0 stays closed"""
    n = e["thing"]
    if n not in w["names"]: raise Wrong("begin: there is no name %r" % n)
    sel = w["names"][n]; L = parts(w["room"], body_in(w["room"], sel, n)); k = sel.get("part", 0)
    if k >= len(L): raise Wrong("begin: %s has %d moving parts" % (n, len(L)))
    b = bodies[P + L[k][0]]; j = next(x for x in b.joints if x.name == P + L[k][1]); v = np.radians(e["open_deg"]) if L[k][2] == "door" else e["open_cm"] / 100; v = -v if abs(j.range[0]) > abs(j.range[1]) else v; ax = np.array(j.axis) / np.linalg.norm(j.axis); q0 = np.array(b.quat); R = np.zeros(9); mujoco.mju_quat2Mat(R, q0); R = R.reshape(3, 3)
    if L[k][2] == "drawer": b.pos = np.array(b.pos) + R @ ax * v
    else: q = np.zeros(4); mujoco.mju_axisAngle2Quat(q, ax, v); X = np.zeros(9); mujoco.mju_quat2Mat(X, q); p = np.array(j.pos); b.pos = np.array(b.pos) + R @ (p - X.reshape(3, 3) @ p); q1 = np.zeros(4); mujoco.mju_mulQuat(q1, q0, q); b.quat = q1
    j.ref = v


# ---------------------------------------------------------------- free floor and ways (the way of looking: homes/starts.py, with many rays at once)
CELL = .1; NEED = .25      # closer than NEED to a thing homes/go.py does not walk


class Floor:
    """how much room there is around every 10 cm of floor, up to 1 m; nan: no floor, or something stands there"""
    def __init__(self, room, lo): self.room, self.lo = room, np.asarray(lo, float)
    def cell(self, p): return tuple(np.clip(np.floor((np.asarray(p[:2]) - self.lo) / CELL).astype(int), 0, np.array(self.room.shape) - 1))
    def at(self, i): return self.lo + (np.asarray(i) + .5) * CELL
    def ways(self, goal, need=NEED):
        """metres of way from every cell to the cells in `goal` (a mask), inf where none leads"""
        ok = np.nan_to_num(self.room, nan=0.) >= need; D = np.full(ok.shape, np.inf); cur = goal & ok; k = 0.
        while cur.any():
            D[cur] = k * CELL; k += 1; n = np.zeros_like(cur); n[1:] |= cur[:-1]; n[:-1] |= cur[1:]; n[:, 1:] |= cur[:, :-1]; n[:, :-1] |= cur[:, 1:]
            if int(k) % 2 == 0: n[1:, 1:] |= cur[:-1, :-1]; n[:-1, :-1] |= cur[1:, 1:]; n[1:, :-1] |= cur[:-1, 1:]; n[:-1, 1:] |= cur[1:, :-1]
            cur = n & ok & np.isinf(D)
        return D
    def near(self, xy, r): X = self.lo + (np.stack(np.indices(self.room.shape), -1) + .5) * CELL; return np.hypot(*(X - np.asarray(xy)[:2]).transpose(2, 0, 1)) <= r


def floor(m, d=None, skip=(), box=None):
    """skip: bodies that do not count (the robot; light things it may push aside count).  box: [x0, y0, x1, y1]"""
    if d is None: d = mujoco.MjData(m)
    mujoco.mj_kinematics(m, d); old = m.geom_group.copy(); B = set(skip); hit = [g for g in range(m.ngeom) if (m.geom_contype[g] or m.geom_conaffinity[g]) and int(m.geom_bodyid[g]) not in B]
    try:
        m.geom_group[:] = 5; m.geom_group[hit] = 0; grp = np.array([1, 0, 0, 0, 0, 0], np.uint8); S = [g for g in hit if m.geom_type[g] != G.mjGEOM_PLANE and d.geom_xpos[g][2] > -1]
        if box is None: V = points(m, d, S)[:, :2] if S else np.array([[-2, -2], [2, 2]]); box = [*(V.min(0) - .3), *(V.max(0) + .3)]      # the true corners of everything
        lo = np.array(box[:2]); nx, ny = np.ceil((np.array(box[2:]) - lo) / CELL).astype(int); F = np.full((nx, ny), np.nan); a = np.arange(24) * 2 * np.pi / 24; V = np.stack([np.cos(a), np.sin(a), 0 * a], 1).ravel(); I = np.zeros(24, np.int32); L = np.zeros(24); one = np.zeros(1, np.int32); mujoco.mj_forward(m, d)
        for i in range(nx):
            for j in range(ny):
                p = np.array([*(lo + (np.array([i, j]) + .5) * CELL), 1.3]); z = mujoco.mj_ray(m, d, p, np.array([0, 0, -1.]), grp, 1, -1, one)
                if z < 0 or abs(p[2] - z) > .04: continue
                e = 1.
                for h in (.12, .45, .9, 1.25):
                    p[2] = h; mujoco.mj_multiRay(m, d, p, V, grp, 1, -1, I, L, None, 24, 1.); r = L[L >= 0]; e = min(e, r.min()) if len(r) else e
                    if e < .1: break
                F[i, j] = e
    finally: m.geom_group[:] = old
    return Floor(F, lo)


@functools.lru_cache(4)
def room_floor(room):
    """the floor of an empty-handed room in the room's own axes; kept in out/bench"""
    f = os.path.join(OUT, "floor_%s.npz" % room)
    if not os.path.exists(f): x = floor(mujoco.MjSpec.from_file(W.path(room)).compile()); os.makedirs(OUT, exist_ok=True); np.savez_compressed(f + ".new.npz", room=x.room, lo=x.lo); os.replace(f + ".new.npz", f)
    z = np.load(f); return Floor(z["room"], z["lo"])


@functools.lru_cache(8)
def _still(room): m = mujoco.MjSpec.from_file(W.path(room)).compile(); d = mujoco.MjData(m); mujoco.mj_kinematics(m, d); return m, d


def _start(c, s, r):
    """a free place `way_m` of walking away from a thing, looking towards it, give or take facing_deg; the way there is at least 60 cm wide everywhere"""
    room = c["world"].get("room"); n = s["to"]
    if not room: raise Wrong('start "to" is for rooms; without a room give "at"')
    if n not in c["world"]["names"]: raise Wrong("start: there is no name %r" % n)
    m, d = _still(room); b = m.body(body_in(room, c["world"]["names"][n], n)).id; V = points(m, d, solid(m, under(m, b))); F = room_floor(room); X = F.lo + (np.stack(np.indices(F.room.shape), -1) + .5) * CELL; lo, hi = V[:, :2].min(0), V[:, :2].max(0); gap = np.hypot(*np.maximum(np.maximum(lo - X, X - hi), 0).transpose(2, 0, 1)); D = F.ways(gap < max(.5, gap[np.nan_to_num(F.room, nan=0.) >= NEED + .05].min() + .1), NEED + .05); w = float(s.get("way_m", 2.)); ok = np.argwhere((abs(D - w) < .15) & (np.nan_to_num(F.room, nan=0.) >= .4))
    if not len(ok): raise Wrong("no free place %.1f m of walking away from %s in %s; the longest way is %.1f m" % (w, n, room, D[np.isfinite(D)].max() if np.isfinite(D).any() else 0))
    p = F.at(ok[int(r.integers(len(ok)))]); g = np.clip(p, lo, hi) - p; g = g if np.hypot(*g) > .05 else (lo + hi) / 2 - p; return [float(p[0]), float(p[1]), float(np.arctan2(g[1], g[0]) + np.radians(s.get("facing_deg", 0.)))]
