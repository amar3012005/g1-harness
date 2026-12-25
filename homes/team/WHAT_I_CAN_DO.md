# What every part of me can do (measured, not guessed)

## My parts
| Part | Joints | Range (rad) | Strength | What it is good for |
|---|---|---|---|---|
| Thumb, turn (`thumb 0`) | 1 | -1.05 to 1.05 | 2.45 Nm | swings the thumb opposite the index or the middle finger |
| Thumb, two links | 2 | -0.72 to 1.05, 0 to 1.75 | 1.4 Nm each | the counter-force of every grip |
| Index, middle | 2 each | 0 to -1.57, 0 to -1.75 | 1.4 Nm each | each finger alone; they cannot spread sideways |
| Wrist | roll, pitch, yaw | 1.97, 1.61, 1.61 both ways | 25, 5, 5 Nm | turns the palm; pitch and yaw are the weakest joints of my arm |
| Elbow, shoulder | 1 + 3 | elbow -1.05 to 2.09 | 25 Nm | carries hand and thing |
| Waist | yaw, roll, pitch | 2.62, 0.52, 0.52 both ways | 88, 50, 50 Nm | turns and leans me so that the arm stays in a natural posture |
Signs are for the left hand. On the right hand all finger joints except `thumb 0` have the opposite sign.

## How exactly my hand arrives (same places, true position)
| Way of moving | Miss |
|---|---|
| `hand_to` (what take.py used so far) | 17 to 45 mm |
| joint loop as in first_ball/motion.py | 3 to 7 mm |

## Which grip holds what
My hand alone took simple shapes from a table in physics: closed, lifted, shaken sideways, then pulled down. `deep` = how far the middle of the thing lies from the middle of my grip along my fingers (minus = nearer to my thumb and wrist), `gap` = the same away from my palm (plus = nearer to the palm). "1 cm wrong" = share of tries that still hold when my hand is 1 cm off: low means I must be exact.
| Thing | Across cm | Tall cm | Grips that hold | Best way | Thumb turn | Finger curl | Close to | deep cm | gap cm | 1 cm wrong | Pull N |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ball | 5.0 | 5.0 | 7 | slanted | 0.0 | curled | 1.00 | 3 | 1.5 | 50 % | 30 |
|  | 5.0 | 5.0 |  | slanted | 0.0 | even | 1.00 | 3 | -0.0 | 50 % | 5 |
| ball | 6.5 | 6.5 | 87 | side | 0.6 | curled | 1.00 | -3 | -1.5 | 50 % | 20 |
|  | 6.5 | 6.5 |  | slanted | 0.0 | even | 1.00 | -3 | -1.5 | 33 % | 30 |
| ball | 8.0 | 8.0 | 86 | slanted | 0.0 | curled | 0.75 | -1 | -1.5 | 78 % | 30 |
|  | 8.0 | 8.0 |  | side | 0.0 | curled | 0.75 | -1 | -1.5 | 50 % | 12 |
| ball | 9.5 | 9.5 | 25 | slanted | 0.0 | curled | 0.75 | 3 | 1.5 | 50 % | 20 |
|  | 9.5 | 9.5 |  | slanted | 0.0 | even | 0.75 | -1 | -0.0 | 17 % | 18 |
| ball | 11.0 | 11.0 | 0 | **I cannot** | | | | | | | |
| square, standing | 3.0 | 16.0 | 239 | side | 0.6 | even | 1.00 | -1 | -1.5 | 100 % | 30 |
|  | 3.0 | 16.0 |  | side | 0.0 | even | 1.00 | -3 | 1.5 | 72 % | 30 |
| square, standing | 4.5 | 16.0 | 337 | side | -0.6 | even | 1.00 | -1 | -1.5 | 100 % | 30 |
|  | 4.5 | 16.0 |  | side | -0.6 | even | 1.00 | 1 | 1.5 | 100 % | 30 |
| square, standing | 6.0 | 16.0 | 373 | side | -0.6 | even | 1.00 | 3 | 1.5 | 67 % | 18 |
|  | 6.0 | 16.0 |  | side | -0.6 | even | 1.00 | -5 | -1.5 | 56 % | 22 |
| square, standing | 7.5 | 16.0 | 345 | side | 0.0 | even | 0.75 | -5 | 1.5 | 100 % | 30 |
|  | 7.5 | 16.0 |  | side | 0.6 | flat | 1.00 | -1 | 1.5 | 100 % | 30 |
| square, standing | 9.0 | 16.0 | 255 | side | 0.0 | even | 1.00 | -1 | 1.5 | 100 % | 30 |
|  | 9.0 | 16.0 |  | side | 0.6 | curled | 1.00 | -1 | 1.5 | 100 % | 25 |
| square, standing | 10.5 | 16.0 | 15 | side | 0.0 | curled | 0.75 | -3 | 1.5 | 61 % | 18 |
|  | 10.5 | 16.0 |  | side | 0.0 | curled | 0.75 | -5 | 1.5 | 28 % | 12 |
| round, lying across | 2.0 | 18.0 | 0 | **I cannot** | | | | | | | |
| round, lying across | 3.5 | 18.0 | 0 | **I cannot** | | | | | | | |
| round, lying across | 5.0 | 18.0 | 29 | slanted | 0.0 | curled | 1.00 | 3 | 1.5 | 100 % | 30 |
|  | 5.0 | 18.0 |  | slanted | 0.0 | curled | 1.00 | 1 | -1.5 | 50 % | 30 |
| round, standing | 5.0 | 9.0 | 482 | side | 0.6 | even, index only | 0.75 | -1 | 1.5 | 100 % | 30 |
|  | 5.0 | 9.0 |  | slanted | 0.0 | curled | 1.00 | 1 | -1.5 | 100 % | 22 |
| round, standing | 7.5 | 9.0 | 445 | side | 0.0 | even | 1.00 | -1 | -1.5 | 100 % | 25 |
|  | 7.5 | 9.0 |  | side | -0.6 | even | 0.75 | -1 | -1.5 | 94 % | 22 |
| round, standing | 10.0 | 9.0 | 42 | slanted | 0.0 | curled | 0.75 | 1 | -1.5 | 72 % | 18 |
|  | 10.0 | 9.0 |  | slanted | 0.0 | curled | 0.75 | 3 | -0.0 | 61 % | 15 |
| round, standing | 12.0 | 9.0 | 8 | slanted | 0.0 | curled | 0.75 | -1 | 1.5 | 44 % | 25 |
|  | 12.0 | 9.0 |  | slanted | 0.0 | curled | 0.75 | 1 | 1.5 | 44 % | 8 |
| round, standing | 3.0 | 18.0 | 130 | side | 0.0 | even | 1.00 | -3 | -1.5 | 100 % | 30 |
|  | 3.0 | 18.0 |  | side | 0.0 | even | 1.00 | -5 | -1.5 | 67 % | 30 |
| round, standing | 4.5 | 18.0 | 219 | side | 0.6 | even | 1.00 | -1 | -1.5 | 100 % | 30 |
|  | 4.5 | 18.0 |  | side | -0.6 | even | 1.00 | -1 | -1.5 | 100 % | 30 |
| round, standing | 6.0 | 18.0 | 296 | side | 0.6 | even | 0.75 | -1 | 1.5 | 100 % | 30 |
|  | 6.0 | 18.0 |  | side | 0.6 | even | 0.75 | -1 | -0.0 | 100 % | 30 |
| round, standing | 7.5 | 18.0 | 272 | side | 0.6 | even | 1.00 | -1 | 1.5 | 100 % | 30 |
|  | 7.5 | 18.0 |  | side | -0.6 | even | 0.75 | -1 | -1.5 | 100 % | 25 |
| round, standing | 9.0 | 18.0 | 85 | side | -0.6 | curled | 1.00 | -1 | 1.5 | 100 % | 28 |
|  | 9.0 | 18.0 |  | side | 0.0 | curled | 1.00 | -1 | 1.5 | 100 % | 28 |
| round, standing | 10.5 | 18.0 | 0 | **I cannot** | | | | | | | |

