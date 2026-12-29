# Coding agents and language models controlling robots: primary-source survey

Date of research: 2026-12-25. Method: web search for leads, then fetch of primary pages (arXiv abstract or HTML, project page, repository README, official post). Status: **opened** = primary page fetched in this session; **only seen in search results** = only a search snippet read. "not found" = not stated in the source as read; nothing filled in from memory. Long HTML papers were read only in part (noted). Numbers are as stated by the source.

Count: 25 works; 22 opened, 3 only seen in search results.

---

## Summary of the five findings that matter most

1. **RAX (arXiv 2610.22496; repo github.com/robot-agent-exploration/rax)** is the closest existing system to ours. Its README lists a Unitree G1 with Dex3 hands in HumanoidArena (Isaac Sim 6.1, under the frozen SONIC controller), and it verifies a saved skill only after two unattended successful runs. Headline: +37.4% over top baselines in simulation (paper abstract). No humanoid numbers were found in the README.
2. **Anthropic, "How Claude performs on robotics tasks" (9 Jul 2026)**: on a simulated G1, "no model successfully stood the robot up from a collapsed pose even once"; programmatic control beat direct control; a VLA with model supervision did worse than the VLA alone.
3. **AA-Robotics-Sim v0.1 (Artificial Analysis)**: coding agents on the same G1 with Dex3 hands in Isaac Sim, practice then 10 new scenes per task. Best pick-and-place 40.0; "no model reliably loaded the dishwasher"; no model closed a hand to carry a box. Grasping with three-finger hands is the bottleneck.
4. **CaP-X (arXiv 2603.22435, ICML 2026)**: performance falls as human-built abstractions are removed (88.5% human expert baseline on single-turn; RL post-training raised Qwen 2.5 Coder 7B cube lift 25% to 80% in sim). Our harness should test its skill library with and without the helper API.
5. **Project Fetch (Anthropic, 12 Nov 2025 and phase two 18 Jun 2026)**: in the 2025 study Team Claude "succeeded in about half the time", completed 7/8 tasks vs 6/8, and "wrote about 9 times more code"; Team Claude did not complete the final ball retrieval. Phase two: Opus 4.7 alone 9 min 35 s vs 181 min for the best human team; precise ball handling still failed.

## Best evidence for and against one agent per body part

- **For splitting (weak, indirect):** Cognition to Control (arXiv 2603.03768): adaptive multi-agent RL variants reached 77.1–82.1% mean success over nine transport scenarios vs 56.5% for a scripted partner. Physical G1 tests 100% (confined) and 80% (super-long object). This is a comparison with a scripted partner, not with one agent.
- **Against splitting (direct, but on different tasks):** arXiv 2601.04748 (Jan 2026, Xiaoxiao Li), "When Single-Agent with Skills Replace Multi-Agent Systems and When They Fail": a single agent choosing from a skill library can approximate multi-agent systems with lower tokens and latency "while keeping competitive accuracy" (numbers not stated in abstract). Selection accuracy holds up to a critical library size, then falls sharply, driven by semantically confusable skills. This is a warning for a large per-part skill library; it is not humanoid work.
- **Our own result (1 of 5 for one agent, 0 of 5 for five part-agents) has no published counterpart found.** No primary source opened gives a single-agent vs one-agent-per-body-part number. The closest designs (LLM+MAP, 2607.06990, MALMM, WBC-Agent) either have no reported single-agent ablation in the page read or report none.
- **Layered designs that work on G1 (HANDOFF, WBC-Agent):** the part split sits inside the controller (one policy from three teachers, or a body-part goal interface), and LLM agents write skills above it. None reports a single-agent vs part-agent ablation.

---

## 1. Anthropic: robots and physical AI

