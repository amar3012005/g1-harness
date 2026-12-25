"""Fast checks without the robot.   ./g1test"""
import os, sys, json, shutil, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from g1harness import runner, watch
from g1harness.events import Sample, Watcher, Usual, as_dict
from g1harness.gate import decide
from g1harness.library import Library
from g1harness.memory import Memory
from g1harness.report import make


class Box(unittest.TestCase):
    def setUp(self): self.d = tempfile.mkdtemp()
    def tearDown(self): shutil.rmtree(self.d)
    def folder(self, text): d = tempfile.mkdtemp(dir=self.d); open(os.path.join(d, "a.py"), "w").write(text); return d


class TestLibrary(Box):
    def setUp(self): super().setUp(); self.L = Library(os.path.join(self.d, "lib")); self.L.create("grip", "hand", "x"); self.L.save("grip", self.folder("1"), "one", "hand"); self.L.promote("grip", "v001")
    def ok(self, s, v, against): self.L.prove(s, v, dict(kind="gate", passed=True, against=against))
    def test_no_proof_no_change(self):
        v = self.L.save("grip", self.folder("2"), "two", "hand")
        with self.assertRaises(PermissionError): self.L.promote("grip", v)
        self.L.prove("grip", v, dict(kind="gate", passed=False, against="v001"))
        with self.assertRaises(PermissionError): self.L.promote("grip", v)
        self.assertEqual(self.L.stable("grip"), "v001")
    def test_proof_against_an_old_version_does_not_count(self):
        a, b = self.L.save("grip", self.folder("2"), "", "hand"), self.L.save("grip", self.folder("3"), "", "hand"); self.ok("grip", a, "v001"); self.ok("grip", b, "v001"); self.L.promote("grip", a)
        with self.assertRaises(PermissionError): self.L.promote("grip", b)
    def test_rollback_keeps_everything(self):
        v = self.L.save("grip", self.folder("2"), "", "hand"); self.ok("grip", v, "v001"); self.L.promote("grip", v); self.assertEqual(self.L.rollback("grip", why="worse later"), "v001"); self.assertEqual(open(os.path.join(self.L.path("grip"), "a.py")).read(), "1"); self.assertEqual(open(os.path.join(self.L.path("grip", v), "a.py")).read(), "2"); self.assertEqual(self.L.version("grip", v)["status"], "rolled back")
    def test_rollback_only_to_what_was_stable(self):
        v = self.L.save("grip", self.folder("2"), "", "hand")
        with self.assertRaises(PermissionError): self.L.rollback("grip", v)
        with self.assertRaises(ValueError): self.L.rollback("grip")
    def test_changed_files_are_noticed(self):
        open(os.path.join(self.L.path("grip"), "a.py"), "w").write("sneaky")
        with self.assertRaises(ValueError): self.L.check("grip")
    def test_owner_and_protection(self):
        with self.assertRaises(PermissionError): self.L.save("grip", self.folder("2"), "", "legs")
        self.L.create("walk", "legs", "", True)
        with self.assertRaises(PermissionError): self.L.save("walk", self.folder("2"), "", "legs")
        with self.assertRaises(PermissionError): self.L.save("walk", self.folder("2"), "", "coordinator")
    def test_rollback_takes_dependents_along(self):
        L = self.L; v = L.save("grip", self.folder("2"), "", "hand"); self.ok("grip", v, "v001"); L.promote("grip", v); L.create("put", "hand", ""); L.save("put", self.folder("p1"), "", "hand", {"grip": "v001"}); L.promote("put", "v001"); w = L.save("put", self.folder("p2"), "", "hand", {"grip": "v002"}); self.ok("put", w, "v001"); L.promote("put", w)
        with self.assertRaises(PermissionError): L.rollback("grip")
        self.assertEqual((L.stable("grip"), L.stable("put")), ("v002", "v002")); L.rollback("grip", together=True); self.assertEqual((L.stable("grip"), L.stable("put")), ("v001", "v001"))
    def test_same_content_is_not_a_new_version(self): self.assertEqual(self.L.save("grip", self.folder("1"), "again", "hand"), "v001")


