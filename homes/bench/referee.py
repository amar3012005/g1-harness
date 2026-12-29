"""The one referee.  It looks at the true physics after every 20 ms and knows a fixed list of facts (FACTS); a challenge only chooses from it.  It never asks the robot, its skills or its answers.
Every fact comes back with what was measured.  "end": true during the last for_s seconds.  "order": one after the other, each for at least for_s.  "always": from the first moment to the last; never having fallen belongs to it in every challenge.
Referee(m, d, challenge) works on any simulation with our G1 in it, so homes/bench/check.py can try to fool it without a robot that balances."""
import json, numpy as np, mujoco
from .. import world as W
from . import scene as S
DT = .02; TOL = .95      # of the ticks (same as homes/taking.py: 95 of 100)
NAME, NAMES = "name", "names"
# fact: {setting: (lowest, highest, usual) | (word, word, ...) | NAME | NAMES}; usual None: may be left out
FACTS = {
    "held": dict(thing=NAME, by=("hands", "left", "right", "both", "arms"), up_cm=(3, 60, 5)),
    "resting": dict(thing=NAME, on=NAME, inside=NAME, near=NAME, within_cm=(2, 50, 10), upright_deg=(5, 45, None)),
    "opened": dict(thing=NAME, at_least_deg=(5, 170, None), at_least_cm=(3, 60, None), at_most_deg=(1, 60, None), at_most_cm=(.5, 10, None)),
    "robot_near": dict(to=NAME, within_m=(.15, 1.5, .6), facing_deg=(5, 90, None)),
    "robot_in_room": dict(kind=("Kitchen", "Bathroom", "Bedroom", "LivingRoom")),
    "looking_at": dict(thing=NAME, within_deg=(3, 30, 12)),
    "thing_near": dict(thing=NAME, to=NAME, within_cm=(2, 100, 15)),
    "upright": dict(thing=NAME, within_deg=(5, 45, 20)),
    "standing": {}, "hands_empty": {},
    "not_fallen": {}, "untouched": dict(things=NAMES, all_but=NAMES), "unmoved": dict(things=NAMES, all_but=NAMES, cm=(1, 30, 3)), "not_thrown": dict(thing=NAME, max_s=(.05, .5, .15))}
ALWAYS = {"not_fallen", "untouched", "unmoved", "not_thrown", "held", "upright", "standing"}; ONLY_ALWAYS = {"not_fallen", "untouched", "unmoved", "not_thrown"}
FOR = dict(end=2., order=.4)


def words(f):
    """a fact in plain words"""
    k = f["fact"]; t = f.get("thing"); L = lambda x: ", ".join(x)
    if k == "held": return "%s held up at least %g cm by %s" % (t, f.get("up_cm", 5), {"hands": "my hands", "left": "my left hand alone", "right": "my right hand alone", "both": "both hands", "arms": "my arms or hands"}[f.get("by", "hands")])
    if k == "resting": return "%s resting%s%s%s, no hand on it" % (t, " on %s" % f["on"] if "on" in f else "", " inside %s" % f["inside"] if "inside" in f else "", " within %g cm of %s" % (f.get("within_cm", 10), f["near"]) if "near" in f else "") + (", upright" if "upright_deg" in f else "")
    if k == "opened": return "%s %s" % (t, " and ".join("%s %g %s open" % (a, f[q], u) for q, a, u in (("at_least_deg", "at least", "degrees"), ("at_least_cm", "at least", "cm"), ("at_most_deg", "at most", "degrees"), ("at_most_cm", "at most", "cm")) if q in f))
    if k == "robot_near": return "I stand within %g m of %s%s, no wall between" % (f.get("within_m", .6), f["to"], ", facing it" if "facing_deg" in f else "")
    if k == "robot_in_room": return "I am in a %s" % f["kind"]
    if k == "looking_at": return "I look at %s and see it" % t
    if k == "thing_near": return "%s within %g cm of %s" % (t, f.get("within_cm", 15), f["to"])
    if k in ("untouched", "unmoved"): return (L(f["things"]) if "things" in f else "everything except %s" % (L(f["all_but"]) or "nothing")) + (" never touched by me" if k == "untouched" else " never moved more than %g cm" % f.get("cm", 3))
    return {"upright": "%s upright" % t, "standing": "I stand on my feet", "hands_empty": "my hands touch nothing", "not_fallen": "I never fall", "not_thrown": "%s never flies free for more than %g s" % (t, f.get("max_s", .15))}[k]


