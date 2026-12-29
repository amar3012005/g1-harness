"""One whole moment of a robot: saved, and gone on from exactly, in this process or another one, as if it had never stopped.
save(w) -> bytes;  load(w, bytes) puts it into any homes robot of the same world.  python -m homes.moment proves it.
What a moment holds: everything the robot object carries (steps, balance memory, gait, orders on their way, touch, gaze, random numbers, notes for the referee ...) in one pickle, so that shared things stay shared; all of MuJoCo's data; and every number of both body models that differs from how they were built (motor stiffness, where the eyes point).
A kind of thing it does not know is an error, never left out silently.  The memory of the skill's own code is not in here: see homes/practice.py.
Origin: own; the test that an exact copy is possible at all is rivals/_try/rax/copy_test.py."""
import ctypes, hashlib, io, pickle, zlib, numpy as np, mujoco
PLAIN = ("enc", "dec", "hook", "live", "done")      # belong to the process, hold no memory of the robot


def _fixed(w):
    """what a new robot brings along itself: referred to by name"""
    k = w.kin; F = {"w": w, "m": w.m, "d": w.d, "s": w.s, "kin": k, "kin.m": k.m, "kin.s": k.s} | {n: w.__dict__[n] for n in ("rgb", "dep", "eye", "eyez", "big", "bigz", *PLAIN) if w.__dict__.get(n) is not None}; return F


def _arrays(m):
    return {n: a for n in dir(m) if not n.startswith("_") for a in [getattr(m, n)] if isinstance(a, np.ndarray)}


def built(w):
    """how both models were before the robot moved: robot.py calls this right after building them.  Without the very large arrays (meshes, pictures), which nothing here ever writes"""
    if not hasattr(w.kin, "built"): w.kin.built = [{n: a.copy() for n, a in _arrays(m).items() if a.nbytes < 2e6} for m in (w.m, w.kin.m)]
    return w.kin.built


def changed(w):
    out = []
    for m, B in zip((w.m, w.kin.m), built(w)): out.append({n: a.copy() for n, a in _arrays(m).items() if n in B and a.tobytes() != B[n].tobytes()})
    return out


def big(w): return hashlib.sha1(b"".join(a.tobytes() for m in (w.m, w.kin.m) for n, a in sorted(_arrays(m).items()) if a.nbytes >= 2e6)).hexdigest()


def save(w):
    F = _fixed(w); names = {id(o): n for n, o in F.items()}

    class P(pickle.Pickler):
        def persistent_id(self, o):
            if id(o) in names: return names[id(o)]
            if isinstance(o, (mujoco.MjModel, mujoco.MjData, mujoco.Renderer)): raise TypeError("a moment does not know this %s" % type(o).__name__)
    f = io.BytesIO(); P(f, 5).dump(dict(world=w.name, me={k: v for k, v in w.__dict__.items() if k not in PLAIN}, built=_print(w), models=changed(w), data=Raw(w.m, w.d).read())); return zlib.compress(f.getvalue(), 1)


def _print(w):
    if not hasattr(w.kin, "print"): w.kin.print = hashlib.sha1(b"".join(n.encode() + b.tobytes() for B in built(w) for n, b in sorted(B.items()))).hexdigest()
    return w.kin.print