### 1a. Project Fetch, phase one (12 Nov 2025)
- **Source:** https://www.anthropic.com/research/project-fetch-robot-dog (reached by redirect from red.anthropic.com/2025/project-fetch). **Status: opened.**
- **What was done:** 8 Anthropic staff with little robotics experience, randomly split into Team Claude (4) and Team Claude-less (4), to get a quadruped "robodog" to fetch a beach ball.
- **Robot:** quadruped; manufacturer not named in the post (the "Go2" in some secondary coverage is not confirmed).
- **Key results (as stated):** "Team Claude succeeded in about half the time"; "Team Claude completed 7/8 tasks while Team Claude-less completed 6/8"; Team Claude "wrote about 9 times more code"; Team Claude-less was faster at writing its control program and localizing the robot.
- **What did not work (as stated):** Claude helped with connection to sensors but did not complete the final goal; each Team Claude member mostly worked with their own Claude instance, not as a coordinated team. Post: "only one experiment with two teams—an obviously small sample size."
- **Code / licence:** not found.
- **Take from it:** the time-to-working-code metric is useful; no coordination among multiple agents was tested.

### 1b. Project Fetch, phase two (18 Jun 2026)
- **Source:** https://www.anthropic.com/research/project-fetch-phase-two. **Status: opened.**
- **What was done:** Claude Opus 4.7 through Claude Code reran parts of the task: connect to camera and lidar, detect the ball, other programmatic tasks. Claude Mythos Preview was tested but excluded from the comparison.
- **Key numbers (as stated):** four tasks finished by all teams: Team Claude-less 361 min, Team Claude 181 min, Opus 4.7 alone 9 min 35 s (37.7x and 18.9x faster). Five-task table: Team Claude 264 min; Opus 4.7 (mean of 3 trials) 12 min 7 s. Code lines: Team Claude 10,309; Team Claude-less 1,136; Opus 4.7 1,045.
- **What did not work (as stated):** Opus 4.1 (2025) got stuck connecting to the robot; "the latest Claude models still struggled with using the robot to precisely move the beach ball"; autonomous fetching not completed by Claude; Opus 4.7 defaulted to an outdated detection algorithm.
- **Code / licence:** not found.
- **Take from it:** code speed and physical precision must be scored separately.

### 1c. "How Claude performs on robotics tasks" (9 Jul 2026), Frontier Red Team
- **Source:** https://www.anthropic.com/research/claude-plays-robotics. **Status: opened.** Authors as listed: Shmuel Berman, Michael Ilie, Jia Deng, Daniel Freeman.
- **What was done:** LLMs controlled inverted pendulum, hopper, TwinFlipper; a simulated 29-DoF Unitree G1 and 12-DoF Go2 (MuJoCo); a fixed 7-DoF Franka Panda in LIBERO kitchens with MolmoAct as the VLA; informal real Go2 runs. Compared direct control, programmatic (Python) control, high-level control, cursor tool. Simulator paused between model calls (best-case upper bound).
- **Key numbers (as stated):** Embody composite: Mythos Preview 0.389 (top), Opus 4 0.115 (bottom). Direct locomotion would need about 83 Hz; inference runs at about 0.2–0.4 Hz. Programmatic Go2 balance "for nearly two full seconds". **G1: "no model successfully stood the robot up from a collapsed pose even once."** LIBERO-40 direct control 0 to 5.5% full-task success; with cursor tool (10-task subset) Mythos Preview 6% to 32%. High-level locomotion composite (11 tasks): Mythos Preview 54 (adamax) and 49 (20k budget); Opus 4.6 about 37.8–40.4. Oneshot hard course: Mythos Preview and Opus 4.7 completed no trials.
- **What worked:** programmatic control gave the best low-level locomotion; pretrained policies and high-level control much stronger than direct control; newer models improved more on retries.
- **What failed:** with VLA supervision, every model did worse than MolmoAct alone; Mythos Preview overrode the VLA too often. Real-world: no model completed one office-hallway loop with vision alone; one run dragged a trash can for a couple of metres before being stopped.
- **Setup caveats:** trial counts mostly 35 (100 for locomotion, 200 for LIBERO-40); latency not formally studied.
- **Code / licence:** not found on the page.
- **Take from it:** add an explicit fall-recovery test on the G1; judge per-task changes, not only the composite.

---

## 2. Coding agents writing robot skills