def S(t, load=(1, 1, 1, 1, 1, 1, 1), closed=1.2, hand=(0, 0, 1), goal=None, move="raising", thumb=-1.3, **k): return Sample(t, list(load), [0, 0, thumb, 1, 1, 1, 1], closed, list(hand), goal=goal, move=move, **k)


class TestSenses(unittest.TestCase):
    def test_slip_is_told_once(self):
        w = Watcher(); [w.feed(S(i / 10)) for i in range(20)]; [w.feed(S(2 + i / 10, load=[0] * 7)) for i in range(20)]; self.assertEqual([e.kind for e in w.bad()], ["lost"]); self.assertIn("while raising", w.bad()[0].text)
    def test_letting_go_is_not_losing(self):
        w = Watcher(); [w.feed(S(i / 10)) for i in range(20)]; w.feed(S(2.1, load=[0] * 7, closed=.8, move="opening my hand")); self.assertEqual(w.bad(), [])
    def test_edge_hold(self):
        w = Watcher(); [w.feed(S(i / 10, load=[1, 1, 1, 0, 0, 1, 1])) for i in range(20)]; self.assertEqual([e.kind for e in w.bad()], ["one finger empty"])
    def test_swing_past(self):
        w = Watcher(); [w.feed(S(i / 10, hand=(x, 0, 1), goal=[0, 0, 1], move="reaching")) for i, x in enumerate([.2, .1, .01, .06])]; self.assertIn("swung past", [e.kind for e in w.bad()])
    def test_first_fault_decides_the_owner(self):
        w = Watcher(); [w.feed(S(i / 10, hand=(x, 0, 1), goal=[0, 0, 1], move="reaching")) for i, x in enumerate([.2, .1, .01, .06, .06, .06, .06, .06, .06, .06])]; w.feed(S(1.1, load=[0] * 7, move="raising")); r = make("t", "pick up", False, "lost it", w.events); self.assertEqual((r.owner, r.crosses), ("arm", "hand")); self.assertIn("Careful", r.text())
    def test_what_is_usual_is_not_blamed(self):
        w = Watcher(); w.feed(S(0, hand=(.05, 0, 1), goal=[0, 0, 1], move="reaching", settled=True)); E = [as_dict(e) for e in w.events]; u = Usual.learn([E] * 10); r = make("t", "pick up", False, "x", w.events, usual=u); self.assertIsNone(r.diverged); self.assertIn("look at the pictures", r.text())
        w = Watcher(); w.feed(S(0, hand=(.2, 0, 1), goal=[0, 0, 1], move="reaching", settled=True)); self.assertIsNotNone(make("t", "pick up", False, "x", w.events, usual=u).diverged)


