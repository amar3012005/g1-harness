# Unitree RobotSkills: what we should take

25 December 2026. Source: `rivals/robotskills`, commit d47e565. Paths marked **RS** are inside `rivals/robotskills/skills/`. Paths without a mark are inside `g1-harness/`. Trials are in `rivals/_try/robotskills`. No robot run of ours was started.

## In short

- RobotSkills is a set of 16 separate skills for wheeled or fixed robots (R1-D, R1-7a, G1-D) with two-finger grippers. An agent looks and decides; ordinary code moves. It is not a harness: most skills share no code, and I found no comparison of old against new versions and no rollback.
- Its grips do not carry over to our three-fingered hands. Its **checks around the movement** do.
- Best piece: check the whole arm path before moving. I moved it to our G1 body and it caught 83 of 83 bad made-up paths with no false refusal for the table. Our skill checks the end posture only, and 77 of those 83 bad paths ended in a posture clear of the table.
- Their time goes to waiting for the model. Ours goes to running the robot. So our quickest win for learning speed is something we already own: many tries at once.

## Ranked list (gain per effort)

Work is a rough guess in lines of code, not a measurement.

### 1. Run the tries of one order at the same time
- **What:** `./try a b c d` runs its things one after the other. `homes/fan.py` already runs many robots at once, but `homes/try_take.py` does not use it.
- **Evidence (our own logs, not theirs):** last round `homes/hold.stream.jsonl`: 1,916 of 2,215 s were spent inside `./try`. Earlier round `homes/out/hold.stream.1.jsonl`: 586 of 1,208 s. In the last round the 116 tries add up to 3,616 robot seconds; the longest try of each version adds up to 1,301. So the most that running each version's tries together could save is a factor of 2.8 in try time. The real factor is lower and not measured.
- **What prompted it:** they split every run into model time and robot time (RS `r1d-plates-to-counter/docs/experience.md:58`: 33.8 of 64.4 minutes waiting for the model). We should print that split too.
- **Where:** `homes/try_take.py`, the `for a in A` loop. About 20 lines. The lock file exists so that only one robot runs at a time; whether several may run is Amar's decision.
- **Needs:** nothing new, runs on the Mac. **Origin:** ours.

### 2. Check the whole arm path before moving
- **What:** every row of a planned movement is tested against table, body and other arm. The answer is one plain sentence, for example "my left_wrist_yaw_link would come within 0.4 cm of table".
- **Files:** RS `r1d-microwave-bread/src/motion/self_clearance.py:19-85` (MuJoCo, like us). Same idea: RS `r1d-plates-to-counter/src/r1d_plates/guard.py:153-222`, RS `r1d-sandwich/src/ik/ik_path.py:176-224`, RS `r17a-bathroom-tidy/src/r1task/real/motion.py:196`.
- **Evidence:** theirs: no before-and-after number for the check alone. The bathroom skill went from 0 or 1 of 5 things (22 November) to 5 of 5 (26 November) after several changes together, one of them "plan the whole path before moving" (RS `r17a-bathroom-tidy/docs/lessons.md`, section 1). Mine: trial A below.
- **Where:** a new order `check(rows, table=[edge, top])` in `homes/serve.py` (`Hands`), with the body-only model in `homes/robot.py` (`Kin`). The agent passes the table **it measured**, never the simulator's truth. `homes/final_versions/with_touch/body.py:81` (`clearance`) looks at one posture only. The same code can become part of the guard that `docs/skill-promotion.md`, gate 3, still lacks.
- **Pure?** Yes. It tells the agent about its own body; it does not say what to do.
- **Work:** about 80 lines, my version is `rivals/_try/robotskills/pathcheck.py`. **Needs:** MuJoCo, no graphics card.
- **Copy with changes.** On our G1 the original would take the legs for arms, because both names start with `left_`. The thing to be gripped must be allowed to touch the hand. **Licence:** Apache-2.0.

