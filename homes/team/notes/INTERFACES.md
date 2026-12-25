# Task of us all
Read BRIEF.md, BODY.md, and the files in skill/. One hand already works well: **do not change what existing functions do** for one hand; only add. New: (a) hold a too wide or slippery thing between both palms; (b) one hand grips, the other palm supports; (c) one hand feels it slipping: the other takes hold at once, while the first still has it.
Unknown things only: no names, no numbers made for one thing. Typical sizes: 19 to 30 cm wide, 20 to 35 cm tall, up to about 1 kg, any turn on the table; boxes, round vases, irregular balls. Table 0.7 to 0.9 m high.
numpy + stdlib only. Python runs top level imports as `from body import ...`. Nobody but the coordinator runs ./try. Write only your own files. Keep code compact, robust against empty clouds / NaN. No calls to orders of `bot` that BODY.md does not list.

# Conventions
Level frame: [ahead, left, up from the floor], origin under my pelvis. Hand pose = (pos of grip center, f = finger direction, q = palm direction). "g7" = 7 finger joints with LEFT-hand signs; `Arm.hold` converts. The palm surface lies about 4.6 cm behind the grip center (at center - .046*q): with the palm flat on a surface, the grip center is 4.6 cm inside the thing.
A **pair** = two opposite sides to press on. yaw (degrees, -45..45): n = (-sin yaw, cos yaw) points from the thing's middle to its left contact; left contact = mid + n*W/2, right contact = mid - n*W/2. Left palm looks along -n, right palm along +n.

