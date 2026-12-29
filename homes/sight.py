"""My eyes.  Only the camera I ask for takes a picture.
eyes: straight ahead.  head: steeply down (the G1's own).  gaze: on a small turning mount at my forehead, like a neck (the real G1 has no neck joint: it would be an add-on).  chest: low, in front, for hands and table.  back: behind my head.  around: all round, stitched from four pictures."""
import json, os, numpy as np, mujoco
D = np.radians; FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "gaze.json")
MORE = {"gaze": ([.095, 0, .47], 60.), "chest": ([.135, 0, .22], 90.), "back": ([-.11, 0, .45], 90.), "around": ([.0, 0, .60], 100.)}
TURN, DOWN, SPEED = 150., (-35., 80.), 240.      # deg, deg, deg per second


def quat(turn, down):
    """camera turned to the left and tilted down, in degrees, seen from my chest"""
    t, p = D(turn), D(down); x = np.array([np.sin(t), -np.cos(t), 0]); f = np.array([np.cos(t) * np.cos(p), np.sin(t) * np.cos(p), -np.sin(p)]); q = np.zeros(4); mujoco.mju_mat2Quat(q, np.stack([x, np.cross(x, f), -f], 1).ravel()); return q


START = {"gaze": (0, 20), "chest": (0, 35), "back": (180, 15), "around": (0, 0)}


def add(torso):
    for n, (at, fov) in MORE.items(): torso.add_camera(name=n, pos=at, quat=quat(*START[n]), fovy=fov)


class Gaze:
    def __init__(self, w): self.w = w; self.now = np.array(START["gaze"], float); self.goal = self.now.copy(); self.spot = None; self.log = []; self.put("gaze", *self.now); [self.put(n, *START[n]) for n in ("chest", "back", "around")]

    def put(self, cam, turn, down):
        q = quat(turn, down)
        for m in (self.w.m, self.w.kin.m): m.cam_quat[m.camera(cam).id] = q
        mujoco.mj_camlight(self.w.m, self.w.d)

    def aim(self, p):
        """angles from my forehead to a point [ahead, left, up from the floor] in my level frame"""
        w = self.w; k = w._fk(w.encoders()); q = w.quat(); B = np.zeros(9); mujoco.mju_quat2Mat(B, q); B = B.reshape(3, 3); y = np.arctan2(B[1, 0], B[0, 0]); c, s = np.cos(-y), np.sin(-y); B = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ B; fl = min((B @ k.geom_xpos[g])[2] for g in w.feet) - .005; T = w.m.body("torso_link").id; R = B @ k.xmat[T].reshape(3, 3); at = B @ k.cam_xpos[w.m.camera("gaze").id] - [0, 0, fl]; v = R.T @ (np.asarray(p, float) - at)
        return np.degrees([np.arctan2(v[1], v[0]), np.arctan2(-v[2], np.hypot(v[0], v[1]))])

    def limit(self, a): return np.array([np.clip(a[0], -TURN, TURN), np.clip(a[1], *DOWN)])

    def stay(self, p): e = self.w.place(); c, s = np.cos(e[2]), np.sin(e[2]); self.spot = np.array([e[0] + c * p[0] - s * p[1], e[1] + s * p[0] + c * p[1], p[2]])

    def tick(self):
        if self.spot is not None and self.w.steps % 5 == 0: e = self.w.place(); c, s = np.cos(e[2]), np.sin(e[2]); d = self.spot[:2] - e[:2]; self.goal = self.limit(self.aim([c * d[0] + s * d[1], -s * d[0] + c * d[1], self.spot[2]]))
        d = self.goal - self.now
        if np.abs(d).max() > .05: self.now += np.clip(d, -SPEED * .02, SPEED * .02); self.put("gaze", *self.now)

    def used(self, cam):
        """for the live window: which eye I look through"""
        if self.w.live is None or (self.log and self.log[-1][1] == cam and np.abs(np.array(self.log[-1][2:]) - self.now).max() < 2): return
        self.log.append([self.w.steps * .02, cam, *map(float, self.now)]); t = FILE + ".%d.new" % os.getpid(); json.dump(self.log, open(t, "w")); os.replace(t, FILE)


def around(w):
    """180 rows x 720 columns: straight ahead in the middle, my left on the left, my back at both ends; 40 deg down to 35 deg up"""
    from journey import body as JB
    az, el = np.meshgrid(D(180 - (np.arange(720) + .5) / 2), D(35 - (np.arange(180) + .5) * 75 / 180)); im = np.zeros((180, 720, 3), np.uint8); P = np.full((180, 720, 3), np.nan); v0 = (np.round(az / (np.pi / 2)).astype(int)) % 4; f = 120 / np.tan(D(50))
    for k in range(4):
        w.gaze.put("around", 90 * k, 0); a, b = JB.Body(w)._depth(w.eye, w.eyez, "around"); h = az - k * np.pi / 2; u = np.clip(160 - f * np.tan(np.arctan2(np.sin(h), np.cos(h))), 0, 319).astype(int); v = np.clip(120 - f * np.tan(el) / np.maximum(np.cos(h), .5), 0, 239).astype(int); M = v0 == k; im[M] = a[v[M], u[M]]; P[M] = b[v[M], u[M]]
    w.gaze.put("around", 0, 0); return im, P