Finger angles of a grip (left hand, order thumb 0, 1, 2, index 0, 1, middle 0, 1): `[turn, .9c, 1.4c, -1.5cu, -1.6cv, -1.5cu, -1.6cv]`, c = "close to"; curl even u, v = 1, 1; flat 1, .35; curled .55, 1; index only: middle 0. Open: `[turn, -.3, 0, 0, 0, 0, 0]`. First close half way softly (`firm` 2), then fully (`firm` 20). Way: side = fingers level, palm facing inwards; slanted = fingers 45 deg down, palm down; above = fingers 80 deg down. All shapes and up to five grips each are in `skill/ability.json`.
Limits of this measurement: simple shapes of 0.2 kg, hand alone, friction 1. Real things have other shapes: the table gives me the grip to begin with, my fingers tell me the rest.

## Where I should stand
For each way and height of my hand: places (ahead, left of me) where the left arm arrives and its tightest joint has most room (rad). Right arm: mirrored. More in `ability.json` under `reach`.
| Way | Height | Best places |
|---|---|---|
| side | 0.8 | 0.46, 0.06 (1.3), 0.52, -0.02 (1.3), 0.52, 0.06 (1.3), 0.46, 0.14 (1.3) |
| side | 0.9 | 0.58, 0.14 (1.5), 0.46, 0.22 (1.4), 0.52, 0.14 (1.4), 0.52, 0.22 (1.4) |
| side | 1.0 | 0.46, 0.30 (1.2), 0.52, 0.22 (1.2), 0.58, 0.22 (1.2), 0.40, 0.30 (1.2) |
| side | 1.1 | 0.58, 0.06 (0.9), 0.58, -0.02 (0.9), 0.52, 0.14 (0.9), 0.52, 0.22 (0.9) |
| slanted | 0.8 | 0.28, 0.30 (1.1), 0.28, 0.38 (1.1), 0.46, 0.14 (1.1), 0.22, 0.38 (1.1) |
| slanted | 0.9 | 0.22, 0.38 (0.8), 0.52, 0.14 (0.8), 0.58, 0.14 (0.8), 0.28, 0.22 (0.7) |
| slanted | 1.0 | 0.40, 0.06 (0.6), 0.34, 0.14 (0.6), 0.40, 0.14 (0.6), 0.46, -0.02 (0.6) |
| slanted | 1.1 | 0.28, 0.06 (0.4), 0.22, 0.06 (0.4), 0.40, 0.06 (0.4), 0.34, 0.06 (0.3) |
| above | 0.8 | 0.22, 0.38 (0.7), 0.22, 0.30 (0.7), 0.28, 0.30 (0.6), 0.28, 0.38 (0.6) |
| above | 0.9 | 0.28, 0.14 (0.4), 0.22, 0.30 (0.3), 0.22, 0.38 (0.3), 0.28, 0.30 (0.3) |
| above | 1.0 | 0.22, 0.06 (0.3), 0.40, -0.10 (0.2), 0.22, 0.14 (0.1), 0.34, -0.02 (0.1) |
| above | 1.1 | 0.22, 0.22 (0.1), 0.34, 0.06 (0.1), 0.28, 0.22 (0.1), 0.34, 0.14 (0.1) |
