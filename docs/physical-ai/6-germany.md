# Physical AI and robotics in Germany: research, companies, funding

Status: second pass, 25 December 2026. Companion to `4-europe-india-others.md`, which covered the rest of Europe, India and others and was not repeated here except where corrected.

How to read each entry:
- **Opened** means the organisation's own page, docs, GitHub repository or organisation, or paper abstract page was fetched and read. Where a GitHub page was read through an organisation summary, that is said.
- **Only seen in search results** means the fact came from a search snippet or a third-party article; the primary page was not opened.
- "not found" means the page read did not state it. Numbers, dates and funding sums not on a page are not filled in from memory.
- Performance figures are the organisation's own claims unless marked otherwise.
- Licences are the ones shown on the repository page; the LICENSE text was opened only where stated.

Relevance key (for the G1 + Dex3 harness: per-part agents, touch reflexes on multi-finger hands, reusable skill or plan libraries, humanoid work; no neural-network training): HIGH, MEDIUM or LOW, with one sentence of reason.

---

## Corrections to file 4 (`4-europe-india-others.md`)

1. **Sereact (file 4, entry 9):** city is Stuttgart, not "not found". The Sereact news page (opened) describes "Stuttgart-based physical AI company Sereact". The "$116M Series B, led by Headline" in file 4 does not appear on the news page read; a search result gives $110M. Series B amount and lead investor: not found on the page; the conflict is unresolved.
2. **Neura Robotics (file 4, entry 3):** file 4 says "latest news: not found" and location not found. The news page (opened) has dated items: 14 Oct 2026 (NEURON AI), 20 Oct 2026 (joint work with NXAI on "memory for physical AI"), 22 Oct 2026 (TUM "Open RoboGym" in Munich), 5 Nov 2026 (E.ON and enviaM), 27 Nov 2026 (Aragón and Costa Group), 17 Dec 2026 (NEURA Gym in Stuttgart). Headquarters "Metzingen" is from search results only.
3. **Devanthro (not in file 4):** the site (opened) shows a banner "Devanthro is now Plim Robotics!" with no date.
4. **Agile Robots (file 4, entry 4):** file 4 lists a "Thor" series and a Series F. The company news page (opened) dates the launch of **Agile ONE** to 19.11.2025 ("Munich, 19.11.2025"), with production "in early 2026" and "fingertip and force-torque sensors in every joint". I did not verify the Thor product list or the Series F headline.
5. **Mercedes-Benz humanoid pilot (not in file 4):** the official Mercedes page (opened, dated 18 March 2025) names Apptronik's Apollo at Berlin-Marienfelde and Rastatt, for intralogistics; the 2026 Gemini Robotics trial at Sindelfingen and Kecskemét is in trade press only (see P2).

Other file 4 claims are outside Germany and were not re-read.

---

## Summary: the five findings that matter most for us

Ranked by open code or design we can use for (a) one agent per body part, (b) touch reflexes on multi-finger hands, (c) reusable skill or plan libraries, (d) humanoid work. Code we could actually run comes first.

1. **ISyHand (Max Planck Institute for Intelligent Systems, Humanoids 2025) for (b) and (d).** An open-source 18-DoF multi-finger hand with a 2-DoF articulated palm, built from Dynamixel servos and 3D-printed parts; about USD 1,300 material cost and about four hours to assemble (site and paper abstract). The site says the software is on GitHub (drivers, ROS 2 wrappers, Isaac simulation); the repository links and licence were not reached, so reuse is not yet possible. https://isyhand.is.mpg.de/ (opened); https://arxiv.org/abs/2509.26236 (opened).
2. **Minsight (MPI-IS authors; code under martius-lab, MIT) for (b).** An open fingertip touch sensor: manufacturing files, training code for the force mapping, and ROS nodes for force-map inference and visualisation. Paper claims (search only): 60 Hz 3D contact force maps, mean absolute force error 0.07 N. Not tested on a Dex3 fingertip. https://github.com/martius-lab/Minsight-sensor (opened).
3. **IROSA (DLR, MIT, RA-L 2026) for (c) without neural training at its core.** Robot skill adaptation from natural language using Kernelized Movement Primitives (learned from demonstrations) and a tool-based LLM architecture (the LLM runs through Ollama or an OpenAI key). The sibling interactive-incremental-learning (MIT, RA-L 2025) runs on a DLR SARA arm. https://github.com/dlr-rm/IROSA (opened); https://github.com/dlr-rm/interactive-incremental-learning (opened).
4. **CRAM and KnowRob (University of Bremen AICOR) for (c).** Plan-based robot control with a knowledge base and reasoning. The cognitive_robot_abstract_machine monorepo is BSD-3-Clause and mentions ROS 2 (README, opened); its README names no simulator, humanoid or LLM use. KnowRob core is BSD-3. Licence caution: pycram is GPL-3.0; cram_ros2_packages is LGPL-3.0. https://github.com/cram2/cognitive_robot_abstract_machine (opened); https://github.com/knowrob (opened).
5. **Giskard (giskardpy, LGPL-3.0, SemRoCo/Bremen) for (a).** Its README says it uses "constraint and optimization based task space control to control the whole body of mobile manipulators" (opened). Humanoids and multi-chain control are not named on the page, so it is a candidate for per-part constraint control, not a proven humanoid stack. https://github.com/SemRoCo/giskardpy (opened).

Honourable mentions (not in the top five):
- **TACTILIA Robotics** (Munich; formerly SCHUNK Humanoid Robotics): the German robot hand closest to our hand goal; closed, no sensor spec, no software. https://schunk.com/de/en (opened).
- **Franka `labs` (Apache-2.0)**: task definitions, demonstration recording on ROS 2 Jazzy, training and running a policy. The learning part is what we avoid; the task and recording layout is a reusable pattern for an arm, not our G1. https://github.com/frankarobotics/labs (opened).
- **Intrinsic Core (Apache-2.0)**: open real-time control and capability layer, ROS-compatible, industrial focus. https://github.com/intrinsic-ai (opened).

Open gap: no German group or company publishes an open per-body-part agent system, an open tactile skin dataset or an open skill format for a multi-finger humanoid hand. The only open hand (ISyHand) and the only open touch sensor (Minsight) are research hardware.

---

## Research groups