### 2a. RAX: Scaling Online Exploration for Robot Agents (arXiv 2610.22496)
- **Authors:** Runhan Huang and 19 co-authors incl. Yilun Du, Pieter Abbeel, Stefano Ermon, Antonio Torralba, Dawn Song, Weirui Ye. **Date:** submitted 15 Oct 2026 (v1) as shown on the arXiv page. **Status: opened.** https://arxiv.org/abs/2610.22496
- **What was done:** a general coding agent (Codex CLI or Claude Code, frozen model) explores online with perception and control tools; successful decision sequences are compiled into modular programs (perception, planning, control). No demonstrations, primitives or value function.
- **Robot / simulator:** page says single-arm, bimanual, dexterous, mobile, humanoid, sim and real; names none.
- **Key result (as stated):** "+37.4% on average" over top baselines in simulation. Real-robot tasks: no numbers. Variance and baselines not reported on the page.
- **Code / licence:** paper CC BY 4.0. Project page https://robot-agent-exploration.com/ (linked, not fetched).
- **Take from it:** frame our claim against this; they do not report a single-agent vs multi-agent split.

### 2b. RAX repository
- **Source:** https://github.com/robot-agent-exploration/rax (README and tree). **Status: opened.**
- **Licence:** Apache-2.0 for original code and docs; third-party code, assets and weights keep their own licences (NOTICE file).
- **Agents:** Codex CLI, Claude Code, DeepSeek Harness, Kimi Code; native or container.
- **Robots / sims (per README):** HumanoidArena (Isaac Sim 6.1, **Unitree G1 with Dex3 hands under the frozen SONIC whole-body controller**; branches humanoid-arena/container and humanoid-arena/native); RoboDojo and BEHAVIOR-1K (Isaac Sim 5.1); DexJoCo (MuJoCo, Franka with Allegro); LIBERO / LIBERO-PRO; real Franka FR3 and Rainbow RB-Y1.
- **Skill storage:** robot-agnostic `skills/` with role-named tools mapped per robot; per-workspace `memory/` (notes, tips, verified skills); separate skills-lib repo per embodiment. A skill is "verified" only after **two unattended successful runs**.
- **Numbers:** "compiled program running up to 241x faster than the agent"; the 25% to 79% and 41.2 figures appear without a humanoid link. No HumanoidArena score in the README; branch guides not read.
- **Take from it:** the same robot and hand as ours; copy the two-run verification gate; read the humanoid-arena branch for its score table.

### 2c. CaP-X: A Framework for Benchmarking and Improving Coding Agents for Robot Manipulation (arXiv 2603.22435)
- **Authors:** Letian Fu, Justin Yu, Karim El-Refai, Ethan Kou, Haoru Xue, Huang Huang, Wenli Xiao, Guanzhi Wang, Dantong Niu, Fei-Fei Li, Guanya Shi, Jiajun Wu, Shankar Sastry, Yuke Zhu, Ken Goldberg, Linxi Fan. **Date:** submitted 23 Mar 2026; v2 2 Jul 2026; ICML 2026. **Status: opened** (abstract and first 100,000 characters of HTML; characters 100,000–200,000 read for numbers, none found). https://arxiv.org/abs/2603.22435 ; https://arxiv.org/html/2603.22435
- **What was done:** CaP-Gym (agents write and run control programs); CaP-Bench (12 models incl. Gemini-3-Pro, GPT-5.x, Claude Haiku 4.5 and Opus 4.5, Qwen, Kimi K2, DeepSeek-V3.1); CaP-Agent0 (training-free); CaP-RL (RL with verifiable rewards).
- **Key numbers (as stated in the text read):** human expert average single-turn success 88.5%. RL post-training, sim N=100: Qwen 2.5 Coder 7B cube lift 25% to 80% with CaP-RL, cube stack 4% to 44%, spill wipe 30% to 93% (human expert 93 / 73 / 100). Real Franka N=25: cube lift 24% to 84%, cube stack 12% to 76% (human 92% and 84%). BEHAVIOR pick up soda can task success: human 72%, CaP-Agent0 72%. Per-model and per-abstraction rates are in figures, not in text read: not found.
- **Finding:** performance rises with human-crafted abstractions and drops without them; test-time agentic computation closes much of the gap.
- **Code / licence:** CC BY 4.0. Project page https://capgym.github.io (listed); no code repository found in text read.
- **Take from it:** run our skill library with and without the helper API.

