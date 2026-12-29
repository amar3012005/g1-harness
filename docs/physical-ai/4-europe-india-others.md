# Physical AI and robotics companies: Europe, India, Canada, Israel, Singapore, Middle East

Status: first pass complete, 25 December 2026. 25 entries: 24 opened on the company's own site or repo (Genesis AI only as a waitlist page; its facts are search-only), 1 only seen in search results (Generative Bionics). Items marked "only seen in search results" were not opened. Numbers, dates and funding not stated on a page are written "not found". Performance numbers are the company's own claims.

## Five findings that matter most for us

1. Sharpa (Singapore/Shanghai): tactile multi-finger hand line (Wave W02, 21 DoF, full-hand tactile) and a three-rate vision-touch-language model whose 100 Hz layer runs on touch. Closest hardware and control-layer match to our touch work. Closed; site https://www.sharpa.com (entry 14).
2. Tacta Systems: glove-based skill capture from touch and force data, then a model that runs on the hand. Same idea as our skill-saving loop. Closed, US HQ per site; https://www.tactasystems.com (entry 25).
3. mimic robotics: a tendon-driven hand (16 DoF per its own description) learned from human video and glove data. Direct comparison for our video-to-skill path. https://www.mimicrobotics.com (entry 6).
4. Hugging Face LeRobot: Apache-2.0 library that lists the Unitree G1 as supported, with datasets and policies. Most reusable open base we found. https://huggingface.co/lerobot and licence https://github.com/huggingface/lerobot/blob/main/LICENSE (entry 11).
5. Genesis AI: a wearable sensor glove for hand data from more than 100 workers, and a model for dexterous manipulation (search results only, no primary page reached). Check before any use. https://techcrunch.com/2026/11/17/genesis-ai-raises-500-million-to-deploy-electric-glove-wearing-robots/ (entry 23).

Open gap noticed: none of the hand companies publishes an open tactile dataset or skill format we could reuse; a saved-skill, sim-tested layer for G1 Dex3 with touch is not in this set.

Relevance key: high / medium / low, with one sentence of reason for our project (open-source harness: coding agents write, test and repair Unitree G1 skills, one agent per body part, touch sensing, saved skill versions, no neural-network training; interest in hands, grasping, touch and robot agent software).

---

## Entries

### 1. Shadow Robot Company (UK)
- City: London, UK (from the press-release dateline on the site; HQ not stated on the page). Status: opened.
- What they have: Dexterous Hand Series ("the world's most dexterous humanoid robot hands", company wording); DEX-EE series incl. DEX-EE Chiral; Shadow Glove teleoperation; tactile sensing (BioTac SP referenced in a caption); "High sensitivity optical touch sensors" on DEX-EE. Robots are built to order.
- Approach: hardware-first dexterous hands, teleoperation via glove, research focus on AI/ML and mobile manipulation.
- Open items: not found.
- Latest news: "Are Robots Taking Jobs?" blog, 17 Nov 2026. A Fraunhofer IFF item is dated 14 Oct 2026 in the list but its dateline reads "Oct. 20, 2027": inconsistent, not resolved.
- Relevance: HIGH. Dexterous hands with touch sensing are the closest hardware match to our Dex3 interest; no licence to reuse.
- Sources: https://www.shadowrobot.com (opened)

### 2. Pollen Robotics (France, location not found on the page)
- Status: opened.
- What they have: Reachy Mini, Microduck (25 cm biped, 15 motors), Reachy 2. No hand or gripper product found; Microduck "grasps with its beak".
- Approach: open-source robots and SDKs; docs on Hugging Face and docs.pollen-robotics.com.
- Open items: footer says "Open source under Apache 2.0"; Reachy Mini licence file at https://github.com/pollen-robotics/reachy_mini/blob/main/LICENSE (linked from the site, not opened). GitHub org: https://github.com/pollen-robotics
- Latest news: not found (blog has no dates).
- Relevance: MEDIUM. Apache-2.0 robot SDK that LeRobot supports; reusable software pattern, but no hand.
- Sources: https://www.pollen-robotics.com (opened)

