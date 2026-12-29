# From practised skill to reflex: the promotion spec

Draft 1, 25 December 2026. How a skill that an agent has practised in the simulator gets into the code that runs in the G1's control loop. The gates and numbers are our proposal; no standard for this exists that we know of. Where a number comes from a measurement or a source, it says so.

## 1. The idea in one picture

| Layer | Speed | What runs there | Who may change it |
|---|---|---|---|
| **Think** | seconds | the agent: looks, plans, picks a skill, repairs code | the agent, any time |
| **Skill** | about 1 to 50 orders per second | saved Python skill: walk there, choose the grip, bring the hands in | the agent, through the harness gate |
| **Reflex** | 50 per second at first, later up to 500 for the fingers | small compiled programs: stop when felt, close until held, keep the grip | only through this spec |
| **Balance** | 50 per second | SONIC, frozen | nobody |
| **Motors** | 500 per second in Unitree's own examples | position, stiffness and damping per joint | nobody |

**We never promote a whole skill.** "Take it" is about 1,000 lines with cameras, searching and planning. It needs time to think and would block the loop. We cut out the parts that must react faster than thinking and promote only those. The skill stays above and switches them on.

## 2. What can become a reflex

A part qualifies only if all are true:
1. It uses only what the body feels at once: joint angles, joint torque, tilt, touch. No camera, no agent, no file, no network.
2. It fits in a small state machine: a handful of states, fixed memory, no open-ended loop.
3. It has one job, a clear start, a clear end and a time limit.
4. It proved useful in at least two different skills or on at least three kinds of things. Otherwise it is a trick, not a reflex.

From "take it", three parts fit:

| Candidate | What it does | Uses |
|---|---|---|
| **R1 stop when felt** | the hand freezes the moment it feels more than a set force | touch |
| **R2 meet in the middle** | both hands close in; the one that touches first waits for the other | touch, joint error |
| **R3 keep the grip** | corrects height and depth, keeps pressing evenly while the robot carries | joint angles, touch |

R1 goes first: it is the smallest, and the easiest to prove wrong.

## 3. The six gates

A candidate goes through them in order. Failing one sends it back to the agent with the recording of the failure.

**Gate 1: Reliable.** Frozen version, fresh cases it never practised with, no retries, every run counted.
- To enter: 29 of 29. That shows at least 90 % with 95 % confidence.
- Before it touches a real robot: 59 of 59, which shows at least 95 %. With failures, more runs are needed: 97 of 100 shows only 92 %.
- For comparison: two clean runs, the rule RAX uses, show only 22 %. That is good for keeping a skill in a library, but far too little for the control loop.
- It must also beat the skill without the reflex in the same cases (our existing gate, `g1harness/gate.py`).

**Gate 2: Predictable.** Rewritten in C++ with fixed memory.
- Same recorded input in Python and C++: orders differ by less than 0.001 rad, over every recorded run.
- Worst case, not average: under 1 ms at 50 per second, under 0.2 ms at 500 per second, measured on the robot's own computer over 1 million steps.
- No waiting, no memory requests, no camera, no language model inside.

**Gate 3: Safe.** A separate guard, not written by the agent, checks every order after the reflex:
- joint ends with a margin of 0.05 rad, joint speed, change of speed, torque and hand force
- limits come from Unitree's data sheet; we start at half of them
- missing, frozen or impossible sensor values: the reflex lets go of control within one step
- time limit reached: hold still, then hand back to the skill
- the balance layer always wins: if the robot leans too far, all hand reflexes pause

We try to break it on purpose: 1,000 runs with random wrong inputs, and not one order may pass the guard outside the limits.

**Gate 4: Robust.** Gate 1 again with a rougher world: friction 0.4 to 1.2, weight half to double, touch noise tripled, single cells dead, 0 to 40 ms extra delay, 1 cm errors in where the thing is. At least 90 % must still work, and it may never fall or break a limit.

