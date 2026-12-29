# RAX taken apart: what makes our harness stronger and faster

25 December 2026. Sources: the RAX paper (arXiv 2610.22496, "paper"), their code in `rivals/rax` (main, db744f59, Apache-2.0), `rivals/rax-humanoid` (branch humanoid-arena/native, 5d39d245, Apache-2.0) and their skills library (branches rby1 d749168b and franka f1845de5, **no licence**). Every number about them is theirs. Numbers marked "measured here" are mine; the scripts are in `rivals/_try/rax`. Nothing in our harness was changed and no run of our harness was started.

Short names below: RH = `rivals/rax-humanoid`, RM = `rivals/rax`, BOX = `rivals/_try/rax/lib/rby1/skills/bimanual-box-pnp/code/bimanual_box_pnp`.

## 1. In short

- RAX is a coding agent in a closed folder. It moves the robot by hand through tool calls, writes the way that worked as a program, tests the frozen program without help, and is then judged on 60 episodes it never saw. No training. That is our idea too.
- With few attempts it is not a fast learner on hard humanoid tasks. "Two desks" gave 0 % after 2 episodes, 1.7 % after 4, about 25 % after 16 to 64, 56.7 % after 128 (paper, table 4). Easy tasks came quickly.
- Every humanoid number was reached **with** three human demonstrations. There is no number for a humanoid that starts from nothing.
- Their humanoid simulator cannot save and restore a moment. Ours can, exactly (measured here). That is the largest thing we can have and they do not.
- Between 50 and 88 % of the time in our four recorded learning rounds the agent only waited for tries (measured here). So: more robots at once, and starting shortly before the failure.
- Nothing new in the code since our older copies in `virtual-matrix-sandbox/third_party/rax` and `rax_humanoid`: a file comparison shows no difference. The skills library is new for us.

## 2. Ranking: gain for us per effort

Work: S = under a day of work for one coding agent, M = a few days, L = more. These are rough guesses. "Mac" = runs on the M5 Max without NVIDIA.

| # | Idea | Work | Mac | Copy or rebuild | Source, licence |
|---|---|---|---|---|---|
| 1 | Several robots per try order | S to M | yes, tested | rebuild; bookkeeping from pool.py | RH, Apache-2.0 |
| 2 | Start again shortly before the failure | M | yes, tested | own; RAX lacks it | none needed |
| 3 | Act by hand first, then write it down | S | yes | rebuild | RH and paper, Apache-2.0 |
| 4 | Frozen skill, rehearsed and examined by the harness | S to M | yes | rebuild | RH, Apache-2.0 |
| 5 | Facts over all tries: where do they end? | S | yes | rebuild | RH and paper, Apache-2.0 |
| 6 | Hold with two hands: measured press, corrected while lifting | M | yes | copy the logic, new body | skills library, **none** |
| 7 | Replay what the eyes saw through new code | M | yes | rebuild | RH, Apache-2.0 |
| 8 | Proof and tested range for each saved skill | S | yes, tested | copy checker, adapt | RM Apache-2.0; checker **none** |

### 1. Several robots per try order

**What.** Up to 8 environments per session, each its own process, one shared budget. Broken simulators are not charged.
**Where.** `RH/services/exploration/pool.py`: 23 (1 to 8), 31 (`Worker`), 151 to 155 (what is not charged), 237 (shared count), 325 (call to one robot). How several agents share findings: `RH/agent_skills/coordination/multi-agent-exploration/SKILL.md` and `references/coordination.md`.
**Evidence.** Making toast, 32 unseen scenes, not a humanoid, one run each (paper, table 7):

| Setup | Hours | Success |
|---|---|---|
| Claude, 1 agent, 1 robot, 48 episodes | 13.7 | 50.0 % |
| Claude, 4 agents, 4 robots, 32 episodes | 4.9 | 87.5 % |
| Codex, 1 agent, 1 robot, 32 episodes | 14.2 | 40.6 % |
| Codex, 2 agents, 2 robots, 32 episodes | 9.2 | 56.3 % |

