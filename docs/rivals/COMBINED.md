# How we make the Heliostics harness robust

25 December 2026. This joins the four single reports: [WBC-Agent](wbc-agent.md), [ASPIRE](aspire.md), [RAX](rax.md) and [Unitree RobotSkills](robotskills.md). Their numbers are their own claims. Numbers marked "ours" were measured or counted here.

## 1. The short version

1. **All four prove the same basic idea as ours:** agents write skills, try them in simulation or on the robot, and keep what works.
2. **They are robust for reasons we mostly lack:** a full record of every try, the same tests for every version, a check that nothing old breaks, and a fast agent that only picks finished skills.
3. **We have one thing RAX's simulator can't do:** save an exact moment and start again from it. With one robot at a time, that is our biggest lever for faster learning.
4. **Order:** first feedback we can trust, then a library that can't get worse, then quick action, then an agent that finds its own exercises.
5. **None of this has shown yet that it makes *our* robot better.** That is what the test at the end is for.

## 2. What each project does best

| Project | Its strongest idea | Evidence | Its weak side |
|---|---|---|---|
| **WBC-Agent** | A fast agent only picks finished skills; an explorer invents the next exercise; a gate protects old skills | 67 % solved with 13 s of thinking, against at most 9 % when a model steers the body directly. 12 skills broken without the gate, 0 with it | Slow learning: about 7 agent-hours per skill. No code yet |
| **ASPIRE** (NVIDIA) | Shows the agent what happened at every single call | From 14 % to 62 % with its whole engine | Two-finger grippers, no walking robot found in its code |
| **RAX** | Act by hand first, then write it down; freeze the skill, rehearse it, then one exam | Up to 150 of 150 on one task | Every humanoid result used three human demonstrations |
| **RobotSkills** (Unitree) | Checks the whole arm path before moving; smooth timing | On our G1 body the path check caught 83 of 83 bad test paths (ours) | A collection of skills, not a harness |

## 3. Where our harness is weak today

Counted from our own 295 "take it" tries:

| Weakness | What we found (ours) |
|---|---|
| The agent sees too little | It gets the last 45 lines of a try. By then, about 86 % of the try is over |
| Versions can't be compared | 69 of 83 versions were tried on only 4 places, and on different ones |
| Old successes break | 7 of 23 broke when tried again in the same place |
| Waiting | In four rounds the agent spent 50 to 88 % of its time waiting for tries |
| Each try starts from zero | About half of a try was over before the last step, in the 7 runs that recorded it |
| Losing the grip | 77 tries lifted the thing and then lost it, the most common failure |
| Our proof can go stale | "Go there" reached 10 of 10 rooms, but across several runs while its code still changed. After its last change we have records for only 3 rooms |
| Skills depend on each other unseen | "Take it" uses "go there", so a change to walking can break taking and nothing warns us |
| The exam is not fully secret | The tissue box from our unseen exam also stands in 3 of our rooms. The ban must go by the 3D model, not by name |
| The referee is too mild | "Take it" counts after 2 s of holding, and it doesn't check that the hands carry the weight. "Go there" relies mostly on the robot's own answer. We should report 2 s and 8 s side by side |
| Results depended on the computer | Robots deleted each other's file, and a busy Mac could stop a good skill. Both are fixed; the first is tested on 12 tries |

## 4. What we build, in this order

### Step 1: Feedback we can trust
| Build | From | Why |
|---|---|---|
| A folder for every try: each call, what the robot saw, felt and did | ASPIRE | The largest measured gain of all four |
| **Start again just before the failure** | ours, tested in the RAX study | An exact copy worked with zero difference. Grip practice without walking there again |
| The same places for old and new versions | ASPIRE, RAX | Only then does "better" mean anything |
| Test a repair on recorded pictures first | RAX, Unitree | Costs no robot run, but can only test seeing and planning |
| Counts of where tries end, as plain facts | RAX, ASPIRE | Shows the real problem without coaching the agent |