### 3. Neura Robotics (Germany, location not found on the page)
- Status: opened.
- What they have: MAiRA, LARA, MAV, MiPA, 4NE1 (Gen 4 humanoid, cognitive), 4NE1 Mini, a quadruped explorer, NEURA OmniSensor. Gen 4 hands "grip more accurately" (no model name).
- Approach (company wording): NEURON AI, "multimodal Physical AI foundation model"; Neuraverse platform and ecosystem; "central brain that sees, hears and feels".
- Open items: not found.
- Latest news: not found (no news section; Gen 4 launch at NEURA Gym opening, undated).
- Relevance: LOW-MEDIUM. Closed commercial stack; useful only as a competitor reference for "feel" claims, which are unverified.
- Sources: https://neura-robotics.com (opened)

### 4. Agile Robots SE (Germany, Munich per the company's own description)
- Status: opened.
- What they have: Thor humanoid series; Diana 7 arm; Agile Hand (no gripper listed); AgileCore software; AMR/AGV mobile robots; a "Physical AI" section.
- Approach (company wording): "combining artificial intelligence and robotics".
- Open items: not found.
- Latest news: dated 10.11.2026 on the site: Series F, "raises $500 million ... at $8.5 billion valuation" (company headline, not checked against a second source).
- Relevance: MEDIUM. A hand exists, but no open software or data we could reuse.
- Sources: https://www.agile-robots.com (opened)

### 5. Sanctuary AI (Canada; country hinted on the site, city not found)
- Status: opened.
- What they have: Phoenix humanoid mentioned only in general terms ("path to humanoids"); proprietary hydraulic hand, described as "in development" (company claim: "world's first industrial-grade robotic hand"); new-generation tactile sensors (no specs); Carbon software not found by name.
- Approach: physical AI policies on existing robotic hardware; NVIDIA Isaac Lab for dexterous learning; zero-shot in-hand manipulation mentioned in headlines.
- Claims (company): "99.5%+ success rate" for its policies. Not verified.
- Open items: not found.
- Latest news: "TIGER: Task-Space Imitation Guidance for Efficient Reinforcement Learning" listed first, date not found on the page.
- Relevance: HIGH. Hydraulic dexterous hand with tactile and in-hand learning is in our area; no open release found.
- Sources: https://www.sanctuary.ai (opened)

### 6. mimic robotics (Europe; location not found on the page)
- Status: opened.
- What they have: mimic hand M1 (tendon-driven, 16 DoF per the mimic-one description), mimic wearable U1, robot stations with one or two arms; models mimic-video (video-action model), FLUX-mimic (with Black Forest Labs), mimic-one (diffusion control for the hand), LAD (cross-embodiment diffusion).
- Approach (company wording): video-action models on pretrained video backbones; diffusion control trained on glove and VR teleoperation; learning manipulation priors from egocentric human hand video (MAPLE, with ETH Zurich and Microsoft Research); unified latent action space.
- Claims (company, not verified): mimic-one up to 93.3% task success including unseen tasks; LAD up to ~25% lift.
- Tactile: not found. Datasets: not found. Open items: project pages at mimic-video.github.io and mimicrobotics.github.io linked; no licence stated on the page.
- Latest news: blog "Video-Action Models for Data-Efficient Industrial Manipulation", 23 Sep 2026. Banner says mimic joins Black Forest Labs (undated).
- Relevance: HIGH. Learns a tendon hand from human video and glove data: directly comparable to our video-to-skill path. Check the project GitHub pages for code before any reuse.
- Sources: https://www.mimicrobotics.com (opened)

