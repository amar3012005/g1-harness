# Physical AI and robotics companies in China (incl. Hong Kong)

Research date: 2026-12-25. Scope: China and Hong Kong. Other regions are covered by other agents.

## How to read this file
- **opened** = a fetch this session returned that page's content. **only seen in search results** = the URL appeared in search results and was not opened.
- Dates are written only as they appear on an opened page. Where a date came from a search snippet, it says so. Missing items say "not found" or "not stated on page".
- Company performance figures are **claims** unless marked as independently verified (none were).
- Licences are as shown on the opened page. Licence status "not stated on page" means the page did not show one.
- Relevance is for our G1 + Dex3-1 harness: touch sensing, saved skills, simulator, open data, no training.

---

## Unitree (Hangzhou) - priority company

- **City:** Hangzhou (GitHub org page shows "Hangzhou China"; opened).
- **What they have:** Humanoids G1 (29 DoF; xr_teleoperate README also lists a 23 DoF G1), H1, H1-2, H2, H2 Plus, R1. Hands: Dex1-1 gripper, Dex3-1, Dex5-1, Dex5-S. Quadrupeds Go2, B2, As2. Lidar L1 and L2. (opened: https://www.unitree.com/opensource)
- **Dex3-1** (opened: https://unitree.com/Dex3-1): three-finger, 7 DoF; "33 tactile sensors" in total; perception range "10g-2500g"; interface "USB2.0". Feedback listed: sensor pressure value, sensor temperature value, joint temperature, IMU data. Manual link on page (opened; image-only, see below).
- **G1+ (opened https://www.unitree.com/G1pl):** "G1+ Fully Upgraded"; G1+ 25 DoF total; G1+ EDU "25 - 45". No hand named for G1+; G1+ EDU says "different dexterous hands can be added" without naming any. Price "US $15K" for G1+ (tax and shipping excluded, as on page); G1+ EDU "Contact sales". Launch date not stated on page.
- **Dex3 interface (opened raw file https://raw.githubusercontent.com/unitreerobotics/unitree_sdk2/main/example/g1/dex3/g1_dex3_example.cpp):** base names `rt/dex3/left` and `rt/dex3/right`; state topics `rt/dex3/left/state` (or `rt/lf/dex3/left/state` when the user picks L); the command topic is built as `<namespace>/cmd`. Message types `unitree_hg::msg::dds_::HandCmd_` and `unitree_hg::msg::dds_::HandState_`. The example reads only `motor_state()[i].q()`. `press_sensor_state()` is resized to 9 in `main()` and never read, so the SDK example does not use the tactile path. Its sensor count (9) does not match the 33 on the product page; the file does not explain the gap. Tactile field layout: not stated in file. The unitree_sdk2 `idl` folder returned HTTP 404, so the message definitions were not read.
- **Dex3 in simulation (opened https://github.com/unitreerobotics/unitree_sim_isaaclab):** README names Dex1, Dex2-5, Dex3 and LinkerHand O6 with DDS flags (e.g. `--enable_dex3_dds`). Robots listed: H2-D, R1-A7-D, R1-7A, G1-D, G1 29-DoF. Dex5 not named; tactile sensing not stated. Licence not stated on page; last update not stated.
- **Dex3 manual (opened https://marketing.unitree.com/article/en/Dex3-1/User_Manual.html):** page holds 21 image scans with no readable text, so the topic and sensor details could not be checked there.
- **Dex5-1** (opened: https://www.unitree.com/Dex5-1): "20 Degrees of freedom (16 active+4)". The Dex5-1P column has "94 pressure sensors in total", arrays 2x5 palm, 2x3 x5 finger pads, 2x3 x5 fingertips, 2x3 x4 finger roots, range 10g-2500g, USB2.0. The base Dex5-1 column shows "/" for tactile sensing.
- **Dex5-S** (opened: https://www.unitree.com/Dex5-S): "22 DoF per hand"; 620 g; 102x187x26 mm; "Price from $6,350" (currency code not stated); tactile sensing "/" for Dex5-S and "YES" for Dex5-S Pro; launch date not stated on page. Chinese press launch date 2026-09-22 at 39,900 RMB is **only seen in search results**: https://stock.10jqka.com.cn/20260922/c680148646.shtml
- **Approach as stated on opened pages:** SDK2 for low-level control; unitree_mujoco for sim-to-real checking of controllers; RL in IsaacLab (unitree_rl_lab) and MuJoCo (unitree_rl_mjlab, seen on org page only); XR teleoperation (xr_teleoperate); UnifoLM VLA/WMA models and whole-body teleoperation datasets; RobotSkills, where the README says "No data collection or training: just write a skill to add a new task."
- **Open items (all opened on GitHub):**
  - unitree_sdk2, BSD-3-Clause, "Unitree robot sdk version 2." https://github.com/unitreerobotics/unitree_sdk2
  - unitree_mujoco, BSD-3-Clause, "simulator developed based on Unitree sdk2 and mujoco". G1 and H1-2 use the unitree_hg IDL. README: "only supports low-level development, mainly used for sim to real verification of controller". README does not mention hands, Dex3, Dex5 or touch sensing; the only sensor listed is the IMU (G1 only). The unitree_robots/g1 folder (opened; listing marked truncated) holds only g1_23dof.xml, g1_29dof.xml, scene*.xml, g1_joint_index_dds.md, meshes and images, so no hand or touch model file is visible. https://github.com/unitreerobotics/unitree_mujoco
  - xr_teleoperate, Apache-2.0 (raw LICENSE file opened: "Licensed under the Apache License, Version 2.0"). Lists G1 (29 and 23 DoF), H1, H1_2, H2, R1, and hands Dex1-1, Dex3-1, Inspire and BrainCo, each marked "Complete". Tactile feedback not mentioned. Dex3 topic names not given in README. Latest release on page: "v1.6 (2026.7.29)". https://github.com/unitreerobotics/xr_teleoperate
  - unitree_rl_lab, Apache-2.0, "reinforcement learning implementation for Unitree robots, based on IsaacLab". Robots: Go2, H1, G1-29dof. Hands and touch not stated. https://github.com/unitreerobotics/unitree_rl_lab
  - unifolm-decoupled-wbt, Apache-2.0, "teleoperation project for the G1 29-DoF robot". Arms only, 7 DoF per arm. Hands and touch not stated. https://github.com/unitreerobotics/unifolm-decoupled-wbt
  - **unitree_robotskills**, Apache-2.0. About text: "out-of-the-box robot skill framework that lets Unitree robots (G1-D, R1-D, R1-7a) autonomously complete tasks in open, complex physical environments, powered by frontier AI models". README (opened): "a skill consists of a `SKILL.md` and its code tools"; `SKILL.md` is "instructions for the agent", `README.md` is "install, calibration and usage for people". Programming language: not stated on page. Testing: "Tested on real robots: see the video demos and the skill list"; simulation testing not stated. Supported robots: "R1-D, R1-7a, G1-D and more", so the G1 with Dex3 is not named. Versioning or rollback: not stated; tactile or hand sensing: not stated. https://github.com/unitreerobotics/unitree_robotskills
  - unitree_sim_isaaclab ("simulation environment built based on Isaac Lab"), teleimager (multi-camera image server), uni_calib, unitree_ros, r1-7a_sdk, unitree_rl_mjlab: on the org page only, not opened.
  - Org: 61 public repos (opened: https://github.com/unitreerobotics).
- **Datasets and models (opened: https://huggingface.co/unitreerobotics):** 478 datasets on the org; licence not stated on page for any item. Models shown: UnifoLM-WLA-1.0-Base (updated "Sep 28"), UnifoLM-WMA-0-Dual, UnifoLM-WMA-0-Base, UnifoLM-ER-Flow, UnifoLM-ER-1, UnifoLM-VLA-Libero, UnifoLM-VLA-Base, UnifoLM-VLM-Base. Families include G1_WBT_SMPL_Inspire_* and G1_WBT_SMPL_Brainco_* (whole-body teleop with Inspire and BrainCo hands; update labels "14 days ago" and "16 days ago" as shown at crawl time). Also unitree_pingpong_datasets.
- **App store or skill platform: UniStore (宇树应用平台)**, opened 2026-05-07 per a secondary article (https://tech.ifeng.com/c/8svtr3vdURu, opened; Unitree's own page not opened). Sections: 用户广场 (user square), 动作库 (motion library), 数据集 (datasets), 开发者中心 (developer centre). Supports G1, H1, B2, Go2 per the article. Developers can upload models through a channel and an SDK, and the article reports a revenue-share mechanism. Beta from 2025-12 (search summary only: https://www.eweek.com/news/unitree-launches-robot-app-store/). Not verified on Unitree's site.
  - **Other GitHub repos (org search pages opened):** unifolm-wla (Apache-2.0, updated Sep 29, 2026), unifolm-world-model-action (licence "Other", Mar 18, 2026), unifolm-vla (licence not stated, Jan 29, 2026); descriptions not stated. unitree_lerobot: "modification of the LeRobot open-source training framework" for "the dual-arm dexterous hands of Unitree's G1"; hands Dex3, Dex1, Inspire, BrainCo; licence not stated (LICENSE link only); no update date on page. UniArmL1 teleoperation framework, licence "Other", updated Aug 28, 2026. https://github.com/unitreerobotics/unitree_lerobot
  - **HF dataset example (opened https://huggingface.co/datasets/unitreerobotics/G1_WBT_SMPL_Inspire_Wipe_Mirror_With_Pink_Towel):** licence "apache-2.0"; 70 episodes, 30 fps, 4 cameras, 640x480 av1; 4.42 GB; 72,759 rows; G1 with Inspire hand. Description not stated. So at least some Unitree HF datasets are Apache-2.0 (checked for one dataset only).
- **Latest news (opened https://www.unitree.com/news, dates as shown):** 2026-12-09 GD01 named to TIME's Best Inventions of 2026; 2026-08-05 founder on Time cover; 2026-06-01 "Unitree Announces H2 Plus, an NVIDIA Isaac GR00T Reference Humanoid Robot for Academic Research"; 2026-05-31 SFG robots.
- **Shipments (claims, not verified):** ABI Research release dated 2026-12-15 (only seen in search results: https://www.abiresearch.com/press/unitree-ships-11200-bipedal-humanoids-in-2026-setting-early-pace-for-the-physical-ai-market) says about 11,200 bipedal humanoids shipped in the first three quarters of 2026, and that Unitree provided some figures. The 20,000 target for 2026 is reported by SCMP (only seen in search results: https://www.scmp.com/tech/big-tech/article/3343825/kung-fu-somersaults-and-scale-unitree-eyes-20000-robot-output-2026-after-gala).
- **Relevance: HIGH.** G1 + Dex3-1 is our exact hardware. unitree_mujoco has no hand or touch model, so touch must be added on our side. RobotSkills (Apache-2.0) is close to our saved-skill design. Dex5-1P (94 tactile sensors) is the next upgrade path.
- **Not found:** the official developer documentation (https://support.unitree.com/home/zh/developer opened; only the title "宇树科技 文档中心" returned). Dex3-1 manual text (image-only). Tactile field layout in HandState (not in the SDK example). The unitree_sdk2 `idl` path returned 404.
- **Sources opened:** https://github.com/unitreerobotics ; https://github.com/unitreerobotics/unitree_sdk2 ; https://github.com/unitreerobotics/unitree_mujoco ; https://github.com/unitreerobotics/xr_teleoperate ; https://github.com/unitreerobotics/unitree_rl_lab ; https://github.com/unitreerobotics/unifolm-decoupled-wbt ; https://github.com/unitreerobotics/unitree_robotskills ; https://unitree.com/Dex3-1 ; https://www.unitree.com/Dex5-1 ; https://www.unitree.com/Dex5-S ; https://www.unitree.com/opensource ; https://www.unitree.com/news ; https://huggingface.co/unitreerobotics ; https://support.unitree.com/home/zh/developer
- **Sources only seen in search results:** https://www.robotics247.com/article/unitree-releases-new-dex5-1-humanoid-robot-hand/technologies ; https://tools.prnewswire.com/en-us/live/20813/release/20260601EN72140 ; https://stock.10jqka.com.cn/20260922/c680148646.shtml ; https://www.abiresearch.com/press/unitree-ships-11200-bipedal-humanoids-in-2026-setting-early-pace-for-the-physical-ai-market ; https://www.scmp.com/tech/big-tech/article/3343825/kung-fu-somersaults-and-scale-unitree-eyes-20000-robot-output-2026-after-gala

---

## Other companies (22 entries; XPeng has no opened page)

### 1. AgiBot (智元机器人)
- **City:** not stated on page. Copyright line: "AGIBOT Innovation (Shanghai) Technology Co., Ltd." (opened https://www.agibot.com/).
- **What they have:** A3 Ultra, A3, A2 Ultra, X2, X1, G2, G1 MAX, G1, D1 series, C5 robots. Hands: OmniHand Ultra, OmniHand, OmniHand Lite, OmniPicker. Platforms: Genie Studio, Data Service. A headline also names "GO-3 Preview" (no description on page).
- **Approach and open items (opened https://github.com/OpenDriveLab/AgiBot-World):** GO-1 foundation model and GO-1 Air, pretrained on AgiBot World. Dataset AgiBot World Beta: "1,003,672 trajectories (~43.8T)"; Alpha: "92,214 trajectories (~8.5T)". The units of ~43.8T and ~8.5T are not stated. **Licence: CC BY-NC-SA 4.0** (non-commercial).
- **Latest news (opened, dates as written):** 2026-11-06 "Six AGIBOT G2 Robots Complete 1,730 Tasks in 24-Hour Shanghai Convenience Store Trial" (company claim); 2026-10-29 "AGIBOT Unveils GO-3 Preview, Takes Top Spot on Three Embodied AI Benchmarks" (claim); 2026-10-28 Worken metric launch.
- **Relevance: MEDIUM.** Large open robot dataset with a non-commercial licence; hands are sold as products but no tactile spec was found.

### 2. UBTECH (优必选)
- **City:** not stated on page (opened https://www.ubtrobot.com/; footer "©2012-2026 UBTECH ROBOTICS CORP LTD").
- **What they have:** Walker S3, S2, S1, S, C1, C, X; Cruzr Y1, S2; U1 PRO; Panda Robot; Alpha Mini, Alpha 1E; "Walker Tienkung DEX" (education lineup).
- **Approach and open items:** open-source software, SDK and dexterous hand not stated on page. Developer platform named: "Yanshee Developer" (footer link).
- **Latest news:** not stated on page (news items are images without dates).
- **Relevance: LOW.** No tactile or open model found on the opened page.

### 3. Galbot (银河通用)
- **City:** not stated on page (opened https://www.galbot.com/).
- **What they have:** robots ET1, G1, S1 (names only). Models: AstraBrain (银河星脑), AstraBrain-WAM, AstraBrain-WBC, AstraBrain-Dex. Page calls AstraBrain-WBC "全球首个人形机器人通用小脑 GPT 基础模型" (company claim).
- **Hands:** no named hand product. AstraBrain-Dex is described as a dexterous-hand world model.
- **Open items:** none found on the page (open-source, dataset not stated).
- **Latest news (dated as written):** 2026-12-10 "通用具身智能的下一个十年，路在何方"; 2026-12-03 "银河通用发布 RoboPSer…"; 2026-11-09 CES innovation award (headline); 2026-11-03 Poly Development partnership; 2026-10-27 national AI conference talk.
- **Relevance: LOW-MEDIUM.** Whole-body end-to-end model (claim); closed as far as the page shows.

### 4. Fourier (傅利叶)
- **City:** not stated on page. GitHub org location shows "China" (opened https://github.com/FFTAI).
- **What they have:** GRx humanoids (product names inferred from repo names only: GR-series, M2, M4, N1). Hands: not stated on page.
- **Site:** https://www.fourierintelligence.com/ returned HTTP 526; https://www.fftai.com/ returned only its title. Product, news and HQ fields: not found on opened pages.
- **Open items (opened GitHub org, 26 repos; 10 shown):** fourier_aurora_sdk ("SDK repository for Fourier Aurora…", updated Oct 23, 2026); fourier_actuator_sdk (Mar 18, 2026); Wiki-GRx-MJCF ("convert robot urdf file to mjcf", Dec 16, 2026); Wiki-GRx-Deploy (Oct 26, 2026); fourier_lab ("Fourier robot rl training examples based on issaclab framwork", Mar 25, 2026); fourier-lerobot (Feb 12, 2026); fourier-grx-M4 docs (Dec 22, 2026). Licences: not stated on page. Other pinned: teleoperation ("F.A.R.T.S."), fourier-grx-client. Org page also lists Wiki-GRx-Mujoco and Wiki-GRx-Gazebo (no dates).
- **Relevance: MEDIUM.** A URDF-to-MJCF tool and MuJoCo docs are close to our sim workflow. No hand or touch found.

### 5. LimX Dynamics (逐际动力)
- **City:** Shenzhen (address on opened page https://www.limxdynamics.com/, 深圳市南山区; headline mentions "全球总部").
- **What they have:** Luna (full-size interactive humanoid), Oli (full-size general humanoid), TRON 2 and TRON 1 (bipedal). Hands: not stated on page.
- **Approach and open items:** FluxVLA Engine is listed as a "standard VLA engineering base" (open-source not stated on page). Community links to GitHub, Hugging Face and ModelScope exist but were not opened.
- **Latest news (dates as written):** 2026-12-23 magazine cover feature; 2026-11-30 "LIMX DAY 2026"; 2026-11-16 APEC official visit site.
- **Relevance: LOW-MEDIUM.**

### 6. EngineAI (众擎机器人)
- **City:** not stated on page (opened https://www.engineai.com.cn/).
- **What they have:** SE01 ("首款实现拟人步态的通用人形机器人"), T800 (full-size, "不含灵巧手"), PM01 ("轻量级、高动态、全开放具身智能体"), SA01, S2, JS01 quadruped.
- **Open items:** "开源" and "开发文档" sections exist under 开放平台, but no project, licence or SDK is named.
- **Latest news:** not stated on page (no dated items).
- **Relevance: LOW.**

### 7. X Square Robot (自变量机器人)
- **City:** Shenzhen (registered address on opened https://x2robot.com/, 深圳市南山区西丽街道).
- **What they have:** QUANTA X2 (wheeled humanoid, "新一代通用轮式仿人形机器人"), QUANTA X1 PRO, Xsquare Span arm, XCOCOBOT. Hands: five-finger dexterous hand; TwinDEX ("three-finger, nine-DoF dexterous manipulation interface").
- **Models and tools:** WALL-B ("全球首个基于世界统一模型架构的具身智能基础模型", company claim), WALL-A, WALL-OSS-1.0, WALL-SS, WALL-WM, X-Tokenizer, XRZero-G0, XRZero-G1, XR Harness, X2Real (simulation benchmark), WALL-API-1.0.
- **Open items:** the page has an open-source category; WALL-OSS-1.0 appears in it. Licence, repo and dataset not stated on the page.
- **Latest news (dated as written):** 2026-12-03 "具身智能，只能是少数人的玩具吗？"; 2026-11-24 "自变量发布新一代具身基础模型 WALL-OSS-1.0"; 2026-11-16; 2026-11-12 "粤港澳大湾区首个通用具身大模型完成备案".
- **Relevance: MEDIUM.** Teleop interface plus XR Harness and a sim benchmark are relevant to our data path; open status of WALL-OSS not confirmed.

### 8. Spirit AI (千寻智能)
- **City:** not stated on page. Footer lists "Beijing, Hangzhou, Shenzhen" (opened https://www.spirit-ai.com/).
- **What they have:** Moz1 ("全身力控人形机器人" for industry, logistics, commercial and research), Moz2 (no specs), uDAS (data-collection tool). Models: Spirit Foundation Model, Spirit v1.6 (VLA plus world model, claim), Spirit v1.8 and Spirit Claw (names only).
- **Open items:** an "开源研究" section exists but names no project. Licence not stated.
- **Latest news:** "全自主推理夺冠！千寻智能斩获世界人形机器人运动会一金一银", dated "8 月 25 日" (year not on page; footer "© 2026").
- **Relevance: LOW-MEDIUM.**

### 9. Astribot (星尘智能)
- **City:** founded in Shenzhen, end of 2022 (opened https://www.astribot.com/; registered name 星尘智能（深圳）人工智能科技股份有限公司).
- **What they have:** S1 robot. AI section lists Lumo 1, Lumo 2, CoMind, Philia and SmoothRL, but the page does not say what they are.
- **Hands, open items, news:** not stated on page (news section empty).
- **Relevance: LOW.**

### 10. Leju Robotics (乐聚机器人)
- **City:** not stated on page; legal entity "Lejoin Intelligence (ShenZhen) Co., Ltd." (opened https://www.lejurobot.com/).
- **What they have:** KUAVO 4Pro and KUAVO 5 / 5-W. Hands: not stated.
- **Open items:** "OpenLET Community", developer tools and download centre are mentioned; no SDK or licence named.
- **Latest news:** headlines without dates (events cited are MBBF2024 and HDC2024).
- **Relevance: LOW.**

### 11. Galaxea Dynamics - Hong Kong address
- **City:** address on opened https://www.galaxea-dynamics.com/ is Tuen Mun, Hong Kong SAR (legal name GALAXEA HK LIMITED). The page does not state a headquarters city.
- **What they have:** LEMO A1Z (6 DoF arm), LEMO (dual-arm desktop), A1Z COMBO, R1 Series (wheeled dual-arm), Kengo (biped humanoid), NEXO ("next-generation mobile manipulator", WRC 2026), WAM G0.7 (name only). Gripper: G1Z. **No dexterous hand named.**
- **Approach and open items (licence not stated on page for each):** Galaxea Open (Galaxea-Open-World-Dataset on Hugging Face); GalaxeaDP (GitHub); G0.5 (embodied foundation model, "think while acting"); Fast-WAM (world action model).
- **Latest news (dated as written):** 2026-06-01 G0.5 release; 2026-03-25 Fast-WAM; 2026-08-23 WRC 2026 page; 2026-10-29 buying guide.
- **Relevance: MEDIUM.** Open dataset and policy code from an HK-registered address; no hand or touch.

### 12. Sharpa
- **City:** "headquartered in Shanghai" (opened https://www.sharpa.com/). Global business HQ in Singapore; operations in Mountain View, California.
- **What they have:** Wave W02 hand ("ultra-compact and lightweight dexterous hand with full-hand tactile sensing"), **21 DoF**; Wave W01 (DoF and tactile counts not stated); Droid D01 (Wave hand on 7-DoF arms with whole-body tactile e-skin).
- **Approach:** CraftNet VTLA model (headline, 2026-01-19, CES 2026 demos). Tactile counts and sensing range: not stated on page.
- **Open items:** not stated on page.
- **Latest news (dated as written):** 2026-06-01 "Sharpa Brings Dexterous, Tactile Manipulation to the NVIDIA Isaac GR00T Reference Humanoid Robot"; 2026-01-19 "Sharpa Aims to 'Manufacture Time' via Its CraftNet VTLA Model".
- **Relevance: HIGH.** Full-hand tactile dexterous hand at 21 DoF, a direct comparison for Dex3-1 and Dex5. Need the datasheet to get counts.

### 13. Daimon Robotics (戴盟机器人)
- **City:** Shenzhen (address on opened https://dmrobot.com/, 深圳市宝安区). Search-only: HKUST incubated, R&D in Hong Kong and Boston.
- **What they have:** visual-tactile sensors DM-Tac W2, DM-Tac X, DM-Tac F, DM-Tac G, DM-Flux (opened page; numeric specs not stated). Teleoperation data-collection system. Five-finger hand: not stated on page.
- **Open items:** Daimon-Infinity dataset appears on the opened page (no licence or size shown there). Search-only (not opened): released 2026-04-15 with Google DeepMind, Tsinghua and PKU; "10000 小时数据直接开源", first batch on ModelScope (source: a search summary that named no single URL; not opened). Search-only claim: 40,000 sensing units per cm² (company claim; the 2025 announcement).
- **Latest news:** 2026-04-15 Daimon-Infinity (search-only; date from snippet).
- **Relevance: HIGH.** Visual-tactile sensors with open data, the nearest match to our touch-sensing need. Verify the dataset page before using it.

### 14. PaXini (帕西尼)
- **City:** the footer lists "中国·深圳" as the address; other offices Beijing, Shanghai, Tianjin, Wuhan, Suqian (opened https://www.paxini.com/). A search snippet calls it Beijing-based (search-only).
- **What they have:** DexH13 ("多维触觉灵巧手", hand spec numbers not stated on page). Tactile products in the "全身力学套件": PX6AX GEN4, PX3Q, PX6D, PX-FOOTRIX, PX6AX GEN3.
- **Specs (search-only; a distributor and Robotics Center, not PaXini):** GEN3 0-25 N normal, ±10 N tangential, IP65; GEN4 modules 9 to 246 taxels, 0.1 N minimum, 1 mm resolution, 6D at 1200 Hz (IP68 for the Neuron). Claims, not verified against PaXini's own page.
- **Open items:** none found on opened page.
- **Latest news:** not stated on page (news has no dated items).
- **Relevance: HIGH.** Magnetic 6-axis tactile arrays for fingertips and palms. Official datasheet needed.

### 15. Inspire Robots (因时/Inspire)
- **City:** Beijing, Shijingshan district (opened https://www.inspire-robots.com/, "公司总部位于北京石景山").
- **What they have:** RH56BFX, RH56DFX, RH56E2, RH56F2, RH5DG2, RH56H1, EG2-4B, EG2-4C, EG2-5C series. **Tactile specs on the official page: not stated.** Search-only retailer and report figures conflict (RH56E2: 17 resistive or 5 capacitive sensors; RH56H1: 260 points per one retailer, 6 sensors per another; RH56F1: 8 palm sensors at 30 N). Treat these as unverified.
- **Open items:** SDK or open source not stated on page.
- **Latest news (dated as written, URL date 2026-12-02):** 2026-11-24 to 28 expo at 高交会 and SPS 2026; 2026-11-12 医工融合 conference; 2026-11-04 高工金球奖 award.
- **Relevance: HIGH.** Inspire hands are the second option in xr_teleoperate and used with G1. Tactile specs need the official datasheet.

### 16. Linkerbot (LinkerHand)
- **City:** Beijing, Haidian district (opened https://linkerbot.cn/: "北京市海淀区大钟寺东路京仪科技大厦").
- **What they have (opened, official product table):** Linker Hand O6 (6 active + 5 passive; tactile sensing "选配", i.e. optional); L6 (6 active + 5 passive); L20 Lite (10 + 10); O20 (16 fully active); L20 (16 active + 5 passive, i.e. 21 joints; this resolves the 16/20/21 conflict in search results); O30 (20 fully active); L30 Pro (17 active + 4 passive; intro says "22个自由度"). Tactile counts: not stated on page for any model.
- **Approach and open items:** page names a "LinkerSkillStore" skill library and a "灵心造物大模型" model; no licence, repo or SDK is stated on the page.
- **Latest news:** not stated on page (news section has no dated entries).
- **Tactile claim (search-only; company post per a press article):** vision-based fingertip sensing on a "320 x 240" grid with a force-sensitivity figure. Company claim; no independent test (https://runtimewire.com/article/linkerbot-vision-tactile-linkerhand-fingertips , only seen in search results).
- **Partnership (only seen in search results):** PolyU and Linkerbot collaboration, 2026-04-30 (https://www.polyu.edu.hk/rio/news/2026/20260430---polyu-and-linkerbot-collaborate-to-advance-embodied-ai-research/ ).
- **Relevance: HIGH** for low-cost dexterous hands with a skill library; the tactile claims need the official datasheet.
- **Sources opened:** https://linkerbot.cn/ . **Only seen in search results:** the two URLs above.

### 17. XPeng Robotics (小鹏 IRON)
- **City:** not stated. Official product page https://www.xiaopeng.com/iron.html returned HTTP 404; no opened page.
- **What they have (search-only, press reports):** IRON humanoid with a 1:1 dexterous hand, "单手21个自由度和375个触觉传感器" (company-reported, per a press report). An earlier Nov 2025 article gave 22 DoF; the change is unexplained.
- **Timing (search-only):** mass production moved from "end of 2026" (March 2026 statement) to January 2027, with public launch in Q2 2027 per press reports.
- **Open items:** none found.
- **Relevance: LOW-MEDIUM.** A 375-sensor hand claim is worth checking when an official page is available.

### 18. Xiaomi Robotics (小米机器人)
- **City:** not stated. GitHub org https://github.com/XiaomiRobotics opened.
- **What they have:** open-source models and code only, found on GitHub. Hardware: not found on opened pages (xiaomi.com not opened).
- **Open items (all Apache-2.0, as shown on the org page):** Xiaomi-Robotics-U1 ("Controllable Multi-View Generation and Editing for Embodied Intelligence", updated Dec 2, 2026); Xiaomi-Robotics-U0 (Sep 10, 2026); Xiaomi-Robotics-1 ("Code for Xiaomi-Robotics-1", Sep 9, 2026); Xiaomi-Robotics-0 (Aug 3, 2026). Model descriptions beyond U1: not stated.
- **Latest news:** not found on opened pages.
- **Relevance: MEDIUM.** Apache-2.0 robot foundation models. Check contents before relying on them.

### 19. Booster Robotics
- **City:** not stated on page (opened https://www.booster.tech/, redirected from boosterobotics.com).
- **What they have:** Booster 1, T2, K1. Hands: not stated.
- **Platform:** Booster Studio, Booster App, Agent Store, Development Guide (names only; licence not stated).
- **Latest news (dated; image or URL dates):** 2026-07-09 RoboCup 2026 medals (company report); 2026-04-19 half-marathon (1:53, company report); 2026-04-17 "raises nearly $150M" (company statement; funds not named on page); 2026-01-11 "operating cash flow positive, CES sold out".
- **Relevance: LOW-MEDIUM.** An "Agent Store" is a skill-platform idea worth a look.

### 20. BAAI - Beijing Academy of Artificial Intelligence (北京智源)
- **City:** Beijing (name; not stated on page).
- **What they have:** RoboBrain 2.5 (embodied brain model, "Depth in Sight, Time in Mind"); RoboBrain 2.0 (7B and 32B per a search summary only, not opened; 2025 per citation); RoboBrain 1.0.
- **Open items:**
  - RoboBrain 2.5 code: https://github.com/FlagOpen/RoboBrain2.5 (Apache-2.0 per FlagOpen org page). Checkpoints: Hugging Face collection BAAI/robobrain25 (collection link on https://superrobobrain.github.io/, opened; model sizes and licence not stated there).
  - FlagOpen org (opened https://github.com/FlagOpen): RoboCOIN ("Open-Sourced Bimanual Robotic Data Collection", Apache-2.0, updated Dec 25, 2026); HumanCOIN ("12,500-Hour Dataset for Human Intent in Egocentric Manipulation", Apache-2.0, Dec 18, 2026); HumanCOIN-DataManager (Apache-2.0, Dec 25, 2026); RoboDriver ("One Driver. Every Robot.", Apache-2.0, Nov 30, 2026); RoboOS (cross-embodied multi-robot OS, Python, licence not stated on page); Robo-Dopamine (CVPR 2026 reward model, licence not stated).
  - BAAI-Agents org (opened https://github.com/BAAI-Agents): SWITCH benchmark (Jul 3, 2026; licence not stated); RoboNoid (bipedal humanoid, Mar 2, 2026); EmuNoid (Nov 20, 2025); Cradle (MIT, 2024).
- **Latest news:** RoboBrain 2.5 arXiv 2601.14352 (search-only, year 2026 in citation). No dated announcement opened.
- **Relevance: MEDIUM-HIGH.** Open human and bimanual data (HumanCOIN, RoboCOIN) under Apache-2.0; RoboBrain as an open high-level planner. No hands or touch specifically.

### 21. Shanghai AI Lab - Intern Robotics
- **City:** Shanghai (name, not stated on page).
- **What they have:** InternUtopia (simulation platform), InternNav (navigation), InternManip (manipulation), InternSR (spatial reasoning), InternHumanoid (WIP, no link), InternWorldModel (WIP, no link). Opened https://sage-physicalai.github.io/ (docs site, 2025 copyright; redirected from the old InternRobotics github.io page).
- **VLA models (opened https://github.com/InternRobotics/InternVLA-A1; repo now named "SageVLA-A series (formerly InternVLA-A series)"):** checkpoints SageVLA-A2-base, SageVLA-A2-WET-OP, SageVLA-A2-RoboDojo, SageVLA-A2-X2Real-Desktop, SageVLA-A2-X2Real-Mobile. **Licence: CC BY-NC-SA 4.0.** Hardware: ARX-ACONE, ARX-LIFT2, Aloha, X2Real desktop and mobile. Benchmarks: RoboTwin 2.0, RoboDojo, WET-OP Bench. Released datasets: not named on page. The org page (https://github.com/InternRobotics, opened) shows only one repo (internrobotics.github.io, which redirects to the sage site); the InternVLA-A1 repo was opened by its direct URL, which shows the SageVLA name, so the current name is not confirmed against the org listing.
- **InternVLA-A1 paper (search-only):** arXiv 2601.02456 (submitted 2026-01-05). Its claimed gains are the authors' own. InternVLA-A1.5 (July 2026) could not be confirmed.
- **Latest news:** not stated on page.
- **Relevance: MEDIUM.** Open VLA and sim tooling, non-commercial licence. Hands and touch not covered.

### 22. Dexmal
- **City:** not stated (GitHub org https://github.com/Dexmal opened; "11 repositories", 10 shown; DM0 not listed on the page).
- **What they have:** open-source embodied AI tooling only; hardware not found on opened pages.
- **Open items (all opened on the org page):** opendm ("An Open-World Foundation Model for General-Purpose Embodied Intelligence", Apache-2.0, Dec 25, 2026); dexbotic ("Open-Source Vision-Language-Action Toolbox", MIT, Nov 11, 2026); dexbotic-benchmark (MIT, Oct 15, 2026); realtime-vla ("Running VLA at 30Hz frame rate and 480Hz trajectory frequency", MIT, Sep 30, 2026); realtime-vla-flash (Apache-2.0, May 27, 2026); realtime-vla-v2 (MIT, Mar 31, 2026); opendw ("An Open-Source World Model for Action-Conditioned Embodied Intelligence", Apache-2.0, Jul 9, 2026); Auto-Insert (MIT, Dec 15, 2026).
- **Latest news:** not found on opened pages.
- **Relevance: MEDIUM.** Permissive open VLA and world-model toolbox; inference speed work relevant to closed-loop control.

---

## Newer or tactile-focused players (only seen in search results; not counted above)

- **TouchWAM (破晓智能 with 哈尔滨工业大学（深圳）)** - tactile dexterous world action model; open weights, training and inference tools, data conversion tools, and "首批共1106小时的训练数据" (per search snippet, Dec 2026). Licence not stated. Relevance HIGH. Only seen in search results; the item came from a search summary that also listed https://www.ncsti.gov.cn/kjdt/kjrd/rgzn_kjrd/202612/t20261211_268794.html (not opened; mapping to TouchWAM unconfirmed). Verify before use.
- **Baihu VTouch (白虎-VTouch, 国家地方共建人形机器人创新中心 with partner teams)** - visual-tactile multimodal dataset across embodiments; "超过 6 万分钟" of real interaction data; 260+ contact-rich tasks; release date "1 月 27 日" (year not shown in snippet). Relevance HIGH. Only seen in search results: https://damodev.csdn.net/69797cc7a16c6648a98595ff.html
- **Tujian (途见科技) TachinGlove** - flexible tactile capture glove; full-hand tactile dataset said to be open-sourced around 2026-08-23. Relevance MEDIUM-HIGH. Only seen in search results: https://news.qq.com/rain/a/20260823A08S8P00 . Its own site https://www.tujian-tech.com/ could not be resolved.
- **Hong Kong (search-only):** CUHK Hong Kong Embodied AI Lab, established 2026-05-18 (CUHK press and eWeek snippets); HKU partnership with Unitree, Noitom Robotics and BrainCo, formalised 2026-02-28 (HKU press snippet). No Hong Kong start-up that combines a tactile hand with humanoid work was found.

---

## Could not find / could not open
- **Kepler (开普勒):** gotokepler.com returned only the word "KEPLER". No robot, hand, SDK or news fields found.
- **RobotEra (星动纪元):** robotera.com returned only its title; robotera.cn timed out; GitHub org https://github.com/Robotera has no public repos. Official site and product fields not found. Search-only (press reports, no single URL confirmed): STAR1 (2024-08 launch, single-hand 12 active DoF); XHAND1 (direct-drive hand, 12 DoF); XHAND1Pro (21 DoF, 18 distributed tactile sensors).
- **DexRobot:** dexrobot.com did not resolve; dexrobot.cn timed out. Search-only: DexHand021 Pro, 22 DoF (press release 2025-11-25: https://tools.prnewswire.com/en-us/live/20823/release/20251125EN32791 ). Its tactile specs were not found.
- **Linkerbot:** linkerbot-ai.com and linkerbot.com failed; linkerbot.cn opened (section 16). Its tactile claim remains search-only.
- **Fourier official site:** fourierintelligence.com returned HTTP 526; fftai.com returned only a title. Products and hand data are not found beyond the GitHub org.
- **XPeng IRON official page:** HTTP 404.
- **Daimon Robotics:** daimonrobotics.com has a certificate mismatch; dmrobot.com opened. The Daimon-Infinity GitHub guess (OpenDriveLab/Daimon-Infinity) returned HTTP 404; the real dataset location was not opened.
- **TouchWAM and Baihu VTouch:** repos not opened; no official page opened.
- **Tujian:** site does not resolve.
- **Unitree:** developer docs returned only the title; Dex3-1 manual is image-only; no tactile field names in HandState from opened files; no 2026 G1 price beyond the G1+ page.
- **Not found anywhere opened:** a Dex3 hand model in unitree_mujoco; any tactile topic that the SDK example reads; the licence for most Unitree HF datasets; a Sharpa tactile count; an Inspire tactile datasheet; an official Dex3-1 price.
- **Dates and figures not verified:** all shipment and funding figures (Unitree, Booster) are company or press claims.
