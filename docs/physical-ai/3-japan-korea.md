# Physical AI and robotics companies: Japan, South Korea, Taiwan

Research date: 2026-12-25. Scope: Japan, South Korea, Taiwan. USA (incl. Boston Dynamics), China, Europe/rest of world and academic/Anthropic work belong to other agents and are only pointed to here.

## How to read this file

- **opened** = we fetched and read the company's own page, repository, or a primary press page.
- **only seen in search results** = appeared in a search snippet or a third-party article; not verified on a primary page.
- **not found** = not on any page we opened. No number, date, funding sum or city is taken from memory.
- **claim:** = a performance or capability statement by the company, not independently verified.
- Dates are as written on the source page.
- Each entry has one relevance level (high / medium / low) with one sentence of reason.

20 companies counted (8 Japan, 10 Korea, 2 Taiwan). Companies whose own site failed or whose facts rest only on search snippets are in "Could not find or open" and are not counted.

---

## Summary

| Company | Country, city | Hand or touch | Open asset we can use | Relevance |
|---|---|---|---|---|
| Honda R&D | Japan, not found | 16 joints, 288 tactile channels (claim of prototype) | none | high |
| Panasonic | Japan, not found | 10 fingertip tactile sensors with VLA (claim) | none stated | high |
| Telexistence (TX) | Japan, Tokyo | no hand disclosed; VLA data loop | none found | high |
| Enactic (OpenArm) | Japan, Tokyo (search snippet) | no hand; gripper only | Apache-2.0 software, MuJoCo node, CERN-OHL-S-2.0 hardware | medium |
| AIRoA | Japan, not found | no hand or tactile channel listed | Apache-2.0 code; Gemma-terms weights; dataset terms `airoa-dataset-terms-d01` | medium |
| PFN (Preferred Networks) | Japan, not found | F1/F2/FAAF hand papers | none released | medium |
| Mujin | Japan, not found | none (picking software) | none | low |
| XELA Robotics | Japan, Tokyo | 3-axis tactile skins | none found; SDK not found | high |
| Wonik Robotics (Allegro) | Korea, not found | touch-enabled 4- and 5-finger hands | ROS 2 V5 driver with tactile topic (BSD-2); ROS 2 V6 (MIT); Allegro V3 MJCF (BSD-2) | high |
| ROBOTIS | Korea, not found | HX5-D20, 20 DOF; no tactile stated | Apache-2.0 ROS 2 hand packages; HX5-D20 MuJoCo models | medium |
| Tesollo | Korea, not found | DG-5F, 20 DOF; no tactile on own site | none found | medium |
| RLWRLD | Seoul, Tokyo, SF offices | RLDX-1 robot-hand foundation model | DexBench (licence not stated) | high |
| Aidin Robotics | Korea, not found | capacitive tactile and force-torque; 5-finger hand planned | none found | high |
| ETRI | Korea, not found | omnidirectional pressure-sensing finger | none | medium |
| Rainbow Robotics | Korea, not found | no hand; RB-Y1 humanoid | Apache-2.0 RBY1 MJCF in MuJoCo Menagerie | low |
| KIMM | Korea, not found | hand and tactile listed as in development (only seen) | none | low |
| NAVER LABS | Korea, not found | no hand | not stated | low |
| AeiROBOT | Korea, not found | humanoid platform; no hand | none | low |
| ITRI (工研院) | Taiwan, not found | AI dexterous palm, 5 fingers 20 DOF (only seen) | none | medium |
| Techman Robot | Taiwan, not found | TM Xplore I humanoid; no hand named on own page | none | low |

---

## Japan

### 1. Honda Research and Development (multi-fingered hand)
- **City:** not found on the opened page.
- **What they really have:** A research-stage multi-fingered hand: 16 active joints, thumb opposability, 288 tactile channels across fingers and palm, a six-axis force sensor at each fingertip, maximum fingertip force 50 N that the page says can be sustained up to 150 s. Actuation is named "Willow Drive". (opened)
- **Technical approach:** Dense tactile skin with fingertip force sensing on a dexterous hand. The page gives no software, learning method or mechanism detail beyond the actuation name.
- **Open assets, licence:** none stated.
- **Latest news (date):** not found on the opened page. Search snippets say Honda showed the hand at Humanoids Summit Tokyo, 28–29 May 2026 (only seen). A Nikkan Kogyo report dated 2026-08-10 says RIKEN and Honda Research Institute are starting a 10 billion yen multi-finger hand project with a flexible tactile sensor for collecting tactile data (only seen).
- **Relevance:** high. Closest match to our hand-plus-touch problem at the hardware level; the 288 channels is the company's own figure for its prototype (claim).
- **Sources:**
  - https://global.honda/en/RandD/field/hgrx/honda-multi-fingered-hand/ (opened)
  - https://global.honda/jp/RandD/field/hgrx/honda-multi-fingered-hand/?from=hgrx (only seen)

