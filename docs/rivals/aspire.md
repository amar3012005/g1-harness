# ASPIRE (NVIDIA), taken apart for our G1 harness

25 December 2026. Code read: `rivals/aspire`, commit fa00f0e. Paper: arXiv 2607.00272v2. Paths starting with `src/`, `.claude/`, `.agents/`, `scripts/`, `docs/` are ASPIRE's; `homes/`, `journey/`, `g1harness/` are ours.

**Licence of every ASPIRE piece below: Apache-2.0, (c) 2026 NVIDIA CORPORATION & AFFILIATES.** When copying, keep the copyright line, `LICENSE` and `NOTICE`, and mark the file as changed. Third-party submodules have their own licences and were not checked out here.

## In short

ASPIRE does what we do: a coding agent writes robot programs, runs them, reads what happened and repairs them. Its largest measured gain comes from **showing the agent what happened at each call**, not from its long prompts or its search. The two things to take first are the trace on disk and tests on enough places per version. Its shipped skill library is nearly empty templates, so there is no hand skill to import.

## What our own records show

Read from `homes/hold/tries.json` and `homes/hold/runs/*.txt`; nothing was run with our robot.

| Fact | Number |
|---|---|
| Tries, versions, taken | 295, 83, 115 |
| Versions tested on 4 places | 69 of 83 |
| A success, tried again at the same place later | 7 of 23 broke |
| Time in back-to-back tries / between versions | 62 min / 97 min (the second includes thinking and the first try) |
| One try | median 15.1 s real for 32.4 robot seconds |
| Traces that fill the 45-line window (70 tries): lines from calls that move nothing / notes the agent wrote itself | 49 % / 34 % |
| How much of the try is already over when that window starts | median 86 % |

- The agent usually sees only the last seventh of a try, and half of those lines are `fk`, `where` and joint readings. It built its own logger inside `take.py` to get around this.
- Four places cannot show whether a version got worse. A version that fell from 90 % to 70 % still passes 4 of 4 with chance 0.24; it gets 15 or more of 16 with chance 0.026 (calculated).
- "14 of 15" is compatible with a true rate of 70 to 99 % (Wilson, 95 %), and it combines versions 81 to 84.

## Ranked: what to take

Work is an estimate for a coding agent plus review. "Mac" means it needs no NVIDIA GPU.

### 1. A folder per try, with every call and pictures

- **What:** each body call becomes a record: full inputs, output, ok or error, start, length, and pictures before and after movements. One file says where the time went.
- **Source:** `src/cap_harness/artifacts.py`: `RunTiming` 62-104, `atomic_json` 131, `span` 437-470, `keyframe` 523-549, `TracedProvider` 807+. Contract: `docs/run-artifacts.md`.
- **Evidence:** 14 % to 62 % on LIBERO-Pro with the execution engine (paper Fig. 7, Opus 4.6). This is their whole engine, not the trace alone, and an older model.
- **Fit:** `drive()` in `journey/body.py` (114-140) already sees every call but cuts it to short text. Write the record there; `homes/taking.py` adds felt forces and pictures; `homes/try_take.py` prints only movements, errors and the folder path. `last_THING.jpg` is overwritten today and should live in the try's folder.
- **Pure:** yes, facts only. Pictures from outside the body must stay marked as the referee's, as now.
- **Work:** about half a day. Mac: yes; numpy, imageio, pillow.
- **Copy:** `RunTiming`, `atomic_json` and the span writer. Rebuild the serializer; theirs is tied to their data types.

### 2. Every version on the same practice set, with old against new

- **What:** a fixed set of about 16 places. Each version runs on all of them; the agent gets a table of place by version, including what broke.
- **Source:** `.claude/skills/iterative-debugging/subagent-prompt.md` 270-273 and 326-347; result matrix with reuse by code hash in `.claude/skills/evosearch/scripts/evosearch_eval.py` 108-148.
- **Evidence:** our 7 of 23 broken successes and the calculation above. ASPIRE gives no separate number for this rule. Its repeated runs vary a lot: one drawer task gave 0, 100 and 0 % in three runs (Table 25).
- **Fit:** `homes/try_take.py` (today at most 4 things), decision by `g1harness/gate.py` `decide()`. The gate wants at least 4 noises per place, but `Robot.begin` always uses `default_rng(3)`, so the noise seed must become an input first.
- **Pure:** yes, a table of results. Do not add their rule text.
- **Work:** about half a day. Mac: yes. **Copy** the hash and reuse part, rebuild the rest. Needs item 3 to be quick.

### 3. Many robots at once, without losing results

