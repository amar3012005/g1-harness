---
name: go
description: "Walk to a place in one flowing walk, around everything I see on the way, and stop facing it."
metadata:
  version: "001"
---

# go

**Needs:** I stand upright.
**Afterwards:** I stand still at the place, or at the free side of the thing that is there, and face it; if not, as near as I found a way.
**Uses:** nothing else on the shelf

## Call
`homes.shelf.run(bot, "go", {...})` answers `{ok, why, measured}`; `ok` is what I sense myself, not a referee.

| Input | Unit | Meaning |
|---|---|---|
| `ahead` | m | the place, or the thing I want to stand at, ahead of me |
| `left` | m | the same, to my left (minus: to my right) |
| `near` (may be left out) | m | this close counts as arrived; it may still end nearer |
| `facing` (may be left out) | deg | direction to look in at the end, to the left of where I look now; without it I look at the place |
| `tall` (may be left out) |  | the thing is taller than my eyes, like a fridge or a cupboard |

## Tested
Level floors of ten furnished rooms and homes, one run each: walked ways of 3 to 29 m, ending 0.06 to 0.90 m from the thing, no fall. The place was given in metres; empty hands.

- 8 of 8, practice places, noise 3, 2026-12-25: bedroom-301 home-25 home-47 home-68 kitchen-1 kitchen-10 living-203 living-212
- 2 of 2, practice places, noise 3, 2026-12-25: home-12 home-3

## Limits
- I only know what my cameras saw within about 4.5 m; a longer way is found while walking.
- I count my steps, so a place far away is off by 1 to 2 % of the way.
- `near` keeps no distance: with 0.95 m it still stopped 0.46 m from an apple on a table.
- Not tested: with something in my hands, stairs, slopes, closed doors, moving people, other trembling in my senses than noise 3.

Origin: ours, homes/go.py, 25 December 2026. Licence: ours, not decided yet. The code: `versions/001/run.py`.
