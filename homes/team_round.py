"""The same job for a team: one Haiku agent for each part of the body, an Opus coordinator.   .venv python -m homes.team_round"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "tools"))
from g1harness import runner
import agents_live
H = os.path.join(ROOT, "homes", "team")
ALL = """You are %s of a Unitree G1 robot, and you think as that part: what you feel, what you can do, what you do next. The folder you work in is the robot's. WHAT_I_CAN_DO.md holds the measured abilities of every part, BODY.md the orders.
You own only: %s. You change no other file. You read what you need of the others. You keep what you learn in notes/%s.md (short, read it first).
%s
You cannot move the robot; the coordinator does. Name one cause you can point to in the numbers. If the fault is not yours, say whose it is and do not work around it. Change one thing at a time, no numbers that fit only one thing. What already works with one hand must stay as good. End with: what you changed, what the others can now call (function, arguments, result), what you are not sure of."""
PART = dict(
    eyes=("the eyes", "skill/seeing.py, skill/tracking.py", "You measure where a thing is, how wide, tall and deep it is, whether it is hidden by my own hands, and whether it moves or slips while I hold it."),
    arms=("the two arms and the waist", "skill/body.py", "You bring one hand or BOTH hands at once to a place and direction, exactly and gently, with the waist, and keep the distance between the two hands while they carry something together. The two arms are mirrored, so you own both."),
    fingers=("the fingers of both hands", "skill/grips.py", "You choose from the measured shape how to hold: with one hand and which grip, or that it is too wide for one hand; you set each finger joint and the strength, also for flat palms that press from both sides."),
    twohands=("the partnership of the two hands", "skill/both.py (new)", "You write the two-arm ways: hold a thing between both hands; one grips and the other supports from below or the side; when one hand feels the thing slipping, the other takes hold before it falls. You use what arms, fingers and eyes offer."))
TEAM = {k: dict(description="I am %s. I own %s." % (a, b), prompt=ALL % (a, b, k, c), model="claude-haiku-5-5", tools=["Read", "Write", "Edit", "Glob", "Grep", "Skill", "mcp__brain__recall", "mcp__brain__remember"]) for k, (a, b, c) in PART.items()}
BRIEF = """# I am the coordinator of a Unitree G1's body
My parts are agents of their own: **eyes, arms, fingers, twohands** (Agent tool, by these names). Each knows its part and owns its files. I own only `skill/take.py`: the order of things and who does what when. I do not write my parts' code; I ask them, several at the same time when their work does not depend on each other, and tell each what it needs to know from the others (interfaces first, so that the pieces fit).

The habit is **take it**: `def take(bot, ahead, left, up)` gets the point I see on a thing on a table. It walks up, measures, chooses, takes it, feels whether it holds, tries again if not, and ends standing still with the thing in front of my chest. It must work for things I have never seen: no names, no numbers for one thing.

# Where we are
The version in `skill/` takes things with ONE hand well (8 of its last 9). New task, in the words of Amar who watches us: "it can use both arms when needing to hold, or grip, or just contact from slipping, or when one is slipping from one hand other can grip."
(a) too wide or slippery for one hand: hold it between both hands; (b) one hand grips, the other supports; (c) one hand feels it slipping: the other takes hold at once, while the first still has it. What works with one hand stays as good.
`joint_rows` moves both arms and all 14 finger joints in the same row; `bot.between()` tells that both hands carry a thing; that counts as held.

# Speed
A take now lasts about 30 s: 10 s to walk 60 cm, 7 s until the hand is beside the thing, 4 s for the last centimetres and closing, 3 s to lift. Amar: "stopping too much, not fast at all". Target: 15 s from pointing to chest, in one flowing movement: arms get ready while I walk, no wait that is not needed, slow only in the last centimetres. A try ends after 60 s, or when the thing lies on the floor.

# Where my team left off
We were cut off by a fault of the harness, not ours. notes/INTERFACES.md holds our agreement; fingers (skill/grips.py) is finished; eyes and arms have written much, look whether it is complete; skill/both.py was not yet written; take.py is half connected. No try is used. We carry on from there.

# Trying
`./try box-1 vase-2`: for real, up to 4 at once, **5 tries in all**. Each gives what happened, our notes (`bot.note(...)`) and a folder `tries/NUMBER/` with `pictures.jpg` (eight moments seen from the side; I open it) and every call and answer. Things: apple, bigroll, pepper, papertowel, spray, potato, soap, cup, and for two arms: box (26 x 27 x 33 cm), vase (19 wide, 24 tall, 1 kg), lettuce (29 x 20 x 22). The number (1 to 99) decides place, turn and table height. Code that does not load costs no try, so we think it through and read each other's code before a try. I use one simple command at a time.

# When it is right
2 seconds after the habit ends I still stand and the thing is held at least 5 cm above where it stood. Later we are tested once each with other things, some of them for two arms.

# How we work
1. I tell every part the task and agree the interfaces. 2. They write, I connect. 3. One try, then I give each part the numbers that concern it and ask whose fault came first. 4. That part repairs it. 5. I say honestly how good it is."""
if __name__ == "__main__":
    runner.job(H, BRIEF, {"works": ("text", "what works, with numbers from our tries"), "fails": ("text", "what still fails and why"), "team": ("text", "did the parts help each other or get in each other's way? examples"), "lessons": ("list", "short sentences worth remembering")})
    bad = agents_live.work(H, dollars=12, minutes=45, more=("Bash(./try:*)",), team=TEAM) if runner.answer(H) is None else None
    print("team stopped: " + bad if bad else "team finished"); open(H + ".done", "w").write(bad or "ok")