class TestRest(Box):
    def test_gate(self):
        T, F = True, False; yes = lambda o, n: decide(o, n)[0]
        self.assertTrue(yes(dict(a=[T] * 6 + [F] * 6), dict(a=[T] * 12))); self.assertFalse(yes(dict(a=[T] * 12), dict(a=[T] * 12)))
        self.assertFalse(yes(dict(a=[T] * 11 + [F]), dict(a=[T] * 12)), "one lucky room is not enough"); self.assertFalse(yes(dict(a=[T, F]), dict(a=[T, T])), "too few runs")
        self.assertFalse(yes(dict(a=[F] * 12, b=[T] * 12), dict(a=[T] * 12, b=[T] * 10 + [F] * 2)), "b got worse"); self.assertFalse(yes(dict(a=[F] * 12, b=[T] * 12), dict(a=[T] * 12)), "b was left out")
        self.assertTrue(yes(dict(a=[F] * 12, b=[T] * 36), dict(a=[T] * 12, b=[T] * 34 + [F] * 2)), "one or two of 36 is noise")
    def test_stubborn_rooms_first(self):
        from g1harness.coordinator import sort_out
        r = lambda room, right, owner="hand": dict(part="gear", room=room, right=right, report=dict(owner=owner)); G = sort_out([r(1, False, "arm"), r(1, False, "arm"), r(1, True), r(2, False), r(2, True), r(2, True), r(3, True), r(3, True), r(3, True)]); self.assertEqual({o: [g["room"] for g in v] for o, v in G.items()}, {"arm": [1]})
    def test_memory(self):
        m = Memory(os.path.join(self.d, "m.jsonl")); a = m.save("x", "closed early", "lost it", dict(part="filter"), owner="hand"); m.save("y", "walked", "ok", dict(part="gear")); self.assertEqual([e["id"] for e in m.recall(part="filter")], [a]); b = m.save("x", "closed early", "lost it", dict(part="filter"), cause="arm swung past", corrects=a); self.assertEqual([e["id"] for e in m.recall(part="filter")], [b]); self.assertEqual(m.recall(part="piston"), [])
    def test_answers_are_checked(self):
        d = runner.job(os.path.join(self.d, "j"), "do it", {"a": ("text", ""), "b": ("list", "")}); self.assertEqual(runner.open_jobs([d]), [d]); open(os.path.join(d, "answer.json"), "w").write('{"a": "x"}')
        with self.assertRaises(ValueError): runner.answer(d)
        open(os.path.join(d, "answer.json"), "w").write('{"a": "x", "b": []}'); self.assertEqual(runner.open_jobs([d]), [])


class TestWatch(Box):
    def setUp(self):
        super().setUp(); import cv2, numpy as np
        self.v = os.path.join(self.d, "v.avi"); w = cv2.VideoWriter(self.v, cv2.VideoWriter_fourcc(*"MJPG"), 10, (320, 180)); [w.write(np.full((180, 320, 3), i % 255, np.uint8)) for i in range(300)]; w.release(); self.old = watch.TASKS; watch.TASKS = os.path.join(self.d, "tasks")
    def tearDown(self): watch.TASKS = self.old; super().tearDown()
    def put(self, d, a): json.dump(a, open(os.path.join(d, "answer.json"), "w"))
    def play(self, W, word, sure="seen", time=3.):
        state, J = watch.step(W); self.assertEqual(state, "overview"); self.put(J[0], dict(what="w", phases=[], moments={o: [dict(start=1, end=4, why="y")] for o in watch.OWNERS})); state, J = watch.step(W); self.assertEqual((state, len(J)), ("owners", 4)); self.brief = open(os.path.join(J[0], "BRIEF.md")).read(); self.assertTrue(os.path.exists(os.path.join(J[0], "sheets", "moment_1.jpg")))
        for d in J: self.put(d, dict(seen=[dict(time=time, what="x", sure=sure)], do=[], dont=[], body_differs="", skill={}, unsure=[]))
        state, J = watch.step(W); self.assertEqual(state, "together"); self.put(J[0], dict(task=word, do=["d"], dont=["n"], behaviour="b", skills=[dict(name="Turn Part", owner="hand", steps=["a"])], practice=[], open=[])); self.assertEqual(watch.step(W), ("done", []))
    def test_watch_rewatch_and_back(self):
        W = watch.start("t", self.v); self.play(W, "first"); T = os.path.dirname(W); read = lambda: open(os.path.join(T, "TASK.md")).read(); self.assertIn("first", read()); self.assertTrue(os.path.exists(os.path.join(T, "skills", "turn-part.md")))
        W2 = watch.start("t", self.v, failures="the gear fell"); self.assertIn("the gear fell", open(os.path.join(W2, "1_overview", "BRIEF.md")).read()); self.play(W2, "second"); self.assertIn("the gear fell", self.brief); self.assertIn("second", read()); watch.use("t", 1); self.assertIn("first", read())
    def test_times_outside_the_video_are_refused(self):
        with self.assertRaises(ValueError): self.play(watch.start("t", self.v), "x", time=99.)
    def test_unmarked_statements_are_refused(self):
        with self.assertRaises(ValueError): self.play(watch.start("t", self.v), "x", sure="surely")


if __name__ == "__main__": unittest.main()
