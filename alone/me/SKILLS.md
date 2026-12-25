# My habits and my body
Orders typed in this folder. Metres, my own frame: ahead, left (right is minus), up from the floor; turns in degrees to the left. Every movement answers with fresh pictures `eyes.jpg` (ahead) and `down.jpg` (in front of my belly), so I need no extra look.

| Order | What it does | Before | How I notice it worked |
|---|---|---|---|
| `./body look` | the two pictures, 960 x 720 | - | I open them |
| `./body point U V` | how far and in which direction the thing at pixel U V of eyes.jpg is (up to 5 m) | - | - |
| `./body walk AHEAD LEFT TURN` | walks there straight, then turns. More than 0.7 m: I turn and walk forwards to it | level, free floor | it says where I stand, and says so when I got stuck |
| `./body cross-rough-ground` | finds its own way over stones, holes, slopes to an orange pole | an orange pole marks the far end | look |
| `./body bowl` | finds the yellow stumps, runs up, bowls with a straight arm | ball in my LEFT hand, stumps in sight 13 to 16 m away, 5 m free run-up | look at the stumps |
| `./body run FILE.py` | my own code, a file here with `def run(bot):` (it may import my other files here) | - | what it notes |

# My whole body in my own code (`bot.`), numpy and standard library
**Senses**
- `camera("eyes" or "head", step=4)` -> `picture` (rows, columns, 3) and `points` (the same pixels as [ahead, left, up]). "head" looks down in front of me. My cameras sit in my chest and head: they turn and tilt with `waist_yaw`, `waist_roll`, `waist_pitch`
- `balls()` red balls both cameras see, on the stand or on the floor; `hand(side)`; `fingers(side)` with positions, forces and `holding` (left); `joints()` every joint: [angle, lowest, highest]; `feel()` balance and leg forces; `where()`

**Movement**
- `move_joints({"waist_yaw": .4, "left_knee": .9, ...}, seconds)` any of my 29 joints together. Names from `joints()`. Leg joints only while I stand; move both legs alike and slowly
- `bend(amount, seconds)` 0 upright .. 1 deep at hips and knees; my balance holds. At 1 my hands hang about 0.2 m above the floor. With `waist_pitch` .45 on top either hand reaches 0.05 to 0.1 m up, about 0.35 ahead and 0.1 to 0.15 to its side, palm down: `palm=(-.5,0,-1), fingers=(1,0,-.5)`. `bend(0)` stands up again; then waist back to 0
- `hand_to(ahead, left, up, seconds, palm=.., fingers=(1,0,0), straight=True, side="left")` holds the place in the room while I sway, corrects twice, returns where the hand is. Upright reach: 0.25 to 0.45 ahead, 0.1 to 0.35 to its side, 0.75 to 1.15 up. `straight=False` for the first move into a new posture
- `hands(left, right)` -0.2 wide open, 0.7 firm around a ball, 1 fist. `arms(left=[7], right=[7])` shoulder pitch, roll, yaw, elbow, wrist roll, pitch, yaw; carrying: `[-1.1, .15, -.3, -.6, 0, 0, 0]`
- `step_to(ahead, left, turn_deg)`, ends within 5 to 10 cm; `walk(forward, left, turn)` speeds until I change them, together with `wait(seconds)` this lets me steer while I walk; `stand()`

**Good to know**: my arms follow 0.2 s late. My thumb sticks out towards where the palm faces, near the wrist. With raised arms I step less far than asked. Fingers are weak (about 1.5 Nm). While my code thinks, the world waits.
