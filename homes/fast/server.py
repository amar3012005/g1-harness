"""One balance network for all robots: a single process on the graphics chip answers whoever is waiting, all in one go.
start() -> address;  join(address) makes every robot of this process use it.  Falls back to the usual network when the server is gone."""
import os, sys, time, socket, struct, select, tempfile, subprocess, atexit, numpy as np
DEC, ACT = 994, 29; SIZES = (1, 4, 16, 64)


def serve(path):
    import torch
    from teach import sonic as SO
    from .net import Net
    N = Net(SO.DIR); dev = "mps" if torch.backends.mps.is_available() else "cpu"; up = lambda M: [(torch.tensor(np.array(w), device=dev), torch.tensor(np.array(b), device=dev)) for w, b in M]
    D = up(N.D)
    def dec(x):
        n = len(x); full = next(k for k in SIZES if k >= n); x = np.concatenate([x, np.zeros((full - n, DEC), np.float32)]) if full > n else x      # always the same few sizes: the chip prepares each one once
        with torch.inference_mode():
            y = torch.from_numpy(x).to(dev)
            for w, b in D[:-1]: y = torch.nn.functional.silu(torch.addmm(b, y, w))
            return torch.addmm(D[-1][1], y, D[-1][0]).cpu().numpy()[:n]
    for n in SIZES * 3: dec(np.zeros((n, DEC), np.float32))
    s = socket.socket(socket.AF_UNIX); s.bind(path); s.listen(64); C = []; buf = {}; born = time.time(); size = DEC * 4
    full = []; since = 0.; seen = {}
    while C or time.time() - born < 60:      # ends by itself when the last robot has left
        for c in select.select([s] + [c for c in C if c not in full], [], [], .0005 if full else 5)[0]:
            if c is s: k = s.accept()[0]; C.append(k); buf[k] = b""; continue
            try: x = c.recv(size - len(buf[c]))
            except OSError: x = b""
            if not x: C.remove(c); buf.pop(c); seen.pop(c, None); c.close(); continue
            buf[c] += x
            if len(buf[c]) == size: since = since if full else time.time(); full.append(c); seen[c] = time.time()
        busy = sum(time.time() - t < .05 for t in seen.values())      # robots that are walking right now, not looking or thinking
        if full and (len(full) >= busy or time.time() - since > .003):
            ask, full = full, []; y = dec(np.stack([np.frombuffer(buf[c], np.float32) for c in ask]))
            for c, a in zip(ask, y):
                buf[c] = b""
                try: c.sendall(a.astype(np.float32).tobytes())
                except OSError: pass

def start():
    path = os.path.join(tempfile.mkdtemp(prefix="g1net"), "s"); here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    p = subprocess.Popen([sys.executable, "-W", "ignore", "-B", "-m", "homes.fast.server", path], cwd=here, env=os.environ | {"PYTHONPATH": os.path.join(here, "..", "virtual-matrix-sandbox")}, stdout=subprocess.DEVNULL); atexit.register(p.terminate); t = time.time()
    while not os.path.exists(path):
        if p.poll() is not None or time.time() - t > 40: raise RuntimeError("the shared balance network did not start")
        time.sleep(.05)
    return path


class Far:
    def __init__(self, path): self.s = socket.socket(socket.AF_UNIX); self.s.connect(path)
    def decode(self, o):
        o = np.ascontiguousarray(o, np.float32); assert o.shape == (1, DEC); self.s.sendall(o.tobytes()); r = b""
        while len(r) < ACT * 4:
            x = self.s.recv(ACT * 4 - len(r))
            if not x: raise RuntimeError("the shared balance network is gone")
            r += x
        return np.frombuffer(r, np.float32).reshape(1, ACT).copy()


def join(path):
    """every robot made in this process from now on: own small encoder, shared big decoder"""
    from teach import sonic as SO
    from .net import Net, As
    N = Net(SO.DIR)
    def init(self): self.enc, self.dec = As(N.encode), As(Far(path).decode); self.enc_in = self.dec_in = "obs_dict"
    SO.SonicPolicy._sonic_init = init


if __name__ == "__main__": serve(sys.argv[1])
