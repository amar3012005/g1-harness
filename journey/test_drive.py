"""python -m journey.test_drive      no robot: skills that crash, hang, sleep, flood or hoard always end, with a clear reason; a busy computer is never the skill's fault"""
import os, tempfile, time
from journey import body as JB
from homes.fast import clock as CL


class W: steps = 0; t0 = 0


class Stub:
    def __init__(self, w): self.w = w
    def _t(self): return self.w.steps * .02
    def feel(self): return dict(ok=True)
    def wait(self, s=.1): self.w.steps += 5


def run(code, **limit):
    d = tempfile.mkdtemp(prefix="drive"); open(os.path.join(d, "take.py"), "w").write("import os, sys, time, math\ndef take(bot):\n" + "".join("    %s\n" % l for l in code.split("\n"))); old = dict(JB.LIMIT), JB.Body; JB.LIMIT.update(limit); JB.Body = Stub; t = time.time()
    try: e, T = JB.drive(W(), d, "import take\ntake.take(bot)\n", wall=100)
    except JB.Busy as x: e, T = "BUSY " + str(x), []
    finally: JB.LIMIT.clear(); JB.LIMIT.update(old[0]); JB.Body = old[1]
    return e, T, time.time() - t


CASES = [      # what, code, limits made smaller for the test, words the reason must have, seconds it may take
    ("runs to its end", "bot.wait(.1); bot.note('fine')", {}, "", 5),
    ("raises", "bot.wait(.1); 1 / 0", {}, "ZeroDivisionError", 5),
    ("process dies", "bot.wait(.1); print('last words', file=sys.stderr, flush=True); os._exit(3)", {}, "the code process ended: last words", 5),
    ("endless loop", "while True: pass", {}, "thought for more than 20 s", 26),
    ("sleeps", "time.sleep(1000)", dict(sleep=4), "slept for 4 s", 8),
    ("sleeps again and again", "while True: time.sleep(.5); bot.wait(.1)", dict(asleep=4), "slept too long", 9),
    ("asks for ever", "while True: bot.feel()", dict(still=4), "without my body moving on", 14),
    ("prints 200 MB", "for i in range(200000): print('x' * 1000)", {}, "", 25),
    ("200 MB of errors", "for i in range(200000): print('x' * 1000, file=sys.stderr)", {}, "", 25),
    ("20000 notes", "for i in range(20000): bot.note('n' * 200)", {}, "", 40),
    ("hoards memory", "L = []\nwhile True: L.append(bytearray(b'x' * 10000000))", dict(memory=1e9), "memory", 15),
    ("unknown order", "bot.fly()", {}, "there is no fly in my body", 5)]
if __name__ == "__main__":
    for what, code, limit, word, most in CASES:
        e, T, s = run(code, **limit); assert (word in e) if word else e == "", (what, e); assert s < most, (what, s); print("ok  %-24s %5.1f s  %s" % (what, s, e.strip().splitlines()[-1][:100] if e else "no error"), flush=True)
    a, b = (run("bot.note(str(list({'apple', 'cup', 'mug', 'box', 'wine'})))")[1] for _ in range(2)); assert a == b, (a, b); print("ok  sets have the same order every time")
    real = CL.state; t0 = time.time(); CL.state = lambda pid: CL.State(.1, time.time() - t0, 1e6)      # as if it waited for a free core all the time
    try: e, _, s = run("time.sleep(1000)", busy=4)
    finally: CL.state = real
    assert e.startswith("BUSY"), e; print("ok  a busy computer: %s" % e)
