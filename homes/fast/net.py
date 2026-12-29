"""The SONIC balance network without onnxruntime: same weights, same numbers, but only the encoder that is in use, on Apple's own matrix engine, weights shared by all robots.
use() switches every robot of this process over."""
import os, numpy as np
from . import onnxread
HERE = os.path.dirname(os.path.abspath(__file__)); STORE = os.path.join(HERE, "..", "out", "sonic_weights")
sig = lambda x: x / (1 + np.exp(-x))      # x times sigmoid(x)


def unpack(folder):
    """once: every matrix as its own file, so that all processes read the same pages of memory"""
    if os.path.exists(os.path.join(STORE, "done")): return
    os.makedirs(STORE, exist_ok=True); sv = lambda n, a: np.save(os.path.join(STORE, n + ".npy"), np.ascontiguousarray(a, np.float32))
    N, T, _, _ = onnxread.load(os.path.join(folder, "model_decoder.onnx")); W = [T[n["i"][1]] for n in N if n["op"] == "MatMul"]; B = [T[n["i"][0]] for n in N if n["op"] == "Add"]
    for k, (w, b) in enumerate(zip(W, B)): sv("dec_w%d" % k, w); sv("dec_b%d" % k, b)
    N, T, _, _ = onnxread.load(os.path.join(folder, "model_encoder.onnx")); C = {n["o"][0]: n["a"]["value"] for n in N if n["op"] == "Constant"}
    for e, name in enumerate(("g1", "teleop", "smpl")):
        for k in range(5): p = "encoders.%s.module.%d." % (name, 2 * k); g = lambda s: next(v for n, v in T.items() if n.endswith(p + s)); sv("enc%d_w%d" % (e, k), g("weight").T); sv("enc%d_b%d" % (e, k), g("bias"))
        q = "quantizer" + ("" if e == 0 else "_%d" % e) + "/"; c = lambda i: next(v for n, v in C.items() if q in n and n.endswith("/Constant_%d_output_0" % i)); sv("enc%d_q" % e, np.stack([c(i) for i in (1, 2, 3, 4)]))
    open(os.path.join(STORE, "done"), "w").write("ok")


class Net:
    def __init__(self, folder):
        unpack(folder); L = lambda n: np.load(os.path.join(STORE, n + ".npy"), mmap_mode="r").view(np.ndarray)
        self.D = [(L("dec_w%d" % k), L("dec_b%d" % k)) for k in range(9)]; self.E = [[(L("enc%d_w%d" % (e, k)), L("enc%d_b%d" % (e, k))) for k in range(5)] for e in range(3)]; self.Q = [L("enc%d_q" % e) for e in range(3)]

    def chain(self, x, M):
        for w, b in M[:-1]: x = sig(x @ w + b)
        return x @ M[-1][0] + M[-1][1]

    def encode(self, o):
        """o: one line of numbers per robot, all in the same mode"""
        n, e = len(o), int(o[0, 0]); p = o[:, 1:]; cut = lambda a, b, k: p[:, a:b].reshape(n, k, -1)
        x = np.concatenate([cut(3, 583, 10), cut(589, 649, 10)], -1) if e == 0 else np.concatenate([p[:, 649:889], p[:, 889:898], p[:, 898:910], p[:, 583:589]], -1) if e == 1 else np.concatenate([cut(910, 1198, 4), cut(1198, 1222, 4), cut(1222, 1246, 4)], -1)
        shift, half, off, wide = self.Q[e]; y = self.chain(x.reshape(n, -1), self.E[e]).reshape(n, 2, 32); return (np.round(np.tanh(y + shift) * half - off) / wide).reshape(n, 64)

    def decode(self, o): return self.chain(np.concatenate([o[:, :64], o[:, -930:]], -1), self.D)


class As:
    """looks like an onnxruntime session"""
    def __init__(self, f): self.f = f
    def run(self, _, d): return [self.f(np.asarray(next(iter(d.values())), np.float32))]
