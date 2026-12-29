"""The G1 in open ground: the simulator side (Explorer), what a skill may sense and do (Body), and the closed process the skill runs in (run).
The frozen balance controller (GEAR-SONIC) stays underneath; everything above it is decided by the parts' own code."""
import os, sys, json, time, pickle, socket, subprocess, threading, numpy as np, mujoco
from multiprocessing.connection import Connection
from . import SANDBOX, ROOT, world as W
from teach.pm_tracker import DEFAULT, DT
from teach.rax_pick.env import PickEnv, JOINTS
from teach.restack.worker import Worker, AHEAD, wrap
from teach.restack import gait as GG
from teach.live.publish import Live
from homes.fast import clock as CL
FRONT = os.path.join(SANDBOX, "teach", "restack", "explore", "workspace", "front.py")
AH, LE, C = np.arange(.0, 3.21, .05), np.arange(-1.3, 1.301, .05), .05      # the ground map: metres ahead, metres to the left


class Steps(GG.Gait):
    """the same walk, but lift, pace, crouch and the height of the ground under each foot can be told"""
    def reset(self): super().reset(); self.lift, self.period, self.low = .09, 1.1, 0.; self.jog = self.jog_goal = 0.; self.want = np.zeros(2); self.at = np.zeros(2); self.pel = 0.; self.old = np.zeros(2); self.air = [False, False]
    def tick(self, v, walk=True):
        g = self.jog = float(np.clip(1. if self.v[0] > .8 else self.jog_goal, self.jog - DT, self.jog + DT)); per, S, lift = (1 - g) * self.period + g * .66, (1 - g) * GG.SWING + g * .62, (1 - g) * self.lift + g * .16      # 0 walk .. 1 run: both feet leave the ground
        self.v += np.clip(np.asarray(v, float) - self.v, -.02, .02); self.amp = float(np.clip(self.amp + (.04 if walk else -.04), 0, 1)); self.ph = 0. if self.amp == 0 else (self.ph + DT / per) % 1.; self.pel += np.clip(self.at.mean() - self.low - self.pel, -.15 * DT, .15 * DT)
        for k, side in enumerate(GG.LEG):
            f = (self.ph + .5 * k) % 1.; T = per * (1 - S)
            if f < S and self.amp > 0:
                if not self.air[k]: self.air[k] = True; self.old[k] = self.at[k]
                aim = self.at[1 - k] + self.want[k]      # measured from the foot I stand on
                a = f / S; e = 10 * a ** 3 - 15 * a ** 4 + 6 * a ** 5; s = -.5 + e; self.at[k] = self.old[k] + (aim - self.old[k]) * min(1., 1.6 * e); z = lift * np.sin(np.pi * a) ** 2
            else: self.air[k] = False; s = .5 - (f - S) / (1 - S); z = g * .03 * np.sin(np.pi * (f - S) / (1 - S))
            yaw = self.v[2] * T * s; c, n = np.cos(yaw), np.sin(yaw); p = self.p0[side]; self.leg(side, np.array([c * p[0] - n * p[1] + self.v[0] * T * s, n * p[0] + c * p[1] + self.v[1] * T * s, p[2] + self.amp * (z + g * .05) + self.at[k] - self.pel]), yaw)
        return self.q.copy()


