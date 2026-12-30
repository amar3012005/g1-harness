"""Talks to ICARUS (the local memory engine) over its own MCP server, for the robot only.
The robot has a store of its own (brain/store).  The person's store (~/.icarus) cannot be written from here and their running engine cannot be reached; on a Mac the system enforces that, and also that nothing leaves this computer.
The way of talking to the engine follows IcarusClient of our icarus-physical-memory project."""
import json, os, queue, signal, subprocess, sys, threading, zlib
BIN = os.environ.get("G1_ICARUS", os.path.expanduser("~/.icarus/bin/icarus")); REAL = os.path.expanduser("~/.icarus")
port = lambda home: str(42000 + zlib.crc32(os.path.realpath(home).encode()) % 6000)      # every store has an engine of its own
FENCE = '(version 1)(allow default)(deny file-write* (subpath "%s"))(deny network-outbound (remote ip "*:*"))(allow network-outbound (remote ip "localhost:%s"))'


class Gone(RuntimeError): pass


class Icarus:
    def __init__(self, home, timeout=20.):
        if not os.access(BIN, os.X_OK): raise Gone("ICARUS is not installed (%s)" % BIN)
        os.makedirs(os.path.join(home, ".icarus"), exist_ok=True); self.home, self.timeout, self.n, self.lock = home, timeout, 0, threading.Lock(); self.lines = queue.Queue()
        env = {k: v for k, v in os.environ.items() if not k.startswith(("ICARUS", "HIVEMIND"))} | dict(HOME=home, ICARUS_HOME=os.path.join(home, ".icarus"), ICARUS_DAEMON_PORT=port(home))
        fence = ["/usr/bin/sandbox-exec", "-p", FENCE % (REAL, port(home))] if sys.platform == "darwin" else []
        self.p = subprocess.Popen(fence + [BIN, "mcp", "serve"], cwd=home, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1)
        threading.Thread(target=self._read, daemon=True).start()
        self._rpc("initialize", dict(protocolVersion="2024-11-05", capabilities={}, clientInfo=dict(name="g1-harness", version="1"))); self._send(dict(jsonrpc="2.0", method="notifications/initialized"))

    def _read(self):
        for l in self.p.stdout: self.lines.put(l)
        self.lines.put(None)

    def _send(self, m):
        try: self.p.stdin.write(json.dumps(m) + "\n"); self.p.stdin.flush()
        except (OSError, ValueError): raise Gone("ICARUS has stopped")

    def _rpc(self, method, params):
        with self.lock:
            self.n += 1; self._send(dict(jsonrpc="2.0", id=self.n, method=method, params=params))
            while True:
                try: l = self.lines.get(timeout=self.timeout)
                except queue.Empty: raise Gone("ICARUS did not answer within %d s" % self.timeout)
                if l is None: raise Gone("ICARUS has stopped")
                try: m = json.loads(l)
                except ValueError: continue
                if m.get("id") == self.n: return m

    def call(self, action, **args):
        r = self._rpc("tools/call", dict(name="icarus", arguments=dict(action=action, args=args)))
        if "error" in r: raise Gone(str(r["error"])[:300])
        r = r["result"]; t = r["content"][0]["text"] if r.get("content") else ""
        if r.get("isError"): raise Gone(t[:300])
        try: return json.loads(t)
        except ValueError: return t

    def close(self):
        try: self.p.stdin.close(); self.p.wait(timeout=3)
        except (OSError, subprocess.TimeoutExpired): self.p.terminate(); self.p.wait(timeout=3)
        self.p.stdout.close()


def stop(home):
    """the engine of this store, by its own number.  Whoever still talks to it gets a new one"""
    f = os.path.join(home, ".icarus", "daemon.pid")
    try: n = int(open(f).read()); mine = ("daemon --run " + port(home)) in subprocess.run(["ps", "-o", "command=", "-p", str(n)], capture_output=True, text=True).stdout      # the number may belong to somebody else by now
    except (OSError, ValueError): return
    if mine: os.kill(n, signal.SIGTERM)