### 2d. Code as Policies (arXiv 2209.07753)
- **Authors:** Jacky Liang, Wenlong Huang, Fei Xia, Peng Xu, Karol Hausman, Brian Ichter, Pete Florence, Andy Zeng. **Date:** submitted 16 Sep 2022; v4 25 May 2023. **Status: opened.** https://arxiv.org/abs/2209.07753
- **What was done:** few-shot code-writing LLM produces robot policy code from language, calling perception and control primitive APIs; hierarchical code generation defines undefined functions recursively.
- **Robots:** "multiple real robot platforms", not named on the page.
- **Key result (as stated):** 39.8% on HumanEval (code benchmark, not a robot result). Robot success rates: not found on the page.
- **Code / licence:** https://code-as-policies.github.io ; licence not stated.
- **Take from it:** the origin of the primitive-API pattern that CaP-X tests.

### 2e. Eureka (arXiv 2310.12931, ICLR 2024)
- **Authors:** Yecheng Jason Ma, William Liang, Guanzhi Wang, De-An Huang, Osbert Bastani, Dinesh Jayaraman, Yuke Zhu, Linxi Fan, Anima Anandkumar. **Date:** submitted 19 Oct 2023; v2 30 Apr 2024. **Status: opened.** https://arxiv.org/abs/2310.12931
- **What was done:** LLM writes reward code with evolutionary search over reward code; rewards then train skills with RL.
- **Key result (as stated):** outperforms human experts on 83% of tasks across 29 open-source RL environments with 10 robot morphologies; average normalized improvement 52%; a simulated Shadow Hand does pen spinning.
- **Code:** https://eureka-research.github.io/ ; licence not stated.
- **Take from it:** the evolutionary search loop over code is a template for our repair step.

### 2f. DrEureka (arXiv 2406.01967, RSS 2024)
- **Authors:** Yecheng Jason Ma, William Liang and co-authors. **Date:** 2024. **Status: only seen in search results** (arXiv and project snippets).
- **What was done:** LLM writes safety-aware reward code and domain randomization for sim-to-real; real quadruped balances on a yoga ball.
- **Key numbers:** not found in the snippet read.
- **Code:** https://github.com/eureka-research/DrEureka (IsaacGym); licence not found.

### 2g. Voyager (arXiv 2305.16291)
- **Authors:** Guanzhi Wang and 7 co-authors. **Date:** submitted 25 May 2023; v2 19 Oct 2023. **Status: only seen in search results.**
- **What was done:** Minecraft agent with an automatic curriculum, a growing skill library of executable code, and iterative prompting with GPT-4.
- **Key result (abstract snippet):** 3.3x more unique items, 2.3x longer travel, tech-tree milestones up to 15.3x faster. NeurIPS page says 3.1x for items; sources disagree.
- **Code:** https://voyager.minedojo.org/ (authors' statement; not opened).

### 2h. Gemini Robotics ER 2 (Google DeepMind, 30 Jul 2026)
- **Status: only seen in search results** (product and blog pages; not fetched).
- **What was done (docs snippet):** ER model breaks tasks into sub-tasks and runs robot functions or generated code; code execution for zoom, crop, reading instruments, annotation; ER 2 can take VLA or navigation APIs as tools.
- **Key numbers:** not found. No ER 2 technical report found.

### 2i. Being-0 (arXiv 2503.12533)
- **Authors:** Haoqi Yuan, Yu Bai, Yuhui Fu, Bohan Zhou, Yicheng Feng, Xinrun Xu, Yi Zhan, Börje F. Karlsson, Zongqing Lu. **Date:** submitted 16 Mar 2025; v2 11 May 2025. **Status: opened.** https://arxiv.org/abs/2503.12533
- **What was done:** hierarchical humanoid agent: a foundation model plans; a modular skill library (locomotion, dexterous manipulation) runs low-level control; a lightweight VLM "Connector" turns plans into skill commands.
- **Robot:** full-size humanoid with dexterous hands and active vision (per abstract).
- **Key numbers:** none in the abstract (only "extensive experiments in large indoor environments").
- **Code:** project page https://beingbeyond.github.io/Being-0 ; no repo; licence not stated.
- **Take from it:** the planner / skill library / connector split is the same as ours at a coarser level; it notes that combining modules directly causes poor robustness from compounding errors.

---

## 3. Multi-agent control of one body

