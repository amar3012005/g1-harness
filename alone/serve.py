"""The body, waiting for orders from the agent that is the G1.  python -m alone.serve ; orders come over a socket from me/body"""
import os, sys, json, socket, time, traceback, numpy as np, cv2, mujoco
from journey import body as JB
from teach.pm_tracker import DT
from . import robot as RB, world as W
HERE = os.path.dirname(os.path.abspath(__file__)); ME = os.path.join(HERE, "me"); OUT = os.path.join(HERE, "out"); SOCK = "/tmp/g1_alone.sock"; REAL = 77
wrap = RB.wrap; MORE = {"balls", "hand", "hand_to", "fingers", "step_to", "joints", "move_joints", "bend", "camera"}; from teach.pm_tracker import DEFAULT; NAMES = list(JB.JOINTS)


class Hands(JB.Body):
    """what my own code can sense and do; lengths in metres, my level frame: ahead, left, up from the floor"""
    def balls(self): return [np.round(p, 3).tolist() for cam in ("head", "eyes") for p in self._w.reds(cam)]
    def hand(self, side="left"):
        w = self._w; p = np.mean([w.hand_at(side) for _ in range(5)], 0); k = w._fk(w.encoders()); B = w.level(); fl = min((B @ k.geom_xpos[g])[2] for g in w.feet) - .005; return np.round(B @ p - [0, 0, fl], 3).tolist()
    def hand_to(self, ahead, left, up, seconds=1., palm=None, fingers=(1, 0, 0), straight=True, side="left"):
        assert side in ("left", "right") and .1 < seconds <= 5; w = self._w; z = w.pose(); X = np.array([ahead, left])

        def goal():      # the place stays where it is in the room while I sway
            p = w.pose() - z; c, s = np.cos(p[2]), np.sin(p[2]); r = X - p_in(p, z); return w.low([c * r[0] + s * r[1], -s * r[0] + c * r[1], up])
        def p_in(p, z): c, s = np.cos(z[2]), np.sin(z[2]); return np.array([c * p[0] + s * p[1], -s * p[0] + c * p[1]])
        w.reach(goal, seconds, palm=tuple(palm or ((0, -1, 0) if side == "left" else (0, 1, 0))), fingers=tuple(fingers), straight=straight, fixes=2, side=side); return self.hand(side)
    def joints(self): w = self._w; q = w.encoders(); return {n: [round(float(q[i]), 3), round(float(w.lo[i]), 2), round(float(w.hi[i]), 2)] for i, n in enumerate(NAMES)}
    def move_joints(self, goals, seconds=1.):
        """any of my 29 joints at once; legs only while I stand"""
        w = self._w; n = max(1, int(seconds / DT)); up0, b0 = w.up_goal.copy(), w.bow_goal.copy(); up1, b1 = up0.copy(), b0.copy(); w.hands_.clear()
        for k, v in goals.items():
            i = NAMES.index(k); v = float(np.clip(v, w.lo[i] + .02, w.hi[i] - .02))
            if i >= 12: up1[i - 12] = v
            else: assert not w.walk, "I move single leg joints only while I stand"; b1[i] = v - DEFAULT[i]
        for t in range(1, n + 1): u = t / n; u = u * u * (3 - 2 * u); w.up_goal[:] = up0 + (up1 - up0) * u; w.bow_goal[:] = b0 + (b1 - b0) * u; w.bow_rate = 3.; w.run(DT)
    def bend(self, amount, seconds=3.): w = self._w; w.hands_.clear(); w.bend(float(np.clip(amount, 0, 1)), float(np.clip(seconds, 1.5, 6))); return dict(hand_left=self.hand("left"), hand_right=self.hand("right"))
    def camera(self, which="eyes", step=4): im, P = self._w.see(which); return dict(picture=im[::step, ::step], points=P[::step, ::step].astype(np.float32).round(3))
    def hands(self, left=0., right=0.):
        w = self._w
        for g, v in ((w.ha[:7], left), (w.ha[7:], right)): k = 20. if v > .5 else 2.; w.m.actuator_gainprm[g, 0] = k; w.m.actuator_biasprm[g, 1] = -k
        w.h_goal[:] = np.clip([left, right], -.2, 1)
    def fingers(self, side="left"): w = self._w; q, f = w.fingers(); a = slice(0, 7) if side == "left" else slice(7, 14); return dict(position=q[a].round(2).tolist(), force=f[a].round(2).tolist(), holding=w.holding() if side == "left" else None)
    def step_to(self, ahead=0., left=0., turn_deg=0.): self._w.hands_.clear(); return self._w.step_to(ahead, left, np.radians(turn_deg))
    def arms(self, left=None, right=None): self._w.hands_.clear(); super().arms(left, right)