class Explorer(Worker):
    def __init__(self): PickEnv.__init__(self, 0, W.build()); self.gait = Steps(self); self.eye = mujoco.Renderer(self.m, 240, 320); self.eyez = mujoco.Renderer(self.m, 240, 320); self.eyez.enable_depth_rendering()

    def reset(self, seed, label="", limit_s=90, publish=True, hard=1., shake=0):
        m, d = self.m, self.d; self.rng = np.random.default_rng([seed, 2, shake]); mujoco.mj_resetData(m, d); self._sonic_reset(); self.L = W.layout(seed, hard); h, t = W.dress(m, d.qpos, self.L)
        for r in (self.rgb, self.dep, self.eye, self.eyez):
            r._gl_context.make_current() if r._gl_context else None; mujoco.mjr_uploadHField(m, r._mjr_context, h); mujoco.mjr_uploadTexture(m, r._mjr_context, t)
        self.b13 = np.zeros(13); self.bow_goal = np.zeros(13); self.bow_rate = .8; d.qpos[3] = 1.; d.qpos[self.qa] = DEFAULT; mujoco.mj_kinematics(m, d); d.qpos[2] += .005 - min(d.geom_xpos[g, 2] - m.geom_size[g, 0] for g in self.feet); mujoco.mj_forward(m, d)
        self.q_cmd = DEFAULT.copy(); self.gait.reset(); self.steps = 0; self.limit = int(limit_s / DT) + 50; self.fell = False; self.lean = 0.; self.imu_bias = np.radians(self.rng.normal(0, .3, 3)); self.up = DEFAULT[12:].copy(); self.up_goal = self.up.copy(); self.up_rate = 2.; self.h = np.zeros(2); self.h_goal = np.zeros(2); self.v = np.zeros(3); self.walk = False; self.yaw = 0.
        self.off = np.zeros(3); self.gone = None; self.scale = self.rng.normal(0, .012); self.path = []; self.log = []; self.live = Live("journey", label, m.nq, seed=int(seed), hard=float(hard)) if publish else None; self.Q = [np.concatenate([DEFAULT, [0, 0, 0, 0]])] * (AHEAD + 1); self.run(1.); self.t0 = self.steps

    def place(self):
        """where I think I am: counted steps and turns, so it drifts (about 1 to 2 % of the way, 0.3 deg per metre) and trembles 1 cm"""
        q = self.d.qpos; y = np.arctan2(2 * (q[3] * q[6] + q[4] * q[5]), 1 - 2 * (q[5] ** 2 + q[6] ** 2)); p = q[:2].copy()
        if self.gone is not None and self.steps != self.gone[1]: s = p - self.gone[0]; l = np.hypot(*s); self.off += [*(self.scale * s), self.rng.normal(0, .005) * np.sqrt(l)]
        self.gone = (p, self.steps); return np.array([*(p + self.off[:2] + self.rng.normal(0, .01, 2)), y + self.off[2] + self.rng.normal(0, .008)])

    def tick(self):
        super().tick(); d = self.d
        x, y, z = d.xpos[self.pel]; self.fell = bool(z - W.height(self.L["base"], x, y) < .45 or self.tilt() > 60)      # measured from the ground here, not from the start
        if d.warning[mujoco.mjtWarning.mjWARN_BADQACC].number or d.warning[mujoco.mjtWarning.mjWARN_BADQVEL].number or d.warning[mujoco.mjtWarning.mjWARN_BADQPOS].number: raise AssertionError("the physics blew up: this run does not count")
        if self.steps % 5 == 0:
            P = d.xpos[self.pel]; self.path.append([round(self.steps * DT, 2), *np.round(P, 3).tolist(), round(self.tilt(), 1)]); F = self.touch()
            if F: self.log.append((self.steps, F))

    def touch(self):
        """for the referee only: what my feet and body really touch"""
        out = []; m, d = self.m, self.d; root = m.body_rootid[self.pel]; g0 = m.geom("ground").id
        for c in d.contact[:d.ncon]:
            for a, b in ((c.geom1, c.geom2), (c.geom2, c.geom1)):
                if m.body_rootid[m.geom_bodyid[a]] != root or m.body_rootid[m.geom_bodyid[b]] == root: continue
                n = m.body(m.geom_bodyid[a]).name; x, y, z = c.pos; what = m.body(m.geom_bodyid[b]).name if b != g0 else "hole" if any(np.hypot(x - h[0], y - h[1]) < h[2] * 1.15 for h in self.L["holes"]) and z - W.height(self.L["base"], x, y) < -.06 else "rock" if any(np.hypot(x - r[0], y - r[1]) < r[2] * 1.05 for r in self.L["rocks"]) and z - W.height(self.L["base"], x, y) > .04 else "ground"; out.append((n, "loose stone" if what.startswith("stone") else "pole" if what == "table" else what))
        return sorted(set(out))