Agents and robots grew together, so the table does not say which of the two helped.
**For us.** Our tries run one after another and wait for `robot.lock` (`homes/try_take.py`, the `flock` line). Waiting for tries took 50, 58, 57 and 88 % of four rounds.
**Measured here** (standing G1 with Dex3 hands, plain MuJoCo, SONIC on the processor, one thread each, **no camera**, the Mac very busy with other work, load 29 to 47):

| Robots at once | Robot seconds per second, two or three runs |
|---|---|
| 1 | 1.8 / 1.9 / 0.6 |
| 4 | 4.9 / 3.8 |
| 8 | 4.3 / 5.4 / 3.8 |
| 12 | 3.8 |

With two threads per robot, 8 robots gave 3.4. So **four processes with one thread each** were enough here; more gave nothing. For ten or more we need the one shared SONIC that already exists in `virtual-matrix-sandbox/teach/fast/brain.py`. If tries take 58 % of a round and run 2.5 times faster, a round becomes about 1.5 times faster (calculated, not tested).
**Fit.** `homes/try_take.py`: count the tries and freeze the version first, then one process per thing, print each result as it comes. `homes/taking.py:one()` can stay; it changes shared names inside the module (`JB.Body`, `JB.OPEN`), so it needs separate processes, not threads. `teach/rax_pick/env.py` sets `ort_threads = 2`; use 1. `tries.json` needs a lock of its own.
**Needs.** Nothing new. `pool.py` itself stops simulators through `/proc` (107 to 120), Linux only; do not copy that part.

### 2. Start again shortly before the failure

**What.** Save the whole moment, for example just before the hands close, and continue from there with new code, as often as wanted.
**RAX does not have it.** `RH/services/humanoid/sim/session.py:236` "One fresh episode per process; no reset", `:444` `"no_rollback": True`. Their environments "are not copies" for comparing two actions (`multi-env-exploration/SKILL.md`).
**Measured here.** An arm pushes a 300 g box 15 cm. I saved the moment of first touch, went on, returned and went on again:

| What was restored | Robot joints, largest difference at the end | Box |
|---|---|---|
| all of MuJoCo's data, SONIC's memory, noise generator | 0 exactly, also in a new robot | 0 exactly |
| MuJoCo's packed state (4.4 kB) instead of all data | 0.0025 rad | 1.2 mm |
| all, but SONIC's memory forgotten | 0.048 rad | 19 mm |

Packed: 0.2 ms to save, 0.3 ms to load. All data: 1.4 MB. Building a new robot took 1.1 s. So SONIC's memory (`hist`, `last_act`, `delta`) must be saved too.
**Why it should help.** Of our 295 tries (repeated worlds included), 77 ended "lifted, then lost". In the 7 saved runs that note their steps, half of the robot time or more was usually over at the last step (median 53 %). Most of our work is on the hands, yet each try pays for the walk again. It also gives a clean comparison: old and new grip from the identical moment. That it speeds learning is my expectation, not a result; nobody has published it for this kind of harness.
**Fit.** New `homes/moment.py`, `save(w)` and `load(w)`. Besides the above it must hold: the model gains (`actuator_gainprm`, `actuator_biasprm`, which `homes/joints.py:rows` changes), the order queue `Q`, gait, gaze, skin, `up`, `h`, `fing`, `soft`, `trail`, map memory, step counts. Test: as mine, the difference must be exactly 0. A skill must be able to begin at a named point, so `take.py` needs entries such as `grip(bot, seen)`. The agent orders `./try toaster-40 --from "last step"`.
**Keep it honest.** Only whole tries from the start count. Restarted ones are practice and are marked so. A real robot cannot do this.

### 3. Act by hand first, then write it down