### Step 2: A body that moves safely and smoothly
| Build | From | Why |
|---|---|---|
| Check the whole path of the arm | Unitree | Our skill checks only the end posture. 77 of the 83 bad test paths looked fine at the end |
| Smooth timing | Unitree | The ordered jolts fell from 36 to 3.8 rad/s² in a calculation (ours), not yet on the robot |
| Send a whole movement in one go | ours, from reading the code | The grip skill sends 0.2 s at a time, so the balance controller may expect a stop five times a second. Likely a second cause of the jerks, not tested yet |
| Check where the arm really goes, not only where it was sent | ours | The skill's own notes say a waist order of 0.42 arrived at 0.18, so a check on the orders alone can be wrong |
| Hold with two hands and correct the pressure while lifting | RAX | Fits our plan for touch reflexes |

### Step 3: A library that can't get worse
| Build | From | Why |
|---|---|---|
| Every skill with its proof, its tested range and its known limits | RAX, WBC-Agent | A skill says honestly what it can do |
| A gate: a new version may not break anything that depends on it | WBC-Agent | 12 broken skills without it, 0 with it |
| The open skill format (`SKILL.md`) | Unitree | Others can use our skills later |
| Practice, check and exam kept apart | ASPIRE, RAX | The agent can't fool itself |

### Step 4: Act quickly in an unknown world
| Build | From | Why |
|---|---|---|
| A fast agent that looks, picks one finished skill, checks, and goes on | WBC-Agent | The biggest difference in their results: 67 % against 9 % |
| Prepare the next decision while the body still moves | WBC-Agent design, ours | Fewer pauses |
| An answer counts only for the picture it was based on | Unitree | The real world doesn't wait while the agent thinks |

### Step 5: The sandbox as imagination
| Build | From | Why |
|---|---|---|
| One referee that only reads physical facts | WBC-Agent | An exercise can't bring its own judge |
| Our own test with 20 to 24 tasks | WBC-Agent | Shows progress over many abilities, not only one |
| An explorer agent that invents the next exercise from what fails | WBC-Agent | Their success grew from 15 % to 67 % this way |
| Videos as a source of exercises and rough movements | ours, WBC-Agent | Our one test didn't show that a video helps (29 of 40, against 34 of 40 with words). So the robot must still learn by trying |

## 5. What we leave out

- **Training of any kind.** WBC-Agent's own test supports us: skills as code reached 87.5 %, trained copies 77.3 %.
- **Long rulebooks for the agent.** No test shows they help, and in ASPIRE's own notes one overgrown skill text ended at 0 of 5. Our harness stays pure.
- **Isaac Sim and NVIDIA's planners.** They need NVIDIA hardware.
- **Their grips.** They are made for two-finger grippers.
- **A new body controller for now.** WBC-Agent uses ScaleBFM, which is stronger at moving hands, hips and feet together. It is worth a trial later (73 MB download), but its hands are less exact than ours when standing.

## 6. When is the harness robust enough to test?

**Status, 26 December: all six were checked on the joined version. Condition 6 rests on 5 easy errands with a real model, all solved.**

All of these must hold first, checked with one robot:

1. The same skill in the same place gives the same result twice.
2. Going on from a saved moment gives exactly the same result as never stopping.
3. A crash, a hang or a busy Mac never counts as the robot's failure.
4. A version we break on purpose is refused, and the old one stays.
5. Four tricks fail against the referee: standing still, falling, pushing the thing away, and a task that was already solved.
6. The fast agent finishes a simple errand without writing any code.

Then comes the real test: **the same new skill, learned once with the old and once with the new harness, with the same time and money.** One pair is only a first sign, because single runs vary a lot.

## 7. What could become truly ours

Not proven, but the parts are there, and we found no one who combines them:

- **Rehearse from the exact moment.** The robot stops before a difficult grip, tries several ways in its sandbox from this very moment, and then does the best one. That is your "sandbox as imagination", used while acting and not only while learning. The open question is how well the sandbox matches what the robot really sees.
- **Touch reflexes** that agents write and that earn their place step by step.
- **Body parts as owners** of their reflexes and knowledge, with one coordinator for the whole movement.

The first one is the strongest candidate in my view: it needs a simulator that can copy a moment exactly, and ours can.

## 8. Not known yet

- Whether any of these steps raises our success rate.
- How fast this Mac runs several robots when nothing else is busy. For now it is one robot.
- Whether our hands can open the drawers and doors in our rooms.
- Licences: ASPIRE, RAX and RobotSkills are Apache 2.0. RAX's extra skill library and the ScaleBFM code show no licence. To settle before launch.
