# What we take from the four, and who builds it (25 December 2026)

**Order (Amar, 25 December): reports first, then the [combined report](COMBINED.md), then build part by part, test last.**

Reports: [ASPIRE](aspire.md) · [RAX](rax.md) · [RobotSkills](robotskills.md) · [WBC-Agent](wbc-agent.md)

| Part | From | Files (one owner each) |
|---|---|---|
| Base: many robots at once, one shared balance network, a clock that counts only work | ASPIRE, own measurements | `homes/fan.py`, `homes/fast/`, `journey/body.py` |
| 1 Practice: many tries per order, a folder per try, same places for old and new, start again shortly before the failure | ASPIRE, RAX | `homes/practice.py`, `homes/moment.py`, `homes/try_take.py`, `homes/taking.py`, `homes/table.py`, `homes/robot.py` |
| 2 Motion: check the whole arm path, smooth timing | RobotSkills | `homes/motion.py`, `homes/serve.py`, `homes/joints.py`, `homes/hold/BODY.md` |
| 3 Challenges: a referee that reads facts, our own benchmark, an explorer that invents the next challenge | WBC-Agent | `homes/bench/`, `homes/explore/`, `homes/world.py` |
| 4 Shelf and executor: saved skills with proof and limits, nothing may get worse, a fast agent that only picks finished skills | WBC-Agent, RAX, Unitree's format | `homes/shelf.py`, `homes/skills/`, `homes/act.py` |

## Rules for everyone
- Pure: the agent gets its body, its goal and what truly happened. Facts yes; advice, coaching, extra rules or limits no.
- No neural-network training. Agents write the skills, builders do not write or tune grips.
- Only the owner changes a file. `g1harness/`, `owners/` and `library/` stay untouched while the round set_down is open. `homes/final_versions/` is frozen.
- Every robot runs inside `homes.fan` (or its `slot()`): **one robot at a time on this Mac, for everybody together** (Amar, 25 December: less load). No other heavy calculation beside it.
- A number counts only when it was measured here. Say what was not tested. Things of the unseen exam (shortcandle, tissue, bottle, carton, atomizer; `homes/final6.py`) are never used.
- Copied code keeps a line with its origin and licence.
