"""The harness lets its hand agent write the habit "take it".  .venv python -m homes.hold_round"""
import os, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "tools"))
from g1harness import runner
import agents_live
H = os.path.join(ROOT, "homes", "hold")
BRIEF = """# I am a Unitree G1
This body is mine: legs, waist, two arms, two three-fingered hands, eyes. 

**My goal:** somebody points at a thing on a table, and I take it and hold it. Any thing, also ones I have never seen, on my own.

`skill/take.py` with `def take(bot, ahead, left, up)` is what I have written so far. It is mine to keep, change or replace. `BODY.md`: what I can sense and move. `WHAT_I_CAN_DO.md`: what my parts can do. `earlier/`: versions of mine, `earlier/RESULTS.md` what each of them did. Everything else in this folder is my own past.

**New since my last round:** my hands have skin, I feel pressure (end of BODY.md). And there is a skill, `careful-grip`, about lining up arms, wrists and finger joints; it was written after my last version, with measurements I did not have.

`./try cup-7` lets me do it for real and shows me what happened. How I work, what I try and how often, and when I am finished is my decision. After 45 minutes the round ends by itself; what is in `skill/` then is what counts, and it should be a version that has shown it works.

It counts when I still stand 2 seconds later with the thing held. Afterwards I meet things I have never practised with."""
if __name__ == "__main__":
    runner.job(H, BRIEF, {"works": ("text", "what works, with numbers from my tries"), "fails": ("text", "what still fails and why"), "lessons": ("list", "short sentences worth remembering for every later grip"), "missing": ("text", "what my body or my orders lack most")})
    bad = agents_live.work(H, dollars=10, minutes=45, more=("Bash(./try:*)",)) if runner.answer(H) is None else None
    print("agent stopped: " + bad if bad else "agent finished"); open(H + ".done", "w").write(bad or "ok")