**Gate 5: Shadow.** The reflex runs on the real G1 but its orders are only written down. A person controls the robot. We compare what it would have done with what happened, for at least 1 hour and 100 contacts. It moves up when it has no dangerous order and no more than 1 false alarm per 100 contacts.

**Gate 6: In control, step by step.** Robot on its safety line, a person at the emergency stop.
1. fingers only, soft things, a quarter of the allowed force
2. one arm, light things
3. both arms, standing
4. while walking

20 clean runs per step. Any fall, broken limit or emergency stop sends it back to gate 3. **A person approves every step here. No agent can promote its own work.**

## 4. After promotion

- **One step back, always.** The previous version stays loaded. Switching back takes one order and no new build.
- **It can be demoted.** The harness counts every use. Two failures in the last 50, or one broken limit, and the skill runs without the reflex until it has been repaired.
- **The agent may tune, not rewrite.** It can choose the force and the thing's width inside fixed limits. Changing the code means all gates again.
- **Every reflex carries its papers:** code version, results of each gate, limits, known failures, date and the person who approved it.

```json
{
  "name": "stop-when-felt",
  "version": 1,
  "from_skill": "take-it/084",
  "inputs": ["touch.left.total", "touch.right.total", "joints"],
  "outputs": ["fingers", "arms"],
  "rate_hz": 50,
  "time_limit_s": 4,
  "agent_may_set": {"force_n": [1, 15]},
  "gates": {"reliable": null, "predictable": null, "safe": null, "robust": null, "shadow": null, "control": null},
  "fallback": "hold",
  "approved_by": null
}
```

## 5. Where "take it" stands today

| Gate | Today | Missing |
|---|---|---|
| 1 Reliable | 14 of 15 first tries (shows at least 72 %), all with kinds of things it had practised with | new things, more runs, comparison with and without touch |
| 2 Predictable | Python only; the three parts are still mixed into `both.py` | cutting them out, C++, timing |
| 3 Safe | orders are clipped to 0.01 rad before a joint's end; no separate guard for speed, torque or hand force | the guard. In 11 recorded runs the arms reached 5.2 rad/s and a wrist came within 0.04 rad of its end, less than the margin above |
| 4 Robust | one fixed noise pattern | the rougher world |
| 5 Shadow | nothing | a real G1 with Dex3 hands and touch |
| 6 In control | nothing | gates 1 to 5 |

**So nothing is ready for promotion yet.** R1 works on its own in one check: two hands swinging together pressed with 32 N without it and 2.5 N with it.

Speeds were measured from recordings with 25 pictures per second, so short peaks may have been higher.

## 6. First steps

1. Cut R1 out of the skill as its own small program, with its papers.
2. Build the guard. Every later reflex needs it.
3. Run gate 1 for R1, with and without touch on the same cases. That also answers whether touch helps.
4. Write the C++ version and compare it with the recordings.
5. Gate 4 in the simulator.

All five need no real robot.

## 7. What others have shown

- Splitting slow thinking from a fast touch loop works: Panasonic's T-Rex plans at about 5 Hz and corrects by touch at about 20 Hz; 65 % success with touch, 42 % without ([source](https://news.panasonic.com/global/press/en261105-2)). It is trained on data, ours is not.
- 50 per second for the controller and 500 for the motor orders is common on the G1; see [our notes](../../virtual-matrix-sandbox/docs/reflex_research/notes/15_g1_hardware.md).
- Moving skills into one fast trained network costs reliability: 10.4 % on average in one study, and far more on new ground; see [our notes](../../virtual-matrix-sandbox/docs/reflex_research/notes/12_promotion.md). That is why we translate the code instead of training a copy.
- **Closest work:** [WBC-Agent](https://arxiv.org/abs/2612.32725) (20 December 2026) lets agents write skill programs for the G1 and also turns some into trained policies. On four skills the programs reached 87.5 % and the trained policies 77.3 %. Again a reason to translate, not to train.
- We found nobody who translates agent-written code directly into a tested touch reflex with gates like these. That may be our own contribution, once it works.