class Body:
    """what the code of the parts can sense and do.  Lengths in metres, angles in radians unless a name says deg; my own frame: ahead, left, up"""
    def __init__(self, w): self._w = w; self._shots = {}; self.end = None
    def _t(self): return (self._w.steps - self._w.t0) * DT
    def where(self): p = self._w.place(); return dict(x=round(float(p[0]), 3), y=round(float(p[1]), 3), heading=round(float(wrap(p[2])), 3), seconds=round(self._t(), 2))
    def feel(self):
        w = self._w; q = w.quat(); R = np.zeros(9); mujoco.mju_quat2Mat(R, q); R = R.reshape(3, 3); g = R.T @ [0, 0, -1]; w3 = w.d.qvel[3:6] + w.rng.normal(0, .02, 3); k = w.d.qfrc_actuator[w.va] + w.rng.normal(0, .5, 29)
        return dict(lean_ahead_deg=round(float(np.degrees(np.arctan2(g[0], -g[2]))), 1), lean_left_deg=round(float(np.degrees(np.arctan2(g[1], -g[2]))), 1), falling_ahead_deg_s=round(float(np.degrees(w3[1])), 1), falling_left_deg_s=round(float(-np.degrees(w3[0])), 1), turning=round(float(w3[2]), 3), knee_left=round(float(k[3]), 1), knee_right=round(float(k[9]), 1), ankle_left=round(float(k[4]), 1), ankle_right=round(float(k[10]), 1), foot_in_air="left" if w.gait.air[0] else "right" if w.gait.air[1] else "none")
    def _depth(self, rgb, dep, cam):
        w = self._w; im = None
        if rgb is not None: rgb.update_scene(w.d, cam); im = rgb.render().copy()
        dep.update_scene(w.d, cam); z = dep.render().astype(float); z = z + w.rng.normal(0, 1, z.shape) * (.001 + .002 * z * z); z[(z < .15) | (z > 5) | (w.rng.random(z.shape) < .01)] = np.nan
        h, l = z.shape; i = w.m.camera(cam).id; f = .5 * h / np.tan(np.radians(w.m.cam_fovy[i]) / 2); v, u = np.mgrid[0:h, 0:l]; X = np.stack([(u - l / 2 + .5) / f * z, -(v - h / 2 + .5) / f * z, -z], -1); q = w.encoders(); k = w._fk(q); R0 = k.cam_xmat[i].reshape(3, 3); B = np.zeros(9); mujoco.mju_quat2Mat(B, w.quat()); B = B.reshape(3, 3); y = np.arctan2(B[1, 0], B[0, 0]); c, s = np.cos(-y), np.sin(-y); B = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ B      # level, looking where I face
        F = np.array([B @ k.geom_xpos[g] for g in w.feet]); fl = F[:, 2].min() - .005; return im, (X @ R0.T + k.cam_xpos[i]) @ B.T - [0, 0, fl]
    def look(self):
        """my two cameras: ground map around me, picture ahead, and for every pixel of it where it is"""
        w = self._w; im, P = self._depth(w.eye, w.eyez, "eyes"); _, N = self._depth(None, w.dep, "head"); A = np.concatenate([P.reshape(-1, 3), N[::2, ::2].reshape(-1, 3)]); A = A[np.isfinite(A[:, 0]) & (A[:, 2] < .9) & (A[:, 2] > -.8)]; i, j = np.round(A[:, 0] / C).astype(int), np.round((A[:, 1] - LE[0]) / C).astype(int); k = (i >= 0) & (i < len(AH)) & (j >= 0) & (j < len(LE)); i, j, z = i[k], j[k], A[k, 2]
        n = len(AH) * len(LE); c = i * len(LE) + j; o = np.lexsort((z, c)); c, z = c[o], z[o]; M = np.full(n, np.nan); lo, hi = np.full(n, np.nan), np.full(n, np.nan); u, s = np.unique(c, return_index=True); e = np.r_[s[1:], len(c)]
        for a, b, g in zip(s, e, u):
            if b - a >= 3: M[g], lo[g], hi[g] = z[a + (b - a) // 2], z[a + (b - a) // 20], z[b - 1 - (b - a) // 20]
        S = (len(AH), len(LE)); me = w.place(); return dict(ground=M.reshape(S).round(3), lowest=lo.reshape(S).round(3), highest=hi.reshape(S).round(3), ahead=AH.round(3), left=LE.round(3), picture=im, points=P.round(3), me=[round(float(me[0]), 3), round(float(me[1]), 3), round(float(wrap(me[2])), 3)], seconds=round(self._t(), 2))
    def walk(self, forward=0., left=0., turn=0.): self._w.walk = True; self._w.v = np.array([np.clip(forward, -.4, .7 + 1.8 * self._w.gait.jog), np.clip(left, -.3, .3), np.clip(turn, -.7, .7)], float)
    def stand(self): self._w.v = np.zeros(3); self._w.run(.3); self._w.walk = False
    def steps(self, lift=None, period=None, crouch=None, run=None):
        g = self._w.gait
        if run is not None: g.jog_goal = float(np.clip(run, 0, 1))
        if lift is not None: g.lift = float(np.clip(lift, .03, .18))
        if period is not None: g.period = float(np.clip(period, .8, 1.8))
        if crouch is not None: g.low = float(np.clip(crouch, 0, .12))
    def foot_height(self, left=0., right=0.): self._w.gait.want[:] = np.clip([left, right], -.15, .15)
    def arms(self, left=None, right=None):
        w = self._w
        for v, a, j in ((left, 3, 15), (right, 10, 22)):
            if v is not None: v = np.asarray(v, float); assert v.shape == (7,), "seven joint angles"; w.up_goal[a:a + 7] = np.clip(v, w.lo[j:j + 7] + .02, w.hi[j:j + 7] - .02)
    def waist(self, turn=0., side=0., bend=0.): self._w.up_goal[:3] = np.clip([turn, side, bend], [-.8, -.25, -.25], [.8, .25, .35])
    def hands(self, left=0., right=0.): self._w.h_goal[:] = np.clip([left, right], 0, 1)
    def wait(self, seconds=.1): self._w.run(float(np.clip(seconds, DT, 2.)))
    def note(self, text): pass


OPEN = set("where feel look walk stand steps foot_height arms waist hands wait note".split())
PROFILE = '(version 1)(allow default)(deny network*)(deny process-fork)(deny signal (target others))(deny file-write*)(deny file-read-data (subpath "/Users") (subpath "/private/tmp") (subpath "/private/var/folders"))(allow file-read-data (subpath "%s") (subpath "%s") (subpath "%s") (literal "%s"))(allow file-write* (literal "/dev/null"))'


def short(v): return "[%d x %d]" % v.shape[:2] if isinstance(v, np.ndarray) and v.ndim > 1 else ("{" + ", ".join("%s: %s" % (k, short(x)) for k, x in v.items() if not (isinstance(x, np.ndarray) and x.ndim > 1))[:230] + "}") if isinstance(v, dict) else str(np.round(v, 2).tolist())[:120] if isinstance(v, (list, np.ndarray)) and len(v) and not isinstance(v[0], (dict, str, list)) else ("%.3g" % v if isinstance(v, float) else str(v)[:120])


class Busy(Exception):
    """the computer's fault, not the robot's: this run does not count"""


LIMIT = dict(once=20, sleep=30, asleep=60, still=120, busy=600, memory=3e9, calls=200000)      # seconds, bytes, calls: see drive


def drive(w, folder, code, memory=None, wall=150, say=None, extra=None, book=None):
    """run the code in a closed process: no files but its own folder, no network, no simulator.  Returns (error, trace).  book: writes down every call and its answer, or answers from an earlier record (homes/practice.py).
    It always ends: 20 s of computing or 30 s of sleep in one go, `wall` s of computing in all, 60 s of sleep in all, 120 s of computing without the body moving on, 3 GB of memory, 200000 calls.  Waiting for a free core never counts"""
    a, b = socket.socketpair(); py = os.path.join(SANDBOX, ".venv"); P = [os.path.realpath(p) for p in (py, sys.base_prefix, folder, FRONT)]; bot = Body(w); T = []; work = awake = slept = 0.; tail = bytearray()
    p = subprocess.Popen(["/usr/bin/sandbox-exec", "-p", PROFILE % tuple(P), os.path.join(py, "bin", "python"), "-B", "-s", "-P", P[3], str(b.fileno()), P[2]], pass_fds=[b.fileno()], cwd="/", env={"PATH": "/usr/bin:/bin", "HOME": "/var/empty", "OMP_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1", "PYTHONHASHSEED": "0"}, stdin=subprocess.DEVNULL, stderr=subprocess.PIPE); b.close(); c = Connection(a.detach())      # hash seed: the order of sets is the same every time

    def drain():      # a full pipe would stop the code
        for x in iter(lambda: p.stderr.read1(65536), b""): tail.extend(x); del tail[:-4000]
    listen = threading.Thread(target=drain, daemon=True); listen.start(); calls = 0; mark = (w.steps, 0., time.process_time())
    try:
        c.send_bytes(pickle.dumps(memory or {})); c.send_bytes(pickle.dumps(dict(code=code)))
        while True:
            t1 = time.monotonic(); s = None; wait = .05
            while True:
                ok = c.poll(wait); s = CL.state(p.pid) or s; real = time.monotonic() - t1
                if ok or p.poll() is not None: break
                wait = .5
                if s is None: continue
                if s.memory > LIMIT["memory"]: return "my code used more than %.3g GB of memory" % (LIMIT["memory"] / 1e9), T
                if s.work - work > LIMIT["once"]: return "my code thought for more than %d s in one go" % LIMIT["once"], T
                if real - (s.awake - awake) > LIMIT["sleep"]: return "my code slept for %d s in one go" % LIMIT["sleep"], T
                if real > LIMIT["busy"]: raise Busy("the computer was too busy: my code got %.1f s of computing in %d s" % (s.work - work, real))
            if s is not None: slept += max(0., real - (s.awake - awake)) if wait > .1 else 0.; work, awake = s.work, s.awake
            # (short answers do not count as sleep: on a busy computer that would be my own waiting for a core)
            w.think = work      # only the time my code really works counts, not the simulator's and not waiting for a free core
            if w.steps != mark[0]: mark = (w.steps, work, time.process_time())
            if work > wall: return "my code thought too long (%.0f s in all)" % work, T
            if slept > LIMIT["asleep"]: return "my code slept too long (%.0f s in all)" % slept, T
            if work - mark[1] + time.process_time() - mark[2] > LIMIT["still"]: return "my code computed and asked for %d s without my body moving on" % LIMIT["still"], T
            if calls > LIMIT["calls"]: return "my code made more than %d calls" % LIMIT["calls"], T
            try: q = json.loads(c.recv_bytes())
            except (EOFError, OSError):
                p.wait(timeout=20); listen.join(2)
                if p.returncode == -9: raise Busy("something outside killed the process of my code")
                return "the code process ended: " + tail.decode(errors="replace")[-600:], T
            if "done" in q:
                if book: book.said = q["done"]["text"]
                return q["done"]["error"], T
            calls += 1; t = "%6.1f s" % (book.time(bot) if book else bot._t())
            try:
                if q["f"] not in OPEN: raise ValueError("there is no %s in my body" % q["f"])
                if q["f"] == "note": T.append("%s  NOTE %s" % (t, str(q["a"][0])[:400])); say and say(str(q["a"][0])[:300]); book and book.note(bot, str(q["a"][0])); r = None
                else:
                    r = book.call(bot, q["f"], q["a"], q["k"]) if book else getattr(bot, q["f"])(*q["a"], **q["k"])
                    if q["f"] not in ("wait",): T.append("%s  %s(%s)%s" % (t, q["f"], ", ".join([short(v) for v in q["a"]] + ["%s=%s" % (k, short(v)) for k, v in q["k"].items()]), "" if r is None else " -> " + (short(dict(me=r["me"], seen="%d %% of the map" % (100 * np.isfinite(r["ground"]).mean()))) if q["f"] == "look" else short(r))))
                m = dict(r=r, shots={}, mem=None)
            except RuntimeError as x: T.append("%s  STOPPED: %s" % (t, x)); m = dict(stop=str(x))
            except Exception as x: m = dict(err="%s: %s" % (type(x).__name__, str(x)[:200])); T.append("%s  %s REFUSED: %s" % (t, q["f"], m["err"]))
            try: c.send_bytes(pickle.dumps(m))
            except OSError: pass      # it is gone: the next round says why
    finally:
        c.close()
        if p.poll() is None: p.kill()
        p.wait(); listen.join(2); p.stderr.close()


def verdict(w, error):
    """the referee, from the true physics"""
    P = np.array([p[1:3] for p in w.path]); g = w.L["goal"]; far = float(np.hypot(*(w.d.xpos[w.pel][:2] - g))); start = float(np.hypot(*g)); best = float(np.hypot(*(P - g).T).min()); t = (w.steps - w.t0) * DT; near = [x for s, F in w.log if s > w.steps - 100 for x in F]
    foot = [n.split("_")[0] + " foot in a hole" if o == "hole" else n.split("_")[0] + " foot on a %s" % o for n, o in near if "ankle" in n and o in ("hole", "rock", "loose stone")]; body = sorted({"%s against a %s" % (n.replace("_link", "").replace("_", " "), o) for n, o in near if "ankle" not in n and o in ("rock", "hole", "pole")}); before = [k for k in dict.fromkeys(foot)]
    allw = [x for _, F in w.log for x in F]; count = {o: sum(1 for n, x in allw if "ankle" in n and x == o) for o in ("hole", "rock", "loose stone")}; ok = far < .7 and not w.fell and abs(w.tilt()) < 20
    return dict(right=bool(ok), why="right" if ok else "fell" if w.fell else "code error" if error and not error.startswith("stopped") else "not there", left=round(far, 2), start=round(start, 2), done=round(100 * max(0., 1 - best / start)), seconds=round(t, 1), fell_at=np.round(w.d.xpos[w.pel][:2], 2).tolist() if w.fell else None, last_touches=before[:4] + body[:4], foot_ticks=count, thinking=round(getattr(w, "think", 0.), 1), most_lean=round(max(p[4] for p in w.path)), error=error)