### 7. Flexion Robotics AG (Switzerland; Zurich, with a San Francisco office per the site)
- Status: opened.
- What they have: no named robot; models "Flexion" (single foundation model) and "Reflect" (reasoning plus whole-body movement) for humanoids, wheeled bases and arms.
- Approach: command, motion and control in one model, trained in simulation with reinforcement learning (site wording).
- Claim (company): "deployable at scale across all robot morphologies". No benchmark on the page.
- Open items: not found. Datasets: not found.
- Latest news: "FUSE: A New Post-Training Paradigm for Robot Learning Research", 3 Dec 2026.
- Relevance: MEDIUM. Sim-trained whole-body RL with one model is a rival design to our part-per-agent split; useful as a contrast, not as reusable code.
- Sources: https://www.flexion.ai (opened)

### 8. ANYbotics (Switzerland; Zurich HQ per the site)
- Status: opened.
- What they have: ANYmal quadruped inspection robot, ANYmal X (new, no specs), ANYbotics Shift operations platform (mission planning, findings to work orders). No manipulation product found.
- Claims (company): over 120,000 inspections analysed per month; over 1,000 assets monitored.
- Open items: not found. Latest news: "ANYbotics Launches ANYmal X", date not found.
- Relevance: LOW. Inspection quadruped; no hands or skill-learning output for us.
- Sources: https://www.anybotics.com (opened)

### 9. Sereact GmbH (Germany per the legal form; city not found)
- Status: opened.
- What they have: Dual-Arm (returns sorting), Semi-Humanoid (picking, sorting, packing), Single-Arm picker; Cortex v2.6 model described as "VLAM (Vision Language Action Model)"; a "patented gripper".
- Approach (company wording): a single model for any robot and task, matching product titles and descriptions to image regions; zero-shot grasping of unseen objects.
- Claims (company): over 300 deployments; pick success above 99%; "2B+" production picks; 300 to 450+ UPH typical.
- Open items: not found.
- Latest news: "$116M Series B, led by Headline", date not found.
- Relevance: MEDIUM. Grasping of unseen objects from production data is relevant to our grasp part; closed warehouse stack.
- Sources: https://www.sereact.ai (opened)

### 10. PAL Robotics (Spain, Barcelona per the site address)
- Status: opened.
- What they have: TIAGo Pro, LEMNI 7-DoF arm, KANGAROO biped, TALOS humanoid, TIAGo base variants, StockBot, ARI, REEM-C (legacy).
- Software: "Native ROS 2 Architecture", "open source ecosystem", "high-fidelity simulation". No product name or repository found on the page.
- Open items: not found (no GitHub link on the page).
- Latest news: none dated. Upcoming: CES 2027 (6 Jan 2027) and NRF 2027 (10 Jan 2027), both from the site.
- Relevance: MEDIUM. ROS 2 platforms with a simulator; useful if our harness ever needs a ROS 2 bridge. No hand work.
- Sources: https://pal-robotics.com (opened)

### 11. Hugging Face, LeRobot library (organisation location not found on the page)
- Status: opened (the LeRobot organisation page).
- What they have: `lerobot` library ("teaching robots by example"); LeLab GUI (SO-101); community plugins for hands and tactile sensors (generic, no hand named); supported robots include SO-101, LeKiwi, Koch v1.1, Reachy 2, Unitree G1 ("and more"); a Unitree G1 MuJoCo simulator Space; 196 datasets and 88 policies listed (examples: lerobot/droid_1.0.1, lerobot/smolvla_libero, lerobot/act_aloha_sim_transfer_cube_human).
- Approach: imitation learning and VLA policies; data collection GUI.
- Open items: code at https://github.com/huggingface/lerobot. Licence: Apache License 2.0, read from https://github.com/huggingface/lerobot/blob/main/LICENSE (opened); the file also contains MIT and Apache notices for code lerobot derives from other projects.
- Latest news: most recent dated item "lerobot/MolmoAct2-LeRobot", Nov 22 (no year on the page).
- Relevance: HIGH. Already supports the Unitree G1 and has open datasets and policies; the main public place where our harness could plug in.
- Sources: https://huggingface.co/lerobot (opened)