# eyes: seeing.py, tracking.py
- `seeing.pairs(d) -> [dict(yaw, W, mid=[ahead, left], z, flat, under)]`, best first. d = result of `measure`. z = best height above the table for the palms (widest slice, near or a little under the middle of the height, never above 0.6 h, at least .06); W at that height; `flat` = straight side faces (box); `under` = degrees the side faces tilt inwards below z (0 for a box). For round things several yaws (0, +-15, +-30) are good. For a box only the turn of its faces (both face pairs if they fall in -45..45).
- `Track.look(hand=...)` also accepts a list of hands (tuples (center, f, q)) and hides all of them.
- `tracking.Carry(bot, b, sides, table)`: b = body.Body, sides = ["left"], ["right"] or both. At creation remembers the cloud of the thing relative to the hand(s) (mean of the two when both), own hands and forearms hidden. `.slip()` -> metres the thing has sunk relative to the hand(s) since creation (positive = it slides down out of my grip; None = cannot tell). `.lifted()` -> metres between the table and the lowest seen part of the thing, or None (the table may hide in the back; take care to cut the table's own points and to follow the thing when its cloud moves up). Must be quick: one or two pictures per call. The gaze must follow the thing: call `bot.gaze_at` itself.

# arms: body.py
- `class Pair`: `Pair(b)`, `.arm["left"]`, `.arm["right"]` are `Arm`s on the same Body b.
- `.plan(goals, waist=None) -> (q29, miss, room)`; goals = {"left": (pos, f, q), "right": ...}; ONE shared waist (yaw and pitch free, near 0, when waist is None); miss and room = worst of both arms. Sets nothing.
- `.swing(q29, fing, sec)`; fing = {"left": g7, "right": g7}: both arms and waist together, smooth, like Arm.swing.
- `.servo(targets, sec, fing=None, waist=None, gain=.4, tol=None, extra=1.5, settle=1, stop=None, press=0.) -> {"left": err3, "right": err3}`; targets() -> goals now. Like Arm.servo but both arms in the same rows.
  `press` = Newton each palm pushes along its palm direction q, as an offset on the joint orders (J^T F / stiffness; constant STIFF at top of file, guess 40 Nm/rad) ON TOP of position control: the position loop holds the hands where the targets are, the integrator must not eat the press nor wind up against the thing. Ramps from the last press to the new one over `sec`. Pressing must persist after servo returns (last orders stay). An arm that is only in one hand's use must not lose its state when a Pair is made around an existing Arm: `Pair(b, arm)` reuses that Arm (its want, corr, nom).
- `.load(side) -> float` Newton the palm is pushed back along -q, estimated from ordered - measured joints (minus what was there at `.zero()`), so that we know that both palms touch and how hard.

# fingers: grips.py
- `palm_hand() -> g7`: hand flat for pressing a palm on a face: fingers straight (a little curled if that lets the pads touch too), thumb out of the way so that it does not poke the thing. `cup_hand(under)`: for round sides, fingers wrap a little.
- `PALM = .046` and, if you judge from the finger ranges that the thumb needs it, a remark in a comment.
- `Feel(b, side)`: made right after closing/lifting; `.slipping() -> (bool, why)`: senses itself (b.sense()); fingers closing further than at the start, torque falling away or thumb losing contact. Must be quiet when nothing slips: noise, arm motion.
- `plan(...)` result gets an extra key `risk` 0..1: how likely one hand is not enough (from W, height, ability.json). Values >= .5 = I want the other hand to support. Things up to 8.5 cm wide and light-looking: low.

# twohands: both.py (new)
- `choose(b, d) -> (cost, g, posture)`: over seeing.pairs(d) and a few finger pitches/heights, with Pair.plan; g = dict(kind="both", W, yaw, z, table, mid, left=(pos, f, q), right=(pos, f, q), hand=g7, why). cost < .65 = good from where I stand, same spirit as `judge` in take.py: miss over 4 mm, joint room < .25, forearm low over the table edge (Arm.clearance).
- `stand(d) -> (ahead, left, turn_deg)`: where the thing's middle should be from me and how far I should turn first (faces of a box: my arms take about 20 degrees of yaw, my feet the rest, at most 30 from square to the table).
- `take_between(bot, b, d, choice, note) -> (ok, word)`: arms are at that moment low beside my hips (joints REST in take.py; go out through SPREAD first, both arms, not through the table). Out wide beside the thing, down/in, servo to 2-3 cm beside, close in on both sides at the same time until both feel load (thing must not be pushed over: watch Track and Pair.load), press, lift 3 cm, check, then 15 cm, then bring it before my chest (thing's near side at least .16 ahead of my pelvis, waist upright), check `bot.between()` all along; if it slips (Carry.slip > .015 or between() lost) press more before giving up, or put it back down and return False. It ends standing still with the press on.
- `support(bot, b, arm, g, d, note, urgent=False) -> bool`: `arm` is the Arm that already grips (g = its grip from grips.plan) and keeps holding without a twitch; the other palm comes from its own side round the front/outside of the thing to the opposite side (or under it, if better reachable), touches and presses gently. urgent: less than 1.5 s. True when it touches (load or between()). Must end in a state in which `Pair(b, arm)` can carry both on: return value True plus attribute `support.pair`.
- `carry(bot, b, g, note) -> bool`: after support: both hands together to my chest, relative pose of the hands kept.
- `let_go(bot, b)`: both hands open, outwards, up, back to SPREAD posture; ends there.
`note(bot, *things)` is take.note; it is passed in, do not import take. Constants SPREAD, REST, MIRROR: SPREAD/REST copied, MIRROR from body.

# coordinator: take.py
Decides one hand / supported / both, walks, and calls the above in order.

# After the first tries: FIST instead of flat palm (replaces palm_hand and PALM wherever a hand presses)
Fault found: the thumb stands 7 to 9 cm out of the palm and cannot be folded flat (thumb 0 only turns it about its own axis). A "flat" palm 2.5 cm off a face already has the thumb on it: 46 to 57 mm miss, then windup to 186 mm.
- fingers: `grips.fist_hand() -> g7` fully closed hand (thumb lies between the two curled fingers): three contacts in one plane. `grips.FIST_F = .045`, `grips.FIST_Q = .010`: contact point = grip center - FIST_F*f + FIST_Q*q. So for a contact point C on a face: grip center = C + FIST_F*f - (FIST_Q + k)*q, k = gap to the face.
- arms: body.CONTACT_F = .045, body.CONTACT_Q = -.010 (contact = center - CONTACT_F*f - CONTACT_Q*q). `Pair.servo(gain=0)`: integrator frozen, corr kept: used whenever a hand may touch something, so it cannot wind up.
- eyes: `pairs(d)`: every pair has `box` (bool). When the top is clearly a box, ONLY its face pairs are returned.
- coordinator: d["points"] for come_both holds the near look and the far look together, so W is the true width.

# Added by the coordinator (second session)
- arms: `Arm.path(qs, fing, secs, settle=0)` and `Pair.path(qs, fing, secs, settle=0)`: qs = list of 29-joint postures, secs = seconds per leg (list). ONE flowing movement: passes through the middle postures without stopping (velocity continuous, smooth start and end), rows built from b.cmd / b.f like swing, fing (g7, or {side: g7} for Pair) reached by the end of the first leg. Sets want of the arm(s) to the last posture; settle = how many `settle` rounds at the end (0 = none, a servo follows). Existing swing always costs .8 s of standing still at its end; path does not.
- eyes: Carry._see already points the gaze and waits .2 s per call: call slip()/lifted() sparingly (each one is a picture).
