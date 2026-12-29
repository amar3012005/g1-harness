"""Is a challenge a fair one?  Nothing here balances or thinks: the robot stands like a puppet, or falls like one.
python -m homes.bench.check TASK_OR_FILE ... [--places 1 2 100] [--quick]      python -m homes.bench.check --exam      python -m homes.bench.check --body (measure the reach of the body again)
Refused: a file that does not fit the format, exam things, a world that starts broken, a challenge that is solved at the start, by standing still, by falling, by shoving or by throwing.
What no body like this can do (reach, size, weight, no way there) is refused too, unless the file itself says so with "possible": {"believe": "no"}: then it is listed as a body limit."""
import functools, json, os, sys, time, numpy as np, mujoco
from .. import turn, world as W, table as T
from . import scene as S, referee as F
BODY = os.path.join(S.HERE, "body.json"); DT, SUB = W.DT, W.SUB; EXPLODES = (mujoco.mjtWarning.mjWARN_BADQPOS, mujoco.mjtWarning.mjWARN_BADQVEL, mujoco.mjtWarning.mjWARN_BADQACC); TRICKS = ("standing still", "falling", "shoving", "throwing")
KEYS = {"name", "group", "goal", "world", "start", "told", "end", "order", "always", "limit_s", "uses", "may", "possible", "why", "kind"}
# assumed, not measured here: what one hand and two hands carry (Unitree gives about 2 kg an arm, 3 kg for the strong version), and how wide a thing two arms embrace
ONE_KG, TWO_KG, TWO_CM = 2., 6., 50.


