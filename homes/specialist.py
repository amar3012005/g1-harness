"""One specialist for one part of the body.  It gets the part's files, one failed try, and `./replay`: the robot goes on from a moment before the failure with the specialist's present code.
python -m homes.specialist HARNESS --try 1 --from 17.8 [--dollars .5] [--minutes 25] [--prepare]
HARNESS: a harness copy that has homes/hold (skill, try).  Costs model calls unless --prepare, which only lays out the folder."""
import argparse, json, os, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MODEL = "claude-haiku-5-5"
MINE = ("take.py", "both.py", "grips.py", "body.py", "reflex.py")      # everything about holding: the only files this specialist may change (not walking, not eyes)

REPLAY = '''#!/usr/bin/env python3
"""./replay [SECOND]: the robot goes on from that second of the failed try (%(at)s without one; 0 is the whole try) with my present files"""
import os, re, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); hold = %(hold)r
for f in %(mine)r:
    try: compile(open(os.path.join(here, "skill", f)).read(), f, "exec")
    except SyntaxError as x: sys.exit("NOT RUN: %%s line %%s: %%s" %% (f, x.lineno, x.msg))
    shutil.copy(os.path.join(here, "skill", f), os.path.join(hold, "skill", f))
T = os.path.join(hold, "tries"); before = set(os.listdir(T))
out = subprocess.run([os.path.join(hold, "try"), "--from", %(n)r, sys.argv[1] if len(sys.argv) > 1 else %(at)r], capture_output=True, text=True, timeout=600).stdout
new = sorted(set(os.listdir(T)) - before)
for l in out.splitlines():
    if l.startswith(("Went on", "NOT RUN", "## ")): print(l[:400])
if new:
    r = os.path.join(T, new[-1]); shutil.rmtree(os.path.join(here, "last"), ignore_errors=True); os.makedirs(os.path.join(here, "last"))
    for f in ("calls.txt", "try.json", "pictures.jpg", "prints.txt"):
        if os.path.exists(os.path.join(r, f)): shutil.copy(os.path.join(r, f), os.path.join(here, "last", f))
    if os.path.exists(os.path.join(r, "calls.txt")):
        text = "".join(m.group(1) for m in (re.search(r"  NOTE (.*)$", l) for l in open(os.path.join(r, "calls.txt"))) if m)
        notes = [x for x in text.split(" ## ") if x]
        print("notes of this run (the whole record is in last/):"); print("\\n".join(x[:260] for x in notes[-18:]))
'''

BRIEF = """# I am the hands of a Unitree G1
I own everything about holding: both hands and fingers, the wrists, and how a thing is approached, gripped, lifted and held, and I think as that part. Somebody else owns eyes and walking. I change only %(mine)s in `skill/`; the rest there I may read.

**My task:** somebody points at a thing on a table and at a blue mark on the floor. The thing is to be in my hands and at the mark.

**What happened:** %(what)s

`./replay` lets me go on from second %(at)s of exactly that try with my present files; `./replay 9` from second 9, `./replay 0` the whole try. The robot is put back as it was then. Until that second my code must ask and order the same as before; if it does not, it says NOT RUN. A replay takes about 7 to 15 seconds and costs nearly nothing: I can make many.
`skill/reflex.py` is called every 0.1 s while I walk with the thing. `bot.grip(...)` changes my hold while I walk (see `BODY.md`). `last/` holds the record of my latest replay, `try0/` the record of the failed try.%(earlier)s

I keep changes small and general: no numbers that fit only this one thing. My work is finished when the thing stays in my hands, or when I cannot get further."""

NEEDS = {"cause": ("text", "what made it fail, with the numbers that show it"), "changed": ("text", "what I changed, or nothing"), "result": ("text", "what ./replay showed at the end"), "unsure": ("text", "what I am not sure of")}


def lay(harness, n, at, earlier=None):
    """-> the specialist's folder, inside the harness copy"""
    harness = os.path.abspath(harness); hold = os.path.join(harness, "homes", "hold"); rec = os.path.join(hold, "tries", "%04d" % int(n))
    J = json.load(open(os.path.join(rec, "try.json"))); F = os.path.join(harness, "homes", "hands")
    if os.path.exists(F): raise SystemExit("%s exists already: move it away first, its work must not be overwritten" % F)
    shutil.copytree(os.path.join(hold, "skill"), os.path.join(F, "skill"), ignore=shutil.ignore_patterns("__pycache__")); os.makedirs(os.path.join(F, "try0"))
    for x in ("calls.txt", "try.json", "pictures.jpg"): shutil.copy(os.path.join(rec, x), os.path.join(F, "try0", x))
    shutil.copy(os.path.join(hold, "BODY.md"), os.path.join(F, "BODY.md"))
    open(os.path.join(F, "BODY.md"), "a").write("\n\n## Changing my hold while I walk\n`bot.grip(side, tighter=0., joints=None, wrist=None)`: tighter closes every bent finger joint of that hand by so many radians (negative opens). joints: 7 radians added to the targets [thumb turn, thumb 1, thumb 2, index 1, index 2, middle 1, middle 2]. wrist: [roll, pitch, yaw] radians added to the wrist. At most 0.3 (wrist 0.15) per call. It gives back the targets now.\n")
    open(os.path.join(F, "replay"), "w").write(REPLAY % dict(at=str(at), n=str(int(n)), hold=hold, mine=MINE)); os.chmod(os.path.join(F, "replay"), 0o755)
    ev = "; ".join("%.1f s %s" % tuple(e) for e in J["events"])
    what = "in try %d, %s: %s. %s." % (int(n), J["thing"], J["why"], ev)
    sys.path.insert(0, ROOT)
    from g1harness import runner
    if earlier: shutil.copy(earlier, os.path.join(F, "earlier.json"))
    runner.job(F, BRIEF % dict(what=what, at=at, mine=", ".join(MINE), earlier="\n`earlier.json` is what I found the last time I worked on this try." if earlier else ""), NEEDS)
    return F


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__); a.add_argument("harness"); a.add_argument("--try", dest="n", required=True); a.add_argument("--from", dest="at", required=True)
    a.add_argument("--dollars", type=float, default=.5); a.add_argument("--minutes", type=float, default=25); a.add_argument("--prepare", action="store_true"); a.add_argument("--work", action="store_true", help="the folder is laid out: start the agent"); a.add_argument("--earlier", help="my own answer.json of an earlier round")
    o = a.parse_args(); F = os.path.join(os.path.abspath(o.harness), "homes", "hands") if o.work else lay(o.harness, o.n, o.at, o.earlier)
    if o.prepare: sys.exit(print("laid out:", F))
    sys.path[:0] = [os.path.join(ROOT, "tools"), ROOT]
    from g1harness import runner
    import agents_live
    runner.MODEL = MODEL
    bad = agents_live.work(F, dollars=o.dollars, minutes=o.minutes, more=("Bash(./replay)", "Bash(./replay:*)"))
    print("stopped: %s" % bad if bad else "finished", "| answer:", runner.answer(F))
