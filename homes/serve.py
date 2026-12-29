"""One body for one agent, in a row of worlds it has never seen, one try each.  python -m homes.serve FOLDER WORLD WORLD ..."""
import os, sys, json, socket, time, traceback, numpy as np, cv2, mujoco
from journey import body as JB
from alone import serve as A
from . import robot as R, world as W, go as G, joints as J
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); MOST = 40
MORE = (A.MORE - {"balls"}) | {"go_to", "gaze", "gaze_at", "joint_sense", "fk", "joint_rows", "can_reach", "between", "small_step", "touch", "moment", "path_gap", "smooth_rows", "free_rows", "smooth_move", "movement", "grip"}; DT = A.DT


class Hands(A.Hands):
    def fingers(self, side="left"): r = super().fingers(side); r["holding"] = self._w.holding(side); return r
    def small_step(self, ahead=0., left=0., turn_deg=0.): return self._w.small_step(float(np.clip(ahead, -.4, .4)), float(np.clip(left, -.4, .4)), np.radians(float(np.clip(turn_deg, -40, 40))))
    def between(self): return bool(self._w.between())
    def joint_sense(self): return J.observe(self._w)
    def fk(self, joints):
        q = np.asarray(joints, float)
        if q.shape[-1] != 29 or q.ndim > 2 or q.size > 29 * 64 or not np.isfinite(q).all(): raise ValueError("29 joint angles, or up to 64 rows of 29")
        return J.hands(self._w, q) if q.ndim == 1 else [J.hands(self._w, x) for x in q]
    def joint_rows(self, rows, firm=None, stop_at=None): return J.rows(self._w, rows, firm, stop_at)
    def camera(self, which="eyes", step=4):
        r = super().camera(which, step); w = self._w; g = w.__dict__.setdefault("shot_rng", np.random.default_rng(5)); d = w.d; w.shots = (getattr(w, "shots", []) + [(int(w.steps), d.qpos[w.qa] + g.normal(0, .002, 29), d.qpos[w.hq] + g.normal(0, .003, 14))])[-6:]; return r      # how I stood when I looked, felt with a tremble of its own: only homes/motion.py reads it, to find my own arms among the points
    # whole movements (homes/motion.py, loaded only when one of these is called)
    def path_gap(self, rows, near=.02, table=None, points=None, thing=None, orders=False): from . import motion as M; return M.path_gap(self._w, rows, near, table, points, thing, orders)
    def smooth_rows(self, postures, speed=1., cut=.1, limits=None, start=None): from . import motion as M; return M.smooth_rows(self._w, postures, speed, cut, limits, start)
    def free_rows(self, postures, near=.02, table=None, points=None, thing=None, speed=1., cut=.1, limits=None, go_around=True): from . import motion as M; return M.free_rows(self._w, postures, near, table, points, thing, speed, cut, limits, go_around)
    def smooth_move(self, postures, speed=1., cut=.1, near=None, table=None, points=None, thing=None, go_around=True, firm=None, stop_at=None, correct=True, settle=.8, limits=None): from . import motion as M; return M.smooth_move(self._w, postures, speed, cut, near, table, points, thing, go_around, firm, stop_at, correct, settle, limits)
    def movement(self): from . import motion as M; return M.movement(self._w)
    def touch(self): return self._w.skin.read()
    def moment(self, name="", kept=None): pass      # practice (homes/practice.py) keeps this moment to go on from; everywhere else nothing happens
    def hands(self, left=0., right=0.): self._w.fing = None; super().hands(left, right)
    def grip(self, side="left", tighter=0., joints=None, wrist=None):
        """change the hold while I walk (fingers are otherwise frozen as last ordered).  side "left" or "right".  tighter: every finger joint that is bent closes this many radians further (negative: opens).
        joints: 7 radians added to the targets [thumb turn, thumb 1, thumb 2, index 1, index 2, middle 1, middle 2].  wrist: [roll, pitch, yaw] radians added to the wrist targets.  Each at most 0.3 (wrist 0.15) per call.  -> the targets now"""
        from teach.rax_pick.env import HANDJ
        w = self._w; k = 0 if side == "left" else 1; h = slice(7 * k, 7 * k + 7)
        if w.fing is None: w.fing = np.array(w.d.ctrl[w.ha], float)
        r = np.array([w.m.joint(j).range for j in HANDJ]); f = w.fing.copy(); x = f[h]
        x += float(np.clip(tighter, -.3, .3)) * np.where(np.abs(x) > .05, np.sign(x), 0.)
        if joints is not None: x += np.clip(np.asarray(joints, float), -.3, .3)
        f[h] = np.clip(x, r[h, 0], r[h, 1]); w.fing = f; out = {"fingers": np.round(f[h], 3).tolist()}
        if wrist is not None:
            i = slice(7 + 7 * k, 10 + 7 * k); j = slice(19 + 7 * k, 22 + 7 * k); v = np.clip(w.up_goal[i] + np.clip(np.asarray(wrist, float), -.15, .15), w.lo[j] + .02, w.hi[j] - .02); w.up_goal[i] = v; w.up[i] = v; out["wrist"] = np.round(v, 3).tolist()
        return out
    def can_reach(self, side, ahead, left, up, fingers, palm, waist=True): return J.can_reach(self._w, side, [ahead, left, up], fingers, palm, waist)
    def gaze(self, turn_deg=0., down_deg=20.):
        g = self._w.gaze; g.spot = None; g.goal = g.limit([float(turn_deg), float(down_deg)]); return self._turned()
    def gaze_at(self, ahead, left, up, stay=True):
        g = self._w.gaze; p = [float(ahead), float(left), float(up)]; g.spot = None; want = g.aim(p); g.goal = g.limit(want); stay and g.stay(p); return self._turned() | dict(can_see=bool(np.abs(want - g.limit(want)).max() < 25))
    def _turned(self):
        g = self._w.gaze
        for _ in range(100):
            if np.abs(g.goal - g.now).max() < 1: break
            self._w.tick()
        return dict(turn_deg=round(float(g.now[0]), 1), down_deg=round(float(g.now[1]), 1))
    def go_to(self, ahead, left, tall=False, near=0., stop=True, facing=None): return go_to(self._w, float(ahead), float(left), bool(tall), float(near), bool(stop), facing)