### 2. Panasonic (T-Rex, tactile-reactive dexterous manipulation)
- **City:** not found on the opened page.
- **What they really have:** Research system T-Rex: tactile sensors on 10 fingertips capturing force and deformation (sensor type not stated), used with a VLA model (name and base not stated). The hand is not named. (opened)
- **Technical approach:** Fingertip tactile input fed into a VLA model so it corrects its actions when contact changes.
- **Claims (company-reported, not independently verified):** average 65% over 12 real-world contact-rich tasks; 30 percentage points above existing methods with the best baseline at 35%; without tactile input the average drops to 42%.
- **Open assets, licence:** the release links an arXiv paper and a project page. It says nothing about code, data or licence. Not checked further.
- **Latest news (date):** press release dated "November 5, 2026" for CoRL 2026 (Austin, 9–12 November 2026), as written. (opened)
- **Relevance:** high. Shows the tactile-in-VLA pattern our fingers would need; the 65% against 42% comparison is a claim to test, not to repeat.
- **Source:** https://news.panasonic.com/global/press/en261105-2 (opened)

### 3. Telexistence (TX)
- **City:** Tokyo (Ota-ku HQ, founded January 2017; opened).
- **What they really have:** TX GHOST (beverage restocking robot in stores; capacity "approximately 1,800 items per day", claim), Smart Shelf, Phantom (depalletising, AEON Global SCM), autonomous forklifts (Nichirei Logistics), and Astra, a humanoid with a VLA foundation model being developed with Seven-Eleven Japan (store deployment "targeted for 2029"). No hand or gripper described.
- **Technical approach:** A single VLA model ("One model. One pass. No handoffs between sub-modules.", dated 2026-06-10); data gathered from robots in operation; partnerships with Physical Intelligence (2025-06-25) and the NVIDIA Cosmos Coalition (2026-07-16).
- **Claims and limits (same page):** claimed autonomous grasping of PET bottles, onigiri and snacks with both arms. The page also says "Autonomous operation has not yet reached practical deployment speed" and "A shift of just a few centimeters in object placement can cause a drop in task success."
- **Open assets, licence:** none found.
- **Latest news (date):** 2026-12-15 Nichirei forklifts; 2026-12-10 AEON Phantom; 2026-11-19 GHOST and Smart Shelf rollout at FamilyMart from January 2027; 2026-07-16 Cosmos Coalition (all on tx-inc.com/en, opened).
- **Relevance:** high. A real-world data loop and a VLA in shipping use, with stated failure modes (placement sensitivity) we can test. No touch sensing disclosed.
- **Source:** https://tx-inc.com/en/ (opened). telexistence.com, telexistence.co.jp and telexistence.jp did not resolve.

### 4. Enactic (OpenArm)
- **City:** Tokyo per search snippet (only seen). The GitHub organisation page shows location "Japan" (opened).
- **What they really have:** OpenArm 2.0, an open 7-DOF humanoid arm, "for physical AI research and deployment in contact-rich environments" (opened). End effector: simple parallel two-finger gripper with in-hand camera (only seen). No multi-finger hand in the opened repos.
- **Technical approach:** Open hardware and software: ROS 2, MoveIt 2, MuJoCo, Isaac Lab. The organisation holds 54 repositories; the opened list of 10 includes dora-openarm-mujoco, a dora-rs node that simulates the OpenArm bimanual robot in MuJoCo (opened). Hands and tactile are not mentioned there.
- **Open assets, licence:** Software: Apache-2.0 (openarm, openarm_driver, openarm_dataset, dora-openarm-mujoco and others). Hardware CAD, STL and BOM: CERN-OHL-S-2.0 (opened).
- **Latest news (date):** OpenArm 2.0 coverage dated 2026-09-30 by cnx-software (only seen). GitHub releases section empty on the opened page; no release date found.
- **Relevance:** medium. An open arm that runs in MuJoCo, which fits our simulator path; no multi-finger hand, so it cannot stand in for Dex3.
- **Sources:**
  - https://github.com/enactic (opened)
  - https://github.com/enactic/openarm (opened)
  - https://github.com/enactic/dora-openarm-mujoco (opened)
  - https://www.cnx-software.com/2026/09/30/openarm-2-0-an-open-source-7-dof-robot-arm-with-qdd-joints-bilateral-force-feedback-in-hand-camera/ (only seen)

