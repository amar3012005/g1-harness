---
name: take
description: "Take one thing that stands on a table in front of me: walk up to it, choose hand and grip, lift it and hold it before my chest."
metadata:
  version: "001"
---

# take

**Needs:** I stand upright with empty hands and see the thing on a table top.
**Afterwards:** I stand near the table and hold the thing, or I stand there with empty hands and the thing may have moved or fallen.
**Uses:** go

## Call
`homes.shelf.run(bot, "take", {...})` answers `{ok, why, measured}`; `ok` is what I sense myself, not a referee.

| Input | Unit | Meaning |
|---|---|---|
| `ahead` | m | the middle of the thing, ahead of me |
| `left` | m | the same, to my left (minus: to my right) |
| `up` | m | the same, above the floor |

## Tested
One thing alone on a bare table, top 0.78 to 0.86 m high; at the start the thing was 0.84 to 1.10 m ahead of me and 0.17 m to my right to 0.23 m to my left. Kinds: apple, big paper roll, cup, mug, paper towel, pepper shaker, potato, soap bottle, spray bottle, tomato, vase, wine bottle.

- 14 of 15, practice places, noise 3, 2026-12-25: tomato-29 -32 -41 -44; one each at number 61: apple potato soap cup mug pepper spray papertowel bigroll vase wine
  - measured with the body code of 25 December, 08:15; not repeated since that code changed

## Limits
- Lost a tomato after lifting it 21 cm (tomato-32); three other tomatoes were taken.
- Not tested with this version: bread, box, lettuce, toaster.
- Not tested: things of a kind never practised with, other things beside it, lower or higher tables, kitchen counters, things on the floor.
- Holding was judged after 2 s only, not after 8 s, and not while walking.
- From more than 1.3 m away it first uses go; no recorded success of this version shows that part.
- Right after go, both starts tried failed, with an apple at one table (apple-61, taken from its usual start): from 0.49 m away it slipped after 3 s in the hand, from 0.87 m away it slipped on the way to my chest and fell to the floor.

Origin: written by the harness's hand agent, 25 December 2026 (homes/final_versions/with_touch); its joint loop follows our own first ball skill. Licence: ours, not decided yet. The code: `versions/001/take.py`.
