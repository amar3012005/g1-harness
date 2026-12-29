# Physical AI and robotics companies in the USA

Date of research: 2026-12-25. Scope: US companies. Part 1 = Y Combinator companies; Part 2 = Silicon Valley and other US companies. Excludes China, Japan/Korea, Europe/rest of world, and Anthropic/academic work (other agents). Academic papers found on the way are only pointers (listed at the end).

How to read this file:
- Source tags: **opened** = page read by us at the URL given (WebFetch, or the browser pane where noted). **only seen in search results** = seen only in a search snippet.
- Pages read through WebFetch are summaries made by a small model. Lines marked "(README)" or "(site)" were checked against the page text, but exact wording should be re-read before quoting.
- "not found" = not on the pages we opened. Nothing filled from memory. Headquarters cities were mostly not on the pages; "about", "careers" and "contact" pages were not all opened.
- Performance numbers are company claims unless marked otherwise.
- Relevance (to a Unitree G1 with Dex3 hands; per-part coding agents; coordinator; touch sensing; saved skill versions; no neural-network training) is high / medium / low, with one reason.

## Summary table

| Company | Part | City (as found) | Relevance |
|---|---|---|---|
| NVIDIA (Isaac Lab, Isaac-GR00T, Cosmos, ASPIRE) | 2 | not found | high |
| Robocurve (Inspect Robots) | 1 | San Francisco | high |
| Runtime | 1 | San Francisco | high |
| Hebbian Robotics (RUA, HFlow) | 1 | San Francisco | high |
| Hemlock | 1 | San Francisco | high (touch data) |
| Outworld Labs | 1 | San Francisco Bay Area | medium |
| Enact | 1 | San Francisco | medium |
| Silica | 1 | San Francisco | medium (force sensing) |
| Theseus Robotics | 1 | San Francisco | low |
| Shiraz AI | 1 | San Francisco | low |
| Hilstart | 1 | San Francisco | low |
| Google DeepMind (Gemini Robotics, Antigravity robotics plugin) | 2 | not found | medium |
| Physical Intelligence (π) | 2 | not found | medium |
| Genesis AI | 2 | not found | medium |
| Generalist AI | 2 | not found | medium |
| Skild AI | 2 | not found | low |
| Figure AI | 2 | not found | low |
| Tesla Optimus | 2 | not found | low |
| 1X | 2 | not found | low |
| Agility Robotics | 2 | not found | low |
| Apptronik | 2 | not found | low |
| Boston Dynamics | 2 | not found | low |
| Dyna Robotics | 2 | not found | low |
| FieldAI | 2 | not found | low |
| Reflection Robotics | 2 | Seattle (search snippet only) | low |

25 companies. NVIDIA's ASPIRE and Google DeepMind's plugin are sub-entries of those companies.

---

## Part 1: Y Combinator companies

Directory sources (**opened**): https://www.ycombinator.com/companies/industry/robotics (162 listed; first 50 loaded) and https://www.ycombinator.com/companies/industry/manufacturing-and-robotics (158 listed; first 50 loaded). Batch labels as shown on YC pages.

Other YC robotics-directory entries seen but not read: Phase Robotics (W2027, robot-hand actuators), HIRO Industries (W2027), Axonnic (F2026, muscle-activity capture), DeepReach (S2026, wearable capture), Preload (F2026, surgeon data), Dreamscale Labs (F2026, cloud inference), Shepherd Robotics (F2026), Odin Robotics (F2026, robot OS), Rodeo Robotics (F2026), Nines (F2026), Neuromorphic (S2026), Proprio (S2026), Manifold (S2026), Libra Robotics (F2026), Aktoria Robotics (S2026, teleoperation layer), Salem Robotics (S2026), Most Robotic (S2026), Sinter (F2026), Agency Tool Company (S2026, embedded CI for field robots), Open Actuation (F2026), Asim (F2026, robot safety layer), Nori (S2026, teachable home robot). Only the first 50 per page were loaded, so the list is partial.