class Raw:
    """the memory of a mjData: its struct, its main buffer and the used part of its arena (contacts, constraint forces).  MuJoCo's own packed state leaves out what was worked out in the last step, and my touch and eyes read exactly that; its pickle carries the whole model (240 MB).
    Pointers are told from numbers by where they point: into this mjData's own two buffers."""
    def __init__(self, m, d):
        assert m.nplugin == 0, "worlds with plugins are not supported"; at = d._address; n = 1024; q = d.qpos.ctypes.data
        while True:      # the struct ends with the signature of its model; in it stand buffer, arena, qpos (the start of the buffer) one after the other
            W = np.ctypeslib.as_array((ctypes.c_uint64 * n).from_address(at)); i = np.flatnonzero(W == q); e = np.flatnonzero(W == m.signature % 2 ** 64)
            if len(i) and len(e) and e[-1] > i[0]: break
            n += 256
            if n > 400000: raise RuntimeError("this MuJoCo keeps its data in another way than 4.2")
        self.W, j = W[:e[-1] + 1], int(i[-1]); self.buf, self.ar = int(W[j - 2]), int(W[j - 1]); self.nb, self.na = int(d.nbuffer), int(d.narena); self.used = int(d.parena); assert self.buf <= q < self.buf + self.nb and int(d.pstack) == 0, "not between two steps"
        self.inb, self.ina = [(self.W >= b) & (self.W < b + k) for b, k in ((self.buf, self.nb), (self.ar, self.na))]

    def read(self): X = self.W.copy(); X[self.inb] -= np.uint64(self.buf); X[self.ina] -= np.uint64(self.ar); return dict(version=mujoco.__version__, nb=self.nb, na=self.na, words=X, inb=np.packbits(self.inb), ina=np.packbits(self.ina), buffer=ctypes.string_at(self.buf, self.nb), arena=ctypes.string_at(self.ar, self.used))

    def write(self, x):
        n = len(self.W); inb, ina = (np.unpackbits(x[k], count=len(x["words"])).astype(bool) for k in ("inb", "ina"))
        if (x["version"], x["nb"], x["na"], len(x["words"])) != (mujoco.__version__, self.nb, self.na, n) or (inb != self.inb).any(): raise ValueError("this moment is from another world or another MuJoCo")
        X = x["words"].copy(); X[inb] += np.uint64(self.buf); X[ina] += np.uint64(self.ar); ctypes.memmove(self.buf, x["buffer"], self.nb); ctypes.memmove(self.ar, x["arena"], len(x["arena"])); self.W[:] = X


def load(w, b):
    """w goes on from there.  Its label in the live window, its networks and its turn on this computer stay its own"""
    F = _fixed(w); built(w)

    class U(pickle.Unpickler):
        def persistent_load(self, n):
            if n not in F: raise pickle.UnpicklingError("this robot has no " + n)
            return F[n]
    x = U(io.BytesIO(zlib.decompress(b))).load()
    if x["world"] != w.name or x["built"] != _print(w): raise ValueError("this moment belongs to another world: %s, not %s" % (x["world"], w.name))
    for m, B, C, now in zip((w.m, w.kin.m), built(w), x["models"], changed(w)):
        for n in now:
            if n not in C: getattr(m, n)[...] = B[n]
        for n, a in C.items(): getattr(m, n)[...] = a
    Raw(w.m, w.d).write(x["data"]); keep = {k: w.__dict__[k] for k in PLAIN if k in w.__dict__}; w.__dict__.clear(); w.__dict__.update(x["me"]); w.__dict__.update(keep); return w


def look(w):
    """everything that can be compared, as bytes: {name: fingerprint}"""
    h = lambda b: hashlib.sha1(b).hexdigest()[:16]; d = w.d; A = {"d." + n: h(np.ascontiguousarray(a).tobytes()) for n, a in _arrays(d).items()}; c = d.contact; A |= {"contact." + n: h(np.ascontiguousarray(getattr(c, n)).tobytes()) for n in ("geom", "pos", "frame", "dist", "efc_address")}
    for k, m in (("m.", w.m), ("kin.m.", w.kin.m)): A |= {k + n: h(a.tobytes()) for n, a in _arrays(m).items() if a.nbytes < 2e6}
    names = {id(o): n for n, o in _fixed(w).items()}; seen = {}

    def plain(o):
        if id(o) in names: return names[id(o)]
        if o is None or isinstance(o, (bool, int, float, str, np.generic)): return type(o).__name__ + repr(o)
        if id(o) in seen: return "seen"
        seen[id(o)] = o
        if isinstance(o, np.ndarray): return "%s%s%s" % (o.dtype, o.shape, o.tobytes())
        if isinstance(o, np.random.Generator): return repr(o.bit_generator.state)
        if isinstance(o, dict): return "{%s}" % ",".join(repr(k) + plain(v) for k, v in o.items())
        if isinstance(o, (list, tuple)): return "%s[%s]" % (type(o).__name__, ",".join(map(plain, o)))
        return type(o).__name__ + plain(vars(o))
    for k, v in w.__dict__.items():
        if k not in PLAIN: seen.clear(); A["me." + k] = h(plain(v).encode())
    return A


def _orders():
    """what homes/final_versions/with_touch ordered in one whole try, call by call: played again without its code, the robot does the same from wherever it goes on"""
    import os
    from journey import body as JB
    from . import taking as K; L = []

    class Book:
        said = ""
        def time(self, bot): return bot._t()
        def note(self, *_): pass
        def call(self, bot, f, a, k): L.append((f, a, k)); return getattr(bot, f)(*a, **k)
    r = K.one(os.path.join(os.path.dirname(os.path.abspath(__file__)), "final_versions", "with_touch"), "table-apple-61", "Moment: the whole try", book=Book()); return L, r["why"]