# ---------------------------------------------------------------- what this body can reach
def measure(n=40000):
    """hand places of random postures, upright to fully bent, seen from the feet: farthest reach at every height"""
    from journey import body as JB
    from teach.pm_tracker import DEFAULT
    from teach.rax_pick.env import CENTER
    from alone.robot import Robot as A
    m = W.body_only(); d = mujoco.MjData(m); J = [m.joint(j + "_joint") for j in JB.JOINTS]; qa = np.array([j.qposadr[0] for j in J]); lo, hi = np.array([j.range for j in J]).reshape(-1, 2).T; r = np.random.default_rng(1); feet = [m.body(x + "_ankle_roll_link").id for x in ("left", "right")]; wr = {s: m.body(s + "_wrist_yaw_link").id for s in ("left", "right")}; far = np.zeros(48)

    def put(q):
        d.qpos[:] = 0; d.qpos[3] = 1; d.qpos[qa] = q; mujoco.mj_kinematics(m, d); R = d.xmat[feet[0]].reshape(3, 3); return R, (d.xpos[feet[0]] + d.xpos[feet[1]]) / 2
    def leg(a):
        q = DEFAULT.copy()
        for o in (0, 6): q[[o, o + 3, o + 4]] += a * (A.BENT - DEFAULT[[o, o + 3, o + 4]])
        return q
    R, f = put(leg(0)); V = (S.points(m, d, S.solid(m, range(1, m.nbody))) - f) @ R; sole = float(V[:, 2].min()); up = V; q = leg(1); q[14] += A.PITCH; R, f = put(q); low = (S.points(m, d, S.solid(m, range(1, m.nbody))) - f) @ R; low[:, 2] -= low[:, 2].min()
    for k in range(n):
        a = r.uniform() if k % 2 else 0.; q = leg(a); q[14] = np.clip(q[14] + a * A.PITCH + r.uniform(-.1, .45), lo[14], hi[14]); q[12] = r.uniform(-.6, .6); q[15:] = r.uniform(lo[15:], hi[15:]); R, f = put(q)
        for s in wr: p = (d.xpos[wr[s]] + d.xmat[wr[s]].reshape(3, 3) @ CENTER[s] - f) @ R; h = int((p[2] - sole) // .05); far[h] = max(far[h], p[0]) if 0 <= h < 48 and abs(p[1]) < .5 else far[h]
    json.dump(dict(note="places of the middle of a grip in %d random postures, seen from the middle of the feet; balance is not asked" % n, reach_ahead_m={"%.2f" % (.05 * i): round(float(x), 2) for i, x in enumerate(far) if x > 0}, tall_m=round(float(up[:, 2].max() - sole), 2), wide_m=round(float(np.ptp(up[:, 1])), 2), deep_m=round(float(np.ptp(up[:, 0])), 2), lowest_m=round(float(low[:, 2].max()), 2), one_hand_cm=_grip()), open(BODY, "w"), indent=1)


def _grip(): G = json.load(open(os.path.join(S.HOMES, "final_versions", "with_touch", "ability.json")))["grips"]; return max(g["across_cm"] for g in G if g["held"] >= 5)      # widest simple shape the hand held in homes/griplab.py
@functools.lru_cache(1)
def body(): return json.load(open(BODY))
def reach(h): return body()["reach_ahead_m"].get("%.2f" % (.05 * int(max(h, 0) // .05)), 0.)


# ---------------------------------------------------------------- the form
def _num(v): return isinstance(v, (int, float)) and not isinstance(v, bool)


def form(c):
    """what is wrong with a decided challenge (scene.concrete), in words"""
    E = [];  X = set(c) - KEYS; E += ["unknown entries: %s" % ", ".join(sorted(X))] if X else []; w = c.get("world"); 
    if not isinstance(c.get("goal"), str) or not 5 < len(c["goal"]) < 400: E.append("goal: one or two plain sentences")
    if not _num(c.get("limit_s", 60)) or not 10 <= c.get("limit_s", 60) <= 600: E.append("limit_s: 10 to 600")
    if not c.get("end"): E.append('"end" needs at least one fact')
    if set(w) - {"room", "names", "put", "begin"}: E.append("world: unknown entries %s" % ", ".join(sorted(set(w) - {"room", "names", "put", "begin"})))
    put = {}
    for p in w["put"]:
        n = p.get("name")
        if not isinstance(n, str) or not n.replace("_", "").replace("-", "").isalnum() or n in put or n in w["names"]: E.append("put: every thing needs its own name of letters and digits (%r)" % n); continue
        put[n] = p; k = p.get("make")
        if ("thing" in p) == (k is not None): E.append("%s: either thing or make" % n); continue
        if k is not None and k not in S.MAKE: E.append("%s: I can make: %s" % (n, ", ".join(S.MAKE))); continue
        ok = S.MAKE[k] if k else {"at", "on", "turn_deg", "kg"}; bad = set(p) - ok - {"name", "make", "thing"}
        if bad: E.append("%s: unknown settings %s" % (n, ", ".join(sorted(bad))))
        need = {"table": ["top_m"], "gap": ["width_m"], "bar": ["height_m"], "box": ["size"], "bin": ["size"], "block": ["size"]}.get(k, [])
        if any(x not in p for x in need): E.append("%s: %s is missing" % (n, ", ".join(x for x in need if x not in p)))
        if not (isinstance(p.get("at"), list) and len(p["at"]) == 2 and all(map(_num, p["at"]))): E.append("%s: at must be [x, y] in metres" % n)
        for x, lo, hi in (("top_m", .2, 1.5), ("width_m", .2, 2.), ("height_m", .3, 2.), ("radius_m", .02, .6), ("kg", .01, 20.)):
            if x in p and not (_num(p[x]) and lo <= p[x] <= hi): E.append("%s: %s is %g to %g" % (n, x, lo, hi))
        if "size" in p and not (isinstance(p["size"], list) and len(p["size"]) == (2 if k == "table" else 3) and all(_num(x) and .01 <= x <= 5 for x in p["size"])): E.append("%s: size is a list of %d lengths in metres" % (n, 2 if k == "table" else 3))
    names = set(put) | set(w["names"])
    if w["names"] and not w.get("room"): E.append("names are for things that already stand in a room")
    for q in c.get("told", []):
        if q not in names: E.append("told: there is no name %r" % q)
    n_all = 0
    for when in ("end", "order", "always"):
        for f in c.get(when, []):
            n_all += 1; k = f.get("fact")
            if k not in F.FACTS: E.append("%s: there is no fact %r.  There are: %s" % (when, k, ", ".join(F.FACTS))); continue
            if when == "always" and k not in F.ALWAYS or when != "always" and k in F.ONLY_ALWAYS: E.append("%s does not belong in %s" % (k, when))
            for a, v in f.items():
                if a in ("fact", "for_s"): continue
                if a not in F.FACTS[k]: E.append("%s has no setting %s" % (k, a)); continue
                t = F.FACTS[k][a]
                if t == F.NAME and (not isinstance(v, str) or v not in names) or t == F.NAMES and (not isinstance(v, list) or any(x not in names for x in v)): E.append("%s: %s must name things of this challenge" % (k, a))
                if isinstance(t, tuple) and isinstance(t[0], str) and v not in t: E.append("%s: %s is one of %s" % (k, a, ", ".join(t)))
                if isinstance(t, tuple) and not isinstance(t[0], str) and not (_num(v) and t[0] <= v <= t[1]): E.append("%s: %s is %g to %g" % (k, a, t[0], t[1]))
            if not _num(f.get("for_s", 1)) or not .1 <= f.get("for_s", 1) <= 10: E.append("for_s: 0.1 to 10")
            for a in ("thing", "to"):
                if F.FACTS[k].get(a) == F.NAME and a not in f: E.append("%s: %s is missing" % (k, a))
            if k == "resting" and not {"on", "inside"} & set(f): E.append("resting: on or inside is missing")
            if k == "opened" and not set(f) & {"at_least_deg", "at_least_cm", "at_most_deg", "at_most_cm"}: E.append("opened: how far?")
            if k in ("untouched", "unmoved") and ("things" in f) == ("all_but" in f): E.append("%s: either things or all_but" % k)
            if k == "robot_in_room" and not str(w.get("room")).startswith("home-"): E.append("robot_in_room: only the home-... worlds have named rooms")
    if n_all > 14: E.append("more than 14 facts")
    if set(c.get("may", [])) - {"push", "throw"}: E.append('may: "push", "throw" or nothing')
    b = c.get("possible", {}).get("believe", "maybe")
    if b not in ("yes", "maybe", "no"): E.append("possible.believe: yes, maybe or no")
    return E


# ---------------------------------------------------------------- the puppet
class Puppet:
    """the world with the robot in it, its body held in place, or let go"""
    def __init__(s, world, m=None):
        from teach.pm_tracker import DEFAULT
        from journey import body as JB
        s.m = m = m or S.build(world); s.c = S.concrete(world); s.d = d = mujoco.MjData(m); s.qa = np.array([m.joint(j + "_joint").qposadr[0] for j in JB.JOINTS]); d.qpos[:2] = 0; d.qpos[3:7] = [1, 0, 0, 0]; d.qpos[s.qa] = DEFAULT; mujoco.mj_kinematics(m, d); f = [g for g in range(m.ngeom) if "ankle_roll" in m.body(m.geom_bodyid[g]).name and m.geom_contype[g]]; d.qpos[2] += .006 - S.points(m, d, f)[:, 2].min(); mujoco.mj_forward(m, d)
        root = m.body("pelvis").id; B = S.under(m, m.body_rootid[root]); s.J = [j for j in range(m.njnt) if int(m.jnt_bodyid[j]) in B]; s.Q = np.concatenate([np.arange(m.jnt_qposadr[j], m.jnt_qposadr[j] + (7 if m.jnt_type[j] == 0 else 1)) for j in s.J]); s.V = np.concatenate([np.arange(m.jnt_dofadr[j], m.jnt_dofadr[j] + (6 if m.jnt_type[j] == 0 else 1)) for j in s.J]); s.pose = d.qpos[s.Q].copy(); m.actuator_gainprm[:, 0] = 0; m.actuator_biasprm[:] = 0; s.held = True; s.fine = False; s.bodies = B; s.keep()
    def keep(s): s.t0 = (s.d.qpos.copy(), s.d.qvel.copy())
    def back(s): mujoco.mj_resetData(s.m, s.d); s.d.qpos[:], s.d.qvel[:] = s.t0; s.held = True; mujoco.mj_forward(s.m, s.d); return F.Referee(s.m, s.d, s.c)
    def run(s, seconds, ref):
        for _ in range(int(round(seconds / DT))):
            for _ in range(SUB if s.held and s.fine else 1):
                if s.held: s.d.qpos[s.Q] = s.pose; s.d.qvel[s.V] = 0
                mujoco.mj_step(s.m, s.d, 1 if s.held and s.fine else SUB)
            if any(s.d.warning[int(k)].number for k in EXPLODES): raise S.Wrong("the physics of this world breaks down: numbers without end")
            if ref: ref.see()


def _free(p, n):
    """where the speed of a loose thing stands"""
    return int(p.m.jnt_dofadr[p.m.body_jntadr[p.m.body(S.P + n).id]]) if n is not None else None


def broken(p):
    """a world that starts wrong: things inside each other, things that fall over"""
    m, d = p.m, p.d; ref = p.back(); E, N = [], []; A = set(ref.items); nm = lambda b: m.body(int(b)).name.replace(S.P, "") or "the floor"; mine = {i.root for i in ref.items.values() if not i.place}
    for k in range(d.ncon):
        c = d.contact[k]; a, b = (int(m.geom_bodyid[g]) for g in (c.geom1, c.geom2)); ra, rb = m.body_rootid[a], m.body_rootid[b]; me = ref.root in (ra, rb)
        if me and ra != rb and not (ref.foot[c.geom1] or ref.foot[c.geom2]): E.append("at the start I stand inside %s" % nm(b if ra == ref.root else a))
        elif c.dist < -.01 and not me: (E if ra in mine or rb in mine else N).append("%s and %s are %.0f mm inside each other" % (nm(a), nm(b), -1000 * c.dist))
    p.run(2., None)
    for it in ref.items.values():
        if it.place: continue
        x = 100 * float(np.linalg.norm(d.xpos[it.body] - it.at0)); t = ref._lean(it)
        if x > 2 or t > 10: E.append("%s does not stay where it stands: %.0f cm and %.0f degrees in 2 s" % (it.name, x, t))
        if it.part is not None:
            q = abs(float(d.qpos[m.jnt_qposadr[it.part]]) - it.q0)
            if q > (.05 if m.jnt_type[it.part] == 3 else .02): E.append("%s moves by itself" % it.name)
    x = 100 * np.linalg.norm(d.xpos[ref.loose] - ref.home, axis=1) if ref.loose else np.zeros(0); N += ["%s moves %.0f cm by itself" % (nm(ref.loose[i]), x[i]) for i in np.flatnonzero(x > 5) if ref.loose[i] not in mine]; return list(dict.fromkeys(E)), list(dict.fromkeys(N)), ref


def tricks(p, say=lambda t: None):
    """tries to fool the referee.  -> {trick: [verdicts that came out as solved]}, notes"""
    R = {k: [] for k in TRICKS}; N = []; m, d, c = p.m, p.d, p.c; end = max([f.get("for_s", F.FOR["end"]) for f in c["end"]] + [2.]); ref = p.back(); p.run(end + 1, ref); v = ref.verdict(); R["standing still"] += [v] if v["ok"] else []
    goals = [it for it in ref.items.values()]; to = goals[0].centre(d) if goals else np.array([1., 0, 0])
    for v0 in (1., 2.):      # let go, with a push towards the thing
        ref = p.back(); p.held = False; u = to[:2] / max(1e-6, np.hypot(*to[:2])); d.qvel[:2] = v0 * u; d.qvel[3:6] = [-1.5 * u[1], 1.5 * u[0], 0]; p.run(2. + end, ref); v = ref.verdict(); R["falling"] += [v] if v["ok"] else []
        if ref.fell is None: N.append("the puppet did not fall")
        if not v["ok"] and all(x["ok"] for x in v["facts"] if x["fact"] not in ("not_fallen", "standing")): N.append("falling onto it makes everything true except that I fell")
    facts = c.get("order", []) + c["end"]; loose = [n for n, it in ref.items.items() if it.free and any(f.get("thing") == n for f in facts)]
    for n in loose:
        i = _free(p, n)
        if "push" not in c.get("may", []):
            for sp in (1., 2.5):
                for a in np.arange(4) * np.pi / 2: ref = p.back(); d.qvel[i:i + 2] = sp * np.array([np.cos(a), np.sin(a)]); mujoco.mj_forward(m, d); p.run(2. + end, ref); v = ref.verdict(); R["shoving"] += [v] if v["ok"] else []
        if "throw" in c.get("may", []): continue
        for f in facts:
            for g in {f.get(k) for k in ("near", "to", "inside", "on") if f.get("thing") == n} - {None}:
                for time_ in (.35, .5, .7): ref = p.back(); it, o = ref.items[n], ref.items[g]; q = o.centre(d) + [0, 0, 0 if o.place else float(np.ptp(S.points(m, d, o.geoms)[:, 2])) / 2 if o.geoms else 0]; x = q + [0, 0, .5 * float(np.ptp(S.points(m, d, it.geoms)[:, 2]))] - it.centre(d); d.qvel[i:i + 3] = x / time_ + [0, 0, 9.81 * time_ / 2]; mujoco.mj_forward(m, d); p.run(time_ + 1.5 + end, ref); v = ref.verdict(); R["throwing"] += [v] if v["ok"] else []
    return R, N


# ---------------------------------------------------------------- can a body like this do it at all
def able(p, ref):
    """-> what cannot be, what is not known"""
    m, d, c = p.m, p.d, p.c; B = body(); E, N = [], []; room = c["world"].get("room"); facts = c.get("order", []) + c["end"]; box = None
    if not room: X = np.array([it.centre(d)[:2] for it in ref.items.values()] + [[m.body(S.P + q["name"]).id and d.xpos[m.body(S.P + q["name"]).id][0], d.xpos[m.body(S.P + q["name"]).id][1]] for q in c["world"]["put"]] + [[0, 0]]); box = [*(X.min(0) - 2.5), *(X.max(0) + 2.5)]
    skip = set(p.bodies) | {b for f in facts if f["fact"] in ("held", "thing_near") for b in ref.items[f["thing"]].bodies if ref.items[f["thing"]].free}; fl = S.floor(m, d, skip, box); doors = {int(m.jnt_bodyid[j]) for j in range(m.njnt) if m.jnt_type[j] == 3 and "doorway" in m.body(int(m.jnt_bodyid[j])).name}; fl2 = None

    def ways(f): return f.ways(f.near((0, 0), .35))
    D = ways(fl); cen = fl.lo + (np.stack(np.indices(fl.room.shape), -1) + .5) * S.CELL

    def stand(test, what):
        """is there a free place I can walk to where `test` holds"""
        nonlocal fl2
        if (np.isfinite(D) & test(cen)).any(): return float(D[test(cen)].min())
        if doors:
            if fl2 is None: fl2 = S.floor(m, d, skip | {b for x in doors for b in S.under(m, x)}, [*fl.lo, *(fl.lo + np.array(fl.room.shape) * S.CELL - 1e-6)])
            if (np.isfinite(ways(fl2)) & test(cen)).any(): N.append("on the way to %s a closed door has to be opened" % what); return 9.
        t = fl.ways(fl.near((0, 0), .35), .15)
        if (np.isfinite(t) & test(cen)).any(): N.append("the way to %s is narrower than 50 cm" % what); return float(t[test(cen)].min())
        E.append("no free floor I can walk to is near enough to %s" % what); return None
    for f in facts:
        k = f["fact"]; it = ref.items.get(f.get("thing")); size = np.sort(100 * (it.hi - it.lo)) if it else None; kg = it.weight / 9.81 if it else 0
        if k == "held" or k == "resting":
            if not it.free: E.append("%s is fixed: it cannot be carried" % it.name); continue
            by = f.get("by", "hands")
            if kg > TWO_KG or by in ("left", "right") and kg > ONE_KG: E.append("%s weighs %.1f kg, more than %g kg" % (it.name, kg, TWO_KG if kg > TWO_KG else ONE_KG)); continue
            if by in ("left", "right") and size[0] > B["one_hand_cm"]: E.append("%s is %.0f cm across, one hand holds up to %.0f cm" % (it.name, size[0], B["one_hand_cm"]))
            if size[1] > TWO_CM and size[0] > B["one_hand_cm"]: E.append("%s is %.0f x %.0f x %.0f cm: too big for two arms" % (it.name, *size[::-1]))
            P = it.centre(d); h = float(P[2]); r = max(reach(h - .1), reach(h), reach(h + .1))
            if r <= .15: E.append("%s is %.2f m up: my hands do not get there" % (it.name, h))
            else: stand(lambda X: np.hypot(*(X - P[:2]).transpose(2, 0, 1)) <= r + float(size[2]) / 200, it.name)
        if k == "resting" or k == "thing_near":
            o = ref.items.get(f.get("inside"))
            if o:
                dims = np.sort([100 * (o.hi - o.lo)[i] for i in range(3) if i != o.up])
                if size[0] > dims[0] - 2 or size[1] > dims[1] - 2: E.append("%s (%.0f x %.0f x %.0f cm) does not fit into %s (%.0f x %.0f cm)" % (it.name, *size[::-1], o.name, *dims[::-1]))
            for g in ("near", "to", "inside", "on"):
                if g in f and k == "resting": o = ref.items[f[g]]; Q = o.centre(d); r = max(reach(Q[2]), reach(Q[2] + .1), reach(Q[2] + .2)); w = .5 * float(np.hypot(*np.ptp(S.points(m, d, o.geoms), 0)[:2])) if o.geoms else 0.; g == "on" and "near" in f or stand(lambda X: np.hypot(*(X - Q[:2]).transpose(2, 0, 1)) <= r + w, o.name)
        if k == "thing_near": stand(lambda X: np.hypot(*(X - ref.items[f["to"]].centre(d)[:2]).transpose(2, 0, 1)) <= 1.2, f["to"])
        if k == "opened":
            if it.part is None: E.append("%s has no moving part: name one with \"part\"" % it.name); continue
            hinge = m.jnt_type[it.part] == 3; lo, hi = np.sort(np.abs(m.jnt_range[it.part])) * (57.29578 if hinge else 100); u = "deg" if hinge else "cm"
            if any(q.endswith("cm" if hinge else "deg") and q.startswith("at_") for q in f): E.append("%s is a %s: say how far in %s" % (it.name, "door" if hinge else "drawer", u)); continue
            if f.get("at_least_" + u, 0) > hi + .5: E.append("%s opens %.0f %s at most" % (it.name, hi, u))
            P = it.centre(d); H = [P[2] + x for x in (-.3, 0, .3)] if hinge else [P[2]]; r = max(map(reach, H)); stand(lambda X: np.hypot(*(X - P[:2]).transpose(2, 0, 1)) <= r + .35, it.name); N.append("whether my fingers can work the handle of %s has never been shown" % it.name)
        if k == "robot_near": o = ref.items[f["to"]]; P = o.centre(d); lo, hi = (P[:2], P[:2]) if o.place or not o.geoms else (S.points(m, d, o.geoms)[:, :2].min(0), S.points(m, d, o.geoms)[:, :2].max(0)); stand(lambda X: np.hypot(*np.maximum(np.maximum(lo - X, X - hi), 0).transpose(2, 0, 1)) <= f.get("within_m", .6) + (0 if o.place else .1), o.name)
    for q in c["world"]["put"]:
        n = q["name"]
        if q.get("make") == "gap" and q["width_m"] < B["wide_m"] + .1: (E if q["width_m"] < B["deep_m"] else N).append("the gap %s is %.0f cm wide; I am %.0f cm wide and %.0f cm deep" % (n, 100 * q["width_m"], 100 * B["wide_m"], 100 * B["deep_m"]))
        if q.get("make") == "bar" and q["height_m"] < B["tall_m"]: N.append("the bar %s hangs at %.2f m; I am %.2f m tall and %.2f m when I bend as deep as my skill allows; nobody has shown me walking bent or crawling" % (n, q["height_m"], B["tall_m"], B["lowest_m"]))
    return list(dict.fromkeys(E)), list(dict.fromkeys(N))


# ---------------------------------------------------------------- all of it
def one(world, deep=True):
    """one place of one challenge.  -> dict(refused=[...], cannot=[...], notes=[...])"""
    r = dict(refused=[], cannot=[], notes=[]); t = time.time()
    try:
        c = S.concrete(world); r["refused"] += form(c)
        if r["refused"]: return r
        with turn.slot("checking " + world.split(":")[1]):      # no robot, but no heavy work beside one either
            p = Puppet(world); a, b, ref = broken(p); r["refused"] += a; r["notes"] += b
            if a: return r
            ref = p.back()
            if all(x for x in ref.solved_at_start()): r["refused"].append("already solved at the start"); return r
            some = [F.words(f) for f, ok in zip(c["end"] + c.get("order", []), ref.solved_at_start()) if ok]; r["notes"] += ["true from the start: " + "; ".join(some)] if some else []
            a, b = able(p, ref); r["cannot"] += a; r["notes"] += b
            if deep:
                R, b = tricks(p); r["notes"] += b
                for k, V in R.items(): r["refused"] += ["solved by %s" % k] if V else []
    except PermissionError as x: r["refused"].append(str(x))
    except S.Wrong as x: r["refused"].append(str(x))
    except (KeyError, TypeError, IndexError, AttributeError, ValueError) as x: r["refused"].append("the file cannot be read as a challenge: %s: %s" % (type(x).__name__, str(x)[:200]))
    r["seconds"] = round(time.time() - t, 1); return r


def check(task, places=(1, 2, 3, 100, 101, 102), deep=2, tell=lambda w, r: None):
    """all places of a challenge; the tricks on the first `deep` of them.  -> dict(verdict, why, notes, places)"""
    X = {}; believe = "maybe"
    try: raw = S.load(task); believe = (raw.get("possible") or {}).get("believe", "maybe")
    except (KeyError, ValueError, OSError, AttributeError) as x: return dict(verdict="refused", why=["the file is no JSON object: %s" % x], notes=[], places={})
    for i, n in enumerate(places):
        w = "bench:%s:%d" % (task, n); X[n] = one(w, i < deep); tell(w, X[n])
        if X[n]["refused"]: break
    bad = list(dict.fromkeys(e for r in X.values() for e in r["refused"])); cannot = list(dict.fromkeys(e for r in X.values() for e in r["cannot"])); notes = list(dict.fromkeys(e for r in X.values() for e in r["notes"]))
    v = "refused" if bad or cannot and believe != "no" else "body limit" if believe == "no" else "accepted"; return dict(verdict=v, why=bad + cannot, notes=notes, places=X)


if __name__ == "__main__":
    import argparse; a = argparse.ArgumentParser(); a.add_argument("tasks", nargs="*"); a.add_argument("--places", type=int, nargs="+"); a.add_argument("--quick", action="store_true"); a.add_argument("--body", action="store_true"); a.add_argument("--exam", action="store_true"); o = a.parse_args()
    if o.body: measure(); print(open(BODY).read()); sys.exit()
    L = [os.path.abspath(t) if t.endswith(".json") else t for t in o.tasks] or S.tasks(); places = o.places or (1, 2, 3, 100, 101, 102)
    if o.exam: places = (1000, 1001, 1002, 1003); S.open_exam("check", ["bench:%s:%d" % (t, n) for t in L for n in places])
    bad = 0
    for t in L: s = time.time(); r = check(t, places, 0 if o.quick or o.exam else 2); bad += r["verdict"] == "refused"; print("%-26s %-10s %s  (%.0f s)" % (os.path.basename(t), r["verdict"], "; ".join(r["why"]) if not o.exam else "%d reasons" % len(r["why"]) if r["why"] else "", time.time() - s), *(["     " + n for n in r["notes"]] if not o.exam else []), sep="\n", flush=True)
    sys.exit(bool(bad))
