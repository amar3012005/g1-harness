"""python -m homes.test_practice      one robot, about 2 minutes: the same try twice is identical, results are used again only then, going on from a moment equals never having stopped, also with the skill's own code, changed code goes on from there or is refused"""
import json, os, shutil, sys, tempfile, time
from . import practice as P, table as T
THING = "apple-61"; HERE = P.HERE


def main():
    assert [T.purpose(x) for x in ("cup-7", "cup-100", "cup-1000", "tissue-5", "shortcandle-3", "cup-07", "nix-1")] == ["practice", "check", "exam", "exam", "exam", None, None]; assert all(T.purpose(x) == "practice" for x in T.SET) and len(set(T.SET)) == 16
    for w, b in (("table-tissue-5", None), ("living-203", next(b for b, k in T.exam_things("living-203").items() if k == "TissueBox"))):
        try: T.refuse(w, b); raise SystemExit("an exam thing was let through")
        except PermissionError: pass
    T.refuse("living-203"); print("ok  exam things are refused by their model, on the table and in a room", flush=True)
    import numpy as np
    A = {}; r = dict(a=[1, 2.5, None, True, "x", float("inf")], picture=np.arange(12, dtype=np.uint8).reshape(3, 4), d=dict(e=(1, 2), f=np.float64(.1), g=np.array([np.nan, 1.])), n={1: 2}, t=(1, (np.int32(4), [np.bool_(True)]))); q = P.unpack(json.loads(json.dumps(P.pack(r, A))), A); assert repr(q) == repr(r), q; print("ok  answers come back exactly", flush=True)

    d = tempfile.mkdtemp(prefix="practice"); p = P.Practice("selftest", d); s = os.path.join(p.dir, "skill"); shutil.copytree(os.path.join(HERE, "final_versions", "with_touch"), s); v = p.freeze(); assert p.freeze() == v and v[0] == "001"
    k = [(*v, THING, 3)]; t = time.time(); a = p.run(k)[0]; t1 = time.time() - t; b = p.run(k)[0]; assert not a["broke"], a["why"]; assert "known" not in b and a["fingerprint"] == b["fingerprint"], (a["fingerprint"], b["fingerprint"]); t = time.time(); c = p.run(k)[0]; assert c["known"] and time.time() - t < 1 and len(p.all()) == 2
    X, Y = (rows(p, n["job"]["try"]) for n in (a, b)); assert X == Y; print("ok  the same try twice: %d calls, every answer and movement identical (%s, %.1f s; %.0f s each); the third time it is not run again" % (len(X), a["why"], a["seconds"], t1), flush=True)
    for q in (.0, .12, .5, .9):      # the second one is in the middle of walking
        M = a["moments"]; m = M[int(q * len(M))]; t = time.time(); _, _, g = p.go_on("1", str(m[0])); assert not g["broke"] and not g["off"], g; assert g["fingerprint"] == a["fingerprint"] and rows(p, g["job"]["try"]) == X; print("ok  going on from %.1f s in a new process, with the skill's own code: identical to the end (%.0f s)" % (m[0], time.time() - t), flush=True)
    t = time.time(); _, _, h = p.go_on("r2", "15"); assert h["fingerprint"] == a["fingerprint"]; print("ok  going on from a try that itself went on: identical", flush=True)

    f = os.path.join(s, "take.py"); old = open(f).read(); open(f, "w").write(old.replace("def take(bot, ahead, left, up):\n", "def take(bot, ahead, left, up):\n    bot.feel()\n")); _, _, g = p.go_on("1", "12"); assert g["off"] and "is now feel()" in g["off"] and g["job"]["version"] == "002", g; print("ok  code that asks something else before the moment is refused: " + g["off"][:150], flush=True)
    open(f, "w").write("""def take(bot, ahead, left, up):
    bot.walk(0, 0, .3); bot.wait(1.); bot.stand(); bot.moment("turned", dict(up=up, side="left")); go_on(bot, "turned", dict(up=up, side="left"))
def go_on(bot, name, kept):
    p = bot.where(); bot.note("%s %s %.3f" % (name, sorted(kept.items()), p["heading"])); bot.hands(1, 0); bot.wait(1.)
"""); v = p.freeze(); a = p.run([(*v, THING, 3)])[0]; _, _, g = p.go_on(a["job"]["try"], "turned"); assert not a["ok"] and a["why"] == "never touched it" and g["how"] == "go_on" and not g["broke"], g; n = lambda r: [x for x in r["trace"] if "NOTE" in x]; assert n(a) == n(g) and n(a), (n(a), n(g)); assert (motion(p, a)[-20:] == motion(p, g)[-20:]).all(); print("ok  a named moment and go_on(bot, name, kept): identical movement", flush=True)
    m = json.load(open(os.path.join(p.tries, "0001", "moments.json")))[5]; q = os.path.join(p.tries, "0001", m["file"]); b = open(q, "rb").read(); open(q, "wb").write(b[:-1] + bytes([b[-1] ^ 1])); g = p.go_on("1", str(m["t"]))[2]; assert g["broke"] and "changed after" in g["why"], g["why"]; print("ok  a moment that somebody changed is not loaded", flush=True)
    a = p.run([(*v, THING, 4)])[0]; assert not a["broke"] and a["fingerprint"] != p.same(v[1], P.body(), THING, 3)[0]["fingerprint"]; print("ok  another noise is another try", flush=True)
    assert len(p.all()) == 4 and P.words(P.ends(p.all(), lambda x: x["version"])[1]) == "taken 1"; shutil.rmtree(d); print("ok  counts of where tries end")


def rows(p, n): return [{k: v for k, v in json.loads(l).items() if k not in ("real_ms", "file")} for l in open(os.path.join(p.tries, n, "calls.jsonl"))]
def motion(p, r): import numpy as np; z = np.load(os.path.join(p.tries, r["job"]["try"], "motion.npz")); return np.hstack([z["joints"], z["fingers"], z["felt_left_right"], z["my_place_and_turn"]])


if __name__ == "__main__": main()