def target(world):
    """for homes/robot.py: the thing the person points at"""
    c = S.concrete(world); w = c["world"]
    for n in c.get("told", []):
        if n in w["names"]: return [("Target", S.body_in(w["room"], w["names"][n], n))]
        if any(p["name"] == n and p.get("make") not in ("mark", "gap", "bar") for p in w["put"]): return [("Target", n)]
    return []


class Item:
    """what a name stands for in the model"""
    def __init__(s, m, d, c, name):
        w = c["world"]; s.name = name; s.part = None; s.place = False; put = next((p for p in w["put"] if p["name"] == name), None)
        if put: s.body = m.body(S.P + name).id; s.place = put.get("make") in ("mark", "gap", "bar")
        elif name in w["names"]:
            sel = w["names"][name]; b = S.body_in(w["room"], sel, name); s.body = m.body(S.P + b).id
            if "part" in sel:
                L = S.parts(w["room"], b)
                if not isinstance(sel["part"], int) or not 0 <= sel["part"] < len(L): raise S.Wrong("%s has %d moving parts, part %r does not exist" % (name, len(L), sel["part"]))
                s.body = m.body(S.P + L[sel["part"]][0]).id; s.part = m.joint(S.P + L[sel["part"]][1]).id
        else: raise S.Wrong("there is no name %r in this challenge" % name)
        s.root = int(m.body_rootid[s.body]); s.bodies = S.under(m, s.body); s.mask = np.isin(m.geom_bodyid, s.bodies); s.geoms = S.solid(m, s.bodies); s.free = bool(m.body_jntnum[s.body] and m.jnt_type[m.body_jntadr[s.body]] == 0); s.weight = 9.81 * float(m.body_subtreemass[s.body])
        R = d.xmat[s.body].reshape(3, 3); V = (S.points(m, d, s.geoms) - d.xpos[s.body]) @ R if s.geoms else np.zeros((1, 3)); s.lo, s.hi = V.min(0), V.max(0); s.mid = (s.lo + s.hi) / 2; s.up = int(np.argmax(abs(R[2]))); s.sign = float(np.sign(R[2, s.up])); s.R0 = R.copy(); s.at0 = d.xpos[s.body].copy(); s.q0 = float(d.qpos[m.jnt_qposadr[s.part]]) if s.part is not None else 0.
        s.near0 = None; s.hands = np.zeros(2); s.body_n = 0.; s.by = {}; s.pushed = np.zeros(2); s.air = 0; s.most_air = 0; s.touched = None; s.touching = s.asleep = False; s.speed = 0.; s.last = s.centre(d)
    def settle(s): x = s.hands.sum() + s.body_n + sum(s.by.values()); q = s.weight / x if x > .2 * s.weight else 1.; s.hands *= q; s.body_n *= q; s.by = {k: v * q for k, v in s.by.items()}
    def centre(s, d): return d.xpos[s.body] + d.xmat[s.body].reshape(3, 3) @ s.mid
    def tilted(s, d): return float(np.degrees(np.arccos(np.clip(d.xmat[s.body].reshape(3, 3)[:, s.up][2] * s.sign, -1, 1))))
    def holds(s, d, p):      # is a point inside me, below my rim
        x = d.xmat[s.body].reshape(3, 3).T @ (p - d.xpos[s.body]); o = [i for i in range(3) if i != s.up]; return bool(all(s.lo[i] + .01 < x[i] < s.hi[i] - .01 for i in o) and s.lo[s.up] < x[s.up] < s.hi[s.up] and s.tilted(d) < 30)


def _names(f): return [f[k] for k in ("thing", "on", "inside", "near", "to") if k in f] + list(f.get("things", [])) + list(f.get("all_but", []))


