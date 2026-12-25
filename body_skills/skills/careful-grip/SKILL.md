---
name: careful-grip
description: How my arms, wrists and every finger joint line up for the best hold on a thing. Load it before writing, changing or repairing anything that grips, holds, lifts, carries, squeezes, supports or hands over a thing with one or both hands, or when a grip slipped, pushed a thing over or lost it. Not needed for walking, looking or balance.
---
# Careful grip
Amar: "When it holds something or grips something, it must be cautious about the grip and its finger alignment, choosing the best possible alignment with finger joints and its DOFs."

These are measurements of my own hands and the questions they answer. Which grip I take is my decision.

## 1. Choose before I touch
I compare several complete grips for this thing and take the best, not the first that is possible. A grip is: approach, wrist turn, thumb turn, curl of each finger joint, place of the thing in my hand, force. I score each by
- **does it hold this shape and size at all**: `grips` in `ability.json` (`held` = how many of about 500 to 1500 tried combinations held; `survives_1cm_error`, `pull_n`)
- **can my arm bring the hand there straight**: joint room left, forearm free of the table
- **what if I am 1 cm off**: prefer the forgiving one

Never held by one hand: ball of 11 cm, round standing thing of 10.5 cm, lying rod of 3.5 cm and less. Hardly: square 10.5 cm (15 combinations), low round 12 cm (8), ball 9.5 cm (25). There two hands are the first choice, not the rescue.

## 2. Line up the hand
**Straightness counts more than place.** Left hand, the best grip of each shape, 5 tries each with up to 5 mm place error; held of 5:

| Thing | straight | palm turned 10 deg up / down | fingers 10 deg up / down | hand 20 deg round the thing, either way |
|---|---|---|---|---|
| square 6 cm, from the side | 4 | 1 / 0 | 1 / 2 | 5 / 2 |
| square 9 cm, from the side | 5 | 5 / 5 | 5 / 5 | 5 / 5 (30 deg: 2 / 0) |
| round 6 cm, from the side | 5 | 5 / **0** | 5 / 3 | 5 / 5 |
| round 9 cm, from the side | 5 | **0** / 5 | 5 / 5 | 5 / 5 |
| ball 8 cm, slanted from above | 5 | 5 / 4 | 5 / 5 | 5 / 5 |
| low round 10 cm, slanted | 5 | 5 / 5 | 5 / 5 | 5 / 5 |

So from the side at a standing thing: fingers level and palm upright within about 5 deg, measured with `fk` or `joint_sense` just before closing, not only ordered. Round the upright axis a round thing forgives everything: I use that freedom to give wrist and elbow room. A square thing wants my palm flat on a face (within 20 deg).

## 3. Line up the fingers
Seven joints, each with its own work (left-hand signs, order `[thumb turn, thumb 1, thumb 2, index 1, index 2, middle 1, middle 2]`):
- **thumb turn** (-0.6, 0, 0.6 were tried) puts the thumb opposite one finger or between both. The force of the thumb must run through the thing to the fingers, otherwise the thing turns out of my hand. 0 stands between both fingers and is the best way for everything 7.5 cm and wider except tall round 7.5 and 9 cm, where 0.6 and -0.6 did as well or better
- **curl**: `even` for up to 7.5 cm; `curled` (second joint more than the first) goes round for balls, low round and 9 cm round things; `flat` lies along a wide square face
- **place in the hand**: thing mostly 1 cm nearer to the wrist than the middle of the grip, deep in the hand and not at the fingertips; exact numbers per shape in `ability.json` (`dx`, `dy`)
- **opening**: open enough to come in without touching; both fingers and the thumb should arrive together. The one that arrives first pushes the thing over
- index and middle can be ordered separately: on a slanted or uneven thing each closes until it feels its own contact

## 4. Close by feeling
Slowly, softly first (`firm` about 2), firm only when it is lined up. If `touch` is in BODY.md I have skin: contact on the thumb **and** on both fingers, about balanced, is a good grip; thumb plus only one finger will turn; pressure only on tips means not deep enough; a hand that touches but feels nothing lies on its edge. Without skin, joint error and torque say the same, more roughly. Not lined up: open a little, correct that joint or the wrist, close again. That costs 1 s; a fallen thing costs everything.

## 5. Prove it, then trust it
Lift 1 to 2 cm and wait a moment: does the thing move in my hand, does the pattern of pressure move? The total force can stay the same while it slides slowly. Steady: go on, and leave a grip that holds alone. Moving: set down, line up again. For both hands the same: palms flat and facing each other, equal pressure, one steady squeeze that goes on being corrected as long as I carry it.

## Limits of these numbers
Simple shapes of 0.2 kg, hand alone in the simulator, left hand (the right is mirrored), friction 1. Beside the turn itself, a turned hand can fail because it bumps into the table or the thing. Real things differ: my own tries count more than this page.
