"""What every part of me can do, from measurements: writes hold/WHAT_I_CAN_DO.md (to read) and hold/skill/ability.json (for my code).   python -m homes.ability"""
import glob, json, os, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "out")
WORD = dict(round="round, standing", box="square, standing", ball="ball", lying="round, lying across")
if __name__ == "__main__":
    G = sorted((g for f in sorted(glob.glob(O + "/griplab_part?.json")) for g in json.load(open(f))), key=lambda g: (g["shape"], g["tall_cm"], g["across_cm"])); X = json.load(open(O + "/reach.json")); reach = {}
    for o in X:
        if o["ok"]: reach.setdefault("%s|%d|%.1f" % (o["way"], o["turn_in"], o["up"]), []).append([o["ahead"], o["left"], o["room"]])
    for k in reach: reach[k] = sorted(reach[k], key=lambda x: -x[2])[:12]
    json.dump(dict(grips=G, reach=reach), open(H + "/hold/skill/ability.json", "w"), indent=1)
    L = ["""# What every part of me can do (measured, not guessed)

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
|---|---|---|---|---|---|---|---|---|---|---|---|"""]
    for g in G:
        if not g["grips"]: L.append("| %s | %.1f | %.1f | 0 | **I cannot** | | | | | | | |" % (WORD[g["shape"]], g["across_cm"], g["tall_cm"])); continue
        for i, b in enumerate(g["grips"][:2]): L.append("| %s | %.1f | %.1f | %s | %s | %.1f | %s%s | %.2f | %.0f | %.1f | %d %% | %.0f |" % (WORD[g["shape"]] if not i else "", g["across_cm"], g["tall_cm"], g["held"] if not i else "", b["approach"], b["thumb"], b["close"], "" if b["fingers"] == "all" else ", index only", b["tight"], 100 * b["dx"], -100 * b["dy"], 100 * b["survives_1cm_error"], b["pull_n"]))
    L.append("""
Finger angles of a grip (left hand, order thumb 0, 1, 2, index 0, 1, middle 0, 1): `[turn, .9c, 1.4c, -1.5cu, -1.6cv, -1.5cu, -1.6cv]`, c = "close to"; curl even u, v = 1, 1; flat 1, .35; curled .55, 1; index only: middle 0. Open: `[turn, -.3, 0, 0, 0, 0, 0]`. First close half way softly (`firm` 2), then fully (`firm` 20). Way: side = fingers level, palm facing inwards; slanted = fingers 45 deg down, palm down; above = fingers 80 deg down. All shapes and up to five grips each are in `skill/ability.json`.
Limits of this measurement: simple shapes of 0.2 kg, hand alone, friction 1. Real things have other shapes: the table gives me the grip to begin with, my fingers tell me the rest.

## Where I should stand
For each way and height of my hand: places (ahead, left of me) where the left arm arrives and its tightest joint has most room (rad). Right arm: mirrored. More in `ability.json` under `reach`.
| Way | Height | Best places |
|---|---|---|""")
    for w in ("side", "slanted", "above"):
        for u in (.8, .9, 1., 1.1): L.append("| %s | %.1f | %s |" % (w, u, ", ".join("%.2f, %.2f (%.1f)" % tuple(p) for p in reach.get("%s|0|%.1f" % (w, u), [])[:4])))
    open(H + "/hold/WHAT_I_CAN_DO.md", "w").write("\n".join(L) + "\n"); print("\n".join(L))