### 5. AIRoA (AI Robot Association)
- **City:** not found on the opened pages. Linked to the University of Tokyo Matsuo-Iwasawa lab (only seen).
- **What they really have:**
  - AIRoA-0 (A-0), a VLA model built on pi0.5 and openpi with a PaliGemma backbone. The Hugging Face card says "the pre-trained model, plus three post-trained checkpoints as examples of the post-training recipe." (opened)
  - YUBI A0 dataset: "16,151 hours of bimanual demonstrations" recorded with YUBI, "our open-source handheld gripper", in five parts, LeRobot v3.0 (opened on the part-1 card: 3,089,390 episodes and 6,588.1 hours in that part).
  - Repositories on the organisation page (opened): yubi-real2sim (MuJoCo evaluation of a pi-0.5 policy on a Franka with YUBI), yubi-go (Quest-based data collection), rebake (ROS bag to LeRobot), openarm-pipeline (runs AIRoA-0 on a bimanual OpenArm v1.0), umi-arena-evaluation.
- **Technical approach:** Large handheld-gripper demonstration data plus an open VLA; fine-tuned and evaluated on robots (opened).
- **Licences and terms (opened):**
  - AIRoA-0 code (https://github.com/airoa-org/AIRoA-0): "Apache License 2.0", with LICENSE and NOTICE files. The README names only the training setup (Linux, CUDA 12) and no robot or hand.
  - AIRoA-0 weights (https://huggingface.co/airoa-org/AIRoA-0): metadata licence "gemma"; "The weights are a Model Derivative of Gemma and are distributed under the Gemma Terms of Use"; use is subject to the Gemma Prohibited Use Policy. The pi0.5 model and openpi are Apache-2.0 (as stated on the card).
  - Dataset part 1 (https://huggingface.co/datasets/airoa-org/yubi-a0-16k-01-6k6): licence field "airoa-dataset-terms-d01"; the terms text itself was not opened. Robot not named. Sensors: two cameras; "Joint, force/torque, tactile, and hand sensors: Not stated."
  - yubi-sw (https://github.com/airoa-org/yubi-sw): Apache License 2.0. YUBI is "a two-handed operation interface for collecting robot manipulation data"; sensors are encoders, hand cameras, a RealSense head camera, footpedal and Quest controllers. No tactile sensing and no dexterous hand.
- **Correction to earlier draft:** the claim that AIRoA data includes wrist force/torque came only from a search snippet. Not used.
- **Latest news (date):** 2026-12-25 open lab announcement; 2026-12-14 dataset release; 2026-11-06 AIRoA-0 release; 2026-10-28 three papers accepted to CoRL 2026 (all on airoa.org, opened).
- **Claims:** "one million hours" and "5,000 hours" public release are AIRoA's forward-looking plans (only seen).
- **Relevance:** medium. Open VLA code and a large data path we can read, but no hand or tactile channel in the data; read the dataset terms before any reuse.
- **Sources:** https://airoa.org/ (opened); https://github.com/airoa-org (opened); https://github.com/airoa-org/AIRoA-0 (opened); https://huggingface.co/airoa-org (opened); https://huggingface.co/airoa-org/AIRoA-0 (opened); https://huggingface.co/datasets/airoa-org/yubi-a0-16k-01-6k6 (opened); https://github.com/airoa-org/yubi-sw (opened).

### 6. Preferred Networks (PFN) and Preferred Robotics
- **City:** not found on the opened pages.
- **What they really have:** Hand research papers, not products: F1 Hand (IROS 2022, RA-L; one motor, one fixed finger; authors Maeda, Fukaya, Maeda; opened), F2 Hand (IROS 2023) and FAAF Hand (IROS 2024) (only seen).
- **Technical approach:** Teleoperation and autonomous grasping with simple hands; in-house prototyping shop (only seen).
- **Open assets, licence:** the F1 page says nothing about released design files, code or dataset; licence not stated (opened). GitHub org https://github.com/pfnet (opened): 46 repositories, none about robot hands, grasping or tactile.
- **Latest news (date):** not found. PFN projects page (opened) gives no robotics dates.
- **Relevance:** medium. Useful hand-mechanics papers, nothing released we can run.
- **Sources:**
  - https://www.preferred.jp/ja/research/publications/f1-hand-a-versatile-fixed-finger-gripper-for-delicate-teleoperation-and-autonomous-grasping (opened)
  - https://github.com/pfnet (opened)
  - https://www.preferred.jp/en/projects/ (opened)

### 7. Mujin
- **City:** not found on the opened page.
- **What they really have:** MujinOS (no-code platform for palletising, depalletising, picking) and MujinFleet (fleet control for AMRs and AGVs). The page uses "physical AI" in its headline; no model named.
- **Claims:** "reliable across unstructured, high-mix bins in any condition" (claim).
- **Open assets, licence:** none found.
- **Latest news (date):** not found (news list has no dates; the 2026-12-22 page timestamp is not a news item).
- **Relevance:** low. Industrial picking software; no dexterous hand or touch.
- **Sources:** https://mujin-corp.com/ (opened). https://www.mujin.co.jp/en/ redirects to mujin-corp.com (opened).

### 8. XELA Robotics
- **City:** Tokyo (per Tokyo Metropolitan Government article, opened). Founded 2018 as a Waseda University spin-out (only seen).
- **What they really have:** uSkin tactile sensors: 3-axis (pressure and shear), sampling up to 500 Hz depending on model (opened article). Demonstrations: a quail egg and origami cranes (opened article).
- **Integration:** uSkin integrated into a Tesollo DG-5F hand (only seen: engineering.com, which returned 403 when we fetched it).
- **Open assets, licence:** not found. Own site https://www.xelarobotics.com/ returned HTTP 403.
- **Latest news (date):** Tokyo Metropolitan Government article "Giving Robots a Human Sense of Touch", dated Jun 17, 2026 (opened).
- **Relevance:** high. Ready tactile skins for finger and palm surfaces, the touch layer a hand agent would need.
- **Sources:** https://www.tokyoupdates.metro.tokyo.lg.jp/en/post-1786/ (opened); https://www.xelarobotics.com/ (403).

**Note (not an entry):** Yaskawa-SoftBank.
Not counted (no hand or touch content). Yaskawa Electric and SoftBank Corp. release dated Jul 13, 2026 on physical-AI deformable-object manipulation: no tactile or hand mention (opened: https://www.yaskawa-global.com/?p=179651). SoftBank Corp. pages (search only) show a physical AI development tool, not a hand.

---

## South Korea

### 10. Wonik Robotics (Allegro Hand)
- **City:** not found on the opened pages.
- **What they really have:** Allegro Hand family (allegrohand.com, opened): V6 V (vision-based tactile plus palm pressure), V6 F (pressure sensing across contact areas), V5 Sense (16 pressure channels), V5 Plus (16-DOF, 360-degree omnidirectional pressure-sensitive tactile sensor), V5 (9-DOF, same sensor), V4. News (wonikrobotics.com, opened): V6 F launched 2026-09-07 as a five-finger, 20-DOF hand "positioned as a data platform".
- **Open software (GitHub org Wonikrobotics-git, opened):**
  - allegro_hand_ros2_v5: "Controls the Allegro Hand V5 (4-finger) on ROS 2"; licence BSD-2-Clause; README "Only V5 supported, V4 is not supported"; topic "/allegroHand_(NUM)/tactile_sensors : REAL tactile sensors data". https://github.com/Wonikrobotics-git/allegro_hand_ros2_v5 (opened)
  - allegro_hand_ros_v5 (ROS 1, V5 4F): licence MIT (org listing); fingertip sensor values mentioned. https://github.com/Wonikrobotics-git/allegro_hand_ros_v5 (opened)
  - allegro_hand_ros2_v6_f: "Official ROS 2 software for the Allegro Hand V6 F", 20 DOF, MIT licence (opened). Sensor topic names not stated; the CSV output includes 18 pressure values. Description (URDF or MJCF) files not named. https://github.com/Wonikrobotics-git/allegro_hand_ros2_v6_f (opened)
  - allegro_hand_ros2_v6_v, allegro_hand_ros2_v4, allegro_hand_model_v4 (URDF model files for V4), allegro_hand_linux_v4 and others: see the org listing (opened; 12 of 20 repositories were shown). https://github.com/Wonikrobotics-git (opened)
  - MuJoCo Menagerie holds an Allegro Hand v3 MJCF (BSD-2-Clause, "simplified robot description (MJCF) of the Allegro Hand v3", no tactile): https://github.com/google-deepmind/mujoco_menagerie/tree/main/wonik_allegro (opened).
- **Latest news (date):** 2026-09-07 V6 F launch; 2026-08-28 investment, quoted as printed: "원익로보틱스가 3500억원의 투자를 유치했습니다."; 2026-07-08 MOTIE award for V5 Plus; 2026-01-08 CES 2026 hand (wonikrobotics.com, opened).
- **Relevance:** high. In the Japanese and Korean entries here, the only one with an open ROS 2 driver that reads tactile sensor topics under a permissive licence. Hardware is Allegro V5 or V6, not Dex3.
- **Sources:** https://www.allegrohand.com/ (opened); https://www.wonikrobotics.com/ (opened); https://github.com/Wonikrobotics-git (opened); https://github.com/Wonikrobotics-git/allegro_hand_ros2_v5 (opened); https://github.com/Wonikrobotics-git/allegro_hand_ros2_v6_f (opened); https://github.com/google-deepmind/mujoco_menagerie/tree/main/wonik_allegro (opened).

### 11. ROBOTIS
- **City:** not found on the opened pages.
- **What they really have:** HX5-D20 robot hand, which the GitHub repo robotis_hand describes as a 20-DOF five-finger hand (org listing, opened); robotis.com says "combines precision mechanics and Physical AI" (opened). DYNAMIXEL actuators; AI Sapiens (open-source humanoid platform, Apache-2.0); AI Worker (semi-humanoid for imitation learning, Apache-2.0); cyclo_lab (RL and Sim2Real, Apache-2.0).
- **Open software (opened):**
  - robotis_hand (https://github.com/ROBOTIS-GIT/robotis_hand): "the official ROS 2 packages for the ROBOTIS Hand", Apache-2.0 (named on the page). Packages include robotis_hand_pressure_broadcaster and robotis_hand_teleop. The README does not state tactile sensing. The folder robotis_hand_description/mujoco contains hx5_d20_rev2 and hx5_d20_rev3 models (opened; no sensor description stated).
  - robotis_hand_pressure_broadcaster: its README and topics are not visible in the directory listing; not confirmed whether it reads tactile data.
  - robotis_mujoco_menagerie (https://github.com/ROBOTIS-GIT/robotis_mujoco_menagerie): MuJoCo models for AI Worker (FFW-SH5, FFW-SG2, FFW-BG2), OpenMANIPULATOR-X and -Y, OMX, OP3, TurtleBot3; Apache-2.0 for the repo, each model's files under their own terms (opened).
  - Organisation: 168 repositories, 10 shown; docs and several packages without a licence (https://github.com/ROBOTIS-GIT, opened).
- **Latest news (date):** 2026-11-10 (Digital Chosun Ilbo, RoboWorld); 2026-10-23 (MIT Technology Review KOREA); 2026-10-06 NVIDIA feature of AI Worker; 2026-04-14 ZDNet Korea (all listed on robotis.com, opened).
- **Relevance:** medium. Open Apache-2.0 ROS 2 hand stack and hand-level MJCF models from a Korean vendor. No tactile spec found for HX5-D20, so the touch question stays open.
- **Sources:** https://www.robotis.com/ (opened); https://github.com/ROBOTIS-GIT/robotis_hand (opened); https://github.com/ROBOTIS-GIT/robotis_hand/tree/main/robotis_hand_description/mujoco (opened); https://github.com/ROBOTIS-GIT (opened); https://github.com/ROBOTIS-GIT/robotis_mujoco_menagerie (opened).

### 12. Tesollo
- **City:** not found on the opened page.
- **What they really have:** Robotic hands: DG-5F-M (5-finger anthropomorphic, 20 DOF, 20 kg payload, 1.76 kg), DG-5F-S (20 DOF, 12 kg, 880 g), DG-4F (18 DOF), DG-3F-M (12 DOF), DG-2F (6 DOF), DG-1F (3-DOF vacuum gripper), DG-C (custom). (opened)
- **Technical approach:** "proprietary integrated actuator technology" (page). Joint-level position and current feedback; tactile sensors are not mentioned on the page.
- **Open assets, licence:** SDK and open-source not stated on the page; none found elsewhere.
- **Latest news (date):** not stated on the opened page; founding year 2019 (no day).
- **Relevance:** medium. A 20-DOF five-finger hand from Korea that XELA's uSkin has been integrated with (only seen); a candidate hand, with no touch on its own page.
- **Source:** https://www.tesollo.com/ (opened).

### 13. RLWRLD
- **City:** offices in San Francisco (US HQ), Seoul and Tokyo (opened). Founding city not found.
- **What they really have:** RLDX-1, "a dexterity-first foundation model for robot hands" (blog dated 2026-04-29, opened). RLDX-1.1 (release date not stated). DexBench, a benchmark on NVIDIA Isaac Lab-Arena for humanoid dexterous manipulation (news item listed as 2026-12-22, opened). Blog "From Human Hands to Robot Hands: Turning Skilled Demonstrations into Robot Training Data" (2026-11-09, opened).
- **Technical approach:** Foundation model for robot hands trained on converted human-hand demonstrations; benchmark on Isaac Lab-Arena.
- **Claims:** "true 5-finger manipulation" (claim).
- **Open assets, licence:** licence not stated on the opened pages. The blog index URL returned 404.
- **Dates:** the four news items are all listed as "Dec 22, 2026" on the home page; that date is as shown on the listing and is unverified (one item is about CoRL, which was in November).
- **Relevance:** high. Works on the same problem (dexterous hand policies) and ships a benchmark in Isaac Lab; its licence decides reuse.
- **Source:** https://www.rlwrld.ai/ (opened).

### 14. Aidin Robotics (에이딘로보틱스)
- **City:** not found on the opened pages.
- **What they really have:** ATT tactile sensor, capacitive, for fingertip or palm, "multiple sensing cells" (company blog, opened). The post calls it "advanced capacitive sensing technology" (claim). Three-axis force/torque sensors for ankle and wrist (opened blog). Korean press (opened, news1.kr, updated 2026.09.18) says Aidin's 6-axis force/torque sensors go on robot-hand fingertips and that Aidin is developing a five-finger humanoid robot hand with HD Hyundai Robotics, with mass production of 30,000 sensors a year planned.
- **Investment (opened, news1.kr):** "총 160억 원 규모의 전략투자" from HD Hyundai Robotics (13 billion won) and Samsung Venture Investment (3 billion won), dated "이달 11일" in an article updated 2026.09.18. HD Hyundai Robotics is part of the HD Hyundai group, not Hyundai Motor Group.
- **Specs:** none on the opened blog (cell count, force range, sampling not stated). A retailer listing (Knox Labs) gives a seven-cell array, 30 N normal force and CAN at 100 Hz (only seen).
- **Open assets, licence:** none found. No official website found; the blog is blogspot and its ownership was not verified on an official domain.
- **Latest news (date):** blog post dated November 17, 2025 (opened); Korean press 2026-09-18 (opened).
- **Relevance:** high. Tactile and force sensing for fingertips, the touch layer we want, with a hand under development; specs must come from the company, which we may not contact.
- **Sources:**
  - https://aidinroboticsinc.blogspot.com/2025/11/robotics-tactile-sensor-att-advanced.html (opened)
  - https://www.news1.kr/industry/sb-founded/6290794 (opened)
  - https://www.knoxlabs.com/products/aidin-att-tactile-sensor (only seen)

### 15. ETRI (Electronics and Telecommunications Research Institute)
- **City:** not found on the opened release.
- **What they really have:** An omnidirectional pressure-sensing tactile sensor, "a new tactile sensor technology that can very precisely detect pressure regardless of the direction applied", on a 3D robotic finger; a full hand is planned; cooperation agreement with Wonik Robotics (EurekAlert release, opened).
- **Open assets, licence:** none stated.
- **Latest news (date):** release dated 29-May-2024 (opened). Later items not found.
- **Relevance:** medium. A research-institute tactile sensor with an industrial partner whose hand already has an open ROS 2 driver (see Wonik).
- **Source:** https://www.eurekalert.org/news-releases/1046083 (opened).

### 16. KIMM (Korea Institute of Machinery and Materials), KAIROS humanoid
- **City:** not found on the opened pages.
- **What they really have:** KAIROS humanoid. The KIMM homepage (opened) has no KAIROS, robot hand or tactile news; its dated items are unrelated (display research, notices, job postings). Search snippets only: KIMM develops actuators, a robot hand and tactile sensors; version 0.7 was shown on 2026-09-07; Version 1 is planned for April 2027.
- **Open assets, licence:** none found.
- **Relevance:** low. Hand and touch plans are press statements so far.
- **Sources:** https://www.kimm.re.kr/ (opened, no KAIROS content); https://hellot.net/news/article.html?no=114879 (only seen).

### 17. NAVER LABS
- **City:** not found on the opened page.
- **What they really have:** "ROBOT & PHYSICAL AI" is one of four research areas. Blog items: Rookie2 and FLOW robot services (2026-11-23); Multi-HMR 2 3D human pose model (2026-11-06); ARC Scan (2026-11-13). No hand or dataset named.
- **Open assets, licence:** not stated.
- **Relevance:** low. Possible use of the pose model for video-to-motion; no hand or touch.
- **Source:** https://www.naverlabs.com/ (opened).

### 18. Rainbow Robotics
- **City:** not found on the opened page.
- **What they really have:** Collaborative robots (RBC, RBC-N series), RBY Series "Mobile Humanoid" (RB-Y1), RBM mobile robots, RBQ quadrupeds. No robot hand or tactile product on the site. The company says it "started from the core technology of the humanoid robot HUBO" (opened).
- **Open software:** the GitHub organisation has no public repositories (opened). MuJoCo Menagerie has an RBY1 MJCF model (rainbow_robotics_rby1): README says Apache-2.0; variants with and without gripper; 1.2 and 1.3 versions (opened: https://github.com/google-deepmind/mujoco_menagerie/tree/main/rainbow_robotics_rby1).
- **Latest news (date):** not stated on the opened page (no dates in the news list).
- **Relevance:** low. RB-Y1 is a usable simulation platform for a two-arm mobile base, not a hand.
- **Sources:** https://www.rainbow-robotics.com/ (opened); https://github.com/rainbow-robotics (opened).

### 19. AeiROBOT (에이로봇)
- **City:** not found on the opened page.
- **What they really have:** ALICE M2 (mobile humanoid for factories), ALICE 5 (bipedal humanoid for rough field work), EDIE (companion robot). Self-described in-house actuators, walking control and AI autonomy (opened). No robot hand, dexterous hand or tactile sensing on the page.
- **Latest news (date):** 2026-12-11 field trial of a bipedal humanoid at industrial sites (opened); 2026-10-06 Defense Innovation Company selection (opened).
- **Relevance:** low. Humanoid platform without hands in its public material.
- **Source:** https://www.arobot4all.com/ (opened).

---

## Taiwan

### 20. ITRI (Industrial Technology Research Institute, 工研院)
- **City:** not found on the opened pages.
- **What they really have:** The "AI dexterous palm" (AI靈巧手掌) shown first at TAIROS 2026 (19–22 August 2026): modular, expandable to five fingers and 20 DOF, waterproof and dust-proof, combined with AI training for electronics assembly and medical-goods handling (only seen: CNA, udn, PTS, cio.com.tw). Tactile sensing not stated in any source found.
- **Opened page:** the ITRI news page we opened is dated 2024/08/21 and is about a dual-arm human-like robot for tool assembly. It does not mention a dexterous palm, tactile sensing or degrees of freedom (opened: https://www.itri.org.tw/ListStyle.aspx?DisplayStyle=01_content&SiteID=1&MmmID=1036276263153520257&MGID=113082114033030757). The ITRI homepage (opened) has no hand news.
- **Open assets, licence:** none found.
- **Relevance:** medium. A Taiwanese hand near our DOF count; touch and licence unknown.
- **Sources:** https://cna.com.tw/news/afe/202608190184.aspx (only seen); https://www.cio.com.tw/artificial-hands-assemble-120-hand-tools-ai-robot-tairos-unveiled/ (only seen); https://www.itri.org.tw/ (opened).

### 21. Techman Robot (達明機器人)
- **City:** not found on any opened page.
- **What they really have:** TM Xplore I, a humanoid upper body on a wheeled base powered by NVIDIA Jetson Thor, "high stability and dexterous manipulation capabilities" (company's GTC 2026 announcement, dated 2026-03-18, opened). The page names no DOF, no hand and no tactile sensing. The SCHUNK five-finger hand is named only in a press snippet (only seen: udn). Training with motion-capture demonstrations from j-mex and NVIDIA Isaac GR00T (opened).
- **View on hands (only seen, TechNews 2026-08-19):** COO Huang Shih-chung says multi-finger hands have high DOF but tiny motors and low durability, so dedicated tooling is more practical on the factory line. A useful counter-view.
- **Open assets, licence:** none found.
- **Relevance:** low. Mainly a counter-argument and a GR00T user; no hand or touch data.
- **Sources:** https://www.tm-robot.com/en/company/news/Techman-Robot-at-GTC-2026_Unveils-New-AI-Strategy-and-Humanoid-Robot-TM-Xplore-I (opened); https://technews.tw/2026/08/19/real-sim-real/ (only seen); https://www.tm-robot.com/ (opened, no humanoid content).

---

## Similar approaches and open gap

Code-written, test-repaired robot skills without neural training are US or other-region work, covered by other agents, seen only in search results. Pointers, not entries:
- NVIDIA ASPIRE: writes and refines robot control programs against the execution engine and keeps a skill library (search result, paper not opened): https://research.nvidia.com/labs/gear/aspire/assets/aspire.pdf
- CaP-X / CaP-Agent0: training-free agent with a skill library, claim of results comparable to post-trained VLAs (arXiv 2603.22435, search result): https://arxiv.org/html/2603.22435
- SIMON: a language agent writes humanoid motion programs; a news summary (not the paper) reports 98.4% in simulation and 53/60 on a real robot, claim (search result): https://aiweekly.co/alerts/simon-writes-humanoid-motion-as-code-5360-on-real-robot

What the opened sources show for our topics:

1. **Touch-enabled hand software with an open ROS 2 driver exists in Korea.** Wonik's allegro_hand_ros2_v5 subscribes to a tactile sensor topic under BSD-2-Clause (opened), and the V6 F ROS 2 package is MIT (opened). It is for Allegro V5 or V6 hardware, not Dex3. Whether the V6 F exposes a tactile topic is not stated.
2. **Hand-level MuJoCo models exist, but none with open tactile.** MuJoCo Menagerie has Allegro v3 (BSD-2, no tactile) and RBY1 (Apache-2.0); ROBOTIS publishes hx5_d20 models (rev2, rev3) under the robotis_hand Apache-2.0 repo, with no tactile stated (opened). No open MJCF of a tactile-equipped multi-finger hand from Japan or Korea was found. A tactile-aware MJCF is the gap we could fill.
3. **Tactile-in-policy is being published by Japanese industry.** Panasonic's T-Rex (10 fingertips, VLA; company claims 65% vs 42% without touch) shows the pattern, but no code, data or licence is stated (opened). Telexistence's stated placement sensitivity is a concrete test target (opened).
4. **Large open data exists, but not for hands.** AIRoA's YUBI data (16,151 hours, a handheld two-handed gripper) and the AIRoA-0 code (Apache-2.0) are open; the weights are under Gemma terms; the data cards list no tactile or hand channels (opened). RLWRLD's DexBench is the only Korean hand-focused benchmark seen; its licence is not stated (opened).
5. **Taiwan is so far a supply and component story.** ITRI's dexterous palm is only seen in press; Techman's own page names no hand; no open tactile sensor or model from Taiwan was found.

Not searched: Dex3 (Unitree's hand), which is the target hardware. It is outside this agent's remit.

## Could not find or open

| Item | What happened |
|---|---|
| Hyundai Motor Group (Atlas hands, Robot Hand Research Lab) | Opened the CES 2026 release: "human-scale hands with tactile sensing" (company claim), no finger count. Atlas is Boston Dynamics (USA agent scope). Not counted as an entry. The Robot Hand Research Lab (December 2026) is only seen in search results. |
| HD Hyundai Robotics | Not Hyundai Motor Group. Five-finger humanoid hand with Aidin (opened via news1.kr, see Aidin entry). Not counted separately. |
| Samsung (Hand Lab, HR humanoid, CES 2027) | news.samsung.com timed out; only press reports (Korea Times, Assembly Magazine). Not counted. |
| Kawasaki Robotics (Kaleido 9) | kawasakirobotics.com blog and asia-oceania blog returned 403; kaleido.kawasaki.com did not resolve. Only search snippets (5 fingers per hand, roadmap 2030 and 2040). Not counted. |
| Sony | Press page returned 404; robotics newsroom 403. Only a US patent application for a robot hand with an opposable thumb (search result, August 2026). Not counted. |
| FANUC | Opened product page: no humanoid, dexterous hand or tactile product; only the mGrip soft gripper. Not counted. |
| Yaskawa | Opened the Jul 13, 2026 SoftBank/Yaskawa release: no tactile or hand. Not counted. |
| SoftBank Robotics | softbank.jp robotics page returned 404; SoftBank Corp. pages (search) show no hand or touch. Not counted. |
| Toyota Frontier Research Center | Opened global.toyota page: projects ELEY, Mascot Robots, CUE, T-HR3, HSR, POTARO, Welwalk; no hand, gripper or tactile project named. Not counted. TRI is US-based (other agents). |
| GITAI | gitai.tech (opened) describes a U.S. defense space company; gitai.co.jp did not resolve. Not counted; space work, low relevance. |
| Holiday Robotics (FRIDAY) | holidayrobotics.com did not resolve; the domain named by directories was not opened. Directories claim about 20 DOF per hand with tactile and force sensing; prices and funding conflict across sources. Not counted. |
| Chelic (Taiwan, 氣立) | Only 2025 search results on a bionic hand sample. Own site not opened. Not counted. |
| Tokyo Robotics | No hand product found; only a directory entry that Yaskawa acquired it. Not counted. |
| AIRoA dataset terms (airoa-dataset-terms-d01) | Named on the card; the terms text was not opened. Needed before reuse. |
| Wonik GitHub organisation | 12 of 20 repositories shown on the opened listing; the rest not visible. |
| Academic hands (Univ. of Tokyo five-finger hand with 190 tactile sensors; Hokkaido Univ. JST Moonshot goal 3; RIKEN-Honda project) | Academic, other agents' scope. Seen only in search results or the Tokyo Metropolitan article. |