def go_to(w, x, y, tall=False, near=0., stop=True, facing=None):
    if np.abs(w.b13).max() > .05: return dict(arrived=False, why="I am bent down; first I stand up: bend(0)")
    p = w.place(); c, s = np.cos(p[2]), np.sin(p[2]); g = p[:2] + [c * x - s * y, s * x + c * y]; r = G.go(w, g, near=near, tall=tall, stand=stop, turn=None if facing is None else p[2] + np.radians(float(facing))); e = w.place(); d = g - e[:2]; c, s = np.cos(e[2]), np.sin(e[2]); r.pop("bumps"); r["now_ahead_left_of_me"] = [round(float(c * d[0] + s * d[1]), 2), round(float(-s * d[0] + c * d[1]), 2)]; return r


class Server(A.Server):
    def __init__(self, folder, worlds): self.me = os.path.join(HERE, folder); self.who = folder; self.todo = list(worlds); self.w = None; self.kind = None; self.left = 0; self.log = open(os.path.join(OUT, folder + ".log"), "a")

    def next(self):
        if self.kind: self.close()
        if not self.todo: self.kind = None; return "There are no more worlds. I am finished."
        self.kind = self.todo.pop(0); self.w = R.Robot(self.kind, label="%s: %s" % (self.who.upper(), W.WORLDS[self.kind][1]), limit_s=900); self.left = MOST; return 'I stand in a place I have never seen. The person beside me says: "%s"  (%d more worlds after this one.) %s' % (W.WORLDS[self.kind][1], len(self.todo), self.look())

    def close(self):
        w = self.w; np.savez_compressed(os.path.join(OUT, "%s.npz" % self.kind), q=np.array(w.reel), world=self.kind); v = self.verdict(); json.dump(v, open(os.path.join(OUT, "%s.json" % self.kind), "w"), indent=1); w.done()      # my turn on this computer ends here

    def look(self):
        w = self.w; im = w.see()[0]; dn = w.see("head")[0]; cv2.imwrite(os.path.join(self.me, "eyes.jpg"), im[..., ::-1]); cv2.imwrite(os.path.join(self.me, "down.jpg"), dn[..., ::-1]); h = [s for s in ("left", "right") if w.holding(s)]; return "Pictures: eyes.jpg (straight ahead), down.jpg (in front of my belly). I %s." % ("feel something in my %s hand" % " and ".join(h) if h else "hold nothing")

    def around(self):
        """twist my waist left and right, feet stay: one wide picture"""
        w = self.w; T = []
        if np.abs(w.b13).max() > .05: return "I am bent down. First I stand up: bot.bend(0)."
        for y in (1.15, 0., -1.15): w.up_goal[0] = y; w.run(1.7); T.append(cv2.resize(w.see()[0], (640, 480), interpolation=cv2.INTER_AREA)); w.memory = w.__dict__.get("memory") or G.Memory()
        w.up_goal[0] = 0.; w.run(1.2); cv2.imwrite(os.path.join(self.me, "around.jpg"), np.hstack(T)[..., ::-1]); return "around.jpg: three pictures side by side, about 66 degrees to my left, ahead, about 66 degrees to my right. I look ahead again."

    def code(self, file):
        w = self.w; old, opened, me = JB.Body, set(JB.OPEN), A.ME; JB.Body = Hands; JB.OPEN |= MORE; w.t0 = w.steps; name = os.path.splitext(os.path.basename(file))[0]
        try: err, T = JB.drive(w, self.me, "import %s\n%s.run(bot)\n" % (name, name), wall=100)
        finally: JB.Body = old; JB.OPEN.clear(); JB.OPEN |= opened; w.v = np.zeros(3)
        if w.fell: raise RuntimeError("fell; the last things my code did:\n" + "\n".join(T[-12:]))
        w.still(.3); return "\n".join(T[-60:]) + "\n" + ("My code stopped: %s" % err if err else "My code ran to its end.")

    def do(self, a):
        w = self.w; c = a[0] if a else ""
        if c == "next": return self.next()
        if self.kind is None: return "I am nowhere yet: ./body next"
        if w.fell: return "I lie on the ground and cannot get up. This world is over: ./body next"
        if self.left <= 0 or w.steps >= w.limit: return "My time in this world is over: ./body next"
        self.left -= 1
        if c == "look": return self.look()
        if c == "point": return self.point(a[1], a[2])
        if c == "walk":
            if np.abs(w.b13).max() > .05: return "I am bent down. First I stand up: bot.bend(0)."
            w.hands_.clear(); return w.step_to(float(a[1]), float(a[2]), np.radians(float(a[3]) if len(a) > 3 else 0))
        if c == "go": return "Go there: %s" % json.dumps(go_to(w, float(a[1]), float(a[2]), tall="tall" in a[3:], facing=a[a.index("facing") + 1] if "facing" in a else None))
        if c == "turn": return "Turned: %s" % json.dumps(go_to(w, 0, 0, facing=float(a[1])))
        if c == "around": return self.around()
        if c == "run": return self.code(a[1])
        return "I do not know '%s'. See SKILLS.md" % c

    def gap(self, bodies):
        """metres between my body and the nearest of these things"""
        m, d = self.w.m, self.w.d; mine = [g for g in range(m.ngeom) if m.body_rootid[m.geom_bodyid[g]] == self.w.root and m.geom_contype[g]]; best = 9.
        for g in range(m.ngeom):
            if not (m.geom_contype[g] or m.geom_conaffinity[g]) or self.w.owner(g) not in bodies: continue
            if np.linalg.norm(d.geom_xpos[g] - d.xpos[self.w.pel]) - m.geom_rbound[g] > best: continue
            for a in mine: best = min(best, mujoco.mj_geomDistance(m, d, a, g, best, None))
        return round(float(best), 2)

    def verdict(self):
        """the referee's facts, never shown to the agent"""
        w = self.w; m, d = w.m, w.d; F = np.array(w.facts) if w.facts else np.zeros((1, 10)); v = dict(world=self.kind, says=W.WORLDS[self.kind][1], fell=bool(w.fell), robot_time=round(w.steps * DT, 1), at=np.round(d.xpos[w.pel], 2).tolist(), orders=MOST - self.left)
        if w.target:
            k = W.WORLDS[self.kind][2]; near = min(w.target, key=lambda i: np.hypot(*(d.xpos[i] - d.xpos[w.pel])[:2])); up = (F[:, 6] > F[0, 6] + .06) & (F[:, 7] > 0); run = best = 0
            for u in up: run = run + 1 if u else 0; best = max(best, run)
            names = {m.body(i).name for i in range(m.nbody)}; pair = lambda kind: [m.body(W.P + b).id for q, b in W.things(self.kind) if q == kind and W.P + b in names]; tch = lambda b: any({w.top(c.geom1), w.top(c.geom2)} == {near, b} for c in d.contact[:d.ncon])
            J = [j for j in range(m.njnt) if m.jnt_type[j] in (2, 3) and w.under(m.jnt_bodyid[j]) in w.target]; v.update(gap_to_target=self.gap(w.target), closest_middle=round(float(np.hypot(F[:, 1] - F[:, 4], F[:, 2] - F[:, 5]).min()), 2), touched_by_hand=bool(F[:, 7].any()), held_up_s=round(best * 10 * DT, 1), target_now=np.round(d.xpos[near], 2).tolist(), target_from_person=round(float(np.hypot(*d.xpos[near][:2])), 2), door_open_deg=round(float(max([np.degrees(abs(d.qpos[m.jnt_qposadr[j]])) for j in J] + [0])), 1), on_bed=any(tch(b) for b in pair("Bed")), in_can=any(np.hypot(*(d.xpos[near] - d.xpos[b])[:2]) < .2 and tch(b) for b in pair("GarbageCan")))
        return v

    def loop(self):
        S = "/tmp/g1_homes_%s.sock" % self.who; os.path.exists(S) and os.remove(S); s = socket.socket(socket.AF_UNIX); s.bind(S); s.listen(1); print("ready", flush=True)
        while True:
            c, _ = s.accept(); a = json.loads(c.recv(65536).decode()); t = time.time()
            try: r = self.do(a)
            except RuntimeError as x: r = ("I FELL. I cannot get up. " if self.w.fell else "Stopped: ") + str(x)
            except Exception as x: traceback.print_exc(); r = "Something went wrong with this order (%s). See SKILLS.md." % type(x).__name__
            if self.kind and a[:1] and a[0] in ("walk", "run", "go", "turn") and not self.w.fell: r += "\n" + self.look()
            self.log.write(json.dumps(dict(order=a, answer=r[-1500:], world=self.kind, at=round(t, 1), wall=round(time.time() - t, 1), robot_time=round(self.w.steps * DT, 1) if self.w else 0)) + "\n"); self.log.flush()
            try: c.sendall(r.encode()); c.close()
            except OSError: pass


if __name__ == "__main__": Server(sys.argv[1], sys.argv[2:]).loop()
