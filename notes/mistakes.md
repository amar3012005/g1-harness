# Mistakes

What we got wrong, mostly the coding agent building this. Each has the rule it left behind.

## Measuring

| Mistake | What happened | Rule now |
|---|---|---|
| Success judged after 2 s of holding | of 19 heavy-ball grips called successes, 3 really held | judge 8 s; report 2 s only beside it |
| Exam rooms reused to diagnose | they stopped being unseen | new numbers for every exam |
| Too few practice places | 9 → 13 of 14 on practice was a tie on fresh tables | confirm on fresh cases |
| Versions tried on different places | 69 of 83 versions on only 4 places, not comparable | same 16 places for every version |
| Skill replaced after one or two good parts | old successes broke unnoticed (7 of 23 on retry) | a gate: nothing may get worse |
| "Go there" called 10 of 10 | collected across changing code | a proof belongs to one frozen version |
| Referee faults | palms did not count as hands; "go there" relied on the robot's own answer | test the referee with cheats first |
| Simulator objects | a parked spare ball under the floor threw things off tables | check the empty world before blaming the skill |
| "Unseen" thing also in rooms | the exam's tissue box stood in 3 of our rooms | exclude by 3D model, not by name |
| First old-vs-new test | an agent read its own notes outside its folder; the pair did not count | write every rule before the round, including where notes may go |
| The guide's example was the test task | the first plan of `./g1 learn` proves nothing about planning | an example never comes from a task we measure on |

## Diagnosis

| Mistake | What happened | Rule now |
|---|---|---|
| Believed a story about a failure | "the second palm pushed it out": the recording showed it left the left hand before the right touched | check the recorded numbers before fixing |
| Smoothing on the controller's input | a 13 ms low-pass on joint speed caused push falls | look for lag first; do not filter policy inputs |
| Blamed noise for jerks | it was the balance controller steering the arm, and waist drift | trace, then fix |
| Blamed doors for falls | walking forward, sideways and turning at once did it, on empty floor too | reproduce in the simplest world |
| Arm move overshoot | `slide` counted the arm's 0.25 s lag as error and pushed the part away | model the lag |

## Working with agents

| Mistake | What happened | Rule now |
|---|---|---|
| Added caution to the person's words | "better slow than fallen" made the robot timid: 0 of 5 | pass the task on unchanged |
| Wrote the skill by hand | the point was that the agent does it | build body, world and referee only |
| Coaching and try limits in the prompt | the agent did worse (5 of 43 before, 18 of 35 after removing them; a referee fix in between) | keep the harness pure |
| Owner boundary too tight | the specialist found the cause but did not own the file | give a part all the files of its job |
| Agent stopped after one diagnostic | no fix | see that it has moments to replay and tries to use |
| Coordinator waiting taken as finished | round ended early | a waiting state is not a finished one |

## Running things

| Mistake | What happened | Rule now |
|---|---|---|
| Ten robots and long test campaigns | the Mac overloaded, little learned | one robot, short runs |
| Robots sharing one file | deleted each other's results | one folder per try |
| A busy computer counted against the skill | good skills were stopped | the clock counts only work |
| Live window filtered by name | announced runs were not visible | look at the window before saying it shows |
| Said a run could be watched without opening the window | it could not | verify, then say |
| Slow stop-and-think control | stops every 4-5 s, falls | agent says what; habits do how |
| The live window filled a gap | a run from a saved moment jumps from second 1 to second 61; the window slid everything in between, so the mug "flew" for a minute while the physics was right | never draw what was not simulated; compare the window with the recorded physics |
| Tested around the agent, not as the agent | trying a repair worked in my test and never started for the agent, which uses another start script | test with the exact command the agent gets |
| A check in words with a hidden meaning | "facing it" meant the nearest edge; the legs took it for the middle and spent their tries finding out | a part reads exactly what the referee measures |
| Too many turns and paid rounds | money and patience spent | cap each round; start paid work only on purpose |

## Research

| Mistake | Rule now |
|---|---|
| Treating "agents write skills, no training" as ours | survey before claiming; say what others have |
| Presenting a single run as a result | say "one run" |
