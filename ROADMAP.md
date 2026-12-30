# Roadmap

Written 29 December 2026. The aim: **a robot that rehearses in its own imagination while it acts, feels with its hands, and earns its reflexes, with agent-written code and no training.**

We have not found anyone who combines those. That is from [our survey](docs/physical-ai/REPORT.md) of 25 December 2026, not a proof, and this field moves weekly. Check again before claiming it anywhere. "Agents write robot skills without training" alone is **not** new.

Every item has a "done when". Until then it is not done.

## The whole loop, in one command

What we are building: **one sentence in, a proven skill out.** It may start from a video, but does not need one. The robot plans it stage by stage, gives each part of the body its own work, a coordinator leads, they try, fail, repair, and remember. Checked against the code on 31 December 2026:

| Stage | Today | Missing |
|---|---|---|
| 1. Find the right video | by hand | **not built** |
| 2. Understand it | `g1harness/watch.py`: overview, then each part watches its own moments. Used for two tasks | our one test found no gain: 29 of 40 with a video, 34 of 40 without |
| 3. Plan stage by stage | `plan.json`, checked by code (`homes/learn/plan.py`) | plans converted from `TASK.md` hold checks in words; the robot cannot run those |
| 4. Work for each part | owners (`owners/`), part agents (`homes/team_round.py`), one specialist (`homes/specialist.py`) | in `./g1 learn` they get it from the plan; the two older ways still do not |
| 5. Coordinator leads | `./g1 learn` leads from start to end | only skills in the home harness |
| 6. Try, fail, find whose fault | any task written as a challenge | faults no check looks for go to the coordinator |
| 7. Repair, keep only what is better | gate and rollback in both harnesses | in `./g1 learn` it starts by itself; the gate for a changed old skill is still started by hand |
| 8. Remember and recall | `brain/`, built 31 December: shared by coordinator, parts and executor, found by ICARUS | not yet shown to help |
| 9. Sink into a reflex | a proven plan runs without an agent and falls back to learning | that is not yet a reflex: the [spec](docs/skill-promotion.md) and its gate 1 are not built |

### The work, in order