### 3. Smooth timing for joint rows
- **What:** turns a list of postures into rows with limited speed and limited change of speed, slower at corners.
- **File:** RS `r17a-bathroom-tidy/src/r1task/real/link.py:49-87`, `plan_timing`. Only numpy.
- **Evidence:** theirs, on the real arm, together with 50 Hz control and more damping: jitter of the ordered speed from 0.028 to 0.0037 rad/s, peak change of speed from 25.6 to at most 2.8 rad/s2 (RS `r17a-bathroom-tidy/docs/lessons.md:33`). Mine: trial B, same duration, peak change of speed 36.0 to 3.8 rad/s2.
- **Why ours is rough:** `body.py` (`send`, 10 rows at a time) joins straight pieces of 0.2 s, so the ordered speed jumps five times a second.
- **Where:** offered beside `joint_rows`, used in `blend`, `swing`, `flow` of `body.py`. About 40 lines. **Copy.** **Licence:** Apache-2.0.
- **Not known:** whether the simulated robot then drops fewer things or may move faster. That needs a paired test with `g1harness/gate.py`.

### 4. Failure kinds and practice per part
- **What:** each failure gets one of ten kinds (perceive, plan, grasp, drop, collide, place, topple, regress, unsure, other), plus "setup", which does not count. Parts are practised alone; a part may join the whole job only after 8 of its last 10 tries worked.
- **Files:** RS `r17a-bathroom-tidy/src/r1task/core/subtask.py:10-37` and `core/trial.py:11-117`. Standard library only.
- **Evidence:** theirs: a single action worked about 40 % of the time, so five in a row less than 2 % (RS `r17a-bathroom-tidy/docs/lessons.md:15`); no number for the practice method itself. Ours: of 180 failures in `homes/hold/tries.json`, 77 were "lifted it, then lost it", 40 "never touched it", 40 "knocked over or moved". 47 times the same thing in the same place failed again for the same reason as the try before.
- **Where:** `homes/try_take.py` writes the kind; `g1harness/library.py` keeps the count per part. The output may state the plain fact "same failure as last time here" and give no advice.
- **Work:** about 100 lines. **Copy** the kinds and the counting. 8 of 10 is a practice mark, not a proof; our gates stay stricter. **Licence:** Apache-2.0.

### 5. Replay a failure before running the robot again
- **What:** keep what the robot saw, ordered and felt in each try, and test a repair on it first.
- **Evidence:** theirs: a working rule, "Replay offline first, then go to the real robot" (RS `r17a-bathroom-tidy/docs/lessons.md`), no number.
- **Ours:** `homes/taking.py` returns the full movement (`reel`), and `try_take.py` throws it away. Only result, reason and seconds stay.
- **Limit:** a replay can test seeing, choosing a grip, planning and the path check. It cannot tell whether a changed grip would hold; that needs the simulator.
- **Work:** about 60 lines to save, more for replaying camera answers. **Rebuild**, their recordings do not fit ours.

