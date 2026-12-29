# Physical AI worldwide: who does what, and where we can win

25 December 2026. Seven research agents read about 160 entries on companies, labs and papers in the USA, China, Japan, Korea, Taiwan, Germany, the rest of Europe, India, Canada, Israel, Singapore and the Middle East. Some appear twice. The claims marked ✓ were checked again at the source for this report. Everything else comes from the agents' notes and should be checked before we rely on it.

## 1. The short version

1. **"Agents write robot skills in a simulator, without training" is no longer new.** NVIDIA, Unitree, RAX and now WBC-Agent all do it. We can't lead with that claim.
2. **WBC-Agent is the closest to us.** It appeared on 20 December, runs on a real G1, and builds skills from goals for single body parts.
3. **Three things still look open:** a separate agent for each body part, touch reflexes in skills written by agents, and secure grasping with the G1's three-finger hands. We found nobody who combines them.
4. **Nobody has shown that one agent per body part is better.** Our own small test did not show it either: 0 of 5 for the team, 1 of 5 for the single agent.
5. **Touch is our best bet.** The need is measured, the G1's hand can have the sensors, and none of the four closest projects shows it.

## 2. The four closest to us

| | [WBC-Agent](https://arxiv.org/abs/2612.32725) ✓ | [ASPIRE](https://github.com/NVlabs/ASPIRE) (NVIDIA) ✓ | [RAX](https://github.com/robot-agent-exploration/rax) ✓ | [RobotSkills](https://github.com/unitreerobotics/unitree_robotskills) (Unitree) ✓ | Ours |
|---|---|---|---|---|---|
| Published | 20 Dec 2026 | June, v1.0 in Oct 2026 | Oct 2026 | 28 Oct 2026 | not yet |
| Agents write skills, no training at the core | yes | yes | yes | yes | yes |
| Walking humanoid | yes, G1 | not seen | yes, G1 in simulation | not seen (wheels and arms) | yes, G1 in simulation |
| Three-finger Dex3 hands | not mentioned | not seen | yes, in simulation | not seen | yes, in simulation |
| Works on a real robot | yes, G1 | yes, arms | yes, an arm and a wheeled robot | yes, says Unitree | **no** |
| Body parts | one agent sets goals per part | not seen | not seen | not seen | one agent per part, tried once |
| Touch | not mentioned | not seen | not seen | not seen | built, benefit not tested |
| Skills or results | about 200 skills, 67 % on its own 100-task test | 99 % on 80 arm tasks in simulation | +37.4 % over the best baselines in simulation | about 16 listed skills | 14 of 15 known things |

"Not seen" means not in the pages we read. It is not proof that it doesn't exist.

**What WBC-Agent teaches us**
- It keeps the balance controller frozen and lets agents work above it, as we do.
- It turned skills into trained policies and lost reliability: 87.5 % as code, 77.3 % as a trained policy, on four skills. That supports our plan to translate code into reflexes instead of training a copy.
- It names "unreliable contact-rich interactions" as one of its main failures. That is where touch should help.

## 3. How good is everyone at our problem?

**Grasping with the G1's three-finger hands is unsolved.** [AA-Robotics-Sim](https://artificialanalysis.ai/articles/aa-robotics-sim) ✓ tests the leading AI models on a simulated G1 with Dex3 hands and SONIC, close to our own setup:

| | Best model | Claude Fable 5.2 |
|---|---|---|
| All ten tasks | 71.0 (GPT-6.2 Astra) | 57.5 |
| Pick and place | 40.0 (GPT-6.2 Astra) | 23.3 |

Pick and place is the weakest group for every model, because it "needs a secure grasp, which models rarely achieve". The robot moves only 1 to 3 % of the time; the rest is looking, thinking and writing code. That supports moving proven parts into reflexes.

Our 14 of 15 can't be compared with this: other tasks, other simulator, and things we had practised with. **Running our harness on this kind of test would show where we really stand.**

## 4. Does a team of agents help?

| For | Against |
|---|---|
| [MALMM](https://arxiv.org/abs/2411.17636) ✓: planner, coder and supervisor reached 81 %, a single agent 50 % (one arm, simulation, a 2024 model) | [Skills instead of teams](https://arxiv.org/abs/2601.04748) ✓: one agent with a skill library can match a team at lower cost, until there are too many similar skills |
| WBC-Agent splits exploring, developing, grounding and executing | Our own test: team 0 of 5, single agent 1 of 5 |

The evidence supports splitting by **kind of work**: plan, write, check. It does not yet support splitting by **body part**. So: keep part agents for knowledge and reflexes, and let one coordinator own the whole movement. A fair test of both is still missing in the literature, and we could publish it.

## 5. Does touch help?

- **Yes, for a trained system:** Panasonic's [T-Rex](https://news.panasonic.com/global/press/en261105-2) ✓ reached 65 % with touch and 42 % without, over 12 real tasks. A slow part plans at about 5 Hz, a fast part corrects at about 20 Hz.
- **Unknown for skills written by agents:** we found no such test.
- **The hardware exists:** the real [Dex3-1](https://www.unitree.com/Dex3-1) ✓ can have 33 pressure cells in 9 groups, the same layout we built. Unitree's own example program never uses them.

## 6. What we can use

| What | For | Licence |
|---|---|---|
| [LeRobot](https://huggingface.co/docs/lerobot/unitree_g1) ✓ | the way to a real G1; supports MuJoCo and SONIC | Apache 2.0 |
| [Inspect Robots](https://github.com/robocurve/inspect-robots) ✓ | an independent judge; supports the G1's arms | MIT |
| [RAX](https://github.com/robot-agent-exploration/rax) ✓ | direct comparison on G1 with Dex3 | Apache 2.0 |
| [Unitree RobotSkills](https://github.com/unitreerobotics/unitree_robotskills) ✓ | the skill format: `SKILL.md` plus code | Apache 2.0 |
| [DeepMind robotics plugins](https://github.com/google-deepmind/robotics-antigravity-plugin) ✓ | agents testing in MuJoCo, then a real arm | Apache 2.0 |
| [Pinocchio](https://github.com/stack-of-tasks/pinocchio) ✓ and [Crocoddyl](https://github.com/loco-3d/crocoddyl) ✓ | fast body calculations for the reflex layer | BSD |
| [CRAM](https://github.com/cram2/cognitive_robot_abstract_machine) ✓ | robot plans and knowledge; older parts have other licences | BSD-3 |
| [Allegro Hand V5](https://github.com/Wonikrobotics-git/allegro_hand_ros2_v5) ✓ | example of reading touch from a real hand | BSD-2 |

**Cheap hands for a first real test**
- [ISyHand](https://isyhand.is.mpg.de/) ✓, Max Planck: about 1,300 US dollars in parts. Licence not found yet.
- [ORCA](https://srl.ethz.ch/orcahand) ✓, ETH Zurich: touch built in, under 2,000 Swiss francs in parts. Licence has non-commercial terms.
- [Minsight](https://github.com/martius-lab/Minsight-sensor) ✓, Max Planck: open fingertip sensor, MIT licence.

## 7. The regions

**USA: strongest in software and models.** NVIDIA is the one to watch. From Y Combinator: Robocurve (testing robots), Hebbian (agent, compiler and controller in layers), Hemlock (touch data) and [Runtime](https://runtime.si) ✓. Runtime says "thinking should happen once" and reports going from under 20 % to over 80 % by raising attempts from 16 to 128. That is our idea of practice in their words. Figure, Tesla, 1X, Agility, Apptronik and Boston Dynamics show little that is open.

**China: strongest in hardware, price and speed.** Unitree now also has the skill format and an [app store](https://tech.ifeng.com/c/8svtr3vdURu) ✓ with revenue sharing, according to Chinese press. For hands and touch: Sharpa, PaXini, Daimon, Inspire and Linkerbot. Their numbers are company claims.

**Japan, Korea and Taiwan: strongest in hands and touch.** Panasonic (T-Rex), Honda (288 touch channels in a research hand ✓), XELA (touch skins you can buy) and Wonik (Allegro Hand).

**Germany: strongest in research and industry, little of it open.**
- Closest to us: [DLR's IROSA](https://github.com/dlr-rm/IROSA) ✓ adapts robot skills from plain language (MIT licence). KIT's ArmarX joins skills and memory on a real humanoid; its licence could not be confirmed. Bremen's CRAM is listed above. Max Planck builds open hands and touch sensors.
- Companies: Neura Robotics, Agile Robots and TACTILIA (formerly Schunk's humanoid hands) are closed. BMW, Mercedes and Siemens are testing humanoids in factories.
- No German group was found that runs one agent per body part.

**Rest of Europe: strong labs.** ETH Zurich (hands), the Italian Institute of Technology (iCub), Inria and LAAS (body calculations), Bristol (touch). Generative Bionics in Genoa reportedly builds a humanoid with touch over the whole body; not confirmed. The Czech Technical University has a new humanoid centre ✓, and a Czech shop sold out its first batch of G1s in six weeks ✓.

**India, Canada, Israel, Middle East: single companies.** CynLr and xSpecies AI (India) and Sanctuary AI (Canada) work on hands. No start-up making robot hands was found in the Middle East.

## 8. Money

**Open now:** the [EIC Accelerator](https://eic.ec.europa.eu/eic-accelerator_en) ✓ gives up to €2.5 million as a grant and €1 to 10 million as investment. One startup can apply alone, if it is in the EU or an associated country or moves there. Full proposals are judged on 20 January, 17 March, 1 September and 4 November 2027. It is for technology already shown in realistic conditions, so it fits only after tests on a real robot.

**Not confirmed:** a €18 million EU call for robotics in industry (18 March 2027, needs partners), and Germany's EXIST programme for founders. Germany's ZIM programme is frozen for new applications.

## 9. What I recommend

1. **Run the touch test first.** Same cases, with and without touch. A clear gain would be a result we found nobody else reporting for skills written by agents.
2. **Test the team idea fairly.** Single agent, team by kind of work, team by body part: same model, same budget, same tasks. Even a "no" is worth publishing.
3. **Compare with RAX** on the G1 with Dex3 hands. Without a comparison nobody will believe us.
4. **Use Unitree's skill format.** Then our skills fit into their world, and maybe their app store.
5. **Get to a real G1 or a cheap hand soon.** All four closest projects show real robots. We don't.
6. **Move quickly.** WBC-Agent is five days old.

**A claim we could try to earn:** "Touch reflexes, written by agents and proven step by step, make three-finger grasping reliable on a humanoid, without training." Today none of that is shown yet.

## 10. How far to trust this

- The research agents are fast but not flawless. Checking found these errors: the benchmark's overall winner and MALMM's single-agent comparison were missed, WBC-Agent's published success rates were reported as missing, Unitree's 9 and 33 touch sensors were called a contradiction, and mimic robotics' 93.3 % does not come from video but from gloves and VR.
- Numbers from companies are their own claims, even with ✓. The tick means the source says it, not that it is true.
- Several sites blocked us: Sharpa, Generative Bionics, Tesla, Kawasaki, Sony, SoftBank Robotics.
- Young companies outside the big lists are probably missing.

## The full notes

[USA](1-usa.md) · [China](2-china.md) · [Japan, Korea, Taiwan](3-japan-korea.md) · [Europe, India and others](4-europe-india-others.md) · [Agents and research](5-agents-and-research.md) · [Germany](6-germany.md) · [Rest of Europe](7-europe.md) · [Our promotion spec](../skill-promotion.md)