**What.** The agent makes one move, sees what truly happened, makes the next. The working sequence becomes the program. The same calls work by hand, in development and in the exam.
**Where.** `RH/auto_research_agent/api/runtime.py:48, 87, 106`; the answer to every move with tracking error, tilt and fall `RH/services/humanoid/sim/session.py:329, 372`.
**Evidence.** The whole paper works like this, but there is no test without it. Examples: in "Hanoi" the agent used its first episode to measure its own fingertips (to 1.1 mm), then reached 150 of 150 (section 11.2). A finished program is far quicker than the thinking agent: toast 17 min to 6 s, car 123 min to 4 min (table 9).
**For us.** The agent of `hold_round.py` writes a whole program, sends 4 tries, and reads the last 45 note lines. It cannot stop in the middle of a grip and feel. A living body for one agent already exists (`homes/serve.py`), used for goals, not for learning a grip.
**Fit.** Open `serve.Server` on a practice table inside `homes/hold`, with `Hands` as it is. Log every order with its result; together with idea 2 also "back to moment X". No text of advice needed: this is only more body.

### 4. Frozen skill, rehearsed and examined by the harness

**What.** `register` freezes the folder with a fingerprint, `rehearse` runs it alone on a new layout, `submit` ends learning; then the exam, once. Submitting needs one clean rehearsal of exactly this version.
**Where.** `RH/services/controller/supervisor.py:381` (register), `:377, 529` (needs a rehearsal), `:533 to 547` (exam only once), `:549` (submit); exam layouts from a fixed formula `RH/services/humanoid/tasks.py:98 to 112`.
**Evidence.** All their results are measured like this. In DexJoCo 101 of 280 used episodes were rehearsals (table 17). In "two desks" the agent predicted "half to two thirds" and got 34 of 60 (section 11.3): with honest rehearsals the agent knows how good it is.
**For us.** The parts exist (`g1harness/library.py` with fingerprints, `gate.py`), but `homes/` does not use them. The agent chooses its own things: 69 of 83 versions had exactly 4 tries, on differing things, so versions can hardly be compared.
**Fit.** `./rehearse N` in `homes`: the harness draws the things and numbers, runs them in parallel, answers "11 of 16" and saves it through `library.prove`. `EXAM` in `homes/table.py` stays closed. Tries broken by the world are given back automatically instead of the hand-written list `GIVEN` in `try_take.py`. Judge holding over 8 s as in our earlier ball work, not 2 s.

### 5. Facts over all tries

**What.** Not only the last try but the count over all: how many saw it, reached it, touched it, lifted it, kept it.
**Where.** `RH/agent_skills/method/prioritize-by-funnel/SKILL.md:8 to 11`, `learn-from-incidents/SKILL.md`; short trace of a run `RH/services/episode_reviews/common.py:36`.
**Evidence.** In "two desks" the agent kept such a table and saw that most failures came at the grasp (held in 40 of 59, section 11.3). No test with and without it.
**For us, pure.** RAX tells the agent to keep the table. We should not write that rule; `./try` just adds it to its answer. Our 295 tries, counted here: taken 115, lifted then lost 77, never touched 40, knocked over or moved 40, fell off the table 16, touched but not lifted 6, robot fell 1.
**Fit.** `homes/try_take.py`, from the `why` in `tries.json`, by thing and version. Also save the notes of every try in full (now only the last 45 lines are printed) and all pictures per try (now `last_THING.jpg` is overwritten).

### 6. Hold with two hands