- **What:** their worker pool survives a dead worker, writes each result at once, replaces workers after 10 runs and counts missing runs as failures.
- **Source:** `src/cap_harness/batch.py`: recycling 55 and 394-397, streamed results 363-370, dead worker 385-393 and 424-429, count over all requested runs 434-451. Same-result check: `scripts/check_batch_equivalence.py`.
- **Evidence:** 50 runs on one L40 took 37 min with a process per run, 18 min with one kept worker, 7 min with four; six and eight workers added only 12 and 19 % (`main-agent-prompt.md` 553-589).
- **Fit:** `homes/fan.py` exists but loses everything on one crash. In my copy of its pattern, one dead worker lost 16 of 16 jobs; ASPIRE's lost 2 of 16.
- **Three traps on our side:**
  1. `SonicPolicy.ort_threads = 2` in `virtual-matrix-sandbox/teach/sonic.py:57`; the environment variables in `fan.py` do not change that.
  2. `drive()` stops a skill after 100 s of *real* thinking time, or 20 s without an answer (`journey/body.py` 121-122, `homes/taking.py`). On a crowded Mac a good skill can fail for that reason alone. Count processor time instead.
  3. `_die_with_parent` (120-147) works only on Linux, so on a Mac workers can be left behind. `_max_rss_mb` (115-117) is 1024 times too high on a Mac.
- **Work:** about half a day, plus one check that serial and parallel runs give the same results. Mac: yes. **Copy.**
- **Limit:** see the measurement below. The balance network, not the physics, is what scales badly. The next step is one shared network for all robots, which `virtual-matrix-sandbox/teach/fast/brain.py` already does.

### 4. Failures grouped by kind, successes compared with failures

- **What:** group failed places by where they went wrong, then show how successes and failures differ in the same measurements.
- **Source:** `subagent-prompt.md` 264-324 (table 307-315); `.claude/skills/evosearch/scripts/analyze_evosearch_traces.py` 90-207. Useful rule: split all runs by one measurement before rewriting the same block twice (`behavior/subagent-prompt.md`, inner loop, step 4).
- **Evidence:** their notes only: five rewrites changed nothing, while the split was 6 of 6 against 0 of 9. For us, 40 failures never touched the thing, 40 knocked it over and 16 pushed it off the table: three separate problems.
- **Fit:** a small report after each sweep, from item 1's records and `why` in `homes/taking.py`.
- **Pure:** yes if it prints measurements and no advice.
- **Work:** 2 to 4 hours after items 1 and 2. Mac: yes. **Rebuild**; their signals belong to a two-finger gripper.

### 5. Practice, one unseen check, exam: three separate sets

- **What:** practise on set A, check a finished version once on set B, and report only from set C with frozen code.
- **Source:** `subagent-prompt.md` 372-391; `run_validation.py` (code identity, resume) and `audit_seeding.py` in `.claude/skills/iterative-debugging/scripts/`.
- **Evidence:** no isolated number; it makes the other numbers believable. We now mix versions in one score.
- **Fit:** `homes/table.py` holds the layouts and exam things; `homes/try_take.py` refuses exam things already. Add the code hash (`digest` in `g1harness/library.py`) to every result.
- **Work:** 2 to 3 hours. Mac: yes. **Copy** the idea of `run_validation.py`, rebuild the code.

### 6. A skill counts only after a fresh agent has used it

- **What:** a new agent gets only the skill text and must succeed. Later users mark it useful, misleading, wrong or not applicable.
- **Source:** `verifier-prompt.md` (at least 4 of 5, at most 2 attempts); grading `subagent-prompt.md` 431-515; repair by replacing `main-agent-prompt.md` 320-411; checks before running `scripts/lint_skills.py` 89-144.
- **Evidence:** full library: 74.6 to 82.2 % on earlier tasks (Table 2). Real robot, soda can: 13 to 19 of 20, tokens 61.9 M to 6.6 M (Table 1). A warning from their notes: one skill file grew to 28,000 words and a task went to 0 of 5. I found no number for the verifier alone.
- **Fit:** `g1harness/library.py`, and before Gate 1 of `docs/skill-promotion.md`.
- **Work:** about 1 day, and each check costs a model run. Mac: yes. **Copy** the linter's two checks for unseeded search and unguarded minimum; rebuild the rest in a few lines of prompt.

### 7. Several different versions at once, only when stuck

- **What:** write several clearly different programs, run all, keep the best three, repeat.
- **Source:** `.claude/skills/evosearch/` (`subagent-prompt.md`, `skills/evosearch-iteration.md` section 8, `scripts/evosearch_eval.py`).
- **Evidence:** 62 to 72 % with Opus 4.6. With newer models at most 2 % on three of the averages, but mug in microwave went 0 to 42 % and bowl in drawer 82 to 98 %. Cost with Opus 5.5: 22.9 dollars per searched task (Table 20). Sometimes the result was worse than the debugged program (Tables 10 and 11).
- **Fit:** next to `homes/hold_round.py`, using items 2 and 3. My suggestion: 4 versions instead of 8, 4 places first, and the full set only for the best two.
- **Pure:** yes if the harness only offers "test several folders at once" and the agent decides.
- **Work:** about 1 day after items 2 and 3. Mac: yes, but computer time is the limit. **Copy** `evosearch_eval.py`'s job queue and leaderboard.

