# My whole body in my own code (`bot.`), numpy and standard library
**Senses**
- `camera(which, step=4)` -> `picture` (rows, columns, 3) and `points` (the same pixels as [ahead, left, up]). I choose which eye I look through, one at a time:
  - `"gaze"`: turns by itself, like a head on a neck. Best for one thing, near or far. `gaze_at(ahead, left, up)` turns it to a point and it **stays on that point while I walk, bend or turn**; `gaze(turn_deg, down_deg)` points it by angle (turn -150 right to 150 left, down -35 up to 80 down). It moves 240 deg a second
  - `"chest"`: low in front, wide: my hands, the table edge and the thing from the side, when I reach
  - `"head"`: steeply down in front of me. `"eyes"`: straight ahead, wide; loses things on a table when I stand close
  - `"around"`: everything round me in one picture, 720 columns: middle is ahead, left part is my left, both ends are behind me; column = (180 - degrees to my left) * 2. Coarse: to find where something is, then `gaze_at` it
  - `"back"`: behind my head, before I step back
  "eyes", "head", "chest", "back" are fixed to my upper body and turn with `waist_yaw`, `waist_roll`, `waist_pitch`
- `look()` -> ground map: `highest`, `lowest`, `ground` [ahead x left] in 5 cm cells, `ahead`, `left` (their coordinates, 0 to 3.2 m ahead, 1.3 m to each side; only what is below 0.9 m), `me` (x, y, heading). With it I find a free way
- `hand(side)`; `fingers(side)` with positions, forces and `holding` (I feel something between thumb and fingers); `joints()` every joint: [angle, lowest, highest]; `feel()` balance and leg forces; `where()`

**Movement**
- `move_joints({"waist_yaw": .4, "left_knee": .9, ...}, seconds)` any of my 29 joints together. Names from `joints()`. Leg joints only while I stand; move both legs alike and slowly
- `bend(amount, seconds)` 0 upright .. 1 deep at hips and knees; my balance holds. At 1 my hands hang about 0.2 m above the floor. With `waist_pitch` .45 on top either hand reaches 0.05 to 0.1 m up, about 0.35 ahead and 0.1 to 0.15 to its side, palm down: `palm=(-.5,0,-1), fingers=(1,0,-.5)`. `bend(0)` stands up again; then waist back to 0
- `hand_to(ahead, left, up, seconds, palm=.., fingers=(1,0,0), straight=True, side="left")` holds the place in the room while I sway, corrects twice, returns where the hand is. Upright reach: 0.25 to 0.45 ahead, 0.1 to 0.35 to its side, 0.75 to 1.15 up. `straight=False` for the first move into a new posture
- `hands(left, right)` -0.2 wide open, 0.7 firm around a ball, 1 fist. `arms(left=[7], right=[7])` shoulder pitch, roll, yaw, elbow, wrist roll, pitch, yaw; carrying: `[-1.1, .15, -.3, -.6, 0, 0, 0]`
- `go_to(ahead, left, tall=False, near=0, stop=True, facing=None)` the same walking habit in my code. `near=.6`: anywhere within 0.6 m is good enough; `stop=False`: I flow on into my next movement
- `step_to(ahead, left, turn_deg)`, ends within 5 to 10 cm; `walk(forward, left, turn)` speeds until I change them, together with `wait(seconds)` this lets me steer while I walk; `stand()`

**Good to know**: my arms follow 0.2 s late. My thumb sticks out towards where the palm faces, near the wrist. With raised arms I step less far than asked. Fingers are weak (about 1.5 Nm). While my code thinks, the world waits.
- Steps: `steps(lift=.03-.18, period=.8-1.8, crouch=0-.12, run=0-1)`, `foot_height(left, right)` -0.15 to 0.15: how much higher or lower the next foothold is than the foot I stand on, for stairs and ramps

# Joint by joint (new; this is how I am precise)
- `joint_sense()` -> `joints` (29 measured angles, same order as `joints()`), `ordered` (29 as played now), `lower`, `upper`, `hands` {"left"/"right": `center` (middle of the grip), `fingers`, `palm` directions, all in my pelvis frame}, `level_from_pelvis` (3x3: turns pelvis frame into my level frame), `pelvis_up` (m above the floor: level height + this = "up from the floor"), `finger_joints` (14), `finger_torques` (14), `step`
- `fk(joints)` -> the same `hands` for any 29 angles, without moving; up to 64 rows of 29 in one call (send all rows of a Jacobian together, much faster)
- `joint_rows(rows, firm=None)`: 1 to 100 rows, one per 20 ms, played at once and without the 0.2 s delay of the other orders. A row = 17 upper joints (waist yaw, roll, pitch, left arm 7, right arm 7) + either left and right hand closure (-0.2 to 1), or **14 single finger joints** (left: thumb 0, 1, 2, index 0, 1, middle 0, 1; then right). `firm=[left, right]` 2 (soft) to 20 (full grip). Only while I stand. Start from `ordered`, never jump
- `can_reach(side, ahead, left, up, fingers, palm)` -> `reaches`, `miss_mm`, `smallest_joint_room`, `joints`: ask before I step or reach
- Checked on this body: first_ball/motion.py with these orders arrives within 3 to 7 mm; each finger joint alone within 0.004 rad
- After `joint_rows`, the older `arms`, `hands`, `hand_to`, `step_to` still work
- `between()`: true when both my hands touch one thing and nothing else carries it (held between my two hands)