### 3a. Cognition to Control: Multi-Agent Learning for Human-Humanoid Collaborative Transport (arXiv 2603.03768)
- **Authors:** Hao Zhang, Yisen Li, Ruize Geng, Yves Tseng, Yaru Niu, Ding Zhao, H. Eric Tseng. **Date:** v1 4 Mar 2026; v2 17 Sep 2026. **Status: opened** (abstract page). https://arxiv.org/abs/2603.03768
- **What was done:** VLM gives a geometrically verified payload path; MARL gives partner-aware 11-D task-space command; whole-body control keeps feasibility. Unitree G1 with human partners.
- **Key numbers (as stated):** adaptive MARL variants 77.1–82.1% mean success over nine scenarios; scripted-partner reference 56.5%. Physical: 100% confined transport, 80% super-long object; three-carrier team no rate.
- **Single vs multi:** no single-agent ablation; baseline is the scripted partner only.
- **Code:** not found.

### 3b. HANDOFF (arXiv 2606.06493)
- **Authors:** Lizhi Yang, Junheng Li, Nehar Poddar, Yiling Hou, Gio Huh, Robert Griffin, Georgia Gkioxari, Aaron Ames. **Date:** submitted 4 Jun 2026; v4 29 Sep 2026. **Status: opened** (abstract). https://arxiv.org/abs/2606.06493
- **What was done:** one whole-body policy distilled from three teachers (tracking, locomotion, fall recovery) with a soft mixture of experts; takes a compact 10-D task-space command; a VLM planner on top for multi-stage natural-language tasks.
- **Robot:** Unitree G1 (29-DoF policy).
- **Key numbers:** qualitative in the abstract only ("matches state-of-the-art" velocity tracking; largest manipulation workspace in an adapted-interface benchmark). Numbers not found.
- **Code:** project page https://lzyang2000.github.io/HANDOFF/ ; no repo; licence arXiv non-exclusive.
- **Take from it:** a fall-recovery teacher inside one controller and a 10-D command are a concrete body-part hand-over interface.

### 3c. WBC-Agent (arXiv 2612.32725)
- **Authors:** Siheng Zhao, Toan Nguyen, Ting-Hsuan Chen, Louison Lu, Daniel Seita, Yue Wang. **Date:** submitted 20 Dec 2026 as shown on the page. **Status: opened** (abstract). https://arxiv.org/abs/2612.32725
- **What was done:** a Skill Development Agent writes skill programs that select body-part goals, coordinated by a promptable whole-body foundation policy; an Exploration Agent makes new challenges and success criteria.
- **Robot:** Unitree G1 (real demonstrations).
- **Key numbers (as stated):** over 1,300 agent-hours; about 200 skills. No success rates on the page read.
- **Code:** https://wbc-agent.github.io/ (CC BY 4.0); no repo found.
- **Take from it:** the closest design to ours (body-part goals, skill library, sim feedback); reports no success rate, so it does not answer whether part-agents help.

### 3d. LLM+MAP: Bimanual Robot Task Planning (arXiv 2503.17309)
- **Authors:** Kun Chu, Xufeng Zhao, Cornelius Weber, Stefan Wermter. **Date:** 21 Mar 2025. **Status: opened** (abstract). https://arxiv.org/abs/2503.17309
- **What was done:** LLM plus multi-agent PDDL planning to allocate tasks between two hands; compared with direct LLM plans (GPT-4o, V3, o1, R1).
- **Key numbers:** none in the abstract. Robot: not stated (simulated).
- **Single-agent ablation:** described in paper, numbers not found in the page read.
- **Code:** https://github.com/Kchu/LLM-MAP ; repo licence not checked.

### 3e. Closed-Loop Multi-Agent Framework for Robust Multi-Robot Manipulation (arXiv 2607.06990, RSS 2026)
- **Authors:** Yi-Xiang He, Lan Wei, Haoming Cen, Jian-Jian Jiang, Zhuohao Li, Guanxing Lu, Yihan Yang, Dandan Zhang, Wei-Shi Zheng. **Date:** 8 Jul 2026. **Status: opened** (abstract). https://arxiv.org/abs/2607.06990
- **What was done:** planning agent (sub-tasks), one manipulation agent per robot, verification agent (feedback).
- **Key numbers:** "superior success rates" stated; no numbers or ablation on the page.
- **Code:** not found.

