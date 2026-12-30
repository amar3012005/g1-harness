"""python -m brain.test_brain       no robot, no model, seconds.  Uses a store and a book of its own in a temporary folder"""
import json, os, subprocess, sys, tempfile, threading, time, types
import brain as B
from brain import server as S, icarus as I
D = tempfile.mkdtemp(prefix="brain"); n = [0]; BORN = []
def new(icarus=True): n[0] += 1; d = os.path.join(D, str(n[0])); BORN.append(I.port(os.path.join(d, "store"))); return B.Brain(os.path.join(d, "book.jsonl"), os.path.join(d, "store"), icarus)
def no(kind, f):
    try: f()
    except kind: return True
    raise AssertionError("that must be refused")
def fill(b):
    b.remember("fingers", "take a cup from a table", "The cup slipped because my thumb closed late. Thumb first helps.", skill="take")
    b.remember("legs", "cross rocky ground", "Short steps at 0.4 m/s kept me upright.", skill="go"); b.remember("eyes", "see the toaster", "My own hand hides the toaster at the end.")


def memory(ic):
    b = new(ic); fill(b); r = b.recall("how do I hold a cup without it slipping"); assert r[0]["id"] == "b00001" and r[0]["truth"] == "believed", r; assert bool(b.ic) == ic, b.why
    assert b.recall("crossing rocks on the ground")[0]["who"] == "legs" and not b.recall("cup", who="legs") and b.recall("zebra") == []
    b.remember("fingers", "take a cup from a table", "Not the thumb: my hand came in 2 cm too high, so the cup slipped.", corrects="b00001"); I_ = [e["id"] for e in b.recall("cup slipped")]; assert "b00004" in I_ and "b00001" not in I_, I_
    no(ValueError, lambda: b.remember("arms", "x", "y", harness=True)); no(ValueError, lambda: b.remember("arms", "x", " ")); no(KeyError, lambda: b.remember("arms", "x", "y", corrects="b99999"))
    b.remember("executor", "take the cup", "went well", "happened", "go + take", "006 + 001", True, "somewhere", harness=True); no(PermissionError, lambda: b.remember("arms", "take the cup", "it did not", corrects="b00005"))
    b.remember("executor", "take the red cup", "fell", "happened", "go + take", "006 + 001", False, "somewhere", harness=True); b.remember("executor", "take the cup", "went well", "happened", "go + take", "005 + 001", True, "somewhere", harness=True); b.remember("executor", "take the cup", "I think it worked", "happened", "take", "001", True)
    P = b.playbook("take the cup", dict(go="006", take="001")); g = P[0]; assert [p["skill"] for p in P] == ["go + take", "take"] and (g["worked"], g["of"], g["older"], g["version"]) == (1, 2, 1, "006 + 001") and P[1]["of"] == 0 and P[1]["believed"] == 1, P
    assert b.playbook("take the cup", dict(go="006")) == []
    return b


def together():
    """several agents at once: nothing is lost, no number twice"""
    a = new(); T = [threading.Thread(target=lambda i=i: [(x := B.Brain(a.book, a.store)), [x.remember("arms", "job %d" % i, "note %d of %d" % (j, i)) for j in range(4)], x.close()]) for i in range(4)]; [t.start() for t in T]; [t.join() for t in T]
    E = a.all(); assert [e["id"] for e in E] == ["b%05d" % (i + 1) for i in range(16)]; assert len(json.load(open(os.path.join(a.store, "ids.json")))) == 16; return a


def tools(b):
    e = dict(os.environ, PYTHONPATH=B.ROOT, G1_BRAIN_BOOK=b.book, G1_BRAIN_STORE=b.store); q = lambda i, m, **p: json.dumps(dict(jsonrpc="2.0", id=i, method=m, params=p)) + "\n"
    t = q(1, "initialize", protocolVersion="2025-06-18") + q(2, "tools/list") + q(3, "tools/call", name="remember", arguments=dict(who="arms", task="carry a box", text="Elbows in keeps the box level.", harness=True, truth="proven")) + q(4, "tools/call", name="recall", arguments=dict(about="carry the box level")) + q(5, "tools/call", name="recall", arguments={}) + q(6, "tools/call", name="fly")
    o = {m["id"]: m for m in map(json.loads, subprocess.run([sys.executable, "-B", "-m", "brain.server"], input=t, capture_output=True, text=True, env=e, timeout=30).stdout.splitlines())}
    assert [x["name"] for x in o[2]["result"]["tools"]] == ["recall", "remember"] and "Elbows in" in o[4]["result"]["content"][0]["text"] and "believed, not measured" in o[4]["result"]["content"][0]["text"] and o[5]["result"]["isError"] and o[6]["result"]["isError"], o