### R1. DLR Institute of Robotics and Mechatronics (Institut für Robotik und Mechatronik)
- City: not found on the pages read.
- Opened: https://www.dlr.de/de/rm (institute name; navigation "Hände und Greifer", "Humanoide", "Software"); https://www.dlr.de/de/rm/forschung/robotersysteme/hande/hand-ii/sensors-of-dlr-hand-ii (Hand II sensors); https://www.dlr.de/en/rm/research/robotic-systems/humanoids/david/applications (David application examples); https://github.com/dlr-rm (64 repositories, 10 shown).
- What they really have:
  - DLR Hand II per its sensor page: a six-axis force-torque sensor in each fingertip (16 x 20 mm, 7 g, 30 N, 150 mNm), a strain-gauge joint torque sensor in every joint, a conductive-plastic potentiometer per joint, two Hall sensors per motor. **No tactile skin is described on that page.**
  - David (application page, opened): "dexterous manipulation" with "robotic hands"; grasp-state estimation that "integrates information from tactile sensing, proprioception and vision into a common formulation"; reinforcement learning for neck control. No skin, no whole-body or torque-control detail on the page.
  - David hardware (2022 flyer and 2024 flyer, search results only; the flyer PDF could not be read): 83 BLDC motors, 100 kHz current loop, 3 kHz robot control loop, 184 position sensors and 3 force sensors. The neoDavid paper (IEEE RAM 2025, search result only) describes 30-DoF underactuated hands.
- Technical approach (repositories, opened): KMP-based skill adaptation (IROSA, interactive-incremental-learning); Gaussian-process learning from demonstration with a stabilising policy and goal attractor, mixed by uncertainty (CAPOF); RAFCON hierarchical state machines for robot programs, with a ROS 2 tutorial (README).
- Open items with licences (repository pages, opened):
  - IROSA: MIT (RA-L 2026, per BibTeX on the page).
  - interactive-incremental-learning: MIT (RA-L 2025).
  - CAPOF: MIT (Robotics and Autonomous Systems, 2026).
  - RAFCON: EPL-1.0 (README: "uses hierarchical state machines, featuring concurrent state execution, to represent robot programs"; no robot named; last commit date not shown).
  - stable-baselines3 fork and rl-baselines3-zoo: MIT (neural RL; not for us).
  - The institute's software page (https://www.dlr.de/de/rm/forschung/publikationen/software) is linked but was not opened.
- Latest news: IROSA and interactive-incremental-learning repositories updated 24 Dec 2026. The institute news page shows no dated items in the page read.
- Relevance: HIGH for (c) (MIT skill adaptation whose core is a movement model, not a trained network) and for (a) as a hierarchical state-machine pattern (RAFCON). LOW for (b): the Hand II fingertip sensor is force-torque, and no tactile skin on David was found.
- Sources: https://www.dlr.de/de/rm (opened); https://www.dlr.de/de/rm/forschung/robotersysteme/hande/hand-ii/sensors-of-dlr-hand-ii (opened); https://www.dlr.de/en/rm/research/robotic-systems/humanoids/david/applications (opened); https://github.com/dlr-rm/IROSA (opened); https://github.com/dlr-rm/interactive-incremental-learning (opened); https://github.com/dlr-rm/CAPOF (opened); https://github.com/dlr-rm/RAFCON (opened).
- Not reached: the first DLR URL returned HTTP 429; the DAVID flyer PDF returned a binary file that was not read.

### R2. KIT, High Performance Humanoid Technologies (H²T) and ArmarX
- City: not stated on the pages read. A lab news title refers to Karlsruhe ("Karlsruhe – Robot Capital?!"), which is only a hint.
- Opened: https://h2t.iar.kit.edu/ (lab name, research areas, software list, dated news); https://gitlab.com/ArmarX (group: "ArmarX is an event-driven component-based Robot Development Environment"; notice that it has moved to git.h2t.iar.kit.edu); https://git.h2t.iar.kit.edu/sw/armarx (project description; no licence or component list on the page); https://arxiv.org/abs/2206.02241 (memory system paper); https://arxiv.org/abs/2401.16899 (MAkEable).
- What they really have: the ARMAR family of humanoids, with ARMAR-7 in 2026 demonstrations; research areas "Tactile Exploration", "Grasp Planning", "Visual Servoing", "Learning from Human Observation", "KIT Gripper, Hands". Software list (no external links): MAkEable, RobotEditor, IVT, Simox, ArmarX, MMM, Deep Episodic Memory.
- Technical approach (arXiv, opened): the memory system (Peller-Konrad, Kartmann, Dreher, Meixner, Reister, Grotz, Asfour; submitted 5 Jun 2022, revised 31 Jan 2023) is a memory-centric cognitive architecture implemented in ArmarX. MAkEable (Pohl, Reister, Peller-Konrad, Asfour; submitted 30 Jan 2024, revised 21 Mar 2024) integrates an affordance-based task description into that architecture to transfer capabilities and knowledge across tasks, environments and robots. Per the paper abstracts: skills live in memory and are linked to executable code; the full text was not read. This is the closest match to (c) we found in Germany.
- Open items: ArmarX licence: **not found**. The LICENSE file on git.h2t.iar.kit.edu returns a sign-in page to this fetch. The H²T GitLab is not public for reading without an account, so no code could be checked. Documentation at http://armarx.humanoids.kit.edu is linked but was not opened. Simox: the fork on github.com/cram2 is LGPL-2.1 (the organisation page, opened).
- Latest news (opened, dated): 27.11.2026 Tamim Asfour receives the 2026 Greve Prize; 09.09.2026 "10 Years Cyber Valley: KIT Presents Humanoid Robot ARMAR-7"; 02.09.2026 euROBIN: ARMAR-7 at the European Parliament; 23.04.2026 ARMAR-7 at Hannover Messe.
- Relevance: HIGH for (c) and (d) (a skill and memory architecture on a real humanoid). Blocked for reuse until the licence is confirmed.
- Sources: https://h2t.iar.kit.edu/ (opened); https://git.h2t.iar.kit.edu/sw/armarx (opened); https://git.h2t.iar.kit.edu/sw/armarx/-/blob/master/LICENSE (sign-in page); https://gitlab.com/ArmarX (opened); https://arxiv.org/abs/2206.02241 (opened); https://arxiv.org/abs/2401.16899 (opened).

