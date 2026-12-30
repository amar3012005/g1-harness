# A challenge is one JSON file

It holds a goal, a world, how the start varies, and the physical facts that must be true. It holds no code. One referee, the same for all, looks at the true physics 50 times a second. It never asks the robot.

```json
{
  "name": "take-the-mug",
  "goal": "Take the mug.",
  "world": {"put": [
    {"name": "table", "make": "table", "at": [{"between": [0.95, 1.2]}, 0.1], "top_m": {"between": [0.78, 0.88]}, "size": [0.5, 1.2]},
    {"name": "mug", "thing": "mug", "on": "table", "at": [-0.14, {"between": [-0.15, 0.2]}], "turn_deg": {"between": [-180, 180]}}]},
  "told": ["mug"],
  "end": [{"fact": "held", "thing": "mug"}, {"fact": "standing"}],
  "limit_s": 60,
  "possible": {"believe": "yes", "why": "..."}
}
```

## Entries
| Entry | Meaning |
|---|---|
| `name` | the same as the file name, small letters and hyphens |
| `goal` | what the person says, in plain words |
| `world` | see below |
| `start` | where the robot stands at first. `{"at": [x, y, turn_deg]}`, or in a room `{"to": NAME, "way_m": 2.5, "facing_deg": 20}`: that many metres of free way from the thing, looking 20 degrees past it, on a way that is 60 cm wide everywhere. Without it: the origin looking along x, or the usual start of the room |
| `told` | the names the person points at. The robot gets their places at the start and nothing else about the world |
| `end` | facts that must be true together at the end, each for `for_s` seconds (usual 2), while the robot has already stopped |
| `order` | facts that must become true one after the other on the way, each for at least `for_s` (0.1 to 10, usual 0.4) |
| `always` | facts that must never be broken. Never falling is always among them |
| `limit_s` | robot seconds, 10 to 600 |
| `may` | `["push"]` or `["throw"]` if a push or a throw is an honest way to do it |
| `possible` | `believe`: yes, maybe or no, and `why` |
| `uses` | names of skills that might fit |
| `why`, `kind`, `group` | words for people |

Any value may vary: `{"between": [low, high]}` or `{"one_of": [a, b, c]}`. A place number decides them all: 1 to 99 practice, 100 to 999 checks, 1000 and up the exam.

## The world
Lengths in metres. `"room"`: one of kitchen-1, kitchen-10, living-203, living-212, bedroom-301, home-3, home-12, home-25, home-47, home-68. Without a room: a bare floor.

`"names"` gives names to things that stand in the room: `{"fridge": {"kind": "Fridge", "index": 0}}`. A door or drawer is a part: `{"kind": "Fridge", "index": 0, "part": 0}`.

`"begin"`: doors and drawers that stand open at first: `{"thing": NAME, "open_deg": 60}` or `"open_cm"`.

`"put"`: a list of things to add, each with `name` and `at` [x, y]:
| What | Settings |
|---|---|
| `"thing"` | apple, bigroll, pepper, papertowel, spray, potato, soap, cup, box, vase, lettuce, tomato, bread, toaster, wine, mug, or any loose thing of a room as [room, kind, index]; `turn_deg`, `kg` |
| `"make": "table"` | `top_m` height, `size` [deep, wide], `turn_deg` |
| `"make": "box"` | a loose box: `size` [long, wide, high], `kg`, `turn_deg` |
| `"make": "bin"` | a loose open bin: `size` [long, wide, high], `turn_deg` |
| `"make": "block"` | a fixed block: `size` [long, wide, high], `turn_deg` |
| `"make": "gap"` | two walls 1.8 m high with `width_m` between them, `turn_deg` |
| `"make": "bar"` | a bar across the way at `height_m`, `turn_deg` |
| `"make": "mark"` | a blue mark, only to be seen: `radius_m` |

Things, boxes and marks may stand `"on"` a table or a thing of the room, also in a drawer; `at` then counts from its middle.

## Facts
| Fact | Settings (lowest to highest, usual) | True when |
|---|---|---|
| `held` | `thing`, `by` (hands, left, right, both, arms), `up_cm` (3 to 60, 5) | it is that much higher than at the start, nothing else touches it with force, and the hands carry more than half of its weight. left or right: the other hand is off it. both: both are on it |
| `resting` | `thing`, `on` or `inside`, `near` with `within_cm` (2 to 50, 10), `upright_deg` (5 to 45) | it lies still, the robot does not touch it, `on` carries more than half of it, or its middle is inside and below the rim |
| `opened` | `thing` (a part), `at_least_deg` (5 to 170), `at_least_cm` (3 to 60), `at_most_deg` (1 to 60), `at_most_cm` (0.5 to 10) | the door or drawer is that far open, and the robot has touched it |
| `thing_near` | `thing`, `to`, `within_cm` (2 to 100, 15) | its middle is that near to the middle of the other, and it is still |
| `upright` | `thing`, `within_deg` (5 to 45, 20) | it is tilted no more than that |
| `robot_near` | `to`, `within_m` (0.15 to 1.5, 0.6), `facing_deg` (5 to 90) | the trunk is that near to the nearest side of the thing, or the hips to the mark, my chest points to that same nearest spot within `facing_deg` (not to the middle of the thing), and nothing taller than 1.6 m, like a wall, stands between |
| `robot_in_room` | `kind` (Kitchen, Bathroom, Bedroom, LivingRoom) | the hips are over the floor of such a room (home-... worlds) |
| `looking_at` | `thing`, `within_deg` (3 to 30, 12) | it is that near to the middle of the straight-ahead camera, and nothing hides it |
| `standing` | | upright, only the feet carry the robot |
| `hands_empty` | | the hands touch nothing |
| `untouched` | `things` or `all_but` | only in always: the robot never touches them; `all_but`: touches nothing except these and the floor under its feet |
| `unmoved` | `things` or `all_but`, `cm` (1 to 30, 3) | only in always |
| `not_thrown` | `thing`, `max_s` (0.05 to 0.5, 0.15) | only in always: it never flies free for longer |
| `not_fallen` | | only in always: hips never below 38 cm above the feet or tilted by more than 60 degrees |

`held`, `upright` and `standing` may also stand in `always`.

## When a file is refused
It does not fit this format; it names an exam thing; the world starts broken (things inside each other, falling, moving by themselves, or physics that breaks down); it is true at the start already, or becomes true by standing still, by falling, by shoving the thing or by throwing it; or it cannot be done by reach, size, weight or because no free way leads there. The reason is given with the measured number.