### 12. Addverb Technologies (India, registered address Noida, Uttar Pradesh)
- Status: opened.
- What they have: AMRs, autonomous forklift, multi-carton picking robot, robotic sorter, ASRS, WMS/WES/WCS/FMS software. Offices in Irvine, Zoetermeer, Dubai and Carlton South per the site. A humanoid and a quadruped appear only in a photo caption ("elixis humanoid", "trakr quadruped"); no product page found.
- Claims (company): 350+ clients; 500+ warehouses; 4,500+ robots deployed.
- Open items: not found (proprietary EULA only). Latest news: CEO interview, no date shown: not found.
- Relevance: LOW. Warehouse logistics; humanoid details not found.
- Sources: https://addverb.com (opened)

### 13. CynLr (India; city and country not found on the page)
- Status: opened.
- What they have: CyRo dual-arm vision system for unknown objects; CyNoid (three 7-axis arms on a mobile base); Mantroid (listed "Coming Soon"); CLX1 vision stack; grippers not found.
- Approach (company wording): one camera for motion, depth and colour; "optical convergence" depth; grasps unknown objects "without pre-training" and learns each object after picking it up.
- Claims (company, not verified): 10x faster depth than stereoscopy at 3x resolution; works with mirror-like parts.
- Open items: not found. Latest news: not found (video "CyRo at automatica 2025" undated).
- Relevance: MEDIUM. Grasping unknown objects with no pre-training and learning on contact is a direct gap idea for our hand part; claims unverified.
- Sources: https://www.cynlr.com (opened)

### 14. Sharpa (Singapore global business HQ; the site also gives Shanghai as headquarters)
- Status: opened (www.sharpa.com). Search results agree on a Singapore global HQ, manufacturing R&D in Shanghai, operations in Mountain View (search result, not opened).
- Location conflict: the site says "Headquarters: Shanghai" and lists "Sharpa Pte Ltd" with a Singapore global business HQ. Not resolved.
- What they have: Wave hand line: W01 (tactile dexterous hand, no specs on the page), W02 (compact, full-hand tactile sensing, 21 DoF); D01 (Droid: Wave hand, 7-DoF arms, whole-body tactile skin, teleoperation); AE01 (data glove with haptic feedback, 22 DoF). The search result says the SharpaWave hand went into mass production in Dec 2025 (search result only; not opened).
- Approach: CraftNet, a proprietary vision-touch-language-action model with three layers (VLM about 1 Hz; motion about 10 Hz; interaction about 100 Hz using tactile feedback). Egocentric human data via partners is mentioned.
- Claims (company): D01 repeatability 0.2 mm; W02 IP54; AE01 256 haptic levels per fingertip. Not verified.
- Open items: developer docs linked, contents not shown. Datasets and open-source: not found.
- Latest news: "Sharpa Brings Dexterous, Tactile Manipulation to the NVIDIA Isaac GR00T Reference Humanoid Robot", 1 Jun 2026 (from the site).
- Relevance: HIGH. Tactile multi-finger hands with a touch-first control layer are the closest match to our touch and hand goals; no open release found, so it is a reference design only.
- Sources: https://www.sharpa.com (opened); search results: https://www.edb.gov.sg/en/news-and-insights/insights/bringing-dexterous-robots-to-the-world-sharpas-founder-on-why-singapore-is-the-launchpad-for-the-future-of-embodied-ai.html (only seen in search results)

### 15. Kinova (Canada; Boisbriand, Quebec per search; the site says "Crafted in Canada")
- Status: opened (www.kinovarobotics.com). Address from search result only.
- What they have: Gen3, Gen3 Lite, Link 6 and Jaco arms, and custom robots. Grippers: not found on the site. A Gen3 Ultra with a three-finger gripper is from a search result only, not on the site. No dexterous hand found.
- Approach: controlled arm robotics; resources on physical AI, haptics, teleoperation and imitation learning.
- Open items: ROS 2 integration articles and a ROS cheat sheet for Gen3, Gen3 Lite and Link 6. No SDK licence stated.
- Claims (company): "Real-Time Motion Intelligence: Cutting Robot Trajectory Time by 34%, Without a GPU" (company claim, no method on the page).
- Latest news: dates not shown; the first "must read" item is "Physical AI in Practice: Haptics, Teleoperation and Imitation Learning Working Together" (undated).
- Relevance: MEDIUM. Arms with a ROS 2 path and teleoperation/haptics material; not a hand, but a possible arm for a bench test.
- Sources: https://www.kinovarobotics.com (opened)