### 6. An answer is valid only for the picture it was based on
- **What:** fast code follows the things all the time. The slow agent gets a round number with its picture and must return it. If the world moved on, or the picture is too old, the answer is refused.
- **File:** RS `r17a-three-cups/three_cups/game.py`: `evidence` 126-160, `select` 162-172, `reveal` 174-188 (thing still for 0.35 s, last sight at most 0.25 s old, agent's picture at most 5 s old).
- **Evidence:** theirs: none stated. Mine: trial C.
- **Where:** between the agent and our habits: `homes/serve.py`, and later the reflex layer. Today "while my code thinks, the world waits" (`homes/hold/BODY.md`); on a real G1 it will not wait. Needed for anything that moves.
- **Work:** about 50 lines for the rule. **Copy the rule**; the follower itself is made for three cups on a flat table. **Licence:** Apache-2.0.

### 7. Measurements that expire, and one form for every answer
- **What:** each measured place keeps its source, its expected error, and where the robot stood. After 2 cm or 1 degree of own movement it counts as old for fine work, and the answer says why. Every order returns the same short form: worked or not, code, what was ordered, what was measured.
- **Files:** RS `r1d-microwave-bread/src/steps/world.py:28-172`, `src/motion/results.py`, `src/steps/runtime.py` (`Outcome`, `Fail`, time limit with time left to clean up).
- **Evidence:** theirs: places drifted 25 cm and 32 degrees in 55 minutes (RS `r1d-microwave-bread/references/lessons.md:56`). No success number.
- **Where:** a helper the agent may use, `homes/serve.py`. Matters for whole-home jobs more than for one table.
- **Work:** about 120 lines, mostly **copy**. The limits must fit a walking robot, which sways; not checked. **Licence:** Apache-2.0.

### 8. For the real G1: hold against gravity, stop when blocked
- **What:** add the torque that carries the arm, plus friction and a slow correction, to each joint order. Separately: freeze when a joint stays behind its order by more than a set angle.
- **Files:** RS `r1d-chess/src/r1d_chess/robot/r1d_torque_ff.py` (176 lines), RS `r1d-chess/docs/r1d_joint_tracking_feedforward.md:68-75`; blocked-arm stop in RS `r1d-plates-to-counter/src/r1d_plates/guard.py:193-222` (0.07 rad).
- **Evidence:** theirs, on a real R1-D: joint error 49 to 71 mrad without, 28 to 29 with gravity, about 10 with everything; hand error 27 to 40 mm (left) and 20 to 29 mm (right) down to 5.7 and 6.2 mm.
- **Where:** below the skill, in the later control loop. In the simulator our skill already adds up joint errors itself (`body.py`, `corr`). The blocked-arm stop is worth trying earlier, because our skin does not cover the whole hand.
- **Work:** 200 to 300 lines plus measuring on the real robot. The friction values are for their motors and must not be copied. **Copy the structure.** **Licence:** Apache-2.0.

## What I ran on this Mac

Apple M5 Max, Python 3.12, MuJoCo 4.2.0, numpy 2.5.5, own environment from PyPI. All scenes are made up.

| Trial | Result |
|---|---|
| **A. Path check on our G1 body** (`t_path.py`) | 254 arm paths to places above a table, half of them through a raised point. 83 really went into the table (measured separately with another MuJoCo function, 4 times denser). Caught 83, missed 0. Of 155 paths with at least 2 cm of room, 0 refused because of the table. 77 of the 83 bad paths ended in a posture clear of the table. 24 other refusals: upper arm within 1 cm of the chest; I did not check whether these are justified. 0.1 to 0.4 ms per row in two runs, so at most about 22 ms for a 60-row movement |
| **B. Smooth timing** (`t_timing.py`) | 200 made-up 14-joint paths of 2.8 s, medians. Ours: peak speed 1.00 rad/s, change of speed 36.0 rad/s2, jerk 1,799 rad/s3. Theirs: 1.08, 3.8 and 62. 0.8 ms to compute, leaves the path by up to 0.012 rad. These are orders, not measured movement. Ours stops at each point, theirs only slows down |
| **C. Three cups** (`t_cups.py`) | 100 made-up shuffles per setting, cup places given with 2 mm noise, no pictures. 30 per second: right 99, 94 and 100 of 100 at 0.6, 0.3 and 0.2 s per swap, otherwise no answer, never a wrong cup. 10 per second: 100 of 100. 5 per second: always "lost", as designed (gap limit 0.18 s). Old choices refused 100 of 100 |
| **D. Arm solver** (`t_ik.py`) | 200 reachable hand poses, arm only. Ours 200 solved, median 11.5 ms. Theirs (microwave) 195 from one start, 200 from our four starts, 10.3 ms. Same room to the joint ends. **No gain, so we keep ours** |
| **E. Their offline tests** | Bathroom: 35 passed, 5 skipped. I left out 3 tests of start-up checks and site profiles, because the start-up check looks for hardware. Plates, guard and kinematics only: 5 passed, 2 skipped, 1 failed. The failure: the robot file they ship does not have the checksum their own test expects |

Trial A and the table in it use the same body shapes for the check and for the truth. It shows that the method works, not that our body model equals the real G1.

## How their skills are built

- **Folder:** `skills/<robot>-<task>/` with `SKILL.md`, README, safety page, settings, code, tests without robot (`docs/skill-conventions.md`). Hard rules are only three: a `SKILL.md`; a header with `name` (same as the folder) and `description` (at most 1,024 characters); shell scripts without syntax errors.
- **How the agent acts:** shell commands, a local service, or MCP tools. The good ones refuse unsafe orders with a reason and return a picture taken after the movement.
- **New skill or robot:** copy a folder. Shared code is copied too, or linked to another skill (`r1d-fold-clothes` links to `r1d-sandwich`). The clearest robot description I saw is in navigation (RS `g1d-r1d-navigation/src/navi_agent/robots/profile.py`).
- **Seeing:** mostly the model points in a picture, then stereo, two views or a known plane give the place. Special detectors for plates, cups and boards.
- **Two hands:** folding uses separate orders for both hands with a check first. The plate planner keeps both hands rigid to each other, but needs an `isaac` package that is not in the repository, so it cannot run.
- **Fast reflex elsewhere:** navigation cuts the speed from the laser scanner without asking the model (RS `g1d-r1d-navigation/src/navi_agent/services/lidar.py`). `limit_forward` and `path_min` are plain geometry. Later we could feed them from our depth picture for walking.
- **Skill card:** each part lists when it applies, how it fails, how to check it and the evidence, with a status such as "verified" or "unreliable" (RS `r17a-bathroom-tidy/docs/skills.md`). Good model for our library entries.

## Numbers they report

| Skill | Reported | Source (RS) |
|---|---|---|
| Bathroom, 5 things | first full 5 of 5 in 11.5 min; over runs 68 to 76: toothpaste 8 of 8, black brush 7 of 9, cream brush 8 of 9, hand wash 8 of 8 | `r17a-bathroom-tidy/docs/lessons.md`, `docs/skills.md:78,106` |
| Plates | 3 of 3 plates in 64.4 min | `r1d-plates-to-counter/docs/experience.md:58` |
| Sandwich | from 55.7 min and 99 model calls to 26.9 min and 41 calls | `r1d-sandwich/references/RESULTS.md` |
| Pens | full run on average 20.6 to 43.6 min, depending on the model; no success rate | `r17a-marker-sort/README.md:101` |
| Bottle from the side | 3 of 11; 2 of 3 with repeated centring | `r1d-meeting-room-tidy/references/side_grasp.md:7` |

I found no success rate for chess, gomoku, folding, microwave, navigation or the three cups. Tests are small, on known things in a prepared place. The main README says some videos are sped up or cut. None of these numbers can be compared with our 14 of 15.

## What our "take it" would need to be a valid skill there

Must have:
1. Folder `g1-take-it/`.
2. `SKILL.md` with `name: g1-take-it` and a `description` of what it does and when to use it.

Expected by their conventions:
3. Units and frames: metres, radians, ahead / left / up from the floor.
4. How to call it: `take(bot, ahead, left, up)`, start conditions, how it ends, when to stop.
5. What it can do: 14 of 15 on known kinds of things; not tested on unknown ones; simulator only.
6. The code from `homes/final_versions/with_touch/`, `ability.json` as settings, and a list of packages.
7. README, safety page, Chinese versions, and tests that need no robot.

The real obstacle is not the format. Our code calls `bot`, which exists only in our simulator. A skill for others needs that body interface shipped along, or a version for the real G1. Our `body_skills/skills/careful-grip/SKILL.md` already has the right kind of header.

## What not to take

- **Their arm solvers** (robokit, warp, pinocchio): ours solved every test pose. I did not run robokit or warp.
- **Grips, plate, cup and board detectors, all tuned numbers:** made for two-finger grippers and one room.
- **The plate planner** (`planning/grasp_plan.py`): parts are missing.
- **Long lists of rules in SKILL.md:** they tie a skill to one room and go against our pure harness. Our agent should get facts from its body instead.
- **`subagent_rules.md` in the meeting-room skill:** it tells agents to brush aside safety worries and never hand back.
- **The reverse check in `guard.py` (`drive`):** it only prints a line and drives on.
- **One folder per skill with copied code:** our library with versions and rollback is better.
- **SAM3 for cutting out things:** optional even there, and they report that it kept failing in the same kinds of places (RS `r17a-bathroom-tidy/docs/lessons.md:98`). Weights `sam3.pt` and `bpe_simple_vocab_16e6.txt.gz`; the parts I read give no size or licence. Not downloaded.
- **Chess error diary:** its own page says it does not prove better grasps.

## Where each piece comes from

| Piece | Origin | Licence |
|---|---|---|
| Path check, timing, failure kinds, three cups, records, answers, feedforward | RobotSkills, commit d47e565 | Apache-2.0 (repository `LICENSE`) |
| `r1d-sandwich/src/ik/*` | says it was copied from an internal project "r1-ik" | no separate licence found; repository licence |
| `r1d.urdf` in the plates skill | unitree_ros | BSD-3-Clause (`THIRD_PARTY_NOTICES.md`) |
| `r1d-chess/third_party/robot_runtime` | third party | Apache-2.0 |

When we copy: keep the licence text and copyright lines, and note in the file that we changed it.

## Not established

- Whether any of these raises our success rate. That needs paired runs with our harness, which I was not allowed to start.
- How much faster `./try` gets with several robots at once on this Mac.
- Whether the path check would have prevented our real failures: the ordered movements of old tries were not kept.
- How the path check behaves with a thing on the table and while both arms carry: not tried.
- Large parts of the chess, gomoku and drawing skills: only skimmed.
