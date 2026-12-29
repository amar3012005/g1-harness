"""python -m homes.test_shelf      no robot, a few seconds: made-up skills on a made-up shelf.  A better version comes in; one that breaks another skill, a lucky one and one with many small losses do not, and the old one stays"""
import functools, json, os, random, shutil, tempfile
from . import practice as P, shelf as S, table as T
runs = []; OLD = .5; print = functools.partial(print, flush=True)


def world(jobs):
    """stands in for the robot.  A made-up skill's file says how often it works, and what it does to those who call it"""
    for j in jobs:
        def says(folder): x = {}; exec(open(os.path.join(folder, "code.py")).read().split("def ")[0], x); return x
        me = says(j["folder"]); r = lambda *k: random.Random(json.dumps([*k, j["place"], j["noise"]])).random(); runs.append(j); ok = r(j["name"], me["SEED"]) < me["RATE"]; calls = []
        if j["name"] == "grab" and int(j["place"].split("-")[1]) % 4:      # at every fourth place it stands close enough already
            calls = ["reach_to"]; you = says(j["uses"]["reach"]); ok = ok and j["place"] not in you["SPOILS"] and r("spoil", you["SEED"]) >= you["SPOIL_RATE"] and not (j["place"] in you["ONCE"] and j["noise"] == 3)
        broke = j["place"] == "mug-1" and sum(x["place"] == "mug-1" for x in runs) % 2; yield dict(ok=ok and not broke, why="THE RUN BROKE" if broke else "worked" if ok else "failed", broke=bool(broke), seconds=10. if j["name"] == "reach" else 20., calls=calls, fingerprint=str(ok), job=j)


def code(d, name, call="", **k):
    f = os.path.join(d, name + str(random.random())); os.makedirs(f); open(os.path.join(f, "code.py"), "w").write("".join("%s = %r\n" % x for x in (dict(RATE=1., SEED=0, SPOILS=[], SPOIL_RATE=0., ONCE=[]) | k).items()) + "def go(bot):\n    %s\n" % (call or "pass")); return f


def card(kind="table", **k): return dict(does="made up", call=dict(file="code.py", function="go", args=[]), needs="-", leaves="-", tested="-", limits=[], origin="test", licence="-", test=dict(kind=kind)) | k
def no(x, f, *a, **k):
    try: f(*a, **k)
    except x as e: return str(e.args[0])
    raise SystemExit("this should have been refused: %s" % (a,))


FIRST = []
def fresh():
    """a shelf with three skills: reach, grab (uses reach), wave"""
    if FIRST: d = tempfile.mkdtemp(prefix="shelf"); shutil.copytree(FIRST[0], d, dirs_exist_ok=True); return d, S.Shelf(os.path.join(d, "skills"), world, os.path.join(d, "out"))
    d = tempfile.mkdtemp(prefix="shelf"); s = S.Shelf(os.path.join(d, "skills"), world, os.path.join(d, "out")); os.makedirs(s.root); s.add("reach", code(d, "reach", RATE=OLD), "first", card(orders=["reach_to"])); s.add("grab", code(d, "grab", "bot.reach_to(1)", RATE=.95), "first", card()); s.add("wave", code(d, "wave"), "first", card()); s.prove("grab"); s.prove("reach"); FIRST.append(tempfile.mkdtemp(prefix="shelf")); shutil.copytree(d, FIRST[0], dirs_exist_ok=True); return d, s