### 16. Mentee Robotics / Mentee by Mobileye (Israel; HQ conflicting in search results)
- Status: opened (menteebot.com). Location and news not on the site.
- What they have: MenteeBot ("Personalized AI-based Robot You Can Mentor"). Hands: not found. AI and software: not found.
- Location: search results give Herzliya (Craft, Crunchbase, The Robot Report) or Tel Aviv (StartupHub). Search results only.
- Approach: not found on the site. Search results describe a bipedal humanoid and a 2025 move toward serial production (search results only).
- Latest news: not found on the site (the News link lists nothing).
- Relevance: LOW-MEDIUM. Israeli humanoid under Mobileye; no hand or open software found.
- Sources: https://menteebot.com (opened); search: https://en.globes.co.il/en/article-1001508274 (only seen in search results)

### 17. Wandercraft (France; Paris not confirmed by the page)
- Status: opened at https://www.wandercraft.eu/calvin (the earlier wandercraft.com domain failed TLS; the .eu domain was found in search).
- What they have: Calvin-40 industrial humanoid (heavy lifting, repetitive work, material flow); Eve, Indego (personal exoskeletons); Atalante X and EksoNR (rehab exoskeletons). Veo: not found. Hands: not found.
- Approach (company claims): high-torque motors, full-body control that adapts to load, AI-based 3D sensing and vision, certifiable safety near people, adaptive balance. Mentions acquiring Ekso Bionics.
- Claims: repetitive workflows up to 3 times more cost efficient; target failure rate below 1 in 1,000; first series delivery expected H1 2027. Not verified.
- Open items: not found.
- Latest news: "Wandercraft acquires Ekso Bionics" (undated on the page). Search result: a September 2026 release on 12 Calvin-40 customers (search only).
- Relevance: LOW. Walking-stability and safety certification are interesting, but the stack is closed and not in our hand/skill scope.
- Sources: https://www.wandercraft.eu/calvin (opened); https://en.wandercraft.eu/calvin-40 (search only)

### 18. Humanoid (UK; SKL Robotics Ltd, London per search results)
- Status: opened at https://thehumanoid.ai (the earlier humanoid.com domain failed DNS; humanoid.ai is a domain-sale page and was not the company).
- What they have: HMND 01 Alpha (wheeled and bipedal variants, early access per the site); KinetIQ ("proprietary four-layer AI stack built on NVIDIA compute"); KinetIQ Ascend (learning from trial and error on industrial tasks). Hands: not found.
- Claims (company): 15 kg payload; about 4 hours runtime; 29 DoF excluding end effectors. A press item (The Robot Report, 5 Jul 2026, per the site) reports RL that "approaches human-level dexterity" (company claim).
- Open items: not found.
- Latest news on the site: a Reuters item dated 23 Dec 2026, about Europe's factory know-how in the AI robot race (a press mention, not a company release).
- Relevance: LOW-MEDIUM. Fleet orchestration and trial-and-error RL on real industrial tasks; no hand or open software.
- Sources: https://thehumanoid.ai (opened); search: https://siliconangle.com/2026/07/21/humanoid-raises-152m-1-35b-valuation-bring-human-like-robots-factories/ (only seen in search results; the $152M at $1.35B figure is from that result)