def errand():
    from homes import act as A, test_act as T
    A.BOT = lambda w: types.SimpleNamespace(_w=w); b = new(); P = dict(do="go", see="a wall", picture="front", x=240, y=180); K = A.keep; A.keep = lambda *x: os.path.join(B.ROOT, "homes", "out", "made-up")
    try:
        go = lambda ok, ref=True: (m := A.Script([P, P | dict(do="take"), dict(do="finished")]), A.run("Go to the table and take the cup.", robot=T.Still(), mind=m, shelf=T.Shelf(), memory=b, early=False, exam=True, referee=(lambda w: (None, lambda: dict(ok=ok))) if ref else None))
        m, r = go(True); assert "did before" not in m.asked[0]; e = b.all()[0]; assert (e["skill"], e["worked"], e["truth"]) == ("go + take", True, "proven"), e
        m, r = go(False); assert "`go + take`: worked 1 of 1 times, measured" in m.asked[0], m.asked[0]; assert b.all()[1]["worked"] is False      # it believed "finished"; the referee counts
        m, r = go(True, ref=False); assert "worked 1 of 2 times, measured" in m.asked[0] and b.all()[2]["truth"] == "believed"; print("     what the one who picks reads:", m.asked[0].replace("\n", " | "))
        n = len(b.all()); A.run("Take it.", robot=T.Still(), mind=A.Script([dict(do="finished")]), shelf=T.Shelf(), exam=True); assert len(b.all()) == n
    finally: A.keep = K
    return b


def round_():
    """an agent round against a program that talks like claude: it gets the memory, the tools, and its lessons are kept"""
    sys.path.insert(0, os.path.join(B.ROOT, "tools")); import agents_live as L; from g1harness import runner
    b = new(); fill(b); d = os.path.join(D, "bin"); os.makedirs(d); f = os.path.join(d, "claude")
    open(f, "w").write("#!%s\nimport sys, json\nl = sys.stdin.readline()\njson.dump(dict(args=sys.argv, ask=json.loads(l)['message']['content'][0]['text']), open('got.json', 'w'))\njson.dump(dict(works='4 of 5', lessons=['Bring the wrist level before I close.', 'Look again after a slip.']), open('answer.json', 'w'))\nprint(json.dumps(dict(type='result', total_cost_usd=0)), flush=True)\n" % sys.executable); os.chmod(f, 0o700)
    j = runner.job(os.path.join(D, "fingers"), "# I am the fingers\nThe cup slips out of my hand.", dict(works=("text", ""), lessons=("list", ""))); K = B.Brain; B.Brain = lambda *a, **k: K(b.book, b.store); P = os.environ["PATH"]; os.environ["PATH"] = d + os.pathsep + P
    try: bad = L.work(j)
    finally: B.Brain = K; os.environ["PATH"] = P
    g = json.load(open(os.path.join(j, "got.json"))); assert bad is None and "thumb closed late" in g["ask"] and "mcp__brain__recall" in g["args"] and "--mcp-config" in g["args"], (bad, g); assert [e["text"] for e in b.all()[3:]] == ["Bring the wrist level before I close.", "Look again after a slip.", "Works: 4 of 5."] and all(e["who"] == "fingers" and e["truth"] == "believed" for e in b.all()[3:])
    return b


if __name__ == "__main__":
    T0 = time.time(); b = memory(False); print("ok  the book alone: finds, corrects, refuses, counts by version"); b = memory(True); print("ok  the same with ICARUS")
    t = time.time(); [b.recall("take the cup") for _ in range(20)]; print("ok  recall takes %.0f ms" % (50 * (time.time() - t))); N = len(b.all()); b.close(engine=True); time.sleep(.5); b.remember("arms", "after the engine was stopped", "it starts again by itself"); assert b.ic and b.recall("engine stopped")[0]["who"] == "arms"
    import shutil; b.close(engine=True); time.sleep(.5); shutil.rmtree(b.store); c = B.Brain(b.book, b.store); assert c.recall("engine stopped")[0]["who"] == "arms" and c.ic and len(json.load(open(os.path.join(c.store, "ids.json")))) == N + 1; print("ok  engine stopped or store lost: it comes back from the book"); c.close(engine=True)
    a = together(); print("ok  four agents write at once, nothing lost"); tools(a); print("ok  the tools; an agent cannot call something proven"); a.close(engine=True)
    e = errand(); print("ok  errands: recalled before, kept after, the referee counts and not my belief, nothing kept from an exam"); e.close(engine=True); r = round_(); print("ok  a round: memory goes in, tools are there, lessons are kept"); r.close(engine=True)
    if sys.platform == "darwin": f = os.path.join(I.REAL, "g1_must_not_exist"); q = subprocess.run(["/usr/bin/sandbox-exec", "-p", I.FENCE % (I.REAL, 1), "/usr/bin/touch", f], capture_output=True); assert q.returncode and not os.path.exists(f)
    assert not os.path.exists(os.path.join(I.REAL, "data", B.ORG)); print("ok  the person's own ICARUS store: writing is refused, nothing of ours is there")
    time.sleep(.5); L = subprocess.run(["pgrep", "-f", "icarus daemon --run (%s)" % "|".join(BORN)], capture_output=True, text=True).stdout.split(); print("engines of mine still running:", L or "none", "| %.0f s" % (time.time() - T0))