### Robocurve (YC Summer 2026) - relevance: HIGH
- City: San Francisco (YC page). Team 3. Founder: Jay Chooi (CEO).
- What they have: real-robot benchmarks (RoboDojo-RC Tier 1, DataCenterBench Tier 1, "Six Easy Tasks", an open benchmark in preview) and the open-source **Inspect Robots** framework.
- Inspect Robots (https://github.com/robocurve/inspect-robots, **opened**): "Open source evals for physical AI. Run any LLM/VLA on any arm/humanoid against any real/sim benchmark." Licence **MIT**. Real arms supported: I2RT YAM, Franka FR3/Panda, AgiBot A2 Ultra, SO-100/101, WidowX 250S, Seeed reBot; any ROS 1/2 arm via rosbridge; sim via Isaac Lab and a mock world. Humanoid entry: "Unitree G1 arms, standing" (arms only, not whole-body). An `agent` plugin lets an LLM drive a robot through tool calls, one guard-checked motion chunk per call. A `capx` plugin is a code-as-policy agent: the LLM writes Python calling perception and planning helpers. No releases tagged.
- Approach as stated on the site (**opened**, https://robocurve.org/): 120 real-world trials per configuration with 95% bootstrap CIs; caps of 40 model calls for LLMs and 3,600 control steps for VLAs; coding agents (Codex, Claude Code, Antigravity) given 20 minutes (60 for Antigravity with Google's robotics plugin). The site does not say how those coding agents write code for the robot; we did not open the post describing it.
- Latest dated posts (site): 2026-12-18 "Previewing a large-scale, real-world robotics benchmark"; 2026-12-01 paper "Refusal Does Not Reliably Generalize When Models Are Embodied"; 2026-11-25 "Six Easy Tasks"; 2026-11-22 "Why is Astra better on Codex for robotics?"; 2026-10-29 "Perceptual Attacks on Embodied AI"; 2026-10-28 "DataCenterBench Tier 1".
- Claims (site, unverified): top RoboDojo-RC Tier 1 scores of 97.3% (Codex config) and 89.0% (Claude Code config); on Six Easy Tasks, humans 100% vs 0% for two frontier models over 72 trials.
- Relevance: HIGH. A MIT-licensed, real-robot evaluator that already accepts coding agents and a G1 arm setup. It could be our scoring harness. Gap: it tests agents on the arm, not a simulator-first, per-body-part skill library with saved versions.
- Sources: https://robocurve.org/ (**opened**); https://github.com/robocurve/inspect-robots (**opened**); https://www.ycombinator.com/companies/robocurve (**opened**).

### Runtime (YC Fall 2026; site runtime.si) - relevance: HIGH
- City: San Francisco (YC). Founders per YC: Chen Peng (CEO), Yim Ying, Liam Zhong (CTO).
- What they have: an "agentic robot brain" that learns new tasks without fine-tuning (YC). The site names no product, robot, model or dataset. Waitlist.
- Approach (site, own words): exploration over demonstrations ("A robot that learns from its own attempts grows with compute instead"); "Thinking should happen once"; "Close the loop and they compound". YC launch text: turns what the robot sees into a simulation, searches options, keeps the simulation synced with reality.
- Open: none mentioned. Dated news: none on site (footer "© 2026 Runtime").
- Claims (unverified, no method given): 16 to 128 exploration attempts raised success on unseen layouts from under 20% to over 80%; with a few thousand attempts "worked every time"; "matches or beats leading robot foundation models" on rope threading and egg grasping (YC).
- Relevance: HIGH. Search-in-simulation then reuse-the-reasoning matches our sandbox-as-imagination idea, but it is closed, so we can only compare ideas.
- Sources: https://runtime.si/ (**opened**); https://www.ycombinator.com/companies/runtime-si (**opened**).

### Hebbian Robotics (YC Summer 2026) - relevance: HIGH
- City: San Francisco (YC). Co-founders: Brandon Ong, Kingston Kuan.
- What they have: **RUA** ("Hebbian Robot-Use Agents"), an agent that turns task instructions and camera feeds into robot actions; **HFlow**, an SDK for robotics teams to check the quality of their training data.
- Approach (RUA, site, **opened**): three layers. System 2: a third-party model (Claude, GPT or Gemini) plans the task. System 1: a compiler and runtime execute the plan. System 0: an AI-based motor controller drives the robot. Camera streams return progress to the planner.
- Open (GitHub org https://github.com/Hebbian-Robotics, **opened**): **hflow** Apache-2.0 (322 stars, pinned); **rua** MIT (194 stars, pinned, Rust); mcap-tools Apache-2.0; so101 MIT; openpi-flash (real-time inference for openpi, no licence shown). Repos updated 2026-12-11 to 2026-12-25.
- Dated posts (site, **opened**): 2026-11-16 "Introducing Hebbian RUA"; 2026-11-02 "Human-centric architectural priors unlock sample-efficient latent spatial reasoning"; 2026-10-09 "Autoresearch on robotics training data"; 2026-08-19 "HFlow: open-source data quality infrastructure for Physical AI"; 2026-07-20 "YouTube System Design for Robotics Data Infrastructure"; 2026-07-16 "Pareto: high quality data curation for robotics"; 2026-02-26 "Finetuning PI05 for a custom task, robot and environment". The RUA post body itself was not opened.
- Claims (site): from idea to working robot "in an afternoon"; HFlow has "100+ contributors".
- Relevance: HIGH. The planner / compiler / controller split is the closest published layering to our coordinator handing control to part agents; the MIT/Apache licences make it reusable. Gap: no skill versioning or simulator-first loop seen in the site.
- Sources: https://hebbianrobotics.com/ (**opened**); https://github.com/Hebbian-Robotics (**opened**); https://www.ycombinator.com/companies/hebbian-robotics (**opened**).

### Hemlock (YC Fall 2026) - relevance: HIGH (touch data)
- City: San Francisco (YC). Founder: Julian Olschwang (CEO). YC team size 1.
- What they have: a "data foundry" for physical AI: egocentric video with contact and force annotations, plus the Bracelet, a proprietary EMG wearable that records muscle signals from skilled workers.
- Approach (site): capture how skilled hands work and turn it into training data ("muscle memory for machines").
- Open: none; data access by "Talk to us" contact only. Dataset size: not found. Dated news: none on site.
- Claims (YC page, unverified): adding its data to demonstrations improved pi0.5 egg pick-and-place success 10x and Gemini 4 Argon lightbulb screwing 2.7x.
- Relevance: HIGH. Contact and force data for hands is the gap our touch sensing targets; commercial, not open.
- Sources: https://hemlock.inc/ (**opened**); https://www.ycombinator.com/companies/hemlock (**opened**).

### Outworld Labs (YC Fall 2026) - relevance: MEDIUM
- City: San Francisco Bay Area (YC). Founders: Matei Gardea (CEO), Daniel Grant (CTO).
- What they have: a simulation platform for training and evaluating robot foundation models, with a new physics engine (site). No named simulator release or dataset.
- Approach (site): build a physics engine and environment generation to close the sim-to-real gap. Claim: "robotics simulation indistinguishable from reality"; no metrics.
- Open: none stated. Site links a GitHub organisation; **not opened**. Dated news: none. Not hiring (site).
- Relevance: MEDIUM. Another sim-first stack; relevant only if the engine is released.
- Sources: https://outworldlabs.com/ (**opened**); https://www.ycombinator.com/companies/outworld-labs (**opened**).

### Enact (YC Summer 2026) - relevance: MEDIUM
- City: San Francisco (YC). Founders: James Stevens (CEO), Govind Chada (CTO). Site says it started at Stanford.
- What they have: physical environments to benchmark and improve robot models (YC). The company site (https://enact.company, **opened**) has only a tagline ("teaching robots to perform real work") and no product detail.
- Approach (YC): find where robots fail, then add targeted recovery data.
- Claim (YC page only, unverified): with pi0.5 on YAM arms, 99/100 successful rollouts with 200 expert demos plus 50 targeted recovery demos, vs 90/100 with 200 expert demos alone.
- Open: none. Dated news: not found.
- Relevance: MEDIUM. Failure-targeted repair loop resembles our repair step, but it is data fine-tuning, which we avoid.
- Sources: https://enact.company (**opened**); https://www.ycombinator.com/companies/enact (**opened**).

### Silica (YC Fall 2026) - relevance: MEDIUM (touch sensing)
- City: San Francisco (YC). Founder: Enrico Milletti (CEO).
- What they have: Q Series actuators (Q-01, Q-3, Q-9, Q-13) that measure torque at the output joint instead of motor current (site). Pre-orders open; production from January 2027 (site).
- Claims (site, unverified): sensing adds 10 to 15% to a standard actuator's price; "can feel things as light as a paperclip". Torque and sensing-range numbers: not found.
- Open: none. Relevance: MEDIUM. Joint-level force sensing addresses touch sensing; compatibility with a Dex3 hand not stated.
- Sources: https://silicamachines.com/ (**opened**); https://www.ycombinator.com/companies/silica (**opened**).

### Theseus Robotics (YC Fall 2026) - relevance: LOW
- City: San Francisco (YC). Team 7. Founders per YC: Kristof Floch (CTO), Adam Weinhardt-Kovacs (CPO).
- What they have: Theo, a two-armed humanoid on a wheeled base for grocery stores (site). Shelf-intelligence software (digital shelf twin, out-of-stock detection). Remote operator can step in (site).
- Claims (YC launch post): 2 robots live; up to 400 units/h restocking and 40 units/h picking; deployed in 2 stores. Site also names Zürich and San Francisco.
- Open: none. Dated news on site: none. Relevance: LOW; commercial retail, no sim or skill-versioning details.
- Sources: https://theseus.bot/ (**opened**); https://www.ycombinator.com/companies/theseus-robotics (**opened**).

### Shiraz AI (YC Summer 2026) - relevance: LOW
- City: San Francisco (YC). Founders per YC: Navid Aghasadeghi (CEO), Mojtaba Mozaffar (CTO).
- What they have: factory robots delivered as hardware, a robot foundation model and on-site deployment (site). Starts in contract manufacturing.
- Claim: a person shows a task once on video and the model adapts in context. Deployment sites: none named. Open: none. Dated news: none.
- Relevance: LOW; one-demo learning is an unevidenced product claim; not humanoid.
- Sources: https://shiraz.ai/ (**opened**); https://www.ycombinator.com/companies/shiraz-ai (**opened**).

### Hilstart (YC Summer 2026) - relevance: LOW
- City: San Francisco (YC). Founders per YC: William A'court (CEO), Simon Alexander (CTO), Rahul Bhati, Josh Schoeman.
- What they have: an automated **hardware validation** product (not robots). AI agents write tests from a board's design files (schematic, layout, requirements); the user approves each limit before a run. A hardware interface called Tracer connects to the board (CAN, SPI/I2C/UART, 0-48 V, 3 A supply, 1 kHz rail telemetry; site specs).
- Claims (site, unverified): "validation runs itself"; the 70-of-70 result is illustrative demo content. Customers, dated news, location: not found on site.
- Relevance: LOW for the robot; medium for the idea of agents that test hardware against a checked plan and keep each run with its result.
- Sources: https://hilstart.io/ (**opened**); https://www.ycombinator.com/companies/hilstart (**opened**).

---

## Part 2: Silicon Valley and other US companies

### NVIDIA (Isaac Lab, Isaac-GR00T, Cosmos, ASPIRE) - relevance: HIGH
- City: not found on pages opened.
- Isaac Lab (https://github.com/isaac-sim/IsaacLab, **opened**): "Unified framework for robot learning"; framework licence **BSD-3-Clause**; the isaaclab_mimic extension is Apache-2.0; some Isaac Sim parts and cuRobo have proprietary terms (README). Lists "humanoids" among more than 16 robot models; Unitree G1 and H1 not named in the Isaac Lab README. Notebook "Train a walking policy" (PPO). Releases section empty; branch release/3.1.0 for Isaac Sim 6.3. (https://github.com/NVIDIA/Isaac-Lab returned 404; the isaac-sim repo was read.)
- Isaac-GR00T (https://github.com/NVIDIA/Isaac-GR00T, **opened**, README read): "GR00T N1.7 - A Foundation Model for Generalist Robots". Code Apache-2.0; weights under the NVIDIA Open Model License; base model GR00T-N1.7-3B; finetunes and physical-AI datasets on Hugging Face (https://huggingface.co/collections/nvidia/gr00t-n17). **Humanoid tag: `UNITREE_G1_SONIC`** supports whole-body humanoid control; `UNITREE_G1` is listed as compatible with the decoupled WBC controller (README). README header GIFs are named unitree_g1 and agibot_g1. No Dex3 or other three-finger hand named; the SONIC controller is described as outputting commands for "legs, arms, and hands". Claims (README, unverified): ~20K hours of human video in pretraining; comparable to N1.6 with better generalization. Inference 16 GB+ VRAM; fine-tuning 40 GB+ recommended. No release date found.
- Cosmos-Predict2.5 (https://github.com/nvidia-cosmos/cosmos-predict2.5, **opened**): code Apache-2.0; models under NVIDIA Open Model License; robot action-conditioned and policy checkpoints; "no longer under active development", points to Cosmos 3.
- ASPIRE (NVIDIA research lab, https://research.nvidia.com/labs/gear/aspire/, **opened**; repo https://github.com/NVlabs/ASPIRE, **opened**): "Agentic Skills Discovery for Robotics"; "training" is skill refinement instead of gradient descent. A closed-loop execution engine, a growing skill library of validated fixes retrieved in context, and evolutionary search; a coding agent inspects rollout traces, diagnoses failures, repairs code-as-policy programs and saves skills. Shared across tasks; claims sim-to-real transfer. Benchmarks named: LIBERO-Pro, Robosuite, BEHAVIOR-1K. Real tasks named: bottle cap, pill into bottle, cup stacking, Rubik's cube, table bussing. Robot named: YAM only. The skills are packaged as agent skills for Claude Code and Codex (README; names iterative-debugging and evosearch). **Licence Apache-2.0** (repo sidebar and README). Models: none released; uses third-party models through APIs. News: "[2026-10] ASPIRE v1.0 is out!" (README). Authors' limitations: not yet a fully autonomous real-world learner; needs success detection, safe resets, safety monitoring; depends on a frozen frontier LLM; bounded by a predefined primitive API; the skill library can go stale; the search is compute-intensive.
- Latest NVIDIA dated items seen: Cosmos repo news "[February 23, 2026] Released Predict2.5 / Robot / Action-Cond Distillation guide"; ASPIRE v1.0 2026-10.
- Relevance: HIGH. ASPIRE is the closest match we found to our loop: a coding agent repairs robot code from traces and keeps a skill library, with Apache-2.0 code. Its open gap is that it has no humanoid, no hand/touch model, and no per-body-part coordinator. Isaac Lab plus the G1 tag in GR00T is the nearest open G1 simulator stack.
- Sources: https://developer.nvidia.com/isaac (**opened**, landing page only); https://github.com/isaac-sim/IsaacLab (**opened**); https://github.com/NVIDIA/Isaac-GR00T (**opened**, README); https://github.com/nvidia-cosmos/cosmos-predict2.5 (**opened**); https://research.nvidia.com/labs/gear/aspire/ (**opened**); https://github.com/NVlabs/ASPIRE (**opened**).

### Google DeepMind (Gemini Robotics; Antigravity robotics plugins) - relevance: MEDIUM
- City: not found on pages opened.
- Gemini Robotics page (https://deepmind.google/models/gemini-robotics/, **opened** via browser): Gemini Robotics 2.5 (VLA, "from bi-arms to full humanoids"), Gemini Robotics ER 2 (embodied reasoning), Gemini Robotics On-Device 2. Partners named: Agile Robots, Apptronik, Boston Dynamics. Trusted-tester waitlist (100+). Models are not described as open.
- **Antigravity robotics plugins** (developers blog, https://developers.googleblog.com/go-agentic-across-robotics-domains-with-gemini-helium-and-google-antigravity/, **opened**; dated **2026-12-18**): four plugin areas (Robotics Planning & Control; Robotics Simulation with MuJoCo Studio; Robotics Hardware Design; Human-Robot Interaction). The agent writes and runs control code (for example a Python pick-and-place script with calibrated transforms and an IK pipeline). Safety checks described are simulation-side (reachability, collision, solvability, contact force); runtime safeguards (e-stop, force limits) not described. Robots named: SO-101, I2RT YAM, Franka FR3 Duo, XLeRobot, Tinybots; no humanoid, though the HRI example uses a Nao model the user supplies. Claims (company, in-house): interactive runs 55% faster with 58% fewer tokens than the prior version; 21-task hardware benchmark pass rate 71% to 100%; ball-track co-evolved CAD and control 12/12 vs 0/12. Requires a paid Google AI Pro or Ultra subscription (blog).
- Repository https://github.com/google-deepmind/robotics-antigravity-plugin (**opened**): sidebar "GDM Robotics Skills for agentic robotics workflows across simulation and real robots"; **Apache-2.0** (LICENSE header text not read directly); plugins/ folder with five plugins; no releases tagged.
- Relevance: MEDIUM-HIGH for the coding-agent pattern (agent writes, tests in MuJoCo, then runs on hardware); the models are closed; the plugin is Apache-2.0 and not humanoid-specific. Keep at MEDIUM in the table because the humanoid path is not shown.
- Latest DeepMind dated robotics item on the blog listing: "Gemini Robotics 2.5 accelerates real-world general dexterity", November 2026 (https://deepmind.google/discover/blog/, **opened**, first page only).
- Sources: as above.

### Physical Intelligence (π) - relevance: MEDIUM
- City: not found on pages opened. The company site redirects to https://www.pi.website/.
- What they have: robot foundation models: π0 (Oct 2024), π0-FAST, π0.5 (Apr 2025), π0.6 (Nov 2025), π0.7 (Apr 2026), and "π1" (dated 2026-12-16 on the site). Pi API beta for fine-tuning and cloud inference (2026-10-13).
- Approach (site, **opened** via browser): "a model that will control any robot to do any task"; RL token for online RL; memory for tasks over ten minutes; human-to-robot transfer.
- Open: **openpi** (https://github.com/Physical-Intelligence/openpi, **opened**): Apache-2.0 (plus a Gemma licence file); π0, π0-FAST and π0.5 weights; fine-tunes for DROID, ALOHA and LIBERO; UR5 example. The README lists no humanoid support. Site post "Open Sourcing π0" dated 2025-02-04.
- Latest dated posts (site): 2026-12-16 "π1: Expanding the Horizon of Physical Autonomy"; 2026-10-13 "Frontier Models for Every Robot"; 2026-04-16 "π0.7: a Steerable Model with Emergent Capabilities"; 2026-03-19 "Precise Manipulation with Efficient Online RL"; 2026-03-03 "VLAs with Long and Short-Term Memory".
- Relevance: MEDIUM. Open VLA weights and a permissive licence, usable as a comparison or a tool-using part; learned policies, not sim-first saved skills; no humanoid hands in the open code.
- Sources: https://www.pi.website/ (**opened** via browser); https://www.physicalintelligence.company/ (WebFetch returned HTTP 429; redirect went to pi.website); https://github.com/Physical-Intelligence/openpi (**opened**).

### Genesis AI - relevance: MEDIUM (open simulator), company itself low
- City: not found. Footer on https://genesis.ai/ (**opened**, waitlist page) reads "Genesis AI SAS", a French legal form; a US base is not confirmed. Flag for the Europe agent to check.
- Site: "Eno" waitlist product (commercial and home); "targeted customer deployments by the end of 2026" (claim). GENE model not on the page.
- Simulator **Genesis World** (https://github.com/Genesis-Embodied-AI/Genesis, **opened**): Apache-2.0; physics engine, renderer and compiler behind a Python interface; "general-purpose robotics & embodied AI learning". No tagged release found; README cites a "Genesis World 1.0" blog from May 2026 (blog not opened).
- Only seen in search results: GENE-26.5 first model (May 2026) and funding claims (TechCrunch snippet).
- Relevance: MEDIUM. An Apache-2.0 physics simulator with parallel environments is a candidate sim backend to compare against ours.

### Generalist AI - relevance: MEDIUM
- City: not found (footer "© 2026 Generalist AI, Inc.").
- What they have: GEN-1 / GEN-1.5 / GEN-1.6 robot foundation models for grippers and hands (site, **opened**); demos of engine assembly, bottle packing, pot wiping, cosmetics kitting.
- Approach (site): large-scale physical-experience pretraining; learns from demonstrations; claims that GEN-1.5 learns a new task in context from 12 seconds of demonstration, or adapts with 1 to 10 gradient steps on minutes of data.
- Open: none listed. Dated posts (site): 2026-12-08 "GEN-1.6 / Accelerating Pretraining" (claim: 1.4% of the compute, 1 day instead of 8 months); 2026-08-19 "Embodied Foundation Models are One-Shot Learners"; 2026-07-23 "Towards Machines with a Thousand Hands".
- Relevance: MEDIUM. Generalist trained model for many end effectors; closed and trained, so it is a contrast to our approach.

### Skild AI - relevance: LOW
- City: not found (footer "© 2026 Skild AI"). https://www.skild.ai/ (**opened**).
- What they have: "Skild Brain", an omni-bodied robot model; no hardware of its own (site). Use areas: inspection platform, mobile manipulation, autonomous packing. Low-level skills exposed by API call.
- Claims: learns from human videos ("a scalable solution for the robotics data problem"); unstructured and dangerous environments; no metrics.
- Open: none. Dated news: none on the page.

### Figure AI - relevance: LOW
- City: not found. https://www.figure.ai/ (**opened**); https://www.figure.ai/news (**opened**).
- What they have: Figure 03 humanoid; Helix model (site).
- Latest dated news (news page, **opened**): 2026-12-22 "Introducing The Loop: Real-World Reinforcement Learning at Fleet Scale" (title only, body not read); 2026-09-30 "F.02 Decommission"; 2026-09-17 "Helix 2.5: Zero-Shot 30-Home Generalization"; 2026-09-03 Nscale partnership for up to 100,000 GPUs (Vera Rubin); 2026-08-25 "Introducing Index: Building The World's Largest and Most Diverse Physical Dataset"; 2026-06-30 "F.03 Arrives at BMW"; 2026-01-27 "Introducing Helix 02: Full-Body Autonomy".
- Claims (site): household tasks "the way you would"; "over 100 years of combined AI & humanoid experience". Open: none.
- Relevance: LOW. Closed; marketing-level detail.

### Tesla Optimus - relevance: LOW
- City: not found. Read via browser at https://www.tesla.com/SI (**opened** via browser; the /AI URL redirects there).
- Site: Optimus is "a general purpose, bi-pedal, autonomous humanoid robot"; software for balance, navigation, perception and interaction; one "SI" approach across vehicles and robots. No version, hardware or dated updates.
- WebFetch of https://www.tesla.com/support/optimus returned HTTP 403 (not read).
- Open: none. Relevance: LOW.

### 1X - relevance: LOW
- City: not found. https://www.1x.tech/ (**opened**, thin).
- NEO home robot, $200 deposit on site; no specs; AI and Robot Fleet sections not described. 143 open roles listed. Dated news: none found. Open: none.

### Agility Robotics - relevance: LOW
- City: not found. Digit is assembled in Salem, OR (site; production, not HQ). https://www.agilityrobotics.com/ (**opened**).
- Digit 5, "our first cooperatively safe humanoid" (in development; "certain safety features are still in development"). Arc cloud fleet platform.
- Claims: 65,000 hours of production experience.
- Dated press releases (site): 2026-12-16 commercial momentum and physical AI; 2026-12-15 Digit 5 for CES 2027; 2026-12-03 Asylon Robotics US Air Force aircraft-inspection contract; 2026-11-18 leadership changes.
- Open: none. Relevance: LOW.

### Apptronik - relevance: LOW
- City: not found. https://apptronik.com/ (**opened**).
- Apollo humanoid, modular; site links "Apollo 2" without detail. Partner logos: Google DeepMind, NVIDIA, GXO, Mercedes-Benz, Jabil, Synology.
- Dated news on page: only 2025 items (CNBC Disruptor 50, 2025-06-10; Forbes quote, 2025-05-31). No 2026 items found on the page.
- Open: none. Relevance: LOW (its DeepMind partnership links to the entry above).

### Boston Dynamics - relevance: LOW
- City: not found. https://bostondynamics.com/ (**opened**).
- Atlas (site: industrial humanoid, "intelligent autonomy"; no version or production status), Spot (SDK for payloads), Stretch, Orbit (enterprise data platform). No AI model partner named.
- Dated news: blog posts listed but undated on the page: not found. Open: Spot SDK only (licence not read).

### Dyna Robotics - relevance: LOW
- City: not found. https://www.dyna.co/ (**opened**).
- Dyna-2.1, a general-purpose physical agent; robot named Taku in examples. Stack (site): workflow orchestrator, VLM, Dyna-2 policy, world-action model, whole-body controller, RL in simulation.
- Claims: "2X speed"; learns in hours; 24/7 operation. Dated news: not found. Open: none.
- Relevance: LOW. A commercial layered stack similar in shape to ours; closed.

### FieldAI - relevance: LOW
- City: not found. https://www.fieldai.com/ (**opened**).
- "Field Foundation Models" robot brain for many robot types; physics-based reasoning with uncertainty quantification (site). Claims: thousands of missions at hundreds of sites.
- Dated news (site): 2026-11-05 Kajima construction-site deployment; 2026-11-03 Disney Accelerator Demo Day; 2026-10-01 HTX Singapore humanoid centre partner; 2026-09-29 Bechtel on-site demo. Open: none.
- Relevance: LOW.

### Reflection Robotics (Seattle, per search snippet) - relevance: LOW
- Company website: not found (reflectionrobotics.com is now a parked domain page; not used).
- Only seen in search results: RM-1 precision-manufacturing robot foundation model, launch reported 2026-12-09 (TechCrunch, SiliconANGLE); $12M seed in July 2026 (snippet). Launch details are company claims; no benchmarks.
- Sources (only seen in search results): https://techcrunch.com/2026/12/09/reflection-robotics-new-model-aims-to-one-shot-electronics-manufacturing/ ; https://siliconangle.com/2026/12/09/reflection-robotics-launches-with-new-model-to-revolutionize-electronics-manufacturing/

---

## Academic pointers (not in scope; for the academic agent)

Seen only in search results: CaP-X (arXiv 2603.22435; benchmark for coding agents writing robot code; a LinkedIn post says MIT licence at capgym.github.io, not verified); HexaShell (arXiv 2610.23479); Kinex (arXiv 2612.12448); Humanoid World (arXiv 2612.11498; skills as Markdown with code and checks, humanoid loco-manipulation). These overlap with our idea and should be read by the academic agent.

## Gaps: what we could not open or find

- Not opened: Tesla support page (403); Physical Intelligence original domain (429; read through the browser instead); Isaac Lab at the NVIDIA org (404; the isaac-sim repo was read); the Robocurve post that describes how its coding agents are run; the Hebbian RUA post body; Google's Antigravity plugin LICENSE file text itself.
- Headquarters cities: not found for 14 of the 15 non-YC companies (Reflection's Seattle is from a search snippet); the 10 YC entries carry the city from the YC page. Not searched deeply enough to fill; "about" and "contact" pages were not opened for most companies.
- Latest news: none found on the pages opened for Skild, Boston Dynamics, Dyna, 1X and Tesla; Apptronik only 2025 items.
- Dataset sizes, funding totals and release dates: not found unless a page gave one.
- Discovery: two generic searches only, plus one Antigravity search. Newer US startups beyond the list are not covered.
- Every performance figure above is a company claim from its own page, YC page, launch post or README, not checked independently.

## Observations for our project (our reading, not company claims)

- The closest open match to our loop is NVIDIA ASPIRE (Apache-2.0): coding agent repairs code-as-policy programs from rollout traces, with a shared skill library. Its gaps for us: no humanoid, no hands, no per-part coordinator, and a predefined primitive API.
- Open G1 path: NVIDIA Isaac-GR00T has a Unitree G1 humanoid tag (UNITREE_G1_SONIC) and Isaac Lab is BSD-3. Both are learned-policy oriented; the simulator side is the part that fits our no-training rule.
- Open evaluation: Robocurve's Inspect Robots (MIT) already accepts coding agents and a standing G1 arm setup.
- Google's Antigravity plugins (Apache-2.0) show a sim-first coding-agent workflow, but no humanoid path is shown.
- Touch: Hemlock (contact and force data) and Silica (joint-level force sensing) are commercial; we found no open touch-sensing software among US companies.