| # | Work | Done when |
|---|---|---|
| 1 | Close the round of 24 December that is still open (finish it or give it up). It locks `g1harness/` and `owners/` | **done** 31 December: given up, nothing accepted, both drafts kept |
| 2 | `plan.json`: stages with owner, skill, start, check, what to do on failure. Written by the coordinator, checked by code | **done**: 18 kinds of wrong plans refused, both old tasks converted |
| 3 | `./g1 learn "GOAL"`: one driver through all stages, which can stop and go on, with a money cap | **done**: `homes.learn.test_loop`, also stopped after every single step |
| 4 | Failure to owner in the home harness: the first broken check of the plan names the part, its specialist gets the saved moment | **done**: 11 of 11 made-up faults |
| 5 | Memory in every round, also `./g1 improve` | **done**, tested in both |
| 6 | Set aside. Video search: several candidates, choose by view, whole body visible and licence; a person agrees before a download | for three goals a person agrees with the choice |
| 7 | First real run of the whole loop on **one** new task, one robot | **done** 31 December, with a report, not a skill: goal reached in 7 of 13 runs at the first place, 0 of 7 at the second. [What broke](notes/results.md#first-real-run-of-the-whole-loop) |
| 7b | A new plan must not throw away what already half works: the coordinator gets the score of every skill so far, and a new plan is tried beside the old one, not instead of it | the same task proven at 4 of 5 new places |
| 8 | Does memory help? Same task, same money, with and without (`G1_BRAIN=0`), rules written first | a number, whichever way it goes |
| 9 | Does the video help? The same way | a number |
| 10 | Promotion: a skill proven often enough runs without the agent, and falls back when it fails | first reflex through gate 1 (29 of 29) |
| 11 | Rehearse from this very moment (bet one below), inside step 6 of the loop | see bet one |

## 0. Make it runnable by others

| Item | Done when |
|---|---|
| Make the [sandbox](https://github.com/amar3012005/virtual-matrix-sandbox) installable as a package, with a script that restores `third_party/` | a fresh clone passes `./g1test` and `homes.test_practice` on a second machine |
| Remove absolute paths (`tools/one`, `homes/*/try`, film makers) | no `/Users/` left outside run records |
| `requirements.txt` with pinned versions and a script that fetches the models under their licences | one command sets it up |
| One test command for all test files | it runs everything; today only some groups are re-run after changes |
| Choose a licence | `LICENSE` file, third-party notices |
| Run tests on every push | a red push is visible |

## 1. Bet one: rehearse from this very moment

The strongest candidate for something new. Before a hard step the robot freezes its state, tries several ways in the sandbox from exactly there, and does the best one. Imagination used **while acting**, not only while learning. `homes/moment.py` already copies a moment exactly; that is the part others mostly lack.

| Step | Done when |
|---|---|
| `bot.imagine(options)`: run N variants from now, return what the referee-free senses would say | gives the same answer twice for the same moment |
| Imagine only from what the robot can sense (its own estimate, not the simulator's truth) | no read of true state inside the rehearsal |
| Use it before the grip | same 16 places, with and without: a difference chance alone would give less than 1 time in 20 |
| Keep it fast enough to wait for | thinking pause under 2 s |

**Main risk:** the rehearsal world is rebuilt from cameras and touch, and may differ from what is really there. Measure that gap first.

## 2. Bet two: touch reflexes that earn their place

| Step | Done when |
|---|---|
| Does touch help at all? Same cases with and without | answered with numbers. **This was never measured** |
| R1 "stop when felt" as its own small program with its papers | passes gate 1 of the [promotion spec](docs/skill-promotion.md): 29 of 29 |
| A guard the agent did not write | 1,000 random wrong inputs, no order outside limits |
| R2 "meet in the middle", R3 "keep the grip" | same gates |
| Promote and demote by itself from counted runs; a person approves any step toward hardware | two failures in 50 demote a reflex |

## 3. Bet three: does one agent per body part beat one agent?

Nobody has shown it either way, and our two small tests went against it (0 of 5 vs 1 of 5; a finger specialist made 14 of 16 into 13 of 16). The fair test is worth publishing whichever way it goes.

| Step | Done when |
|---|---|
| Every specialist change is tested on the 16 places automatically, free | a worse version can never be kept |
| Specialist gets a moment, many replays, and may not stop after one | it reports what it tried |
| At least 6 paired rounds, same model, money and time, rules written first | a result, or an honest "no difference" |
| Split by kind of work (plan, write, check) as a third arm | same pairs |

## 4. A library that only grows better

| Item | Done when |
|---|---|
| Carrying while walking on the shelf | a kept skill passes the gate with proof and limits |
| Open the fridge and drawers, then "tomato from the fridge" | solved by the referee |
| Pick up from the floor | it has never worked |
| Connect the full five-part restack job to the current skills | one run start to end |
| Run all 24 bench challenges and publish the table | a score per version |
| Explorer proposes, referee accepts, library grows overnight | share solved rises across rounds |

## 5. Show where we stand

| Item | Done when |
|---|---|
| Run our harness on a public G1 + Dex3 test (for example AA-Robotics-Sim) | our number beside theirs |
| Head to head with RAX on its humanoid branch | same tasks, same money |
| 8 s holding reported beside 2 s everywhere | no result with only 2 s |
| Unseen exam for touch (`homes/final6.py`) | run once, reported as it falls |

## 6. Toward a real G1

| Item | Done when |
|---|---|
| Record real G1 sensor logs and delay; tune the simulator to them | measured latency known. The balance controller falls from about 20 ms delay without compensation |
| Estimate state from sensors only, everywhere | no skill reads simulator truth |
| Shadow mode, then gated steps with a person at the stop button | gates 5 and 6 of the spec |

## Not doing

Training networks. Long rulebooks for agents. Claims from the simulator about the real robot. More robots at once than the machine can carry.

## Suggested order

the loop, 1 to 9 → 0 → bet two's first question (cheap, answers much) → bet one → the fair test of bet three → library → comparisons → hardware. Paid agent rounds are started on purpose, one at a time, with a money cap.