### 19. xSpecies AI (India; Bengaluru per search results; site gives no location)
- Status: opened (www.xspecies.ai).
- What they have: DexteraX five-finger anthropomorphic hand with tactile sensing (force and joint sensing per search results only); HANDY (wheeled humanoid manipulator); HOMIE (planned biped).
- Approach (company wording): embodied intelligence integrating perception, manipulation and mobility. Software: not found by name.
- Claims: no quantitative metrics on the site.
- Open items: GitHub account linked (github.com/xspecies-ai, returned 404 when fetched, so not opened). No named projects or licence.
- Latest news: a Scaler School of Technology cohort item; no date shown: not found.
- Relevance: MEDIUM-HIGH. A five-finger tactile hand from an Indian start-up is a direct peer for our hand part; details are thin and unverified.
- Sources: https://www.xspecies.ai (opened); search: https://www.indiandefensenews.in/2026/09/this-indian-start-up-is-building.html (only seen in search results)

### 20. Perceptyne (India; Hyderabad, from the press release dateline)
- Status: opened (www.perceptyne.com).
- What they have: PR-OMNI semi-humanoid (two 7-DoF arms with multimodal sensing: vision, force, tactile; holonomic base; claims 10 kg payload); PR-Duo and PR-Uno (no specs); PR-PhI ("Physical Intelligence" system with skill modules, visual servo, teleoperation, claw-like gripper); PR-sync (coming soon). Hands: "articulated hands" in image captions only.
- Approach (company wording): modular skill modules, visual servoing, multimodal perception, pre-deployment testing in NVIDIA Isaac Sim (site spells it "ISSAC").
- Claims (company): "From 6 Months to 10 Days"; "Zero Production Downtime"; "human-like dexterity" for PR-OMNI. Not verified.
- Open items: not found.
- Latest news: a New Indian Express interview, dated 11 Dec 2025 from the article URL (search result; the page shows no date).
- Relevance: MEDIUM. Skill modules plus tactile and force data in a deployed-minded stack; closed, and hands are not specified.
- Sources: https://www.perceptyne.com (opened)

### 21. TII, Technology Innovation Institute (UAE)
- Status: opened at https://www.tii.ae/node/3760.
- What they have: experimental humanoid arms (standalone or on a torso) and companion robot dogs (trialled as delivery robots). No named model, hand or dataset found.
- Approach (TII wording): embodied AI, robots that learn from their surroundings; robot dogs preferred on stairs. Safety and ethics goals.
- Open items: not found.
- Latest news: "TII Leads the Charge in Humanoid Robotics to Power the UAE's AI-Driven Future", 25 Jul 2025 (the only dated item; the 2026 in the footer is a copyright year).
- Relevance: LOW. Public research body in the Middle East; a possible academic partner later, but no hand or open data found on the page.
- Sources: https://www.tii.ae/node/3760 (opened)

### 22. CNTXT (Saudi Arabia; part of HUMAIN; not a robot maker)
- Status: opened at https://cntxt.com/ (the cntxt.ai domain redirected there).
- What they have: cloud, Google Cloud services and inSafe industrial safety SaaS. Robots: not found. Physical AI products: not found. Data facilities: the site says services run in Google Cloud's Dammam region, not a CNTXT-owned facility.
- Claims (company): 99.99% availability in an aviation migration; downtime cut 30% for an energy client. Not verified.
- Search result (not opened) describes it as an Abu Dhabi-based company planning robot data facilities: this conflicts with the site, which gives Saudi Arabia. Not resolved.
- Open items: not found. Latest news: "HUMAIN Welcomes CNTXT into Its Full-Stack AI Platform", undated.
- Relevance: LOW. Enterprise cloud and industrial SaaS; no robot work seen on the site.
- Sources: https://cntxt.com/ (opened)