**What.** A box is held between two hands: move each hand in until its force changes, press 4 mm more, check the force, and correct it while lifting and lowering.
**Where.** `BOX/motion/touch.py:9` (go until contact), `BOX/motion/squeeze.py:69` (press), `:139` (from a table), `BOX/motion/carry.py:17, 25, 47` (keep the force while the arms move), `BOX/motion/place.py:13` (lower until contact), numbers in `BOX/params.py:56 to 61, 87 to 95`.
**Their numbers.** Contact at 4.5 N, at least 9 N, tighten below 11 N, loosen above 30 N, about 1.4 N per mm. For their robot and one 1.4 kg box.
**Evidence.** Thin: status "draft", each direction worked once, with a manual correction in each run.
**For us.** Two-hand holds are our weak place (toaster, box). `docs/skill-promotion.md` already wants the same: R2 "the one that touches first waits", R3 "keep the grip". New are the force band while lifting, setting down by feel, and refusing to lift when the press is too weak.
**Fit.** In our case an offer for the skill folder (`homes/hold/skill/both.py`), better as a body reflex next to `joint_rows(stop_at)`: "keep this press". Their code needs the RB-Y1 tools and pinocchio, so only the logic can move over. Our skin gives newtons per hand; the thresholds must be measured again.
**Licence.** None: all rights remain with them. Fine to study; before anything of ours is published, ask or write it anew.

### 7. Replay what the eyes saw

**What.** Every recorded episode becomes a test for new seeing code, without a robot.
**Where.** `RH/agent_skills/method/evidence-and-regression/SKILL.md:34 to 54`. Limit (line 52): the world does not answer, so it holds only up to the first changed decision.
**Evidence.** Described in the method; no separate number.
**Fit.** `homes/robot.py` or `sight.py` saves each picture with depth, joints and the true place (closed to the agent) under `hold/seen/`. `./see` runs `skill/seeing.py` over all and reports centimetres and degrees off. This hits "never touched it" (40) and "knocked over" (40), as far as they come from seeing; I did not establish how many do.

### 8. Proof for each saved skill

**What.** A skill says what it needs, what range was tested, and lists every run. "Verified" needs two unattended successes. It returns `{ok, measured, why}`.
**Where.** `RM/skills/continual-learning/references/library-format.md:24, 79 to 96`; checker `rivals/rax-skills-lib/scripts/check_skills.py` (235 lines, Python only, runs nothing of the skill).
**Evidence.** On the real RB-Y1 box and bucket skills were reused with about 25 of over 1200 lines changed (paper). But all 11 skills in the library today still say "draft".
**Fit.** Add `measured`, `tested` and a file `runs.jsonl` to `g1harness/library.py`. Two successes is too weak; keep our gate.
**Tested here.** The checker runs on this Mac and passes both branches (6 and 5 skills).

## 3. Small pieces worth having

- **A second G1 body model** without MuJoCo: `RH/agent_skills/perception/depth-humanoid/robot-interface/scripts/g1_model.py` with `robot.json` (Apache-2.0). Measured here: over 200 random poses its wrists differ from our MuJoCo model by at most 0.01 mm. Useful as a check and on a real robot; 1.3 ms per pose. Joint names are the same, the order differs.
- **Try to break it:** freeze the world, hide the thing, push it 8 or 15 mm. `engineer-the-controller/SKILL.md:100 to 109`; used in "Hanoi" (section 11.2). Good as a harness test in `./rehearse`.
- **Look again just before touching, and hide the own arms in the picture:** `RH/agent_blocks/humanoid/tracking-loop.md`, `robust-detection.md`. We have most of it in `skill/tracking.py`.
- **Depth, not only colour:** plus 17.3 points on average (table 8). We have depth.
- **Keep trying within one try** while time remains: `keep-trying/SKILL.md:16 to 24`. It needs no rule: give 60 s and judge the end, as we do.

## 4. What not to take

- **Isaac Sim, cuRobo, Docker, bubblewrap, GPU handling.** Need Linux and NVIDIA. Our MuJoCo runs here and can copy moments.
- **Their hands.** Only open or closed, no touch (`RH/services/humanoid/robot.py`). Ours has 14 finger joints and skin.
- **Their motion planner for grasping.** There is no grasp planner in it and it looks only at self-collision.
- **The thick method texts** (a dozen skills on evidence, budget, discipline). This is the coaching Amar does not want, and no test shows it helps. Build the function into the harness as facts (ideas 4, 5, 7).
- **Human demonstrations as a base.** 81.9 % without the recorded actions against 89.8 % with them (tables 10 and 4), and never tested with no demonstration at all. The data is 879 GB, CC BY-NC 4.0.
- **"Success at the first moment".** The box need not even be let go (`task_rules/pickplace_box.md`). Our check that it stays is stricter; keep it.
- **An outside picture model as judge** (Gemini, about 10 dollars per session). Extra cost, and we know the truth in simulation.
- **The effort of the paper as a model.** Over 100,000 dollars of model calls in total; one "two desks" session took 125 episodes and 10.7 hours.

