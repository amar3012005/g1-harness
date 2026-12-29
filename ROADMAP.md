# Roadmap

Written 29 December 2026. The aim: **a robot that rehearses in its own imagination while it acts, feels with its hands, and earns its reflexes, with agent-written code and no training.**

We have not found anyone who combines those. That is from [our survey](docs/physical-ai/REPORT.md) of 25 December 2026, not a proof, and this field moves weekly. Check again before claiming it anywhere. "Agents write robot skills without training" alone is **not** new.

Every item has a "done when". Until then it is not done.

## 0. Make it runnable by others (first, or nothing else counts)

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

0 → bet two's first question (cheap, answers much) → bet one → the fair test of bet three → library → comparisons → hardware. Paid agent rounds are started on purpose, one at a time, with a money cap.