### 23. Genesis AI (location conflicting in search results: France in one, San Carlos, California in another; not resolved)
- Status: site opened at https://www.genesis.ai/, but it is a waitlist page with no product, model, hand or news content. Everything below is "only seen in search results".
- Search results: GENE-26.5, a robot foundation model (May 2026 coverage); a hand sized to a human hand with 20 active DoF (search result says the hand is sourced from another manufacturer; not verified); wearable sensor gloves worn by more than 100 workers to collect training data (company claim as reported); $105M seed and a $500M raise reported by TechCrunch on 17 Nov 2026.
- Relevance: HIGH on paper: human glove data at scale for hands is close to our touch and grasp goals. No primary material was reachable, so every fact needs checking before use.
- Sources: https://www.genesis.ai/ (opened, waitlist only); search: https://techcrunch.com/2026/11/17/genesis-ai-raises-500-million-to-deploy-electric-glove-wearing-robots/ (only seen in search results); https://www.therobotreport.com/genesis-ai-introduces-gene-foundation-model-more-dexterous-manipulation/ (only seen in search results)

### 24. Generative Bionics (Italy; Genoa per search results)
- Status: only seen in search results. https://generativebionics.com redirects to https://gbionics.ai/, which returned HTTP 403 to our fetch.
- Search results: Gene.01 humanoid with full-body sensor skin (touch, proximity, force, temperature), an IIT spin-off founded July 2024, €70M raised December 2025 (search only), and a welding robot with Fincantieri for shipyards. Hands are offered as a customisable option.
- Relevance: MEDIUM. Full-body tactile skin is relevant to our touch-sensing interest, but no hand data or open software was reachable.
- Sources (only seen in search results): https://www.eweek.com/news/generative-bionics-gene-01-humanoid/ ; https://forklog.com/en/generative-bionics-unveils-humanoid-robot-with-full-body-tactile-sensing/

### 25. Tacta Systems (US HQ per the site; Singapore production facility per search results)
- Status: opened at https://www.tactasystems.com (address on the site: Palo Alto, CA). The Singapore facility is only seen in search results (Woodlands, announced 24 Sep 2026, per an EDB result).
- What they have: Tacta Hand (human-scale hand); TactaBot (runs the models on the hand); Tacta Sensor (force, texture, temperature); Tacta Glove (worker wears it during normal work to record touch and force data).
- Approach (company wording): "Tacta Dexterous AI", physical AI models that train on glove-captured touch data and keep learning on the job. No teleoperation or code needed for skill capture (company claim).
- Claims (company, unverified): "human-level sense of touch"; "industrial-grade" reliability. The page cites the Stanford 2026 AI Index: 90% in simulation, 12% in the real world (a third-party statistic quoted by the company). Durability figures: not found.
- Open items: not found. Latest news: not found on the site.
- Relevance: HIGH. Glove-based skill capture with touch data is the same idea as our touch and skill-saving goals; closed and US-led, so a design reference only.
- Sources: https://www.tactasystems.com (opened); search: https://www.edb.gov.sg/en/news-and-insights/tacta-systems-expands-global-manufacturing-footprint-with-new-singapore-facility (only seen in search results)

### Not reached or not opened
- Generative Bionics: gbionics.ai returned 403 (see entry 24).
- Wandercraft: wandercraft.com failed a TLS check; the .eu site was opened instead (entry 17).
- Humanoid: www.humanoid.com failed DNS and humanoid.ai is a domain-sale page; the real site thehumanoid.ai was opened (entry 18).
- Mentee: www.mentee-robotics.com failed DNS; menteebot.com was opened (entry 16).
- xSpecies GitHub (github.com/xspecies-ai) returned 404.
- Genesis AI: the official site is a waitlist; product facts are search-only (entry 23).
- Hyperhands (China, debuted in Dubai) is not a Middle East company; not included.
- Minerva Humanoids: HQ San Francisco per a directory (search only); its UAE tie is an MBZUAI research partnership (search only). Official site not found, so not included as an entry.
- Middle East: two searches found no dexterous-hand start-up headquartered in the UAE or Saudi Arabia. The Middle East entries are therefore TII (research), CNTXT (cloud, not robots), and the Dubai humanoid showroom and Humanoid's Saudi partner QSS AI & Robotics (search only).
- Academic labs (NUS, MBZUAI) were left out by scope.
