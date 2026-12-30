# Heliostics G1 harness

A coding-agent harness that teaches a Unitree G1 humanoid (Dex3 three-finger hands, MuJoCo simulation) to do things, checks them in physics, and keeps what it learned. **No neural network is trained here.** Agents write and repair skill code; a frozen balance controller (NVIDIA GEAR-SONIC) keeps the robot standing.

> **Status, December 2026: research code, simulation only.** Nothing has run on a real robot. It does not run from a fresh clone yet, see [What you need](#what-you-need).

| Read this | For |
|---|---|
| [ROADMAP.md](ROADMAP.md) | what we build next, and what would make it new |
| [notes/results.md](notes/results.md) | every measured number, with what it does not show |
| [notes/mistakes.md](notes/mistakes.md) | what we got wrong, and the rule each mistake left behind |
| [notes/lessons.md](notes/lessons.md) | what the body and the simulator taught us |
| [notes/decisions.md](notes/decisions.md) | how we decided to work, and why |
| [notes/history.md](notes/history.md) | how it got here |

## The idea

1. **The sandbox is the robot's imagination.** It tries a task in simulation again and again, not to train a network, but to throw out what fails.
2. **Each part of the body has an owner.** An agent owns the hand, arm, legs or eyes; one coordinator shares out the work.
3. **What works is saved** as a skill with its proof, its tested range and its known limits.
4. **Proven skills sink into habits and reflexes** that run without the agent.

These are hypotheses. Part 3 is built. Part 1 is used for learning, not yet while acting. Parts 2 and 4 are partly built and **not shown to help** (see [results](notes/results.md)).

## The layers

| Layer | Speed | What runs there | Who changes it |
|---|---|---|---|
| Think | seconds | the agent: looks, plans, picks a skill, repairs code | the agent |
| Skill | 1 to 50 orders/s | saved Python: walk there, choose a grip, bring the hands in | the agent, through a gate |
| Reflex | 50/s | step safely, stop when felt, keep the grip | a few built; promotion [spec](docs/skill-promotion.md) not used yet |
| Balance | 50/s | GEAR-SONIC, frozen | nobody |
| Motors | simulator | joint position, stiffness, damping | nobody |

## One goal in, a proven skill out (`./g1 learn`)

```bash
./g1 learn "Take the mug and put it on the other table." --agents claude --dollars 3
```

```
goal ──> world ──> plan ──> practice ──> proof at places nobody practised at ──> shelf + saved plan
          │         ^         │  ^                      │
          │         │         v  │ new version          └── too few: more practice places
          │         │   first fault: which part?
          │         │         │
          │         │         ├── hand, arm, legs, eyes: its own agent gets the saved moment before its stage and repairs its skill
          │         └─────────┴── a fault of the plan, or a part failed twice: the coordinator plans again
          └── no fair world for this goal yet: the coordinator writes one, a checker tries to cheat it
```

| Point | How |
|---|---|
| Who leads | code (`homes/learn/loop.py`). The coordinator writes the plan, the parts write skills, the simulator and the referee say what is true |
| The plan | [`plan.json`](homes/learn/PLAN.md): stages with owner, skill, start, check and what to do on failure. Code refuses a plan that does not fit and says why |
| Whose fault | the first broken check names the part (`homes/learn/plan.py`), not the stage in which it showed |
| Trying a repair | `./g1 replay .` goes on from the saved moment instead of from the beginning |
| Memory | what fits stands in every brief; every run is remembered as measured, every lesson as believed |
| Money | `--dollars` is the cap for the whole goal. The same line again goes on where it stopped |
| What stays | a new skill goes on the shelf with its proof. A changed old skill is only a draft until its own gate says yes |
| Next time | a proven plan runs first, with no agent. If it fails, learning goes on from that fault |
| Video | not needed. `--video NAME` adds what `./g1 watch` wrote down. Searching for one is not built |

**Status:** every step works with stand-ins and has run once for real. That run did not learn its task: the goal was reached in 7 of 13 runs at one place, 0 of 7 at the next ([details](notes/results.md#first-real-run-of-the-whole-loop)).

Without `--agents claude` every job waits as a folder with `BRIEF.md`.

## The two harnesses in this repository

They grew one after the other and share the simulator.

### A. The owner harness (`./g1`, `g1harness/`, `owners/`, `library/`)

Body-part owners, learning from video, versions with rollback.

```
video ──> overview ──> hand · arm · legs · eyes watch their own part ──> task, do, don't, behaviour, skills
                                                                                  │
      ┌───────────────────────────────────────────────────────────────────────────┘
      v
 run on the robot ──> sentences from the sensors ──> failure report ──> owner of the FIRST fault
      ^                                                                         │ changes only its own skill
      │                                                                         v
 stable version <── gate: no part worse, more right in total <── same rooms, old against new
      │
      └── every version is kept; rollback moves back to an earlier stable one
```

| Command | What it does |
|---|---|
| `./g1 skills` | all skills, their owner and stable version |
| `./g1 history set-down` | every version with its test results |
| `./g1 rollback pick-up` | back to the stable version before; `--to v001`, `--together` for skills that need the newer one |
| `./g1 test "set down"` | run the stable skills and explain failures; `--use pick-up=v002` tries another version |
| `./g1 rounds`, `./g1 giveup runs/... --why TEXT` | open rounds; close one without accepting anything |
| `./g1 improve "pick up"` | one round: test, hand failures to their owners; `./g1 go runs/...` tests the answers |
| `./g1 try JOBFOLDER` | an agent tries its changed skill on the robot (counted) |
| `./g1 watch NAME VIDEO` | learn a task from a video; `./g1 go NAME` takes the next step |
| `./g1 rewatch NAME --round runs/...` | watch again with the failures from practice |
| `./g1 use NAME 1` | go back to what an earlier watching said |

`--agents claude` lets command line agents (Claude Code) fill the open jobs. Without it every job waits as a folder with `BRIEF.md`, and anyone may answer with `answer.json`.

### B. The home harness (`homes/`)

One agent is the robot's body, in rooms and at tables it has not seen. This is where current work happens.

| Part | File | What it does |
|---|---|---|
| Body server | `homes/serve.py` | the orders an agent may give: cameras, walking, arms, fingers, touch |
| Worlds | `homes/world.py`, `homes/table.py` | 10 MolmoSpaces rooms, an obstacle course, object tables; `table-OBJECT-NUMBER` fixes the case |
| Practice | `homes/practice.py`, `./try` | one folder per try with every call, what was seen and the referee's facts; the same 16 places for every version |
| Saved moments | `homes/moment.py` | freeze the whole robot and go on from exactly there; `./try --from TRY SECOND` |
| Motion | `homes/motion.py` | checks the whole arm path, times it smoothly |
| Touch | `homes/touch.py` | 33 pressure cells per hand, like the Dex3-1 option; [body notes](homes/TOUCH.md) |
| Shelf | `homes/shelf.py`, `homes/skills/` | finished skills with proof and limits; a gate refuses a version that breaks another |
| Memory | `brain/`, `memory/brain.jsonl` | shared by all agents: recall before, remember after. `measured` comes from the referee, `believed` from an agent. ICARUS finds the page, in a store of the robot's own |
| Learning loop | `homes/learn/` | `./g1 learn`: plan, practice, fault to its part, proof, shelf |
| Executor | `homes/act.py` | a fast model that only picks finished skills; it writes no movement code |
| Challenges | `homes/bench/`, `homes/explore/` | a task is a JSON file; one referee reads true physics; an explorer agent proposes the next task |
| Specialist | `homes/specialist.py` | a small model owns one body part and replays one failure in seconds |
| Many tries | `homes/fan.py`, `homes/turn.py` | one process per robot, with a lock on how many may run |
| Live window | `homes/viewer.py`, `homes/view/` | the runs in 3D in a browser |

### Other folders

| Folder | What |
|---|---|
| `journey/`, `journeys/` | rough ground, slopes and steps, planned from a sentence |
| `alone/` | one agent is the G1 with only a goal in words |
| `bowling/` | cricket bowling learned from a clip, [result](bowling/RESULT.md) |
| `tasks/` | what video learning wrote down |
| `memory/` | what the robot lived through, found again by conditions |
| `docs/` | [rival projects](docs/rivals/COMBINED.md), [world survey](docs/physical-ai/REPORT.md), [prior art](docs/prior-art-2026-12-25.md), [skill to reflex](docs/skill-promotion.md) |

## What you need

This repository is the harness, not the whole robot. Clone [virtual-matrix-sandbox](https://github.com/amar3012005/virtual-matrix-sandbox) beside it and follow its README.

| Needed | Where it is | In this repository? |
|---|---|---|
| Sandbox modules `teach.sonic`, `teach.pm_tracker`, `teach.rax_pick`, `teach.restack`, `teach.live` | `../virtual-matrix-sandbox`, or `G1_SANDBOX` | no, in [its own repository](https://github.com/amar3012005/virtual-matrix-sandbox) |
| GEAR-SONIC balance controller, G1 and Dex3 models | the sandbox's `third_party/` | **no** |
| Rooms and obstacle course | `../worlds` | **no** |
| Python 3.12 with `mujoco` 4.2.0, `numpy` 2.2.6, `onnxruntime` 1.32.0 (the versions used here) | the sandbox's `.venv` | **no** |
| Claude Code, signed in (only for agent rounds) | your machine | no |
| [ICARUS](https://github.com/amar3012005/ICARUS) for the memory; without it the words are looked up in the book itself | your machine | no |

Some scripts still hold absolute paths from the development Mac (`tools/one`, `homes/*/try`, the film makers). Fixing both is the first item of the [roadmap](ROADMAP.md).

## Run it

With the sandbox in place, from this folder:

```bash
export PY=../virtual-matrix-sandbox/.venv/bin/python PYTHONPATH=../virtual-matrix-sandbox:.
```

No robot, no model cost:

```bash
./g1test
```

```bash
$PY -B -m homes.test_shelf
```

```bash
$PY -B -m brain.test_brain
```

```bash
$PY -B -m homes.learn.test_loop
```

One robot in the simulator, no model cost:

```bash
$PY -B -m homes.test_practice
```

```bash
$PY -B -m homes.learn.test_robot
```

```bash
$PY -B -m homes.viewer 8795
```

Costs model calls:

```bash
$PY -B -m homes.hold_round
```

`python -m homes.specialist HARNESS --try 1 --from 17.8 --prepare` lays a specialist out without calling a model.

## Rules that keep it honest

- **No agent judges itself.** A referee reads true physics; the gate decides.
- **Exam things are never practised on** (`homes/final6.py`).
- **Old successes must not break.** A version that loses is kept with its result.
- **The harness stays pure.** An agent gets its body, its goal and what truly happened. No coaching, no added caution, no try limits dressed as advice.
- **One simulated robot at a time** on the development machine.
- **A number counts only if it was measured here**, and we say what was not tested.
- Never edit `library/*/versions`, `memory/usual.json`, `g1harness/` or `owners/` while a round is open. Change skills through `./g1 improve` and `./g1 go`.

## Credits

| Source | What we took | Licence |
|---|---|---|
| [NVIDIA GEAR-SONIC](https://github.com/NVlabs/GR00T-WholeBodyControl) | the balance controller, used from the sandbox | see its repository |
| [RAX](https://github.com/robot-agent-exploration/rax) | ideas: frozen tests, run funnels, status from recorded runs | Apache-2.0 |
| [ASPIRE](https://github.com/NVlabs/ASPIRE) | ideas: a record per call, results by code fingerprint, isolated workers | Apache-2.0 |
| [Unitree RobotSkills](https://github.com/unitreerobotics/unitree_robotskills) | path checking idea (`homes/motion.py`), the `SKILL.md` format | Apache-2.0 |
| [WBC-Agent](https://arxiv.org/abs/2612.32725) | ideas: an executor that only picks skills, the no-regression gate | paper CC BY 4.0, no code |
| [three.js](https://threejs.org) (`homes/view/lib/`) | the live window | MIT |

Each file with a borrowed idea says so in its header. This repository is public but has no licence yet: it can be read, not reused.
