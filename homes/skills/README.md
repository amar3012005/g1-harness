# The shelf

One folder per finished skill. `skill.json` is the version in use, `SKILL.md` says the same for people and other agents (written from it), `versions/` keeps every version for ever, `results.jsonl` every counted run, `book.json` what the gate decided.

| Field of `skill.json` | Meaning |
|---|---|
| `name`, `does` | one line |
| `call` | `file` (from the skill's folder), `function`, `args`: `[{name, type, unit, meaning, default?}]`. An arg with `default` may be left out. `how`: `closed` (agent's code, closed process) or `body` (a habit that runs in the body's own loop, function gets `bot`). `ok_when`: what I must feel at the end |
| `needs`, `leaves` | state before and after |
| `uses` | other skills on the shelf. `orders`: body orders that this skill carries out for others |
| `tested`, `limits` | the range that was tried; what fails or is unknown |
| `test` | how it is tested: `kind` `table` or `room`, `places` if not the usual ones |
| `proof` | `[{place_kind, passed, tried, noise, digest, body, date, places, failed}]`. `place_kind`: practice, check, exam as in `homes/table.py`. `digest`: fingerprint of the code, `body`: of the body code (`homes/practice.py`); `null`: not on record |
| `version`, `digest`, `origin`, `licence` | |

One way to call them all: `homes.shelf.run(bot, name, args)` answers `{ok, why, measured}`. `bot` is `homes.serve.Hands(robot)`. `ok` is the robot's own sense, never a referee's word.
