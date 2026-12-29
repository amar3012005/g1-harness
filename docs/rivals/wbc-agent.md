# WBC-Agent: what to take into our harness

Studied 25 December 2026. Nothing was run with our robot, no weights were downloaded, nothing in the harness was changed.

Labels: **[P]** WBC-Agent paper, **[W]** its website, **[S]** ScaleBFM paper, code or model page, **[O]** our own files, **[C]** computed here, **[D]** design choice of mine, not a measured fact.

Sources: [paper 2612.32725v1](https://arxiv.org/html/2612.32725) (20 Dec 2026, CC BY 4.0, no appendix), [site](https://wbc-agent.github.io/), [repo](https://github.com/sihengz02/WBC-Agent) (README and release plan only, no code), [ScaleBFM 2607.15163](https://arxiv.org/abs/2607.15163), [HANDOFF 2606.06493](https://arxiv.org/abs/2606.06493), [HuGo 2609.30594](https://arxiv.org/abs/2609.30594), [WB-RSI 2611.41697](https://arxiv.org/abs/2611.41697), [ATLAS 2611.39194](https://arxiv.org/abs/2611.39194).

## 1. What to take, ranked

1. **A gate that re-runs everything a change can break.** Without it WBC-Agent broke 12 skills over six rounds, with it 0 [P]. In our own "take" log, 44 tries repeated a world that an earlier version had solved, and 23 of those failed [C].
2. **An Explorer that reads the library and invents the next challenge.** Success rose from 15.0 % at 175 agent-hours to 67.1 % at 1,372 as the library grew to 188 skills [W].
3. **An Executor that only picks finished skills.** 13.0 s of model time and 3.4 steps per task, 67 % solved; the same class of model driving the body directly reached at most 8.8 % [P].
4. **Known limits stored with each skill.** They tell the Explorer what to repair and the Executor when not to use a skill [P].
5. **Body-part goals.** Same five skills: 100 % with body-part goals, 78 % with full joint motion, 28 % with three-point control [P].
6. **Senses that come from challenges, not rules:** look by moving (50 to 100 %), feel weight by tracking error (38 to 94 %), correct the camera using the own arm (13 to 94 %) [P].
7. **A sealed test of our own** in five groups, scored on success, thinking time and steps.
8. **First with true state, then with own senses.** Programs lost 12.1 points on average in that step (99.6 to 87.5 %), and the button lost 28 [P]. We already work from own senses, so use true state only to find out whether the body or the seeing is the problem.

## 2. How WBC-Agent works

| Part | What it does | What is not told |
|---|---|---|
| Exploration Agent (Claude Opus 5.5) | Reads programs, interfaces, records and known limits; searches the web for tasks people expect of humanoids; proposes a missing skill, a repair or a composition; writes goal, simulated scene and yes/no success check | Prompts; how it proves its own check cannot be cheated |
| Skill Development Agent | Writes a program that gives goals for chosen body parts; sees which criteria failed, logs and key pictures; may read true state | Tries per skill |
| Verification | Separate from development, held-out seeds, then regression tests | Pass mark, number of seeds |
| Library gate | Finds dependent skills by code analysis; accepts only if every affected test passes at least as often as recorded | Treatment of luck |
| Robustness tests | Noise, delay, changed dynamics, pushes. A failure is recorded as a limit; it does **not** reject the skill | Strengths used |
| Grounding Agent (GPT-6.1 Sol) | Swaps true state for robot senses behind the same interface; chooses its own vision models | Hours needed |
| Execution Agent (GPT-6.1 Sol) | One look, one skill with arguments or "finished", repeat | What the clock includes besides model time |

Published example of a challenge: "Get the bottle out from under the table"; check: bottle held 0.6 m up, no contact with furniture. The solution reuses `crawl_under`, `reach` and `pick_up` [P, Fig. 2].

Real plans shown: `pickup_object`, `turn_in_place_holding`, `drop_in_any_bin`; and `crawl_under`, `walk_forward` twice, `carry_box` [W].

### Results

| Group (60 tasks x 4 seeds) | Solved | Model time | Steps |
|---|---|---|---|
| Locomotion | 46/48 (96 %) | 9.1 s | 2.8 |
| Whole body | 45/80 (56 %) | 13.8 s | 3.6 |
| Tabletop | 24/40 (60 %) | 17.4 s | 4.2 |
| Articulated | 25/32 (78 %) | 6.5 s | 1.6 |
| Cross-category | 21/40 (52 %) | 17.1 s | 4.4 |
| **All** | **161/240 (67 %)** | **13.0 s, $0.033** | **3.4** |

| Agent-hours | 175 | 345 | 527 | 854 | 1,372 |
|---|---|---|---|---|---|
| Solved | 15.0 % | 30.0 % | 39.6 % | 48.3 % | 67.1 % (60.9 to 72.7) |

That is about 7.3 agent-hours per skill (1,372 / 188) [C]. **It is not fast learning.** It is slow, parallel learning that makes later action fast.

| From true state to own senses (64 tries each) | True state | Own senses | Trained copy |
|---|---|---|---|
| Pick up box | 100 | 100 | 100 |
| Open drawer | 100 | 95.3 | 100 |
| Place bottle | 98.4 | 82.8 | 76.6 |
| Press button | 100 | 71.9 | 32.8 |

The program beat the trained copy on average (87.5 against 77.3 %). That supports staying without training.

**Weak points they name:** larger or heavier things than practised, targets out of reach, difficult contact, changed appearance. Real-robot success rates are not published; only demonstrations are.

## 3. WBC-Bench: everything that is public

100 tasks: locomotion 26, whole body 20, tabletop 16, articulated 18, cross-category 20; 36 are long, about 5 scene variants each. Only these 20 are named on the site [W]. "Rule" is what is stated, not the exact check.

| # | Task | Rule as stated |
|---|---|---|
| 1 | Squeeze through a gap | Sidestep through 30 to 45 cm, touch no furniture |
| 2 | Climb stairs | 3 to 6 steps, stop on the landing |
| 3 | Crawl under a barrier | Bar untouched, stand up on the other side |
| 4 | Cross a balance beam | Walk its length, 10 to 20 cm wide |
| 5 | Pick up an object | From floor to waist height |
| 6 | Push an office chair | To a set position and angle at the desk |
| 7 | Push a loaded cart | Through a doorway, stop on the mark |
| 8 | Lift a box onto a shelf | Pick, carry, set on the mark |
| 9 | Place an object on a shelf | Shelf height varies |
| 10 | Take an object from a drawer | Drawer stays still |
| 11 | Water a plant | Tilt so that the pour goes into the pot |
| 12 | Wipe a spill | At least 95 %, with the back of a hand |
| 13 | Open a drawer | To a set opening; load and friction vary |
| 14 | Open a pedal bin | Hold lid open with the foot, then release |
| 15 | Flip a light switch | To the requested position |
| 16 | Close a cabinet door | Hinge stiffness and width vary |
| 17 | Carry a bottle over an obstacle | Deliver to a second desk, bring back |
| 18 | Throw away rubbish | Pick, carry, press pedal, drop in |
| 19 | Move a bottle | Low platform, desk, and back |
| 20 | Fetch a bottle from the oven | Open, take, close with the free hand |

The paper also mentions taking an object from beneath a bed and carrying a box upstairs. I found no names for the remaining tasks.

## 4. The controller

### ScaleBFM

| Question | Finding |
|---|---|
| Code | [Public](https://github.com/zengweishuai/ScaleBFM), but **no licence file**, so reuse rights are unclear |
| Weights | [Public](https://huggingface.co/WeishuaiZeng/ScaleBFM), model card says MIT; third-party data has its own terms |
| Files (not downloaded) | M: `model_22200.pt`, 72,856,655 bytes. XL: 239,257,015 bytes. Whole repository 9.09 GB |
| Size | M 3.00 million, XL 9.91 million parameters |
| Reads | Last 3 body states and actions, 6 future targets for up to 14 links, mask |
| Gives | 29 joint targets, 50 times a second. **No fingers** |
| Modes | 8 fixed ones: pelvis; hands; pelvis and hands; hands and feet; pelvis, hands and feet; upper body; upper body and pelvis; all 14 links. No free choice of any mask |
| Shipped runner | Demands CUDA and TensorRT: **does not start on a Mac** |
| Without NVIDIA | The network is plain PyTorch. A [third party](https://github.com/ChRis98Wang/scalebfm-loco/blob/HEAD/docs/SCALEBFM_SIM_CHAIN_20260909.md) reports the official M weights in MuJoCo with the policy on a CPU (worst p95 about 1.42 ms, on their machine) |
| Speed here | Network with **random** weights on this M5 Max, one thread, machine under heavy load: M 2.9 ms median, 13.7 ms p99; XL 7.9 and 99.9 ms. SONIC in the same session: 4.3 and 22.8 ms. Budget: 20 ms [C] |

Its strengths: 97.8 % on its own test set against 59.4 % for SONIC, in global mode [S]. Its warning: in local mode it falls to 25.5 % on that set.

**Hand accuracy is not clearly better.** The third party reports 5 to 7 cm mean link error over 962 motions, and 1.2 to 4.1 cm when standing still with tiny targets. Our own joint loop already gets a standing hand to 3 to 7 mm [O]. The gain would be in moving body, feet and hands together, not in fine gripping.

### Compared

| Controller | Goal it takes | Public weights | Licence | On this Mac | Verdict |
|---|---|---|---|---|---|
| **GEAR-SONIC** (ours) | Joint motion, three points, or human skeleton | Yes; our variant 45.9 + 149.8 MB | NVIDIA Open Model; code Apache-2.0 | Runs today | Keep |
| **ScaleBFM** | 8 body-part modes | Yes | Weights MIT, code none shown | Needs a port | Trial |
| [HANDOFF](https://github.com/lzyang2000/HANDOFF) | Speed, body height, wrist positions (10 numbers) | Yes, 1.2 MB ONNX | None shown | Likely, untested | Simple second trial; no wrist direction |
| [BFM-Zero](https://github.com/LeCAR-Lab/BFM-Zero) | Goal, reward or motion as a hidden code | Yes | Custom | Untested | Hard to steer by body part |
| ECHO (2611.25778) | Motion | Yes | Apache-2.0 / MIT | Linux deployment | No advantage for us |
| P-BFM (2610.15833) | Motion plus depth for terrain | Unclear | Custom | Unknown | Watch for stairs |
| METATRON, Ada-BFM | Not checked in depth | No public code found | - | - | Not usable |

SONIC's own three-point mode was strong at a narrow gate (97.5 %) but weak at lifting a box (24.9 %, rising to 72.3 % after one short geometry hint) [HuGo]. So part of its weakness is how it is commanded.

### Is ScaleBFM a realistic upgrade?

**Yes as a trial, no as a replacement now.** Reasons for: small, fast enough, public weights, and a clear result in WBC-Agent's test. Reasons against: that test is the authors' own and covers five skills; the config I read shows flat ground; hands may be loaded with only 0 to 1 kg in training; Dex3 fingers and our own walking would need fresh work; the code has no licence.

Trial [D], after Amar allows the 73 MB download and the licence question is settled:

1. Write `g1harness/body/scalebfm.py` from the paper's description, with its own joint gains.
2. Same 20 starts, SONIC and ScaleBFM: stand, reach at 5 heights, squat, reach to the floor, carry 0.5, 1 and 2 kg, step while holding a hand still.
3. Switch only for modes where it wins on the paired test and never falls more often. Both can stay in the library; a switch between them during movement needs its own test.

## 5. Where we stand

| Need | We have | Missing |
|---|---|---|
| Immutable versions, rollback | `g1harness/library.py` | Limits and tests per skill; "take" and "go there" are not in it |
| Fair comparison | `g1harness/gate.py`: paired starts, luck at most 10 % | Dependencies are typed by hand in `coordinator.py` (`USES`, `STEPS`) |
| Worlds | 11 rooms and a course; `table-THING-N` | Challenges other than walk-to and take |
| Referee | `homes/taking.py`, `verdict()` in `homes/serve.py` | One general referee |
| Quick action | `homes/serve.py` | A chooser of skills |

Useful facts:

- **Learning speed:** 295 tries, 84 versions, 2.65 h of work for "take", ending at 14 of 15 on known kinds [O, C]. That is faster than WBC-Agent's average of 7.3 agent-hours, but the skills and pass marks differ, so it is no fair race.
- **Thinking:** two logged errands show 27.9 s of pauses (20 orders, fridge) and 114.4 s (37 orders, bathroom, not reached) [C]. The agent steers too finely; it should call skills.
- **Pictures matter:** HuGo reached 52.6 % with text, events and key pictures together, and 30 to 32 % with any one alone.
- **Moving parts are there.** Compiled models contain: kitchen-1 14 cabinet hinges and 9 drawers; kitchen-10 11 and 3; bedroom-301 8 chest and 9 desk drawers; home-12 14 door hinges; fridges, ovens and microwaves too [C]. Whether our hands can work their handles is untested.
- **Videos:** our own test gave no proof that a video helps (29 of 40, against 34 of 40 with words) [O]. ATLAS lifted real floor pickups from 25 to 63 % by correcting the hand's error during the reach. Use video as a source of challenges and a rough motion, then learn by trying.

## 6. Design

Everything in this section is a proposal [D]. Principle: **the agent gets its body, its goal and what truly happened.** The harness may be strict about truth, never talkative about method.

### 6.1 Explorer

| File | Content |
|---|---|
| `homes/explore/explorer.py` | Runs one agent. It sees skill cards, results and the list of worlds. It writes one `challenge.json`. Web search is for ideas only |
| `homes/explore/build.py` | Turns the file into a world from `homes/world.py`, `homes/table.py` or `../worlds`; no code from the agent |
| `homes/explore/referee.py` | The only judge. Fixed list of physical facts |
| `homes/explore/check.py` | Tests the challenge itself before anyone practises |
| `homes/explore/queue.jsonl` | Challenges, origin, state, results |

```json
{"kind": "repair", "goal": "Take the bottle from the low table.",
 "why": "take: 4 of 5 below 0.78 m unknown",
 "world": "table-wine", "vary": {"top_m": [0.55, 0.75], "mass_x": [1.0, 1.5]},
 "true_at_end": [["held", "target", 2.0], ["raised", "target", 0.05]],
 "true_always": [["standing"], ["untouched", "furniture_except_table"]],
 "limit_s": 60, "uses": ["go", "take"]}
```

The number in `why` only illustrates the format.

**Facts the referee knows:** standing; body in place X; target raised, held, resting at X, inside X; joint opened by N; contact with X; force on X; other things moved; time. Each is read from physics at every step. "Held" keeps today's rule: more than 5 cm up and held for at least 95 of 100 ticks over 2 s.

**Why it cannot easily be fooled:**

1. The skill runs in the closed process we already have and never sees challenge checks, seeds or the simulator.
2. The Explorer chooses facts and numbers but cannot write judging code. New facts are added by a person.
3. `check.py` rejects a challenge if it is already solved at the start, or solved by standing still, falling, random arm movement or pushing the thing away.
4. It rejects unstable worlds: things must rest for 2 s before the start.
5. It asks for a **witness**: true-state placement shows that the end state exists and the hand can reach it. This does not prove the task can be done; after three failed rounds it is parked as "not shown possible", not deleted.
6. Practice seeds and exam seeds are separate; exam seeds stay hidden.
7. Every new kind of check gets ten wins and ten failures looked at by a second judge once. Any disagreement blocks the kind.

"Cannot be fooled" is a goal, not a proof. The last step exists for that reason.

**Choosing the next challenge:** first a repair that several tasks need, then a composition, then something new. Prefer challenges solved in 20 to 80 % of five trial runs: always or never solved teaches little. Provoke senses by changing worlds (heavier thing, hidden edge, camera turned by 2 degrees), not by adding advice.

### 6.2 Library gate

| File | Change |
|---|---|
| `g1harness/library.py` | Card per version: what it does, arguments, start and end conditions, record, `limits`, `tests`, `needs` |
| `g1harness/depends.py` (new) | Reads imports and skill calls from the code, and records actual calls during runs. Replaces `USES` and `STEPS` |
| `g1harness/regress.py` (new) | Finds all skills that depend on the change, including indirect ones, and runs their stored tests |
| `g1harness/gate.py` | Two questions: is the new one better, and does it break nothing |
| `homes/try_take.py` | Later a general `try.py SKILL CHALLENGE` |

Rules:

1. **Better:** keep today's paired test.
2. **Breaks nothing:** each affected test needs at least its recorded passes on the same 10 starts. If it is one short, run 10 fresh paired starts and let the paired rule decide. The paper has no such second look; without it, luck would reject good skills.
3. **Fresh starts:** 10 hidden ones before a promotion, replaced after use. Today the same rooms serve every gate, so a skill can grow used to them.
4. **Limits:** heavier, slipperier, sensor noise, 40 ms delay, push. Failures go on the card, for example "fails above 0.8 kg", and make a repair challenge. They do not block.
5. **Honest wording:** 14 of 15 shows at least about 72 % (95 % confidence); 29 of 29 is needed for 90 % [O]. The card shows counts, never just "works".
6. **Order:** cheapest and most often broken test first, stop when hopeless.

### 6.3 Fast Executor

| File | Content |
|---|---|
| `homes/act.py` | Goal in, one skill at a time, until finished or stopped |
| `homes/cards.py` | Prints promoted skills in one line each: name, arguments, needs, limits, counts |
| `homes/skills/` | `go`, `take`, `set_down`, `open_joint`, `look_for` and others, called through one function |

1. World and model session are warm before the goal arrives.
2. One request: goal, two pictures, own state, cards, last result. Answer: one line on what it sees, one line why, **one** skill call or "finished".
3. While a skill moves, the next look is prepared. The robot keeps balancing while the model thinks; the world does not pause.
4. After each skill the robot checks the result with its own senses. The hidden referee speaks only at the end.
5. A failed skill may be tried once more from a changed position. Then choose another way or stop honestly.
6. Unknown need: call `look_for`; if no skill fits, report the gap to the Explorer. Writing new code belongs to practice, not to a live errand.

Targets: first movement within 5 s, model time at most 15 s for a task of 3 to 4 skills. The second comes from 13.0 s and 3.4 steps [P]; the first is mine. Model choice should be measured: same 10 errands, two or three models, success first and time second.

### 6.4 Our benchmark: G1-Home-24

| File | Content |
|---|---|
| `homes/bench/tasks.json` | 24 tasks in the challenge format, sealed by digest |
| `homes/bench/run.py` | Runs, records films, gives counts with 95 % range, model time, steps, falls |
| `homes/bench/seeds.json` | Four hidden starts per task; not readable by learning agents |

"Now" means that a related skill exists today, not that the task will pass. "Try" means the parts exist but nobody has shown it. "Body?" means the controller may not allow it.

| # | Task | Rule | State |
|---|---|---|---|
| **Move** | | | |
| 1 | Go to a named room | Middle of body inside, standing 2 s | Now |
| 2 | Stand in front of the fridge | At most 0.6 m, facing it within 30 degrees | Now |
| 3 | Go through a narrow gap | 45 to 60 cm, furniture untouched | Try |
| 4 | Cross rough ground | End zone reached, no fall | Now |
| 5 | Go up a ramp and stop on top | Standing 2 s in the zone | Try |
| 6 | Climb three low steps | Both feet on top, 2 s | Body? |
| **Whole body** | | | |
| 7 | Pass under a low bar | Bar untouched, upright afterwards | Body? |
| 8 | Pick a thing up from the floor | More than 0.6 m up, held 2 s | Body? |
| 9 | Take from a low table, 45 to 60 cm | As "held" | Try |
| 10 | Carry a box with two hands for 3 m | Never below 0.5 m, in the zone | Try |
| 11 | Push a chair to a mark | Within 15 cm, chair upright | Try |
| **Table** | | | |
| 12 | Take a known kind of thing | As "held" | Now |
| 13 | Take an unknown thing | As "held", kind never practised | Now |
| 14 | Take the named one of three | Others move less than 3 cm | Try |
| 15 | Set a thing down on a mark | Within 8 cm, upright, hand free, 2 s | Try |
| 16 | Hand over from left to right | Held by the other hand only, 2 s | Try |
| **Moving parts** | | | |
| 17 | Open a drawer | At least 15 cm, stays 1 s | Try |
| 18 | Close a cabinet door | At most 5 degrees open | Try |
| 19 | Open the fridge | At least 60 degrees | Try |
| 20 | Push open a room door and go through | In the next room, standing | Try |
| **Long** | | | |
| 21 | Bring a thing from one table to another | Rules 12 and 15 | Try |
| 22 | Put a thing in the bin | Resting inside, 2 s | Try |
| 23 | Take a thing out of a drawer | Drawer moves less than 5 cm while taking | Body? |
| 24 | Find a thing in another room and bring it | At the start point, held | Try |

A light switch is left out: the rooms have the object, but I found no movable joint for it.

**Order of work:** give each task five trial runs with true state before sealing it. Tasks no version can physically do stay in the table as "body limit" and are reported separately, so the score does not hide them.

**Size:** 24 x 4 = 96 runs. At 50 % solved, the 95 % range is about 40 to 60 % [C], so it shows large gains, not differences of a few points. Logged errands ran at roughly twice real time (397 robot-seconds in 204 s) [C]; at 90 robot-seconds per run that gives about 72 minutes plus model time. One robot at a time, as `out/robot.lock` demands.

**Compare three versions on the same starts:** agent steering directly; Executor with today's library; Executor after each ten new skills. That shows whether learning, rather than the model, brings the gain.

## 7. Order of building

| Step | Build | Finished when |
|---|---|---|
| 1 | Cards, dependencies, regression; bring in "take" and "go there" | A deliberately broken "see" is refused because "take" fails |
| 2 | General referee and `check.py` | Four cheats fail: stand still, fall, push away, already solved |
| 3 | First 10 bench tasks and the baseline | Sealed counts exist |
| 4 | Executor | Beats direct steering in success or time on the same starts |
| 5 | Explorer | Of 10 challenges, at least 8 pass `check.py`, and a repair improves a hidden test |
| 6 | ScaleBFM trial | Paired result, whichever way it goes |

The gate comes before the Explorer: more challenges mean more changes, and each change can break something.

## 8. Not established

- The other WBC-Bench tasks, exact success checks, prompts, pass marks, and how invented checks are protected from cheating.
- Hardware, number of parallel agents and cost of the 1,372 agent-hours.
- Success rates on the real robot.
- Behaviour of real ScaleBFM weights on this Mac, with Dex3 hands or loads. Apple GPU speed was not measured; my first test hung or was starved and I stopped it.
- Whether SONIC can crawl, pick from the floor or climb steps with our hands.
- Whether handles in our rooms can be worked at all.
- The 23 of 44 failed repeats are not a clean regression rate: versions, worlds and tries were chosen during learning.
