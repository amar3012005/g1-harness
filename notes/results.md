# Measured results

All in MuJoCo simulation. None on a real robot. Small samples: read the last column.

| What | Number | What it does not show |
|---|---|---|
| Set a car part down on both racks (sandbox) | 52 of 60 unused rooms; previous skill 48 | difference not significant (p .42) |
| Filter grip to set-down (sandbox) | 24 of 30, before 21 of 30 | not proven (p .55) |
| Rocky ground from words only | first try 0 of 5; after learning 19 of 20; later 20 of 20, median 16 s | blind walking got 2 of 20; same code can pass or fall on the same ground |
| Slopes 5-17° and steps 4-8 cm | 8 of 20 before, 34 of 40 after | 11 cm steps hardly ever; real stairs no |
| Same with a lesson from a video | 29 of 40 | the video did not help; one learning run each |
| Running | 1.4 m/s with 2 m to brake; 1.9 m/s needs 3 m | |
| Cricket bowling from a clip | 19 of 20 without a fall, 6-7 m/s, stumps 3 of 20 | 9 m not 20; no aim correction; robot knows its place exactly |
| One agent as the G1, goal only | crossed rocks, took ball, hit all 3 stumps | **one** real run, 5 falls in practice |
| Careful stepping reflex | falls 3 of 20 small moves → 0 of 20 | |
| "Go there" | 10 of 10 rooms, 0 falls; on the shelf 8 of 8 and 2 of 2 | the 10 of 10 was collected while the code still changed |
| "Take it", final version | 14 of 15 first tries on known kinds of things | shows at least 72 %; unseen exam not run; toaster weak |
| "Take it", unseen things (earlier version) | one agent 1 of 5, specialist team 0 of 5 | not a fair proof either way |
| Two-hand soft stop | 32 N pressed without, 2.5 N with | one check |
| Walk while holding, old harness vs new, pair 1 | start 0 of 16; old 9, new 11. Old $3.24, 26.6 min; new $2.02, 29.5 min | no winner; the pair does not count under its own rules |
| Finger specialist (small model) | found the true cause of a lost grip; its fix made 16 places 14 → 13. $0.15 | one case, two short rounds |
| Path check vs bad arm paths | caught 83 of 83 | built test paths |
| Salsa from video (sandbox) | score 67 → 79 | footwork and backward slide open |

## Never measured

- Whether touch helps grasping.
- Whether the new harness learns better than the old one.
- Whether one agent per body part beats one agent.
- Anything on real hardware.