### R3. TUM Munich Institute of Robotics and Machine Intelligence (MIRMI) and TUM Tactile Mechatronic Systems (RSI)
- City: not stated on the pages read.
- Opened: https://www.mirmi.tum.de/ (institute description; news dated 11.12.2026 and 18.12.2026); https://www.ce.cit.tum.de/rsi/forschung/taktile-mechatronische-systeme/ (tactile mechatronic systems group).
- What they really have (group page): proprioceptive force-torque sensing in joints, sensory skins, torque-controlled drives and viscoelastic actuators for hands and exoprostheses, tendon-driven humanoid wrists, HASy (DLR hand-arm system) and the DLR humanoids Justin and Toro as references, Garmi (assistive humanoid), AutoEvolve Cycle (co-evolving body and intelligence). The group page calls the Franka Emika robot "the world's first commercial and fully safety certified tactile robot" (the group's wording; a claim).
- Technical approach: torque-controlled hardware with tactile and proprioceptive sensing. The MIRMI news item of 18.12.2026 describes a model that lets robots recognise uncertainty and learn new capabilities without forgetting old ones (abstract not read).
- Open items: no code, dataset or licence link found on either page.
- Latest news (opened): 18.12.2026 (uncertainty-aware skill learning, Schoellig and Römer); 11.12.2026 (MIRMI General Assembly on 17 Nov 2026; Schoellig to receive the Leibniz Prize 2027); 02.12.2026 (robo.innovate hackathon).
- Relevance: MEDIUM. Tactile skin and hand actuator design are close to (b), but no open code; the uncertainty-aware learning result is worth reading for (c).
- Sources: https://www.mirmi.tum.de/ (opened); https://www.ce.cit.tum.de/rsi/forschung/taktile-mechatronische-systeme/ (opened).

### R4. Fraunhofer IPA
- City: not found on the page read.
- Opened: https://www.ipa.fraunhofer.de/en.html.
- What they have (page): a benchmark for humanoid robots in industry (energy efficiency, cleanroom compatibility, data security), news dated 27.5.2026; construction robotics under Jens Kober (11.06.2026); euROBIN event on AI-based robotics in Brussels (02.09.2026). Robot skills, programming by demonstration, grasping, tactile and skill frameworks: **not on page**.
- Open items: none found; no software links on the page.
- Search only: IPA leads the "Robo-Hub ProLog" consortium in Heilbronn, one of seven Robo-Hubs pilots (see funding table).
- Relevance: LOW for code (none open found); MEDIUM as a partner for a benchmark or a Robo-Hub consortium.
- Sources: https://www.ipa.fraunhofer.de/en.html (opened).

### R5. Max Planck Institute for Intelligent Systems (MPI-IS), Haptic Intelligence: ISyHand and Minsight
- City: not found on the pages read.
- Opened: https://isyhand.is.mpg.de/ (ISyHand project page); https://arxiv.org/abs/2509.26236 (ISyHand paper, Richardson, Grüninger, Mack, Stueckler, Kuchenbecker; submitted 30 Sep 2025; Humanoids 2025, Seoul); https://github.com/martius-lab/Minsight-sensor (Minsight repository); https://github.com/martius-lab (organisation, 10 of 61 repositories).
- Pages that failed: https://hi.is.mpg.de/ redirected to a bot-check page; https://www.is.mpg.de/al/projects/minsight-... returned a bot-check page; https://isyhand.is.mpg.de/software returned HTTP 404 (the project page says the software page links to GitHub repositories for drivers, ROS 2 wrappers and NVIDIA Isaac simulation; those links were not reached).

**5a. ISyHand**
- What it is (project page, opened): "the open-source ISyHand (pronounced easy-hand), a highly dexterous, low-cost" hand; "off-the-shelf Dynamixel motors, fasteners, and 3D-printed parts"; "a total material cost of about 1,300 USD"; "can be assembled within four hours". Paper (opened abstract page): 18 DoF with a 2-DoF articulated palm (paper per search snippet); Dynamixel XL330 and XC330 motors (search snippet).
- Licence: the project page links a license.html that was not read. Licence: **not found**.
- Repository links: not reached. Software: not found.
- Relevance: HIGH for (b) and (d): an open multi-finger hand that a small team can build and drive from ROS 2, the form factor we would need for a G1-scale hand test. It is not the Dex3 hand; any G1 use would need a mount and a driver.

**5b. Minsight**
- What it is (repository README, opened): "Code for the Minsight vision-based haptic sensor"; "This project provides manufacturing details and files for Minsight"; code "for training the force mapping on the preprocessed data"; "ROS nodes to run Minsight's force map inference and visualization". Lump-classification data is in an external DOI (not opened).
- Licence: **MIT** (repository sidebar, opened). LICENSE text not read. The README states 45 commits, no date.
- Claims (paper, search only: arXiv 2304.10990 and Advanced Intelligent Systems 2023): fingertip-sized soft sensor; 3D contact force maps at 60 Hz; mean absolute force error 0.07 N; contact location error 0.6 mm. Successor of Insight.
- Technical approach: camera-based soft fingertip with a learned image-to-force mapping (not a physics model).
- Relevance: HIGH for (b): open hardware files plus ROS nodes for a touch sensor. Not tested on a Dex3 fingertip; fitting it is a hardware project.

- Latest news: not found for either.
- Relevance (group): HIGH.
- Sources: https://isyhand.is.mpg.de/ (opened); https://arxiv.org/abs/2509.26236 (opened); https://github.com/martius-lab/Minsight-sensor (opened); https://arxiv.org/abs/2304.10990 (only seen in search results).

### R6. TU Darmstadt, Institute for Intelligent Autonomous Systems (IAS)
- City: not stated on the page read (the university is in Darmstadt, per the RIG partner list).
- Opened: https://www.ias.informatik.tu-darmstadt.de/.
- What they have: "Robot Grasping and Manipulation" that uses tactile sensing, reinforcement learning and active perception for dexterous manipulation and autonomous assembly; "Torque-Controlled Humanoids" with the HAINER humanoid (control, long-horizon planning, human-robot safety); "Teaching Robot Assistants" (imitation and reinforcement learning). No dedicated hand research topic on the page; a thesis on sim-to-real piano playing with dexterous hands is listed for 8 Jan 2027.
- Open items: code or dataset links: not found; robot software: not found.
- Latest news (dated, from upcoming talks): 08.01.2027 thesis defence (dexterous hands); 22.01.2027 talk on proprioceptive contact localisation; 29.01.2027 qualifying exam talk.
- Relevance: MEDIUM for (b) and (d) as a research partner; LOW for code (none found).
- Sources: https://www.ias.informatik.tu-darmstadt.de/ (opened).

### R7. Bielefeld University, Neuroinformatics group (CITEC): tactile gloves and hands
- City: Bielefeld.
- Opened: none. https://ni.www.techfak.uni-bielefeld.de/tactile and https://ni.www.techfak.uni-bielefeld.de/robotics/dextrous-manipulation each timed out ("No data for 30s") on two attempts. Content below is **only seen in search results**.
- What they have (search snippets): a tactile-sensing glove from the WearHap EU project, about 60 taxels across the palm, used to record human grasp forces; a 12-taxel fingertip sensor for the Shadow Hand (normal force); work by Qiang Li and Helge Ritter on tactile information for manipulation (DFG project DEXMAN); a 2013 sensory glove that feeds touch back to the user.
- Open items: code or dataset: not found.
- Latest news: not found in the snippets.
- Relevance: MEDIUM for (b): touch data from human glove demonstration is the idea behind our skill capture from touch; nothing open to reuse yet. Re-read when the pages are reachable.
- Sources (only seen in search results): https://ni.www.techfak.uni-bielefeld.de/tactile ; https://ni.www.techfak.uni-bielefeld.de/robotics/dextrous-manipulation.

### R8. University of Bremen, AICOR Institute for Artificial Intelligence (Michael Beetz): KnowRob, CRAM, GISKARD
- City: Bremen.
- Opened: https://www.ai.uni-bremen.de/ (institute page, dated news 2026); https://github.com/cram2 (organisation, 10 of 18 repositories); https://github.com/cram2/cognitive_robot_abstract_machine (README); https://github.com/knowrob (organisation, 10 of 12 repositories); https://github.com/SemRoCo/giskardpy (README).
- What they really have (from repositories, opened):
  - cognitive_robot_abstract_machine: README "Monorepo for the CRAM cognitive architecture"; ROS 2 workspace build; **BSD-3-Clause**; updated 23 Dec 2026. No simulator, humanoid or LLM named on the page.
  - cram_ros2_packages: C++, LGPL-3.0, updated 23 Dec 2026.
  - pycram: "Cognitive Robot Abstract Machine in Python", **GPL-3.0**, updated 1 Dec 2025.
  - semantic_digital_twin: "Unified API for semantic digital twins in cognitive robotics", **LGPL-3.0**, updated 1 Dec 2025.
  - cram (Common Lisp): archived; points to the successor.
  - knowrob: "A Knowledge Base System for Cognition-enabled Robots", C++, **BSD-3-Clause**, updated 4 Jun 2025; knowlog (BSD-3, 2025); knowrob_ros (BSD-3, 2025); rosprolog (licence not shown, 2023).
  - giskardpy: README "an open source library for implementing motion control frameworks"; "constraint and optimization based task space control to control the whole body of mobile manipulators"; **LGPL-3.0**; no humanoid or multi-robot example on the page.
  - Institute site links: OpenEASE, RoboKudo (robokudo.ai.uni-bremen.de, not opened).
- Technical approach: knowledge base with ontologies (KnowRob), plan-based control with designators and reasoning (CRAM, pycram), constraint-based motion control (giskardpy).
- Humanoids and hands: not found.
- Latest news (dated, opened): 2026/06/03 Erasmus+ exchange; 2026/06/01 Virtual Research Building workshop at AIM (7 to 10 July 2026); 2026/05/21 IJCAI-ECAI tutorial (15 and 16 Aug 2026).
- Relevance: HIGH for (c): plans and knowledge base are the reusable skill and plan layer we are looking for; the BSD-3 core is usable. Caution: GPL-3.0 (pycram) and LGPL-3.0 need a licence decision; the stack is ROS 2 and Python.
- Sources: https://www.ai.uni-bremen.de/ (opened); https://github.com/cram2 (opened); https://github.com/cram2/cognitive_robot_abstract_machine (opened); https://github.com/knowrob (opened); https://github.com/SemRoCo/giskardpy (opened).

### R9. Robotics Institute Germany (RIG)
- City: not stated; a network of institutions across Germany.
- Opened: https://www.robotics-institute-germany.de/ and https://www.robotics-institute-germany.de/news.
- What it is (own wording): "connects leading experts and talents in science, academia, and the industry", supported by the Federal Ministry of Research, Technology and Space (BMFTR); five areas: research, education, infrastructure, benchmarking, transfer with industry. Partners on the page include TU Munich, KIT, TU Darmstadt, University of Bremen, Bielefeld, DLR, Max Planck Institute for Intelligent Systems, Fraunhofer, DFKI and others (the page does not say which group each belongs to).
- Dated news (opened):
  - 15.12.2026: RIG research network at Humanoids 2026 (21 papers; a team won Best Oral Paper).
  - 16.12.2026: "Robotics Institute Germany welcomes Robotics Roadmap and €500 million in funding and commits to swift implementation" (headline only). The teaser says RIG "helped shape the roadmap" and gives no amount in the text; what the €500 million covers, who announces it and its source are **not on the page**. No other page read confirms the figure.
  - 17.12.2026: "RIG in 2026".
- Events: 3rd German Robotics Conference (GRC 2027), 17 to 19 March 2027, Munich.
- Programmes: RIG Talent Programme, RIG Innovation Programme, Healthcare Challenge @ RoboCup 2027 (dates not found).
- Open call: RIG Outstanding Startup Award, deadline extended to 20 December 2026, 23:59 CET (closed as of 25 Dec 2026).
- Relevance: HIGH as a map of who does what in Germany and as a contact route (startup award, RoboCup, GRC). Not a code source.
- Sources: https://www.robotics-institute-germany.de/ (opened); https://www.robotics-institute-germany.de/news (opened).

---

## Companies

### C1. Franka Robotics GmbH (Munich)
- City: Munich ("headquartered in Munich"; footer address Koppstraße 12, 81379 Munich).
- Opened: https://www.franka.de/ (Franka Research 3 (FR3), Diana 7 announcement, Franka Control Interface (FCI)); https://github.com/frankarobotics (organisation; moved from frankaemika).
- What they have: research robot arms. Hands or grippers on the site: not found. The labs repository lists a Robotiq 2F-85 gripper and the Franka GELLO teleop device.
- Open items (repositories, opened; Apache-2.0 unless stated): libfranka (C++ real-time client, updated 7 Sep 2026); franka_ros2 (9 Dec 2026); franka_follower_controllers (7 Oct 2026); franka_ros2_teleop (force-sensitive teleop, 4 Aug 2026); franka_description (17 Aug 2026); labs (22 Dec 2026, see the honourable mentions); franka_simulation (no licence shown, 12 Aug 2026).
- Latest news: the Diana 7 announcement page has no date; the file names carry 2026-10-22 but are not news dates.
- Relevance: MEDIUM. Apache-2.0 ROS 2 and task-recording software on a real arm; the arm is not our G1.
- Sources: https://www.franka.de/ (opened); https://github.com/frankarobotics (opened); https://github.com/frankarobotics/labs (opened).

### C2. Intrinsic (Alphabet; German presence not verified)
- City: not found on the page (no Germany or Mountain View location given).
- Opened: https://www.intrinsic.ai/ (Flowstate, capabilities and skills, architecture); https://www.intrinsic.ai/intrinsic-core (open-source capabilities); https://github.com/intrinsic-ai (organisation).
- What they have: Flowstate (industrial software platform); Intrinsic Core, described as "an open source set of ROS-compatible capabilities", with capability groups: pose estimation (NVIDIA FoundationPose), sensor-based control, motion planning, simulation services, camera calibration, grasping.
- Open items (repositories, opened): intrinsic-core, "open, local runtime, SDK, and hardware agnostic, real-time control framework for industrial robotics", Apache-2.0, updated 24 Dec 2026; intrinsic-moveit (Apache-2.0); sdk and sdk-examples (Apache-2.0, updated 25 Dec 2026); icon-hwm-controller (connects ros2_control to ICON; Apache-2.0; 14 Dec 2026); malloc-guard ("C++20 library for detecting and preventing dynamic heap allocations in real-time threads"; Apache-2.0; 26 Nov 2026); icon-shared-memory (Apache-2.0; 29 Oct 2026).
- Relevance: MEDIUM. Apache-2.0 capability layer and a real-time heap guard we could use in our robot-side code; industrial focus, no humanoid or hand.
- Sources: https://www.intrinsic.ai/ (opened); https://www.intrinsic.ai/intrinsic-core (opened); https://github.com/intrinsic-ai (opened).

### C3. Wandelbots GmbH (Dresden, per footer)
- City: Dresden (footer address; not labelled as headquarters).
- Opened: https://www.wandelbots.com/. Docs linked at https://docs.wandelbots.io/ (not opened).
- What they have: NOVA ("bridges your digital twin and your shop floor"). SDK, GitHub, PyPI: not found on the page.
- Latest news: not dated on the page; only the copyright line 2017 to 2026.
- Relevance: LOW: an industrial digital-twin platform for robot fleets; no hand, touch or skill library found.
- Sources: https://www.wandelbots.com/ (opened).

### C4. RobCo GmbH (Munich)
- City: Munich (address Augustenstraße 12 on the page).
- Opened: https://www.rob.co/de (reached from robco.de by redirect).
- What they have (page): products "Alfie", "RobFlow", "RobCo Studio", "RobVision", "XL-Modul", modular robots; "beidhändige Präzision" (dual-arm precision) and Physical AI wording. Operating system, skill names and SDK: not found on the page. The partner portal robco.studio is linked but not opened.
- Tactile or sensor features: not found. News with dates: not found; the RobCoN 2027 summit has no date.
- Search only: RobCo raised USD 100 million (TUM MIRMI news item; not opened for detail).
- Relevance: LOW for us; industrial modular stack, no open code.
- Sources: https://www.rob.co/de (opened).

### C5. micropsi industries (location not found)
- Opened: https://www.micropsi-industries.com/.
- What they have: MIRAI and MIRAI 2 ("AI-vision software" for robots); application categories insertion, end-of-line testing, rack hanging. Testimonial from BSH: "All cycle time, accuracy, and performance KPIs have been reached" (no figures).
- Open items: none found. Dated news: not found (the CNN item and the MIRAI 2 release are undated).
- Relevance: LOW: vision-based industrial skill product; not humanoid, no hand, no open code.
- Sources: https://www.micropsi-industries.com/ (opened).

### C6. Devanthro, now Plim Robotics (Munich)
- City: Munich (address Freddie-Mercury-Str. 5, 80797 München; footer "Made in Munich, Germany").
- Opened: https://www.devanthro.com/.
- What they have: "Robodies" / "Robody" home humanoids combining AI with human teleoperation; edge AI plus cloud, 5G and WiFi 6, stereo RGB plus depth. Named software: not found.
- Claims (company): "In private homes since early 2024" (page milestone).
- Latest news: not dated; banner "Devanthro is now Plim Robotics!" (undated).
- Open items: none found; all links point to the company site, LinkedIn or YouTube.
- Relevance: LOW-MEDIUM: home humanoid with teleoperation data collection; no open code.
- Sources: https://www.devanthro.com/ (opened).

### C7. Fruitcore Robotics (Konstanz)
- City: Konstanz (footer: Macairestraße 3, 78467 Konstanz).
- Opened: https://www.fruitcore-robotics.com/.
- What they have: HORST600 G2 to HORST1500 G2 six-axis robots; horstOS (graphical programming); PLEXA OS (AI-supported automation); "PLEXA One Industrial Humanoid" (named on the page; specs not found).
- Open items: developer documentation linked (developer.fruitcore-robotics.com/de/), not opened; no open-source licence on the page.
- Latest news: not dated.
- Relevance: LOW: industrial cobots; humanoid named, no detail.
- Sources: https://www.fruitcore-robotics.com/ (opened).

### C8. TACTILIA Robotics GmbH (Munich; formerly SCHUNK Humanoid Robotics GmbH)
- City: Munich (per the Schunk news text: "TACTILIA, based in Munich").
- History (Schunk news page, opened): SCHUNK Humanoid Robotics GmbH founded January 2026; now operates as TACTILIA Robotics GmbH; headline "SCHUNK spin-off for humanoid robot hands becomes TACTILIA Robotics", November 2026. The search snippet gives 18 Nov 2026 (only seen in search results).
- Opened: https://schunk.com/de/en; https://www.munich-startup.de/en/startups-and-ecosystem/tactilia-robotics (profile: "Founded 2026"; "building a robotic hand that comes as close to the human hand as possible"; "near series production"; "the hardware can be configured"; no sensors, no funding figures on the page).
- Bosch cooperation (Schunk news page, opened; dated "June 2026"): SCHUNK and Robert Bosch Robotics GmbH start a development cooperation for "an industrial-grade humanoid robot hand that can be integrated into various humanoid robot systems"; SCHUNK contributes about 20 years of humanoid hand development, Bosch mechanics, electronics, AI, software and industrialisation. No sensors, DoF or production date on the page. Shown at Bosch ConnectedWorld, Berlin, 10 to 11 June 2026.
- Search only: designed to fit humanoids, cobots and mobile manipulators; tactile sensing described as "sensors to add touch to camera vision" (intelligentcio article: https://www.intelligentcio.com/eu/2026/11/23/tactilia-robotics-targets-industrial-automation-with-ai-powered-robot-hands/). Pricing not published (search summary); CEO Markus Netzer (search only).
- Open items: no SDK, repository or skill library found.
- Relevance: HIGH for (a) and (b) as the German hand product closest to our hand goal; closed, so a design reference only.
- Sources: https://schunk.com/de/en (opened); https://schunk.com/de/en/news/schunk-and-bosch-launch-development-cooperation-for-humanoid-robot-hands/39424 (opened); https://www.munich-startup.de/en/startups-and-ecosystem/tactilia-robotics (opened); https://www.intelligentcio.com/eu/2026/11/23/tactilia-robotics-targets-industrial-automation-with-ai-powered-robot-hands/ (only seen in search results).

### C9. Agile Robots SE (Munich)
- City: Munich (company's own description, "based in Munich"; Agile ONE to be built at a new facility in Bavaria).
- Opened: https://www.agile-robots.com/en/news/detail/agile-robots-launches-humanoid-robot-for-industry-agile-one/ (dated "Munich, 19.11.2025").
- What they have (company): Agile ONE humanoid, full production planned "in early 2026"; hands with "fingertip and force-torque sensors in every joint", plus proximity sensing. DoF: not on the page. AgileCore "the AI-driven software platform": openness not stated.
- Funding: file 4 reports a Series F at $500 million. Not verified here: search snippets give $500M at $8.5B, and a Munich Startup article gives a €7.6B valuation (conflict unresolved).
- Open items: none found for software or data.
- Relevance: MEDIUM: a humanoid with tactile-capable hands from a German company; closed.
- Sources: https://www.agile-robots.com/en/news/detail/agile-robots-launches-humanoid-robot-for-industry-agile-one/ (opened).

### C10. NEURA Robotics GmbH (Metzingen per search; NEURA Gym in Stuttgart per news)
- City: Metzingen (search result only); NEURA Gym Stuttgart (opened news, 17.12.2026).
- Opened: https://www.neura-robotics.com/news (dated items 14 Oct to 17 Dec 2026).
- What they have: the news page names NEURON AI ("The Brain of the Physical World", 14.10.2026) and the 4NE1 humanoid (only as the slug of the 22.10.2026 article; release statements not on the page). The product list from file 4 (MAiRA, LARA, MAV, MiPA, OmniSensor, Neuraverse) was **not** re-read here; it is file 4's own wording.
- Relevant news: 20.10.2026 "NEURA Robotics and NXAI Join Forces on Memory for Physical AI" (memory is in our (c) interest; the page gives no technical detail); 22.10.2026 TUM "Open RoboGym" in Munich; 17.12.2026 NEURA Gym Stuttgart.
- Funding: not on the pages read. Search snippets report $1.4 billion at $7 billion (only seen in search results; not used).
- Open items: none found for software or data.
- Relevance: MEDIUM: memory for physical AI is in our (c) interest; closed stack.
- Sources: https://www.neura-robotics.com/news (opened).

### C11. Sereact GmbH (Stuttgart)
- City: Stuttgart (news text "Stuttgart-based physical AI company Sereact").
- Opened: https://www.sereact.ai/news (dated items 15.12.2026, 30.11.2026, 28.10.2026).
- What they have (news page): dual-arm returns handling with NVIDIA-powered physical AI (Otto Group; MS Direct and BESTSECRET live operations from 30 Nov 2026); Paxon fleet expanded to 10 robots (15.12.2026). The file 4 product list (dual-arm, semi-humanoid, single-arm, Cortex v2.6) is not re-read here.
- Funding: Series B amount and lead investor: **not found** on the page read. File 4's $116M is unconfirmed; a search snippet gives $110M.
- Open items: none found.
- Relevance: MEDIUM (as in file 4): grasping and returns in production; closed.
- Sources: https://www.sereact.ai/news (opened).

### C12. KUKA AG (city not stated on the page read)
- Opened: https://www.kuka.com/en-de.
- What they have (page): industrial robots "in a wide range of versions"; iiQWorks engineering suite; iiQKA ("Robots for the People") initiative; automation management platform; AI and software strategy (news 15.12.2026). Robot series, humanoid and KUKA Sim: not on the page.
- Open items: none found.
- Dated news: 15.12.2026 ("KUKA Group Focuses on AI and Software"); 12.11.2026 robot safety beyond the safety fence.
- Relevance: LOW for us: industrial arms and software; no open hand or skill library found.
- Sources: https://www.kuka.com/en-de (opened).

### C13. igus GmbH (city not stated on the pages read)
- Opened: https://press.igus.eu/?p=2026 (headline "Shaking hands with a robot: igus launches bionic hand for ReBeL cobot on the market", dated 21 Nov 2023).
- What they have: a finger gripper hand for the ReBeL cobot, from €1,840 (page); controlled "via DIO at the tool centre point", USB, TTL (5 V) serial and internal scripting. Finger count, DoF and sensors: not on the page.
- Search only: igus Iggy Rob (humanoid built on the ReBeL Move AMR, ROS 2 interface, about $54,500, July 2025). No open-source licence found.
- Not reached: the igus humanoid URL (igus.com/info/humanoid-robot-arm-projects) returned 404.
- Relevance: LOW for us: a low-cost hand with a clear control interface, not dexterous; no open code.
- Sources: https://press.igus.eu/?p=2026 (opened); Iggy Rob: https://www.robotics247.com/article/igus_introduces_iggy_rob_humanoid_robot_for_industrial_service_applications/Igus (only seen in search results).

### C14. Festo SE (city not stated on the pages read)
- Opened: none. https://www.festo.com/group/en/cms/10217.htm returned 404; press.festo.com not opened.
- What they have (search only): BionicSoftHand 2.0, a soft pneumatic hand with a tactile glove (force sensors on the fingertips, palm and outer sides), learned by trial and error (Bionic Learning Network); a third-party site lists it as in production with a price (not verified). No 2026 open-source release found.
- Relevance: MEDIUM for (b) as a tactile soft hand; no open code found; re-check on press.festo.com when reachable.
- Sources (only seen in search results): https://www.festo.com/us/en/e/about-festo/research-and-development/bionic-learning-network/bionicsofthand-id_68106/ ; https://humanoid.guide/?p=6794.

### C15. Bosch Robotics (Robert Bosch GmbH; Bosch Robotics GmbH)
- Opened: https://www.bosch-presse.de/pressportal/us/en/press-release-31104.html (dated 10.06.2026: "BCW 2026: Bosch pushes ahead with technologies for automation and robotics").
- What they say (page): "With the advent of humanoid robotics, the demand for Bosch components and solutions is increasing" (no figures); a photo caption "Demonstrator for robotic hand" (no statement); Neura Robotics named as a German start-up partner for cognitive robots (no figures); Bosch Robotics Center China drives physical AI (no figures). Touch-sensor remark by Hartung: "Humans have 4 million touch sensors"; the release gives no sensor spec for Bosch products.
- Search only: NEURA and Bosch strategic partnership (Jan 2026) with sensor suits to record worker movement in Bosch plants; a manufacturing partnership with Humanoid (UK) for the HMND 01 for Europe. Schunk hand: see C8.
- Open items: none found.
- Relevance: MEDIUM as a German industrial buyer and component supplier for humanoid hands and actuators; LOW for open code.
- Sources: https://www.bosch-presse.de/pressportal/us/en/press-release-31104.html (opened); https://www.iaa-mobility.com/en/newsroom/news/future-technology/bosch-neura-robotics-humanoid-ai-robots-industry (only seen in search results).

---

## Pilots and deployments in German plants (not companies)

### P1. BMW Group, Werk Leipzig and Spartanburg (USA)
- Opened: https://www.bmwgroup.com/de/news/allgemein/2026/humanoide-roboter-in-leipzig.html (dated 21.09.2026).
- Leipzig: robot AEON from **Hexagon Robotics** (Zürich, per the BMW article); first use in testing December 2025; pilot phase from summer 2026; tasks: high-voltage battery assembly and component manufacturing. Specs listed by BMW: 1.65 m, 60 kg, up to 2.5 m/s.
- Spartanburg (USA): Figure 02 (pilot 2025) moving and positioning sheet-metal parts in the body shop; Figure 03 next.
- Claims (company, not verified): Figure 02 supported "more than 30,000 BMW X3" over ten months; over 90,000 parts moved; about 1,250 operating hours.
- Leipzig performance results: not found.
- Relevance: MEDIUM: factory humanoid tasks in Germany; closed.
- Sources: https://www.bmwgroup.com/de/news/allgemein/2026/humanoide-roboter-in-leipzig.html (opened).

### P2. Mercedes-Benz (Berlin-Marienfelde, Rastatt; Sindelfingen and Kecskemét in trade press)
- Official (opened): https://group.mercedes-benz.com/company/production/production-network/mbdfc-humanoid-robots.html (dated 18 March 2025): Apptronik's Apollo humanoids at the Digital Factory Campus Berlin (Marienfelde) and Rastatt; initial focus "repetitive tasks within intralogistics", transporting components and initial quality checks; investment "a low double-digit-million-euro investment into Apptronik"; axial-flux motor work, "more than 30 patent filings" (company claims). The page does not use "pilot" and gives no equity stake.
- Trade press (opened, 19 Nov 2026): https://www.cio.de/article/4248506/mercedes-benz-testet-robotik-ki-von-google-in-der-fertigung.html: Apollo 2 with Gemini Robotics 2.5 at Sindelfingen (Germany) and Kecskemét (Hungary); "96 Prozent" success in a proof of concept for picking and packing vehicle parts; robots 20 to 30% faster. The trade article attributes these to the Mercedes proof of concept and cites no study.
- Search only: Google DeepMind announcement dated 10 Nov 2026 (Unite.AI snippet); a Feb 2026 report of Apptronik's round at USD 520M and USD 5B valuation (search snippet, not verified).
- Relevance: MEDIUM: a VLA model running on a humanoid in German and Hungarian plants; closed; figures are company or press claims.

### P3. Siemens and Humanoid (Erlangen electronics plant)
- Opened: https://press.siemens.com/global/en/pressrelease/siemens-and-humanoid-bring-physical-ai-factory-floor-deploying-humanoids-industrial (dated 16 April 2026).
- Robot: HMND 01 wheeled Alpha humanoid, made by Humanoid (UK); a semi-humanoid (torso on an omnidirectional platform). Hand: optional (a 12-DoF hand or a two-finger gripper); the logistics trial used the gripper.
- Claims (Siemens release, company claims): all target KPIs met, including "throughput of 60 tote moves per hour", "uptime exceeding 8 hours", "autonomous pick-and-place success rates above 90 percent". Test duration: not on the page. Software: NVIDIA Jetson Thor, Isaac Sim, Isaac Lab (RL and policy training).
- Search only: a later Siemens release dated 24 June 2026 describes a two-week trial in Erlangen handling crates onto a conveyor.
- Relevance: MEDIUM: a German factory trial with an open-to-industry KPI list; closed robot, but the Isaac-based stack matches the simulation route we would need to compare with.

### P4. Schaeffler (search results only)
- Partnerships: Humanoid (UK) for several hundred humanoids by 2030, beta 2026 and 2027, first deployment December 2026 to June 2027 at two German sites (Herzogenaurach: box handling); Hexagon Robotics; Neura Robotics (actuators and components). A planetary roller actuator for humanoids was shown at CES, January 2026.
- Sources (only seen in search results): https://industriemagazin.at/industrie/humanoide-roboter-schaeffler-humanoid-kooperation/ ; https://www.computer-automation.de/robotik/schaeffler-und-neura-robotics-entwickeln-gemeinsam-humanoide.htm
- Relevance: LOW for code; shows where German demand is.

---

## Not reached or not opened

- **ArmarX licence:** the H²T GitLab LICENSE URL returns a sign-in page; no licence text read. The ArmarX code itself was not read.
- **ArmarX documentation** (http://armarx.humanoids.kit.edu): linked, not opened.
- **MPI-IS:** https://hi.is.mpg.de/ and the Minsight project page on is.mpg.de returned bot-check pages.
- **ISyHand repositories and licence:** the project page links to GitHub repositories and a license page; the software page returned 404 and the repositories were not found by search.
- **Bielefeld** pages timed out on two attempts (R7); content is search-only.
- **DLR:** the first institute URL returned 429; the David flyer PDF was a binary file that could not be read; the neoDavid paper (IEEE RAM 2025) is search-only.
- **Festo** (C14), **igus** humanoid page (404), and **Schunk**-only product pages: not opened beyond the entries above.
- **Siemens** later release (24 June 2026): search-only.
- **Mercedes** 2026 trial: trade press (cio.de) only; the Mercedes Pressemitteilung was not found.
- **Schaeffler** primary press release: not opened.
- **MicroAGI** (Munich; USD 55M seed, July 2026, led by Hummingbird per search): search-only; not entered as an entry. Facts from search: it collects factory and home work data to train humanoid models, does not build its own robots, and reports conflicting headcount (20 or 41) and founding dates.
- **Hexagon Robotics**: only via BMW and Schaeffler.
- **Prototype Fund Germany** (prototypefund.de): 403 on both URLs; status for 2026 not found.
- **EXIST**: ptj.de page returned 404; exist.de home returned 404; deadlines from search only.
- **ZIM**: the programme page was read; funding percentages and amounts not on the page.
- **BMFTR robotics page** (bmftr.bund.de/robotik): read in full (both parts). No funding amount, no open call and no deadline on it. The roadmap PDF and the Robo-Hubs notice were not opened.
- **EIC Accelerator** page: read (see table).
- **NLnet** (nlnet.nl/funding.html): returned empty content; deadlines from search only.
- **Sovereign Tech Fund**: no result found.
- **Horizon Europe CL4 2026-2027** robotics topics: draft or secondary PDFs only; the Funding and Tenders Portal was not opened.
- **Open tactile dataset or open skill format** from any German group: not found.

---

## Funding calls and programmes (checked 25 Dec 2026)

| Programme | Who runs it | Status on 25 Dec 2026 | Deadline or date | Official page | Opened? |
|---|---|---|---|---|---|
| EIC Accelerator (startups and SMEs; grant TRL 6 to 8, equity TRL 6 to 9) | European Innovation Council | Open; batched | 2027 batch dates: 20 Jan 2027, 17 Mar 2027, 1 Sep 2027, 4 Nov 2027. Grant up to EUR 2.5M; equity EUR 1M to EUR 10M. SMEs must be established in an EU Member State or Associated Country. 2027 budgets: EUR 150M (Challenges), EUR 428M (Open). | https://eic.ec.europa.eu/eic-funding-opportunities/eic-accelerator_en | opened |
| RIG Outstanding Startup Award | Robotics Institute Germany | Closed | Deadline extended to 20 Dec 2026, 23:59 CET | https://www.robotics-institute-germany.de/ | opened |
| Roadmap Robotik (government strategy, not a call) | BMFTR (Hightech Agenda Deutschland) | Policy | Milestones on the BMFTR page: humanoid moonshot initiative starts in 2027; IPCEI Robotics implemented by 2028; autonomous domain-specific multi-purpose robots by 2030; certifiable safe AI-robot models by 2031. Funding amount: not on the page. "€500 million" appears only in the RIG headline (see R9). | https://www.bmftr.bund.de/robotik | opened |
| Robo-Hubs (innovation labs for AI-based robotics; concept competition) | BMFTR | Closed to new applications; seven pilots selected | Full applications closed 31 Jul 2026, expressions of interest 20 Jul 2026 (search results; the BMFTR notice of 11 Jun 2026 was not opened). Pilot concept phase 1 Dec 2026 to 31 Aug 2027; ProLog (Fraunhofer IPA-led, Heilbronn) is one pilot; around EUR 70M planned for 2028 to 2030 for ProLog (search only). | not opened | no |
| KI-Robotikbooster (embodied AI) | BMFTR | Name only (search) | not found | not found | no |
| EXIST-Gründungsstipendium | BMWE / PtJ; ESF+ co-financed | Open; deadline conflicting | Search: 31 Dec 2027 (phase 1 outlines) vs 31 Dec 2029 (programme validity). Stipend and material amounts per grantbite (search only). NRW Bank states AI-only admission (search only). | https://www.ptj.de/exist/gruendungsstipendium (404) | no |
| EXIST-Forschungstransfer | BMWE | Open; deadline not found | not found; up to EUR 180,000 (search only) | not found | no |
| ZIM (Zentrales Innovationsprogramm Mittelstand) | BMWE | Temporary application freeze | Freeze from 7 Jul 2026, 12:00; end date not found | https://www.zim.de/ZIM/Navigation/DE/Home/home.html | opened |
| Prototype Fund Germany (open source, public interest) | Prototype Fund | Status not found | Official pages returned 403. A page lists 30 Nov 2025 (stale). Search: up to EUR 47,500 (6 months) or EUR 79,167 (10 months). | https://www.prototypefund.de/ (403) | no |
| NLnet / NGI Zero Commons Fund (open source) | NLnet Foundation | Last Commons Fund call closed 1 Jun 2026; next general deadline 3 Nov 2026 (closed) | Next round after that: not found | https://nlnet.nl/funding.html (empty on fetch) | no |
| Sovereign Tech Fund | Sovereign Tech Agency | not found | not found | not found | no |
| SPRIND challenges | SPRIND | No robotics call open | AI-native chip design: application period closed (listed 22 Sep 2026) | https://www.sprind.org/en/ | opened |
| Horizon Europe Cluster 4 (Digital, Industry, Space) robotics topics 2026 to 2027 | European Commission | Deadlines not found | Draft or secondary sources list HORIZON-CL4-2026-05-DIGITAL-EMERGING-03 "Apply AI: Next-Generation Agile and Intelligent Robotics Platforms" (RIA); HORIZON-CL4-2026-04-DIGITAL-EMERGING-08 "Apply AI: Robotics for Manufacturing" (RIA); HORIZON-CL4-2027-04-DIGITAL-EMERGING-05 "Apply AI: AI-Driven Robotics for Industry" (IA). Consortium calls; a startup would need partners. | https://ec.europa.eu/info/funding-tenders (not opened) | no |
| German Robotics Conference GRC 2027 (event, not funding) | RIG | 17 to 19 Mar 2027, Munich | Call for contributions linked; deadline not found | https://www.robotics-institute-germany.de/ | opened |

Notes on the table:
- For a startup, the only call above that is open now with a confirmed date is the EIC Accelerator (next batch 20 Jan 2027). The RIG award has closed; NLnet's Nov 2026 round has closed.
- The BMFTR robotics page links a 2023 RIG call (23 Nov 2023), which is not current.
- Horizon topics are for consortia; a startup would need a partner.

---

## Gaps against the brief

- (a) one controller or agent per body part: no German group or company found that publishes this. Closest: giskardpy constraint control (Bremen, LGPL-3.0) and DLR's state-machine programs (RAFCON, EPL-1.0). Usable as design patterns, not as an agent system.
- (b) touch reflexes on multi-finger hands: ISyHand (MPI-IS, open hand, licence not confirmed), Minsight (MPI-IS, MIT, open touch sensor), TACTILIA (SCHUNK/Bosch hand, closed), Festo BionicSoftHand (tactile glove, closed), Bielefeld tactile glove (search only). No open reflex controller found.
- (c) reusable skill or plan libraries: CRAM and KnowRob (Bremen, BSD-3 core), ArmarX memory (KIT, licence not found), IROSA (DLR, MIT), Franka labs (Apache-2.0, arm side).
- (d) work on humanoids: KIT ARMAR-7 (research, licence blocked), BMW (Hexagon AEON, Figure 02), Mercedes (Apptronik Apollo, Gemini), Siemens (Humanoid HMND 01, Erlangen), DLR David (no tactile skin found).
- Any German project that combines per-body-part agents with saved skill versions and runs without neural-network training: **not found**.