def main():
    d, s = fresh(); assert s.dependents("reach") == ["grab"] and s.dependents("grab") == [] and s.needs("grab") == {"reach"}; print("ok  it finds by itself: grab uses reach")
    good = [r["place"] for r in s.known("grab") if r["ok"] and r["calls"]]; free = [r["place"] for r in s.known("grab") if not r["calls"]]; assert len(good) > 6 and free

    v = s.add("reach", code(d, "reach", RATE=1., SEED=1), "really better"); n = len(runs); g = s.gate("reach", v, 16); assert g["accepted"] and s.stable("reach") == v == "002", g; assert not [r for r in runs[n:] if r["name"] == "grab" and r["place"] in free]; assert json.load(open(s.at("reach", "skill.json")))["proof"][0]["tried"]; print("ok  better: accepted, %d won, %d lost; %d of grab's places never use reach and were not run" % (len(g["won"]), len(g["lost"]), len(free)))

    s.prove("grab"); good = [r["place"] for r in s.known("grab") if r["ok"] and r["calls"]]; d2, t = fresh(); bad = good[2]
    v = t.add("reach", code(d2, "reach", RATE=1., SEED=1, SPOILS=[bad]), "better itself, breaks grab at one place"); g = t.gate("reach", v, 16); assert not g["accepted"] and g["broken"] == ["grab at " + bad] and bad in g["why"] and t.stable("reach") == "001" and t.book("reach")["status"][v] == "refused", g; print("ok  breaks another skill: refused, 001 stays.  " + g["why"])

    d2, t = fresh(); v = t.add("reach", code(d2, "reach", RATE=1., SEED=1, ONCE=[bad]), "one unlucky run"); g = t.gate("reach", v, 16); assert g["accepted"] and "grab at " + bad in g["uncertain"] and any(bad in l for l in t.card("reach")["limits"]), g; print("ok  one failure that does not come back does not count, and stands under limits")

    d2, t = fresh(); L = code(d2, "reach", RATE=OLD, SEED=next(i for i in range(2, 9999) if all(random.Random(json.dumps(["reach", i, p, 3])).random() < OLD for p in T.SET[:6]))); v = t.add("reach", L, "6 of 6 in practice, by luck"); g = t.gate("reach", v, 12); assert not g["accepted"] and t.stable("reach") == "001", g; print("ok  lucky in practice: refused.  " + g["why"][:110])

    a = 0; series = 40
    for i in range(series):      # three versions that are no better, one after the other, against the same old one
        d2, t = fresh()
        for k in range(3):
            g = t.gate("reach", t.add("reach", code(d2, "reach", RATE=OLD, SEED=1000 * i + k + 50), "no better"), plan=[(p, 5000 + 100 * i + 20 * k + j) for j, p in enumerate(T.SET[:12])]); assert g["level"] == round(.1 / (k + 1), 4), g
            if g["accepted"]: a += 1; break
        shutil.rmtree(d2)
    assert a <= 9, a; print("ok  versions that are no better, three attempts each: one got in in %d of %d such series" % (a, series))

    hits = 0
    for i in range(20):
        d2, t = fresh(); g = t.gate("reach", t.add("reach", code(d2, "reach", RATE=1., SEED=i + 1, SPOIL_RATE=.4), "breaks grab now and then"), 16); hits += bool(g["broken"]); assert g["accepted"] != bool(g["broken"]) or not g["accepted"]; shutil.rmtree(d2)
    assert hits >= 14, hits; print("ok  breaks another skill in 40 %% of its runs, by chance: noticed %d of 20 times" % hits)

    m = no(PermissionError, s.back, "reach", "001") if s.book("grab")["works_with"].get("001", {}).get("reach") == ["002"] else None; assert s.back("reach") == "001" and s.stable("reach") == "001"; s.back("reach", "002"); print("ok  back and forward again")
    v = s.add("grab", code(d, "grab", "bot.reach_to(2)", RATE=.95, SEED=5), "needs the new reach"); B = s.book("grab"); B["works_with"][v] = dict(reach=["002"]); B["status"].update({"001": "earlier", v: "stable"}); s._keep("grab", "book.json", B); s._show("grab", s.card("grab", v)); w = no(PermissionError, s.back, "reach", "001"); s.back("reach", "001", together=True); assert (s.stable("grab"), s.stable("reach")) == ("001", "001"); print("ok  going back: refused while another skill needs the newer one (%s)" % w[:75])

    f = s.at("reach", "versions", "001", "code.py"); x = open(f).read(); open(f, "a").write("#"); no(ValueError, s.folder, "reach"); open(f, "w").write(x); print("ok  a stored version that somebody changed is not used")
    no(PermissionError, lambda: list(s.tries("grab", [("tissue-5", 3)]))); no(ValueError, s.add, "x", code(d, "x"), "no card"); r = list(s.tries("wave", [("mug-1", 3)]))[0]; assert r["ok"] and not r["broke"]; print("ok  exam places refused; a run that broke is run again and not counted")
    b = s.known("wave")[-1]; list(s.tries("wave", [("mug-1", 3)])); assert len(s.known("wave")) == 1 and b["ok"]
    with s.alone(): no(RuntimeError, S.Shelf(s.root, world).add, "wave", code(d, "wave"), "at the same time"); print("ok  one change at a time")
    class W: steps = 0; fell = False
    class B: _w = W()
    assert "not started" in s.run(B(), "nothing")["why"] and "needs ahead" in S.run(B(), "take", {})["why"] and "no input" in S.run(B(), "take", dict(speed=1))["why"] and "finite" in S.run(B(), "go", dict(ahead=float("nan"), left=0))["why"]; print("ok  wrong names and inputs are answered, not raised")
    for n in S.SHELF.names(): c = S.SHELF.card(n); assert all(k in c for k in S.FIELDS) and c == S.SHELF.card(n, c["version"]) and P.digest(S.SHELF.at(n, "versions", c["version"])) == c["digest"] and os.path.exists(S.SHELF.at(n, c["call"]["file"])); assert open(S.SHELF.at(n, "SKILL.md")).read() == S.page(c)
    assert P.digest(S.SHELF.folder("take")) == P.digest(os.path.join(S.HERE, "final_versions", "with_touch")); print("ok  the real shelf: every card complete, code as stored, take is final_versions/with_touch")


if __name__ == "__main__": main()
