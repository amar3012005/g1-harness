# G1 harness

A small team of coding agents that teaches a Unitree G1 to do things, and keeps what it learned.
Each agent owns one part of the body. One coordinator shares out the work. What counts as better is decided by tests in the simulator, never by an agent.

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

## Use

| Command | What it does |
|---|---|
| `./g1 skills` | all skills, their owner and stable version |
| `./g1 history set-down` | every version with its test results |
| `./g1 rollback pick-up` | back to the stable version before; `--to v001`, and `--together` for skills that need the newer one |
| `./g1 test "set down"` | run the stable skills on the robot and explain the failures; `--use pick-up=v002` tries another version |
| `./g1 improve "pick up"` | one round: test, hand the failures to their owners; `./g1 go runs/...` tests the answers |
| `./g1 watch NAME VIDEO` | learn a task from a video; `./g1 go NAME` takes the next step |
| `./g1 rewatch NAME --round runs/...` | watch again with the failures from practice |
| `./g1 use NAME 1` | go back to what an earlier watching said |
| `./g1test` | fast checks, no robot. `tests/loop_on_robot.py` checks the whole repair loop with physics |

`--agents claude` lets command line agents (Claude Code) fill the open jobs. Without it every job waits as a folder with `BRIEF.md`; anybody may answer with `answer.json`.

## The parts

| Where | What |
|---|---|
| `owners/` | who owns what, what each looks for in a video, the rules for all |
| `library/` | skills. `versions/vNNN` is never changed again; `skill.json` holds the stable pointer, the proofs and what each version needs |
| `g1harness/events.py` | sensor numbers to sentences, and what is normal in good runs (`memory/usual.json`) |
| `g1harness/report.py` | expected, noticed, first thing that did not fit, whose it is |
| `g1harness/bench.py` | runs chosen versions on the G1; the skill runs in a closed process without files, network or simulator |
| `g1harness/coordinator.py`, `gate.py` | a round, and the rule for accepting |
| `g1harness/watch.py`, `tasks/` | learning from video |
| `g1harness/memory.py` | what the robot lived through, found again by conditions |

## Limits, honestly

- The robot, the room and the start moments are in the sandbox next door (`../virtual-matrix-sandbox`, or `G1_SANDBOX`). This repository does not run the robot without it.
- Rooms exist for two steps: picking up the filter, and setting down all five parts. The full five-part job is not connected yet and still uses older skills in the sandbox.
- The report names the first unusual thing. That is a lead, not a proof: about one good run in three also contains something unusual.
- `walk` is protected and only recorded here; its files run from the sandbox.
- Watching uses pictures only, not the sound. What is marked `guess` was not visible.
- The same rooms are used for every gate. A version that wins should also be tried in unused rooms before big claims.
- Command line agents keep to their folder by Claude Code's permissions. Agents of an open session are only told to; the harness checks that stored versions and referees are unchanged.

Ideas on frozen tests, notes with conditions and one coordinator were compared with [RAX](https://github.com/robot-agent-exploration/rax) (Apache-2.0); no code was copied.
Agents that work in this repository read `owners/RULES.md` first.
