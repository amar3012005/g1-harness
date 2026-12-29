"""One world for the live window, in a process of its own: builds it, hands out its shapes and works out where every body is for each published row.
Started by server.py, which speaks to it through a pipe.  Reads only.  If it dies, the window starts another one."""
import hashlib, io, json, os, struct, sys, time
pipe = os.fdopen(os.dup(1), "wb"); os.dup2(2, 1)      # whatever a library prints must not get into the answers
import cv2, mujoco, numpy as np
from homes import sight, world as W, table  # noqa: F401  (imported early so that a waiting worker is quick)
try: from homes.bench import scene, referee  # noqa: F401
except Exception: pass
G = mujoco.mjtGeom


class World:
    def __init__(self, name):
        self.name = name; m = self.m = W.build(name); m.opt.enableflags = 0; d = self.d = mujoco.MjData(m); mujoco.mj_kinematics(m, d); self.mesh = {}; self.tex = {}; self.ids = {}; self.gaze = {}
        robot = {m.body("pelvis").id}
        for b in range(1, m.nbody):
            if m.body_parentid[b] in robot: robot.add(b)
        show = [g for g in range(m.ngeom) if m.geom_group[g] < 3 and self.look(g)[0][3] > 0 and not (d.geom_xpos[g][2] < -2.5 and m.geom_bodyid[g] not in robot)]
        self.dyn = [b for b in sorted({int(m.geom_bodyid[g]) for g in show} | {m.body("pelvis").id, m.body("torso_link").id}) if m.body_weldid[b]]; at = {b: i for i, b in enumerate(self.dyn)}; L = []
        for g in show:
            b = int(m.geom_bodyid[g]); rgba, mat = self.look(g); t = int(m.geom_type[g]); q = np.zeros(4)
            if b in at: p, q = m.geom_pos[g], m.geom_quat[g]
            else: p = d.geom_xpos[g]; mujoco.mju_mat2Quat(q, d.geom_xmat[g])
            o = dict(b=at.get(b, -1), t=t, s=self.r(m.geom_size[g]), p=self.r(p), q=self.r(q), c=self.r(rgba), robot=b in robot, u=int(m.body_rootid[b]))
            if t == G.mjGEOM_MESH: o["mesh"], uv = self.shape(int(m.geom_dataid[g]))
            else: uv = t in (G.mjGEOM_PLANE, G.mjGEOM_BOX)
            if mat >= 0:
                o.update(rough=float(1 - min(.9, m.mat_shininess[mat])), spec=float(m.mat_specular[mat]), glow=float(m.mat_emission[mat])); x = int(m.mat_texid[mat][1])
                if x >= 0:
                    k, mean = self.picture(x)
                    if uv and m.tex_type[x] == 0: o.update(tex=k, rep=self.r(m.mat_texrepeat[mat]), uniform=bool(m.mat_texuniform[mat]))
                    else: o["c"] = self.r([*(np.array(rgba[:3]) * mean), rgba[3]])
            L.append(o)
        name_of = lambda b: m.body(b).name; hand = [i for i, b in enumerate(self.dyn) if name_of(b) in ("left_wrist_yaw_link", "right_wrist_yaw_link")]
        self.info = dict(world=name, goal=W.WORLDS[name][1], nq=int(m.nq), n=len(self.dyn), geoms=L, pelvis=at[m.body("pelvis").id], torso=at[m.body("torso_link").id], hands=hand, room=not name.startswith("table-"))

    @staticmethod
    def r(v): return [round(float(x), 5) for x in v]

    def look(self, g):
        m = self.m; c = m.geom_rgba[g]; k = int(m.geom_matid[g]); return (m.mat_rgba[k] if k >= 0 and np.allclose(c, [.5, .5, .5, 1]) else c), k

    def shape(self, i):
        if i in self.ids: return self.ids[i]
        m = self.m; v0, f0, nf = m.mesh_vertadr[i], m.mesh_faceadr[i], m.mesh_facenum[i]; V = m.mesh_vert[v0:v0 + m.mesh_vertnum[i]]; F = m.mesh_face[f0:f0 + nf].ravel().astype(np.int64); N = m.mesh_normal[m.mesh_normaladr[i]:m.mesh_normaladr[i] + m.mesh_normalnum[i]]; FN = m.mesh_facenormal[f0:f0 + nf].ravel().astype(np.int64); a = m.mesh_texcoordadr[i]; uv = a >= 0
        T = m.mesh_texcoord[a:a + m.mesh_texcoordnum[i]] if uv else np.zeros((1, 2)); FT = m.mesh_facetexcoord[f0:f0 + nf].ravel().astype(np.int64) if uv else np.zeros_like(F)
        key = (F * len(N) + FN) * len(T) + FT; _, first, back = np.unique(key, return_index=True, return_inverse=True); n = len(first)
        b = struct.pack("<3I", n, len(back), int(uv)) + V[F[first]].astype("<f4").tobytes() + N[FN[first]].astype("<f4").tobytes() + (T[FT[first]].astype("<f4").tobytes() if uv else b"") + back.astype("<u4").tobytes(); k = hashlib.sha1(b).hexdigest()[:16]; self.mesh[k] = b; self.ids[i] = k, bool(uv); return self.ids[i]

    def picture(self, x):
        if ("t", x) in self.ids: return self.ids["t", x]
        m = self.m; h, w, c, a = int(m.tex_height[x]), int(m.tex_width[x]), int(m.tex_nchannel[x]), int(m.tex_adr[x]); im = m.tex_data[a:a + h * w * c].reshape(h, w, c)
        if m.tex_type[x]: im = im[:w]
        mean = im[..., :3].reshape(-1, im[..., :3].shape[-1]).mean(0) / 255; mean = np.resize(mean, 3); im = im[..., 0] if c < 3 else cv2.cvtColor(im, cv2.COLOR_RGB2BGR if c == 3 else cv2.COLOR_RGBA2BGRA); s = 1024 / max(h, w)
        if s < 1: im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        clear = c == 4 and im[..., 3].min() < 250; b = cv2.imencode(*((".png", im) if clear else (".jpg", im[..., :3] if c == 4 else im, [1, 90])))[1].tobytes(); k = hashlib.sha1(b).hexdigest()[:16] + (".png" if clear else ".jpg"); self.tex[k] = b; self.ids["t", x] = k, mean; return self.ids["t", x]

    def eye(self, run, t, newest, started):
        """which eye the robot looked through at that moment, if it still is on record"""
        try:
            if newest and os.path.getmtime(sight.FILE) > started: self.gaze[run] = json.load(open(sight.FILE))
        except (OSError, ValueError): pass
        x = [x for x in self.gaze.get(run, []) if x[0] <= t + .05]; return (x[-1][1], x[-1][2:]) if x and x[-1][1] != "around" else ("eyes", None)

    def frames(self, f, start, most, newest):
        """rows of a run: time, held, fell, success, eye (place, direction, angle of view), then place and direction of every moving body"""
        m, d = self.m, self.d; w = 4 * (4 + m.nq); run = os.path.basename(f); started = int(run.split("_")[0]) / 1000
        with open(f, "rb") as h: h.seek(start * w); b = h.read(most * w)
        R = np.frombuffer(b[:len(b) // w * w], "<f4").reshape(-1, 4 + m.nq); O = np.zeros((len(R), 12 + 7 * len(self.dyn)), "<f4"); q = np.zeros(4); E = self.eye(run, R[-1][0], newest, started) if len(R) else None; g = m.camera("gaze").id
        for i, r in enumerate(R):
            cam, a = self.eye(run, r[0], False, started) if run in self.gaze else E
            if a and cam == "gaze": m.cam_quat[g] = sight.quat(*a)
            d.qpos[:] = r[4:]; mujoco.mj_kinematics(m, d); mujoco.mj_camlight(m, d); c = m.camera(cam).id; mujoco.mju_mat2Quat(q, d.cam_xmat[c]); O[i, :4] = r[:4]; O[i, 4:7] = d.cam_xpos[c]; O[i, 7:11] = q; O[i, 11] = m.cam_fovy[c]; O[i, 12:] = np.concatenate([d.xpos[self.dyn], d.xquat[self.dyn]], 1).ravel()
        return struct.pack("<2I", len(R), O.shape[1]) + O.tobytes()


def main():
    w = None
    for line in sys.stdin:
        try:
            j = json.loads(line); do = j["do"]
            if do == "open": t = time.time(); w = World(j["world"]); print("world %s ready in %.1f s" % (j["world"], time.time() - t), flush=True); b = json.dumps(w.info).encode()
            elif do == "mesh": b = b"".join(struct.pack("<I", len(w.mesh[k])) + w.mesh[k] for k in j["keys"])
            elif do == "tex": b = w.tex[j["key"]]
            elif do == "frames": b = w.frames(j["file"], j["start"], j["most"], j["newest"])
            else: b = b"ready"
            pipe.write(struct.pack("<BI", 1, len(b)) + b)
        except Exception as x: b = ("%s: %s" % (type(x).__name__, x)).encode()[:500]; pipe.write(struct.pack("<BI", 0, len(b)) + b)
        pipe.flush()


if __name__ == "__main__": main()
