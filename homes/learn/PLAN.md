# A plan is one JSON object

It says who does what, in which order, and how everybody can see that a stage worked. Code reads it, so it holds no prose that must be understood. A checker refuses a plan that does not fit and says why.

```json
{
  "stages": [
    {"name": "go to the door", "owner": "legs", "skill": "go", "to": "door", "inputs": {"near": 0.4},
     "check": [{"fact": "robot_near", "to": "door", "within_m": 0.7}], "fail": "again"},
    {"name": "open it", "owner": "arm", "skill": "push-open", "to": "door",
     "start": [{"fact": "robot_near", "to": "door", "within_m": 0.7}],
     "check": [{"fact": "opened", "thing": "door", "at_least_deg": 60}], "until": "go through", "fail": "back to go to the door"},
    {"name": "go through", "owner": "legs", "skill": "go", "to": "hall",
     "check": [{"fact": "robot_near", "to": "hall", "within_m": 0.5}], "fail": "stop"}
  ],
  "new": {
    "push-open": {"owner": "arm", "does": "Push a door open with one hand.",
                  "needs": "I stand in front of the closed door.", "leaves": "I stand upright, the door is open, my hands are free.", "sense": "said"}
  }
}
```

| Entry of a stage | Meaning |
|---|---|
| `name` | short and different from the others |
| `owner` | `hand`, `arm`, `legs` or `eyes`: the part whose skill does the work. It gets the stage back when the check fails |
| `skill` | a skill on the shelf, or one described under `new` |
| `to` | a name from `told`: the place the person pointed at. The skill gets it as `ahead`, `left`, `up`, seen from where I stand at that moment. Leave it out when the skill needs no place |
| `inputs` | other inputs the skill's card allows |
| `start` | facts that must be true when the stage begins (may be left out) |
| `check` | 1 to 3 facts that must be true when the stage ends. The facts and their settings are in FORMAT.md; use those for `end` |
| `until` | the checks of this stage stay true until that later stage begins. For everything that is carried, held or kept open |
| `fail` | what I do when I feel that the stage did not work: `stop`, `again` (once more), `again 2`, or `back to STAGE NAME` (once) |

`new`: skills nobody has yet, by name (small letters and hyphens). Their owner writes them later; the plan only says what they do, need and leave. `sense` is how I notice at the end that it worked: `holding` (I feel something in my hands), `empty` (my hands are empty), or `said` (the skill's own code answers true or false).

Every fact that the goal needs at the end must be the check of some stage; standing needs no stage. The checks are measured from the true physics by a referee. The robot never sees them while it acts; it goes by what it feels.