## 5. A fair comparison on this Mac

Their published numbers cannot be put next to ours: other simulator, three demonstrations, other hands, other definition of success. Their simulator does not run on this Mac.

**Way A, here (recommended).** Compare the method, not the simulator.
1. Build two or three of their tasks in MuJoCo from `RH/services/humanoid/task_rules/*.md`: open door, football, box to shelf. Rules, step limits and the layout formula are open; the objects would be our own, since the originals are Isaac scenes.
2. Two agents, same model, same money and hours, same number of episodes (8, 32), same body, no demonstrations. One gets our folder; the other gets RAX's workspace text and rules (the text generator is plain Python; I did not run it), on a small adapter to our body.
3. Both frozen, then 60 fresh layouts, same seeds and noise, both rulers: first moment, and held for 8 s.
4. At least 3 sessions each. In the paper one session per point jumps up and down (box: 23.3, 20, 51.7, 46.7 %).
Cost: about a week of building, then 12 sessions for two tasks and one budget. I have no measured price for the RAX side; our own finished rounds cost 4.42 and 8.94 dollars.

**Way B, their arena.** Rent a Linux machine with NVIDIA, run our harness through their tool interface on their 60 test episodes. This gives a number that can stand next to theirs, but our touch, fingers and copied moments are lost. Only worth it for the paper.

Do not say "better than RAX" before A or B is done.

## 6. Order of work I suggest

1 and 5 first (small, felt in every round), then 2, then 3 on top of 2, then 4. Measure each: hours and dollars until the same things reach the same rate on a fresh `./rehearse`, before and after.

## 7. Found by the way

`virtual-matrix-sandbox/teach/sonic.py:121` passes `d.qvel[3:6]` without a copy. Line 71 keeps it in SONIC's memory, so all ten remembered turning rates silently follow the present one. In my test exactly this destroyed the copy (up to 0.23 rad off) until I added `.copy()`. `PickEnv` and our `homes` robots are not hit: they add noise, which makes a new array. Older results made with the class `Sonic` may be affected.

## 8. Not established

- How many robots at once this Mac carries when it is quiet, and with cameras. All my timings were made under heavy other load and without pictures.
- That ideas 1 to 5 raise our success rate. RAX has no test of its single parts, except depth, demonstrations and the number of episodes.
- Whether the 77 lost grips can truly be practised from saved moments.
- What the other RAX branches (dexjoco, libero-pro, robodojo-behavior, real/franka, real/rainbow) contain; I only used the paper for them.
- Licence texts of SONIC (Hugging Face says "nvidia-open-model-license", 37 GB in total) were not read.

## 9. Where each piece comes from

| Piece | Origin | Licence |
|---|---|---|
| Robot pool, freeze and exam, trace, G1 model, method texts, task rules | github.com/robot-agent-exploration/rax, branch humanoid-arena/native | Apache-2.0: keep licence, notice and mark changes when copying |
| Library format | same, branch main | Apache-2.0 |
| Two-hand box, checker | github.com/robot-agent-exploration/skills-lib | none |
| HumanoidArena recordings | ModelScope Twang2026/HumanoidArena_raw, 879 GB | CC BY-NC 4.0; not downloaded |
| Moment copy | own, `rivals/_try/rax/copy_test.py`, `copy2.py` | ours |

Scripts: `copy_test.py` (copy, speed), `copy2.py` (box), `fk/fk_compare.py` (body model), `time_use.py` (waiting time), `grip_start.py` (share of walking).