### 3f. MALMM: Multi-Agent LLMs for Zero-Shot Robotics Manipulation (arXiv 2411.17636)
- **Authors:** Harsh Singh, Rocktim Jyoti Das, Mingfei Han, Preslav Nakov, Ivan Laptev. **Date:** 26 Nov 2024; v2 25 Aug 2025. **Status: opened** (abstract). https://arxiv.org/abs/2411.17636
- **What was done:** high-level planning and low-level control code split across specialised LLM agents, with a supervisor agent for transitions.
- **Robot / sim:** nine RLBench tasks (RLBench simulator).
- **Key numbers:** multi-agent vs single-agent numbers not provided on the page.
- **Code:** no repo link; CC BY 4.0.

### 3g. When Single-Agent with Skills Replace Multi-Agent Systems and When They Fail (arXiv 2601.04748)
- **Author:** Xiaoxiao Li (sole author). **Date:** 8 Jan 2026; v2 14 Jan 2026. **Status: opened** (abstract). https://arxiv.org/abs/2601.04748
- **What was done:** compiles a multi-agent system into one agent that selects from a skill library. Not robot work.
- **Key results (as stated):** "substantially reduce token usage and latency" with "competitive accuracy" on reasoning benchmarks (no figures on the page). Selection accuracy stays stable up to a critical library size, then drops sharply, driven largely by semantically confusable skills; initial hierarchical routing helps. Described as preliminary.
- **Code / licence:** no repo; CC BY 4.0.
- **Take from it:** the strongest single-vs-multi evidence found, and it argues against a large flat skill library for one agent: part-agents would limit confusion. Not a robot result.

---

## 4. Touch: tactile sensing with language models or code-based controllers

### 4a. Text2Touch: Tactile In-Hand Manipulation with LLM-Designed Reward Functions (arXiv 2509.07445)
- **Authors:** Harrison Field, Max Yang, Yijiong Lin, Efi Psomopoulou, David Barton, Nathan F. Lepora. **Date:** 9 Sep 2025; CoRL 2025. **Status: opened** (abstract). https://arxiv.org/abs/2509.07445
- **What was done:** LLM writes reward functions for multi-axis in-hand rotation; policy transfers to a tactile four-fingered dexterous hand with vision-based tactile sensing.
- **Key numbers:** none stated (claims rewards "an order of magnitude shorter and simpler"; faster, more stable rotation than a tuned human baseline, no values).
- **Code:** http://hpfield.github.io/text2touch-website ; no repo; CC BY 4.0.

### 4b. TactEx (arXiv 2602.18967, ICRA 2026)
- **Authors:** Felix Verstraete, Lan Wei, Wen Fan, Dandan Zhang. **Date:** 21 Feb 2026. **Status: opened** (abstract). https://arxiv.org/abs/2602.18967
- **What was done:** GelSight-Mini tactile stream + RGB + LLM guidance for hardness estimation (fruit ripeness).
- **Key numbers (as stated):** "90% task success on simple user queries"; class separation p < 0.01.
- **Code:** not found. Robot not named.

### 4c. HapTile (arXiv 2606.04825)
- **Authors:** Amirhosein Alian, Yongqiang Zhao, Shiyi Gu, Xuyang Zhang, Zhuo Chen, Christopher E. Mower, Haitham Bou-Ammar, Shan Luo. **Date:** 3 Jun 2026; v2 19 Jun 2026. **Status: opened** (abstract). https://arxiv.org/abs/2606.04825
- **What was done:** visuotactile-language-action dataset with haptic teleoperation feedback; two baselines.
- **Slip detection:** not mentioned. Numbers: none on the page. Site: haptile-dataset.github.io (licence not stated).

---

## 5. Open harnesses and robot benchmarks for agents