### 8. Two hands: look again before the second hand closes

- **What:** the first hand holds still, the thing is located again *in the hand*, the second hand closes, and only then does the first open and withdraw. For turning: a small test turn first.
- **Source:** `.claude/skills/iterative-debugging/robosuite/two_arm_handover_fix_code.py` 207-216, both arms together 91-113 and 206, choice of the easier wrist turn 162-172; `.agents/skills/manipulation-tasks/rubiks-cube.md`.
- **Evidence:** handover 20 % (CaP-Agent0) to 92 %; this file scored 90 of 100. Rubik's cube: 16:58, 7:48, then 3:05 minutes per turn over three episodes of one session (Fig. 6), with a human-written guide.
- **Fit:** a later handover skill beside `homes/hold/skill/take.py`. Give the agent the abilities (locate a thing in the hand, move both hands together), not the recipe.
- **Work:** 1 to 2 days, uncertain. Mac: the idea and their `mink` arm solver yes, the cuRobo planner no. **Rebuild**; theirs is for two-finger grippers.

## Order of building

1 and the crash protection of 3 first, then 2, 5 and 4, then 6. Items 7 and 8 only when a skill is stuck or handover is the goal. Test the gain honestly: the same new skill, learned once with the old and once with the new harness, same time and money. One pair will not prove it, because single runs vary strongly.

## What not to take

- **cuRobo, SAM3, Contact-GraspNet, Isaac Sim/BEHAVIOR.** These need CUDA or gated weights; BEHAVIOR also needs about 40 GB of data. The grasp network is made for two-finger grippers, not Dex3 hands. Nothing was downloaded.
- **The long prompt rulebooks and task guides.** They are coaching, against the pure harness, and ASPIRE's own notes show long skill text doing harm.
- **The skill files as knowledge.** Prompt lists, thresholds and waypoint sections are blank.
- **Lists of forbidden calls and the program checker** (`src/cap_harness/runtime.py`). Their README says it is not a security sandbox; our closed process is stronger.
- **The Rubik's cube way of thinking before every action.** Minutes per turn is the opposite of acting quickly.
- **Search as the default.** Newer models gain little from it on average.
- **The GPU bookkeeping and coordinator scripts.** Written for many agents on shared GPUs.

## What I ran on this Mac

All in `rivals/_try/aspire`, on a copy of ASPIRE. The Mac was busy throughout (load 23 to 53 on 18 cores, from other programs and other robot runs), so speeds are rough.

**ASPIRE's tests (8 of its test files):** first run 151 passed, 4 failed, 5 errors. All 9 had causes on my side: a missing video package and robot meshes I had left out of the copy. After fixing both, the two affected files passed completely (16 of 16). That includes their arm solver for two arms, which uses `mink` and runs on this Mac without a GPU (`src/cap_harness/providers/yam_kinematics/client.py`). It checks that a position is really reached before calling it a success.

**One dead worker** (`crash.py`): shared pool as in `homes/fan.py` finished 0 of 16; ASPIRE's `batch.py` finished 14 of 16 and reported the 2 lost ones. This was a copy of the pattern with dummy jobs, not `fan.py` itself.

**Several G1s side by side** (`scale.py`: G1 with hands, SONIC-sized network, small pictures; robot falls freely, no skill):

| Robots | Robot seconds per second, all together |
|---|---|
| 1 | 3.8, 4.2, 6.4 |
| 2 | 6.7 |
| 4 | 2.6 |
| 8 | 3.1, 6.4, 6.6 |
| 12 | 4.1 |
| 16 | 1.7 |

- More separate processes gave no reliable gain while the Mac was this busy.
- Network time per step rose from 1.7-2.8 ms with one robot to 16-27 ms with eight. Physics rose from 0.6-1.2 to 2.0-4.8 ms.
- Without the network, eight robots reached 25, 32 and 8 robot seconds per second, against 8 to 14 for one. The spread is large.
- Likely cause, not proven: every process reads its own copy of a large network (the saved file is 166 MB), so they compete for memory.
- One process answering 16 robots together took 1.0 to 1.4 ms per robot, against 2.3 to 4.8 ms for one alone; batches of 4 and 8 were no better. The inputs were random and caused number overflow, so take this as a hint only.
- The 2-thread run is left out: one of its figures overlapped with another test of mine.

**Repeat this on a quiet Mac before choosing the number of robots.**

## Not established

- Whether any item speeds up *our* learning. Their gains are for gripper arms on tabletop benchmarks, partly with older models.
- Whether parallel runs give the same results as serial ones in our harness.
- How much the trace alone, the verifier alone or the curriculum alone helps; I found no such numbers.
- What ASPIRE's learned library contains; it is not in the repository.
- Whether PyRoki, their other arm solver, runs on this Mac. Sizes of the SAM3 and Contact-GraspNet weights.
- Parts of the BEHAVIOR prompts and the middle of `evosearch-iteration.md` were only skimmed.