class Referee:
    def __init__(s, m, d, challenge):
        s.m, s.d, s.c = m, d, challenge; s.end = [dict(f) for f in challenge.get("end", [])]; s.order = [dict(f) for f in challenge.get("order", [])]; s.always = [dict(f) for f in challenge.get("always", [])]; s.always += [] if any(f["fact"] == "not_fallen" for f in s.always) else [dict(fact="not_fallen")]
        s.items = {n: Item(m, d, challenge, n) for f in s.end + s.order + s.always for n in _names(f)}; N = [m.body(int(b)).name for b in m.geom_bodyid]; s.pel = m.body("pelvis").id; s.root = int(m.body_rootid[s.pel]); s.me = m.body_rootid[m.geom_bodyid] == s.root
        s.hand = np.array([0 if not me else 1 if n.startswith("left_hand") or n.startswith("left_wrist_yaw") and m.geom_pos[g][0] > .05 else 2 if n.startswith("right_hand") or n.startswith("right_wrist_yaw") and m.geom_pos[g][0] > .05 else 0 for g, (n, me) in enumerate(zip(N, s.me))]); s.arm = np.array([me and any(x in n for x in ("elbow", "wrist", "shoulder")) for n, me in zip(N, s.me)]); s.foot = np.array([me and "ankle" in n for n, me in zip(N, s.me)]); s.feet = [m.body(x + "_ankle_roll_link").id for x in ("left", "right")]; s.trunk = [g for g in range(m.ngeom) if N[g] in ("pelvis", "torso_link", "waist_yaw_link", "waist_roll_link") and (m.geom_contype[g] or m.geom_conaffinity[g])]; s.torso = m.body("torso_link").id
        s.loose = [b for b in range(1, m.nbody) if m.body_jntnum[b] and m.jnt_type[m.body_jntadr[b]] == 0 and b != s.root and m.body(b).name.startswith(S.P)]; s.home = d.xpos[s.loose].copy() if s.loose else np.zeros((0, 3)); s.n = 0; s.fell = None; s.seen = {}; s.log = [bytearray() for _ in s.end]; s.last = [{}] * len(s.end); s.k = 0; s.run = [0, 0]; s.when = []; s.sofar = {}; s.bad = [None] * len(s.always); s.worst = [{}] * len(s.always); s.hits = {}; s.my_hands = False; s.leans = 0.; s.start = None; s.see(count=False)
        L = [it for it in s.items.values() if it.free and not d.body_awake[it.body]]
        if L:      # asleep since before I came: contacts are missing, so I look at a wake copy of this moment; the robot's world is not touched
            s.d = mujoco.MjData(m); s.d.qpos[:] = d.qpos; mujoco.mj_forward(m, s.d); keep = dict(s.hits); s.see(count=False); s.d, s.hits = d, keep
            for it in L: it.settle(); it.asleep = True
        s.start = [s.true(f) for f in s.end + s.order]

    # ------------------------------------------------------------ one look at the physics
    def see(s, count=True):
        m, d = s.m, s.d; n = d.ncon; g = d.contact.geom[:n].astype(int) if n else np.zeros((0, 2), int); adr = d.contact.efc_address[:n]; on = adr >= 0; me = s.me[g]; mine = np.flatnonzero(on & (me[:, 0] != me[:, 1])); f6 = np.zeros(6); s.my_hands = False; lean = 0.

        def push(k):      # the force on geom2 of a contact, in the room
            mujoco.mj_contactForce(m, d, int(k), f6); return d.contact.frame[k].reshape(3, 3).T @ f6[:3]
        for k in mine:
            a, o = (g[k, 0], g[k, 1]) if me[k, 0] else (g[k, 1], g[k, 0]); nz = abs(d.contact.frame[k][2])
            if s.foot[a] and nz > .7 and d.contact.pos[k][2] < .1: continue      # my feet on the floor
            F = push(k); F = -F if me[k, 0] else F; power = float(np.linalg.norm(F))      # on me
            if s.hand[a]: s.my_hands = True
            lean += max(0., F[2]) if not s.hand[a] and m.body_weldid[m.geom_bodyid[o]] == 0 else 0.; b = int(m.geom_bodyid[o])
            if power > .05 and (b not in s.hits or power > s.hits[b][1]): s.hits[b] = (s.hits[b][0] if b in s.hits else s.n, power, m.body(int(m.geom_bodyid[a])).name)
        s.leans += .1 * (lean - s.leans)
        for it in s.items.values():
            if it.place: continue
            rest = it.free and not d.body_awake[it.body]; it.touching = False
            if not rest or not count:
                H = np.zeros(2); B = 0.; by = {}; free = True; X = it.mask[g]
                for k in np.flatnonzero(X[:, 0] != X[:, 1]):
                    free = False; j = 1 if X[k, 0] else 0; o = g[k, j]
                    if not on[k]: continue
                    F = push(k); F = F if j == 0 else -F      # on the thing
                    if s.me[o]:
                        if np.linalg.norm(F) > .05: it.touching = True; it.touched = s.n if it.touched is None else it.touched
                        if s.hand[o]: H[s.hand[o] - 1] += F[2]; it.pushed[s.hand[o] - 1] = s.n
                        elif s.arm[o]: B += F[2]
                        else: by["me"] = by.get("me", 0.) + F[2]
                    else: r = int(m.geom_bodyid[o]); by[r] = by.get(r, 0.) + F[2]
                w = 1. if not count else .1; it.hands += w * (H - it.hands); it.body_n += w * (B - it.body_n); it.by = {k: v for k in {**it.by, **by} for v in [it.by.get(k, 0.) + w * (by.get(k, 0.) - it.by.get(k, 0.))] if abs(v) > .005 * it.weight or k in by}; it.air = it.air + 1 if free and it.free and count else 0; it.most_air = max(it.most_air, it.air)
            elif not it.asleep:      # it has fallen asleep: it lies still, so what touches it carries exactly its weight
                it.settle()
            it.asleep = rest; p = it.centre(d); it.speed += .2 * (float(np.linalg.norm(p - it.last)) / DT - it.speed); it.last = p
        low = min(d.xpos[b][2] for b in s.feet); s.height = float(d.xpos[s.pel][2] - low); s.tilt = float(np.degrees(np.arccos(np.clip(d.xmat[s.torso][8], -1, 1)))); s.hip = float(np.degrees(np.arccos(np.clip(d.xmat[s.pel][8], -1, 1))))
        if s.fell is None and (s.hip > 60 or s.height < .38): s.fell = s.n
        if not count: return
        s.n += 1; s.seen = {k: v for k, v in s.seen.items() if s.n - v[0] < 5}
        for i, f in enumerate(s.end): ok, s.last[i] = s.true(f); s.log[i].append(ok)
        for i, f in enumerate(s.always):
            ok, v = s.true(f)
            if not ok and s.bad[i] is None: s.bad[i] = s.n; s.worst[i] = v
            elif s.bad[i] is None: s.worst[i] = v
        if s.k < len(s.order):
            f = s.order[s.k]; ok, v = s.true(f); s.run = [s.run[0] + 1, 0] if ok else [s.run[0] if s.run[1] < 2 and s.run[0] else 0, s.run[1] + 1]
            if ok or not s.sofar: s.sofar = v
            if s.run[0] * DT >= f.get("for_s", FOR["order"]) - 1e-6: s.when.append((round(s.n * DT, 1), v)); s.k += 1; s.run = [0, 0]; s.sofar = {}

    # ------------------------------------------------------------ the facts.  Each: (true now, what was measured)
    def true(s, f):
        r = getattr(s, "_" + f["fact"])(f); return bool(r[0]), r[1]

    def slow(s, key, do):      # what takes long is looked at 10 times a second
        if key not in s.seen: s.seen[key] = (s.n, do())
        return s.seen[key][1]

    def _held(s, f):
        t = s.items[f["thing"]]; d = s.d; up = 100 * float(d.xpos[t.body][2] - t.at0[2]); L, R = t.hands / t.weight; arms = t.body_n / t.weight; other = sum(abs(v) for k, v in t.by.items() if k != "me") / t.weight; by = f.get("by", "hands"); lately = s.n - t.pushed < 5; share = {"hands": L + R, "left": L, "right": R, "both": L + R, "arms": L + R + arms}[by]
        ok = up >= f.get("up_cm", 5) and other < .05 and share > .5 and (by != "left" or not lately[1]) and (by != "right" or not lately[0]) and (by != "both" or lately.all()) and t.air == 0
        return ok, dict(up_cm=round(up, 1), left_hand_carries_pct=round(100 * float(L)), right_hand_carries_pct=round(100 * float(R)), arms_carry_pct=round(100 * float(arms)), others_carry_pct=round(100 * other))

    def _resting(s, f):
        t = s.items[f["thing"]]; d = s.d; v = dict(speed_cm_s=round(100 * t.speed, 1), i_touch_it=t.touching, tilted_deg=round(s._lean(t), 0)); ok = t.speed < .03 and not t.touching and t.air == 0
        if "on" in f: o = s.items[f["on"]]; x = sum(n for k, n in t.by.items() if k in o.bodies) / t.weight; v["carried_by_%s_pct" % f["on"]] = round(100 * x); ok &= x > .5
        if "inside" in f: x = s.items[f["inside"]].holds(d, t.centre(d)); v["inside_%s" % f["inside"]] = x; ok &= x and (t.by.get("me", 0) + t.body_n + t.hands.sum()) < .05 * t.weight
        if "near" in f: x = 100 * s.apart(t, s.items[f["near"]]); v["cm_from_%s" % f["near"]] = round(x, 1); ok &= x <= f.get("within_cm", 10)
        if "upright_deg" in f: ok &= s._lean(t) <= f["upright_deg"]
        return ok, v

    def _lean(s, t): return float(np.degrees(np.arccos(np.clip((s.d.xmat[t.body].reshape(3, 3) @ t.R0.T)[2, 2], -1, 1))))
    def apart(s, a, b): return float(np.hypot(*(a.centre(s.d) - b.centre(s.d))[:2]))
    def _upright(s, f): x = s._lean(s.items[f["thing"]]); return x <= f.get("within_deg", 20), dict(tilted_deg=round(x))
    def _thing_near(s, f): x = 100 * s.apart(s.items[f["thing"]], s.items[f["to"]]); return x <= f.get("within_cm", 15) and s.items[f["thing"]].speed < .03, dict(cm_apart=round(x, 1), speed_cm_s=round(100 * s.items[f["thing"]].speed, 1))

    def _opened(s, f):
        t = s.items[f["thing"]]; q = abs(float(s.d.qpos[s.m.jnt_qposadr[t.part]])); deg = s.m.jnt_type[t.part] == mujoco.mjtJoint.mjJNT_HINGE; x = np.degrees(q) if deg else 100 * q; u = "deg" if deg else "cm"; x0 = np.degrees(abs(t.q0)) if deg else 100 * abs(t.q0); mine = any(b in s.hits for b in t.bodies)
        return mine and x >= f.get("at_least_" + u, -1) and x <= f.get("at_most_" + u, 1e9), {"open_" + u: round(float(x), 1), "at_the_start_" + u: round(float(x0), 1), "i_touched_it": mine}

    def ray(s, a, b, own=()):
        """the first thing between two points that is neither me nor in own: (geom, metres) or None"""
        v = b - a; l = float(np.linalg.norm(v)); v = v / max(l, 1e-9); at = 0.; g = np.zeros(1, np.int32)
        for _ in range(40):
            z = mujoco.mj_ray(s.m, s.d, a + v * at, v, None, 1, -1, g)
            if z < 0 or at + z >= l: return None
            k = int(g[0]); at += z + .002
            if not s.me[k] and k not in own and (s.m.geom_contype[k] or s.m.geom_conaffinity[k]): return k, at
        return None

    def gap(s, t):
        """metres between my trunk and a thing, the nearest point of it, and what tall thing stands between"""
        m, d = s.m, s.d; P = d.xpos[s.pel]; best, at = 9., None; ft = np.zeros(6)
        for g in t.geoms:
            if np.linalg.norm(d.geom_xpos[g] - P) - m.geom_rbound[g] - .6 > best and m.geom_rbound[g] > 0: continue
            for a in s.trunk:
                x = mujoco.mj_geomDistance(m, d, a, g, best, ft)
                if x < best: best, at = x, ft[3:].copy()
        if at is None: return 9., t.centre(d), None
        r = s.ray(np.array([*P[:2], 1.6]), np.array([*(at[:2] + (P[:2] - at[:2]) / max(1e-6, np.hypot(*(P[:2] - at[:2]))) * .05), 1.6]), set(np.flatnonzero(m.body_rootid[m.geom_bodyid] == t.root).tolist())); return float(best), at, None if r is None else m.body(int(m.geom_bodyid[r[0]])).name.replace(S.P, "")

    def _robot_near(s, f):
        t = s.items[f["to"]]; d = s.d; P = d.xpos[s.pel]
        if t.place: x, at, wall = float(np.hypot(*(d.xpos[t.body] - P)[:2])), d.xpos[t.body], None
        else: x, at, wall = s.slow(("gap", t.name), lambda: s.gap(t))
        v = at[:2] - P[:2]; R = d.xmat[s.torso].reshape(3, 3); turn = float(np.degrees(abs((np.arctan2(v[1], v[0]) - np.arctan2(R[1, 0], R[0, 0]) + np.pi) % (2 * np.pi) - np.pi))); return x <= f.get("within_m", .6) and wall is None and ("facing_deg" not in f or turn <= f["facing_deg"]), dict(metres=round(x, 2), looks_past_it_by_deg=round(turn), wall_between=wall)

    def _robot_in_room(s, f):
        def look():
            P = s.d.xpos[s.pel][:2]; J = json.load(open(W.path(s.c["world"]["room"]).replace(".xml", ".json"))).get("rooms", [])
            for r in J:
                try: b = s.m.body(S.P + r["id"].replace("|", "_")).id
                except KeyError: continue
                for g in np.flatnonzero(s.m.geom_bodyid == b):
                    a = s.m.geom_dataid[g]
                    if a < 0: continue
                    V = s.m.mesh_vert[s.m.mesh_vertadr[a]:s.m.mesh_vertadr[a] + s.m.mesh_vertnum[a]] @ s.d.geom_xmat[g].reshape(3, 3).T + s.d.geom_xpos[g]; T = V[s.m.mesh_face[s.m.mesh_faceadr[a]:s.m.mesh_faceadr[a] + s.m.mesh_facenum[a]]][:, :, :2]; e = np.stack([(T[:, (i + 1) % 3, 0] - T[:, i, 0]) * (P[1] - T[:, i, 1]) - (T[:, (i + 1) % 3, 1] - T[:, i, 1]) * (P[0] - T[:, i, 0]) for i in range(3)], 1)
                    if ((e >= -1e-9).all(1) | (e <= 1e-9).all(1)).any(): return r["roomType"]
            return "no room"
        x = s.slow("room", look); return x == f["kind"], dict(room=x)

    def _looking_at(s, f):
        t = s.items[f["thing"]]

        def look():
            d = s.d; c = s.m.camera("eyes").id; o = d.cam_xpos[c].copy(); R = d.cam_xmat[c].reshape(3, 3); p = t.centre(d); x = R.T @ (p - o); side, high = np.degrees(np.arctan2(x[0], -x[2])), np.degrees(np.arctan2(x[1], -x[2])); own = set(np.flatnonzero(t.mask).tolist()); r = s.ray(o, p, own); return float(abs(side)), float(abs(high)), None if r is None else s.m.body(int(s.m.geom_bodyid[r[0]])).name.replace(S.P, "")
        a, b, h = s.slow(("look", t.name), look); return a <= f.get("within_deg", 12) and b < s.m.cam_fovy[s.m.camera("eyes").id] / 2 and h is None, dict(sideways_deg=round(a), up_or_down_deg=round(b), hidden_by=h)

    def _standing(s, f): return s.fell is None and s.height > .6 and s.tilt < 25 and s.leans < 20, dict(pelvis_above_feet_m=round(s.height, 2), leaning_deg=round(s.tilt), something_else_carries_N=round(s.leans))
    def _hands_empty(s, f): return not s.my_hands, dict(hands_touch_something=s.my_hands)
    def _not_fallen(s, f): return s.fell is None, dict(leaning_deg=round(s.hip), pelvis_above_feet_m=round(s.height, 2)) if s.fell is None else dict(fell_after_s=round(s.fell * DT, 1))
    def _not_thrown(s, f): x = s.items[f["thing"]].most_air * DT; return x <= f.get("max_s", .15) + 1e-6, dict(longest_flight_s=round(x, 2))

    def _which(s, f):
        if "things" in f: return {b for n in f["things"] for b in s.items[n].bodies}, None
        return None, {b for n in f["all_but"] for b in (s.items[n].bodies if s.items[n].part is not None else S.under(s.m, s.items[n].root))}

    def _untouched(s, f):
        if "w" not in f: f["w"] = s._which(f)
        A, B = f["w"]; L = [(v[0], b, v) for b, v in s.hits.items() if (b in A if A is not None else b not in B)]
        if not L: return True, dict(touched="nothing")
        t, b, v = min(L); return False, dict(touched=s.m.body(b).name.replace(S.P, "") or "the floor or a wall", after_s=round(t * DT, 1), with_my=v[2], strongest_N=round(v[1], 1))

    def _unmoved(s, f):
        if "w" not in f: f["w"] = s._which(f)
        A, B = f["w"]; best = 0.; who = "nothing"
        for it in (s.items[n] for n in f.get("things", [])): x = 100 * float(np.linalg.norm(s.d.xpos[it.body] - it.at0)); best, who = (x, it.name) if x > best else (best, who)
        if A is None and s.loose:
            x = 100 * np.linalg.norm(s.d.xpos[s.loose] - s.home, axis=1); x[[i for i, b in enumerate(s.loose) if b in B]] = 0; i = int(np.argmax(x)); best, who = (float(x[i]), s.m.body(s.loose[i]).name.replace(S.P, "")) if x[i] > 0 else (0., "nothing")
        return best <= f.get("cm", 3), dict(most_moved=who, cm=round(best, 1))

    # ------------------------------------------------------------ the verdict
    def kept(s, i, seconds, upto=None):
        L = s.log[i] if upto is None else s.log[i][:upto]; n = int(round(seconds / DT)); return len(L) >= n and sum(L[-n:]) >= TOL * n and sum(L[-5:]) >= 3

    def verdict(s, upto=None):
        """upto: judge the end as it was at this tick"""
        R = []; clean = lambda f: {k: v for k, v in f.items() if k != "w"}
        for f, b, v in zip(s.always, s.bad, s.worst): R.append(dict(when="always", **clean(f), says=words(f), ok=b is None, measured=v | (dict(broken_after_s=round(b * DT, 1)) if b is not None else {})))
        for i, f in enumerate(s.order): R.append(dict(when="order", **clean(f), says=words(f), ok=i < s.k, measured=s.when[i][1] | dict(true_after_s=s.when[i][0]) if i < s.k else s.sofar if i == s.k else dict(not_looked_at="the step before it did not happen")))
        for i, f in enumerate(s.end): n = f.get("for_s", FOR["end"]); L = s.log[i] if upto is None else s.log[i][:upto]; k = int(round(n / DT)); R.append(dict(when="end", **clean(f), says=words(f), ok=s.kept(i, n, upto), measured=s.last[i] | dict(true_for_s="%.1f of the last %g" % (sum(L[-k:]) * DT, n))))
        bad = [r for r in R if not r["ok"]]; bad.sort(key=lambda r: (r["fact"] != "not_fallen", ["always", "order", "end"].index(r["when"]))); return dict(ok=not bad, why="solved" if not bad else "not true: %s (%s)" % (bad[0]["says"], ", ".join("%s %s" % (k.replace("_", " "), v) for k, v in bad[0]["measured"].items())), true="%d of %d facts" % (len(R) - len(bad), len(R)), seconds=round(s.n * DT, 1), facts=R)

    def solved_at_start(s): return [ok for ok, _ in s.start]