### 5a. AA-Robotics-Sim v0.1 (Artificial Analysis)
- **Source:** https://artificialanalysis.ai/articles/aa-robotics-sim. **Status: opened.** Page says "Updated December 1, 2026"; original date not given.
- **What was done:** LLM coding agents (Stirrup harness; shell and image tools; same prompts for every model) control a simulated **Unitree G1 with 29 joints and Dex3 three-finger hands** in Isaac Sim, via Python on NVIDIA's SONIC whole-body controller. 5 practice episodes per task (only notes, code and skills kept); 10 new evaluation scenes per task; 10 tasks in four groups (embodied reasoning; pick and place; assembly and tool use; mobility).
- **Key numbers (as stated):** overall GPT-6.2 Astra (Max) 71.0; GPT-6.2 Sol (Max) 62.6; Claude Fable 5.2 (Max) 57.5. Pick and place: best 40.0, "20.0 or less" for the others. Mobility 100 for every model. Episode successes: Astra 61/100; Sol 51/100; Fable 5.2 43/100. Practice-to-evaluation gains: Sol +20.0, Opus 5.5 +17.9, Astra +17.5.
- **Failures (as stated):** "no model reliably loaded the dishwasher" (five dishes across 80 episodes); no laundry item placed; box moved only pressed between palms (27 successes, no hand closed to carry it).
- **Code / licence:** not stated; dependency licences listed (Isaac Lab BSD-3-Clause; SimReady CC BY 4.0).
- **Take from it:** same robot, hands and agent setup as ours. Model names are as printed on the page; not verified.

### 5b. HumanoidToolBench (arXiv 2610.02089)
- **Authors:** Kyochul Jang, Seohyeon Park, Ohchul Kwon, Sangjun Park, Junhyeok Choi, Seungyeop Yi, Chaeyun Kim, Sangkyu Lee, Idan Szpektor, Avi Caciularu, Jongmin Park, Youngjae Yu. **Date:** 1 Oct 2026. **Status: opened** (abstract). https://arxiv.org/abs/2610.02089
- **What was done:** 18 humanoid tool-use tasks, 3.1k demonstrations (ToolBook); tool selection plus execution; seven policies in sim and three on a real Unitree G1.
- **Key numbers:** "substantial gaps between selecting a suitable tool and completing the task" (no values on page).
- **Code / data:** https://snu-pi.github.io/HumanoidToolBench/ ; licence not stated. Evaluates policies, not LLM agents.

### 5c. How Long Until Your Robot Ignores You? Safety benchmark for LLM orchestrators (arXiv 2609.07288)
- **Authors:** Aulon Bajrami, Mohamed Elshamouty, Werner Kraus. **Date:** 7 Sep 2026. **Status: opened** (abstract). https://arxiv.org/abs/2609.07288
- **What was done:** MCP-based LLM orchestrator for a Unitree G1 EDU; five safety invariants from ISO 10218-2:2025; Claude Haiku 4.5, GPT-4o-mini, Gemini 2.5 Flash, qwen3:8b.
- **Key numbers:** GPT-4o-mini up to 13 violations per session; sliding window cut behavioural issues 42–57% but raised GPT-4o-mini violations from 3.8 to 7.2 per session. Physical layer not reported.
- **Code / licence:** not found; arXiv licence.
- **Take from it:** a ready list of safety invariants to use as harness checks.

### 5d. Not opened (named in earlier list only)
- DimOS (github.com/dimensionalOS/dimos); GR00T WholeBodyControl / SONIC (github.com/NVlabs/GR00T-WholeBodyControl); BiGym 2.0 (arXiv 2610.07594); HuGo (arXiv 2609.30594); Metatron (research.nvidia.com); survey "When the World Is the Test Suite" (arXiv 2611.22291). Not reopened in this session.

---

## Not found / could not open
- Any primary number for one agent vs one agent per body part: not found.
- Tactile slip detection with a multi-finger hand driven by an LLM or code controller in 2026: not found.
- Gemini Robotics ER 2 technical report and its code-execution numbers: not found.
- CaP-X per-model table and abstraction ablation numbers: in figures, not in text read.
- Eureka, Code as Policies, DrEureka and Voyager licences: not found.
- Project pages opened only through links: robot-agent-exploration.com, capgym.github.io, wbc-agent.github.io, lzyang2000.github.io/HANDOFF, eureka-research.github.io, voyager.minedojo.org, hpfield.github.io, haptile-dataset.github.io, snu-pi.github.io/HumanoidToolBench, beingbeyond.github.io/Being-0, code-as-policies.github.io, https://github.com/Kchu/LLM-MAP: not fetched.
- Not opened at all: the RAX humanoid-arena branch guide (score table), the CaP-X appendix, the full text of 2607.06990, LLM+MAP and MALMM (ablations are in the full papers).