class Server:
    def __init__(self): self.w = RB.Robot(); self.kind = None; self.n = 0; self.log = open(os.path.join(OUT, "orders.log"), "a"); self.used = False

    def begin(self, kind):
        w = self.w; self.n += 1; self.kind = kind
        if kind == "real":
            if self.used: return "The real world starts only once, and that was already."
            self.used = True; w.reset(REAL, label="REAL WORLD")
        else:
            seed = 500 + self.n; L = W.layout(seed); w.reset(seed, start=None if kind == "ground" else [L["stand"][0] - 1.6, L["stand"][1] + .1 * (self.n % 3 - 1)], label="Practice world %d" % self.n)
        return "I stand in %s. %s" % ("the REAL world" if kind == "real" else "a practice world (a new one, not the real one)", self.look())

    def look(self):
        w = self.w; im = w.see()[0]; dn = w.see("head")[0]; f = os.path.join(ME, "eyes.jpg"); cv2.imwrite(f, im[..., ::-1]); cv2.imwrite(os.path.join(ME, "down.jpg"), dn[..., ::-1]); return "Pictures: eyes.jpg (straight ahead), down.jpg (in front of my belly). I %s." % ("hold a ball in my left hand" if w.holding() else "hold nothing")

    def point(self, u, v):
        w = self.w; P = w.see()[1][max(0, int(v) - 2):int(v) + 3, max(0, int(u) - 2):int(u) + 3].reshape(-1, 3); P = P[np.isfinite(P[:, 0])]; r = w.ray(float(u), float(v))[0]; return ("There: %.2f m ahead, %.2f m left, %.2f m above the floor." % tuple(np.median(P, 0)) if len(P) > 4 else "Too far to measure.") + " Direction: %.1f deg to the left." % np.degrees(np.arctan2(r[1], r[0]))

    def code(self, file):
        w = self.w; old, opened = JB.Body, set(JB.OPEN); JB.Body = Hands; JB.OPEN |= MORE; w.t0 = w.steps; name = os.path.splitext(os.path.basename(file))[0]
        try: err, T = JB.drive(w, ME, "import %s\n%s.run(bot)\n" % (name, name), wall=60)
        finally: JB.Body = old; JB.OPEN.clear(); JB.OPEN |= opened; w.v = np.zeros(3)
        if w.fell: raise RuntimeError("fell")
        w.still(.3); return "\n".join(T[-60:]) + "\n" + ("My code stopped: %s" % err if err else "My code ran to its end.")

    def do(self, a):
        w = self.w; c = a[0] if a else ""
        if c in ("walk", "cross-rough-ground", "bowl") and self.kind and np.abs(w.b13).max() > .05: return "I am bent down. First I stand up: bot.bend(0)."
        if c == "practice" and len(a) > 1 and a[1] in ("ground", "stand"): return self.begin(a[1])
        if c == "real": return self.begin("real")
        if self.kind is None: return "I am nowhere yet: ./body practice ground, ./body practice stand, or ./body real"
        if w.fell: return "I lie on the ground. I cannot get up." + ("" if self.kind == "real" else " Start another practice.")
        if c == "look": return self.look()
        if c == "point": return self.point(a[1], a[2])
        if c == "walk": return w.step_to(float(a[1]), float(a[2]), np.radians(float(a[3]) if len(a) > 3 else 0))
        if c == "cross-rough-ground": return w.cross()
        if c == "bowl": return w.bowl()
        if c == "run": return self.code(a[1])
        return "I do not know '%s'. See SKILLS.md" % c

    def referee(self):
        w = self.w; m, d = w.m, w.d; down = [i for i in range(3) if d.xmat[m.body("stump_%d" % i).id][8] < .8]; return dict(kind=self.kind, seed=int(w.seed), fell=bool(w.fell), stumps_down=len(down), robot=np.round(d.xpos[w.pel], 2).tolist(), balls={n: np.round(d.xpos[m.body(n).id], 2).tolist() for n in W.BALLS}, robot_time=round(w.steps * DT, 1))

    def loop(self):
        if os.path.exists(SOCK): os.remove(SOCK)
        s = socket.socket(socket.AF_UNIX); s.bind(SOCK); s.listen(1); print("ready", flush=True)
        while True:
            c, _ = s.accept(); a = json.loads(c.recv(65536).decode()); t = time.time()
            try: r = self.do(a)
            except RuntimeError as x: r = "I FELL. I cannot get up." if self.w.fell else "Stopped: %s" % x
            except Exception as x: traceback.print_exc(); r = "Something in my body went wrong: %s: %s" % (type(x).__name__, x)
            if self.kind and a[:1] and a[0] in ("walk", "cross-rough-ground", "bowl", "run") and not self.w.fell: r += "\n" + self.look()
            if self.kind: self.log.write(json.dumps(dict(order=a, answer=r[-1500:], at=round(t, 1), wall=round(time.time() - t, 1), referee=self.referee())) + "\n"); self.log.flush(); np.savez_compressed(os.path.join(OUT, "%s_%d.npz" % (self.kind, self.n)), q=np.array(self.w.reel), seed=self.w.seed)
            try: c.sendall(r.encode()); c.close()
            except OSError: pass


if __name__ == "__main__": Server().loop()