def _play(w, L, upto=None, at=()):
    """the orders of L; saves before the calls in `at`"""
    from . import serve as S; bot = S.Hands(w); out = {}; h = hashlib.sha1()
    for i, (f, a, k) in enumerate(L):
        if i in at: out[i] = save(w)
        try: r = getattr(bot, f)(*a, **k)
        except RuntimeError: break
        except Exception as x: r = repr(x)
        out["answers", i] = hashlib.sha1(pickle.dumps(r)).hexdigest()
    return out


def _again(file):
    """in a new process: go on from every moment and see where it ends"""
    from . import robot as R; L, S = pickle.load(open(file, "rb")); w = R.Robot("table-apple-61", label="Moment: going on in a new process", limit_s=60); E = {}
    for i, b in S.items(): load(w, b); t = look(w); o = _play(w, L[i:]); E[i] = (t, look(w), {i + k[1]: v for k, v in o.items()})
    w.done(); pickle.dump(E, open(file + ".end", "wb"))


def prove():
    import os, subprocess, sys, tempfile, time
    from . import robot as R
    L, why = _orders(); n = len(L); print("the skill made %d calls, end: %s" % (n, why), flush=True)
    name = "table-apple-61"; w = R.Robot(name, label="Moment: never stopping", limit_s=60); moving = [i for i, c in enumerate(L) if c[0] in ("joint_rows", "gaze_at", "go_to", "small_step")]; at = sorted({0, 1, *(moving[int(len(moving) * q)] for q in (.2, .5, .7, .85, .97))}); A = _play(w, L, at=()); end = look(w); B0 = big(w); full = {k[1]: v for k, v in A.items()}
    w = R.Robot(name, label="Moment: saving on the way", limit_s=60); B = _play(w, L, at=at); end2 = look(w); assert end2 == end, ("saving changes something", [k for k in end if end[k] != end2.get(k)]); assert big(w) == B0, 'a large array was written'
    S = {i: B[i] for i in at}; print("saving %d moments on the way changes nothing; one takes %s kB" % (len(S), ", ".join("%d" % (len(b) / 1e3) for b in S.values())), flush=True)
    t = time.time(); [save(w) for _ in range(20)]; a = (time.time() - t) / 20; t = time.time(); [load(w, S[at[3]]) for _ in range(20)]; print("save %.0f ms, load %.0f ms" % (a * 1e3, (time.time() - t) / 20 * 1e3)); bad = 0
    for i in at:
        load(w, S[i]); d = w.d; st = w.steps, d.ncon, ", ".join(sorted({w.m.body(b).name for b in range(1, w.m.nbody) if w.m.body_parentid[b] == 0 and w.m.body_dofnum[b] and not d.body_awake[b]})) or "nothing"; o = _play(w, L[i:]); e = look(w); diff = [k for k in end if e.get(k) != end[k]] + [k for k in e if k not in end]; ans = [k for k, v in o.items() if v != full[i + k[1]]]; bad += bool(diff or ans); print("from call %3d (step %4d, %d contacts, asleep: %s): same robot: %d of %d things differ, %d answers differ %s" % (i, *st, len(diff), len(end), len(ans), diff[:6]), flush=True)
    load(w, S[at[3]]); w._sonic_reset(); _play(w, L[at[3]:]); e = look(w); n = sum(e.get(k) != end[k] for k in end); assert n > 20, n; print("control: with only the balance memory forgotten %d of %d things differ" % (n, len(end)), flush=True)
    w.done(); f = os.path.join(tempfile.mkdtemp(prefix="moment"), "x"); pickle.dump((L, S), open(f, "wb")); subprocess.run([sys.executable, "-W", "ignore", "-B", "-m", "homes.moment", "again", f], cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for i, (t, e, o) in pickle.load(open(f + ".end", "rb")).items(): diff = [k for k in end if e.get(k) != end[k]]; ans = [k for k, v in o.items() if v != full[k]]; bad += bool(diff or ans); print("from call %3d in a new process: %d of %d things differ, %d of %d answers differ %s" % (i, len(diff), len(end), len(ans), len(o), diff[:6]), flush=True)
    print("EXACT" if not bad else "NOT EXACT"); return bad


if __name__ == "__main__":
    import sys
    if sys.argv[1:2] == ["again"]: _again(sys.argv[2])
    else: sys.exit(prove())
