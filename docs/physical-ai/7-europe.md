# Physical AI and robotics in Europe without Germany (research pass 2)

Status: 25 December 2026, complete first pass. Germany is skipped (another agent covers it). Builds on `4-europe-india-others.md`; corrections to that file are in the last section.

Labels used on every item:
- **opened** = read on the organisation's own site, repo, paper page or programme page (fetched 25 Dec 2026).
- **only seen in search results** = appeared in a search snippet or secondary press; not opened.
- "not found" = not stated on the page that was opened. No figure, date or sum is filled from memory.
- Performance numbers are the organisation's own claims unless stated otherwise.

Relevance key: HIGH / MEDIUM / LOW with one sentence on why, for our project (open-source harness: coding agents write, test in a simulator and repair Unitree G1 skills; one agent per body part; touch reflexes on the Dex3 hand; saved skill versions; no neural-network training).

---

## Five findings that matter most for us

1. **CTU Prague Interdisciplinary Center for Humanoid Robotics (ICHR)**, opened: names the Unitree G1 as the robot of the first batch that Alza sold in Czechia ("sold out within six weeks", company-page wording). A European G1 user group with a public centre. https://www.ciirc.cvut.cz/en/from-research-to-the-safe-deployment-of-humanoid-robots-in-practice-ciirc-ctu-establishes-a-new-interdisciplinary-center/ (25 Mar 2026).
2. **ETH Zurich ORCA hand**, opened: 17-DoF tendon-driven hand with integrated tactile sensors, design files and software public, with a licence statement that is inconsistent on the page (MIT and CC non-commercial; some files "soon available"). Closest open tactile multi-finger hand to our touch goal, though not Dex3-compatible. https://srl.ethz.ch/orcahand (no dated news on the page).
3. **Pinocchio (BSD-2-Clause) and Crocoddyl (BSD-3-Clause)**, opened on GitHub: rigid-body dynamics with analytical derivatives (Inria, LAAS-CNRS, NYU) and an optimal-control library for multi-contact motion. Permissive, reusable as the physics/control layer for a skill-testing loop. Not checked: whether either loads the G1 model. https://github.com/stack-of-tasks/pinocchio and https://github.com/loco-3d/crocoddyl
4. **Behaviour-tree ROS library (`almc/behavior_trees`, GPL-2.0)**, opened: a ROS behaviour-tree library; a search result links it to KTH authors (Marzinotto, Colledanchise, Ögren), and the owner's identity is not confirmed on the page. Relevant to our saved-skill and coordinator structure. Copyleft licence: check before copying any code into an MIT project. https://github.com/almc/behavior_trees
5. **ARIA Robot Dexterity programme (UK)**, opened: 26 funded projects, including tactile skins (Touchlab GRIT, Cambridge, UCL MagTecSkin), a co-design project (Imperial with Bristol), an EPFL generative-design project and Shadow Robot hardware. A map of who works on dexterity and touch in Europe. Funding stated as £94m on the page; per-project amounts not found. https://www.aria.org.uk/opportunity-spaces/smarter-robot-bodies/robot-dexterity/funded-projects

Open gap, still true: no European group found that publishes a per-finger controller or agent layer for a 3-finger hand with saved, tested skills. The nearest are ORCA's learning stack (see entry 14) and the ARIA projects, neither of which is a skill library.

---

## Entries

### Companies

#### 1. ETH Zurich Soft Robotics Lab: ORCA hand
- City: Zurich, Switzerland (ETH Zurich, Soft Robotics Lab).
- Status: opened (srl.ethz.ch/orcahand; orcahand.com/dashboard opened but page text is empty).
- What they have: ORCA, a 17-DoF tendon-driven anthropomorphic hand (16 in fingers, 1 in wrist) with integrated tactile sensors (sensor type not given on the page). Material cost stated as under 2,000 CHF; assembly in under 8 hours (paper claim).
- Approach: hardware-first research platform for robot learning; the page describes variants with tactile sensing or joint encoders, one software stack (arXiv 2504.04259; search snippet).
- Claims (company or paper, not verified): more than 10,000 continuous cycles (about 20 hours) without hardware failure.
- Open items: design files, control software and assembly instructions described as public on the external dashboard in one section and "soon available" in another. Licence: "permissive MIT and Creative Commons licenses for non-commercial use" (page wording), file-by-file licence not stated. Check the dashboard licence before use.
- Latest news: none dated on the page (footer 2026; citation year 2025).
- Relevance: HIGH. Open 17-DoF tactile tendon hand, the best open tactile multi-finger candidate we found in Europe; not Dex3-compatible, so it is a reference or a bench-test hand, not a drop-in.
- Sources: https://srl.ethz.ch/orcahand (opened); https://www.orcahand.com/dashboard (opened, empty text); https://arxiv.org/abs/2504.04259 (only seen in search results)

#### 2. Pisa/IIT SoftHand (Pisa + Istituto Italiano di Tecnologia; commercial qbhand by qbrobotics)
- City: Pisa, Italy (Centro Piaggio; the location is from the group's name, not from the opened page).
- Status: opened (iit.it SoftHand Pro page). Pisa centre page only seen in search results.
- What they have: Pisa/IIT SoftHand: one motor, 19 DoF of soft synergies (page wording). SoftHand Pro is the prosthetic version. qbhand is the commercial version.
- Approach: adaptive synergies, grasp-first, one actuator.
- Open items: "open hardware project" under the Natural Machine Motion Initiative (page). Licence: not found. Design file links: not found on the page. A low-cost 3D-printed derivative (BRL/Pisa/IIT SoftHand, arXiv 2206.12655) states an intent to open-source its design (search snippet, not opened).
- Latest news: not found on the page (timeline empty; latest dated item is a 2018 paper).
- Relevance: MEDIUM. Single-motor synergy grasping is a useful contrast to per-finger control, but it has no touch sensing and no skill layer.
- Sources: https://www.iit.it/web/robotics-for-a-better-life/softhand_pro (opened); https://arxiv.org/abs/2206.12655 (only seen in search results)

#### 3. Faive hand (ETH Zurich with Max Planck ETH Center for Learning Systems)
- City: Zurich, Switzerland (per search).
- Status: only seen in search results. No primary page reached.
- What they have (search snippet): a biomimetic, tendon-driven, 3D-printable hand driven by servo motors; control learned with reinforcement learning in Isaac Gym with skill transfer shown (snippet wording; not verified).
- Open items: not found (no licence or repository confirmed).
- Latest news: not found.
- Relevance: MEDIUM-HIGH on paper: 3D-printable tendon hand with RL skill transfer; needs a primary source before any use.
- Sources: https://www.3dnatives.com/en/researchers-develop-3d-printed-biomimetic-faive-hand-2108234/ (only seen in search results)

#### 4. EPFL CREATE Lab: Open Parametric Hand (OPH)
- City: Lausanne, Switzerland (EPFL; the city is from the institution, not from the opened page).
- Status: opened (sites.google.com/view/open-parametric-hand/about). Licence and paper facts from search snippets of the EPFL repository and project pages.
- What they have: parametric, 3D-printable tendon hand with 56+ parameters, designed in OpenSCAD; three hand designs (human, two-thumb, aye-aye) in a Science Robotics paper, 14 May 2025 (EPFL Infoscience record; search snippet). A RoboSoft 2025 follow-up explores 60,000 simulated designs (search snippet).
- Approach: morphology as a design variable; low-DoF synergistic actuation.
- Open items: the About page calls it "open-source" with no licence name and no repository link (opened). Search snippet: code under GPLv3, 3D assets under CC BY 4.0 (not verified on the page).
- Tactile: not found.
- Latest news: not found on the page.
- Relevance: MEDIUM. Cheap, printable design space for hands; no touch; it is a morphology and design tool rather than a control stack.
- Sources: https://sites.google.com/view/open-parametric-hand/about (opened); https://infoscience.epfl.ch/entities/publication/ad0430e1-0d8f-4ada-b5f4-98366e7f91d2 (only seen in search results)

#### 5. IIT Genoa: iCub / ergoCub and YARP (Istituto Italiano di Tecnologia)
- City: Genoa, Italy.
- Status: YARP repository opened (github.com/robotology/yarp). iCub skin documentation and ergoCub software repository returned 404 when fetched; their content is only seen in search results.
- What they have (search results): iCub and ergoCub hands with fingertip and palm tactile sensors (palm skin on the iCub skin electronics board; ergoCub fingertips wired to the MMA board from SN001). Tactile data streamed over YARP ports at 50 Hz by default.
- Open items (opened): YARP, the robotics middleware, is mostly BSD-3-Clause, with some optional components under LGPL, GPL and Apache-2.0; the README points to COPYING and LICENSE. Release date: not found (Releases empty). Tactile and skin software licence: GPL/LGPL per search results.
- Latest news: not found.
- Relevance: HIGH for software: YARP is the middleware that iCub, ergoCub and several EU labs use; touch data over ports is a pattern we could mirror. Licence mix must be checked per component.
- Sources: https://github.com/robotology/yarp (opened); https://icub-tech-iit.github.io/documentation/tactile_sensors/software/reading_data (only seen in search results)

#### 6. Generative Bionics (Genoa, Italy; IIT spin-off, July 2024)
- City: Genoa, Italy (search results). The official site gbionics.ai returned HTTP 403 when fetched.
- Status: only seen in search results.
- What they have: Gene.01 humanoid with full-body sensor skin that detects touch, temperature, proximity and force (company description via search). Hands are one of three customisation options. First industrial use case: a welding humanoid for shipyards with Fincantieri (partnership signed Feb 2026, per search).
- Funding: €70 million round closed December 2025, led by CDP Venture Capital (Robot Report headline says $81M). Funding stage is labelled seed in one source and not in another.
- Approach (company claims): distributed tactile and force sensors derived from iCub work; open-source URDF of Gene.01 for simulation (search snippet, not opened).
- Latest news (search only): Gene.01 shown at CES in January 2026 and at AMD Advancing AI 2026; a July 2026 release says the platform was built in six months (company claim). Q4 2026 launch planned (search).
- Relevance: HIGH on paper. Full-body touch skin on a humanoid is our touch-reflex idea at body scale. Verify the URDF licence before any use.
- Sources: https://www.therobotreport.com/from-icub-to-humanoids-generative-bionics-raises-81m/ (only seen in search results; the page itself was not fetched successfully); https://opentalk.iit.it/en/born-from-iit-generative-bionics-raises-e70-million-to-build-a-new-generation-of-intelligent-made-in-italy-humanoid-robots/ (only seen in search results)

#### 7. Touchlab (UK; Scottish per The Register, company site not found)
- City: not found on a page opened (described as Scottish in one press item, search only).
- Status: company site not found. Product details come from the ARIA page, which was opened.
- What they have: TACTO, an adaptable tactile electronic skin designed to sit on a robot fingertip, integrated into the Shadow Hand (ARIA article, opened). Printable nanocomposite materials (ARIA article). A 19-element "Dexterous Fingertip" is mentioned on a Confluence page (search snippet; not verified).
- Funding: GRIT project (Generalisable Robot Intelligence in Tactile scenarios), ARIA Robot Dexterity programme (opened, funded projects page). Amount: not found.
- Latest news: ARIA article dated 30 July 2026 (opened); TACTO integration shown at ICRA in June 2026 (ARIA article).
- Relevance: HIGH for touch: a fingertip tactile skin already on a dexterous hand. Closed; no open release found.
- Sources: https://www.aria.org.uk/insights/giving-robot-hands-a-sense-of-slip (opened); https://www.aria.org.uk/opportunity-spaces/smarter-robot-bodies/robot-dexterity/funded-projects (opened)

#### 8. Enact Intelligence (Zurich; registered entity Eta Robotics AG per one profile)
- City: Zurich, Switzerland.
- Status: only seen in search results. The company site was not reached.
- What they have (press): foundation models for robot touch and force; the company says it senses force and touch through motor actuators rather than dedicated skin sensors (press description of its claim).
- Funding: $30M pre-seed announced 22 October 2026 (several outlets agree); backers redalpine, Notion Capital, firstminute capital (search); valuation not disclosed. The size in euros is given as about €27M (search).
- Team: CEO Manuel Yves Galliker; one profile says he led the controls team for NEO at 1X (search only, not verified).
- Open items: not found.
- Relevance: MEDIUM-HIGH. Touch without a skin is a different route to the same reflex goal; closed, and no results shown on the site.
- Sources: https://thenextweb.com/news/enact-intelligence-30m-pre-seed-robot-touch (only seen in search results); https://www.i-scoop.eu/enact-intelligence/ (only seen in search results)

#### 9. Lute (Warsaw, Poland; offices also in San Mateo, California)
- City: Warsaw, Poland.
- Status: only seen in search results.
- What they have: co-designed elastomer tactile sensors built into a portable data-collection rig; first model Lute-0 takes wrist-camera video, an instruction and touch data to predict the next step (company description via press).
- Funding: founded January 2026; $20M pre-seed and seed, co-led by OTB Ventures and FORWARD.one (press, Nov 2026, roboticsandautomationnews dated 26 Nov 2026).
- Claims: deployments at a large automotive parts distributor and in hospital corridors (company claim; distributor not named).
- Open items: not found.
- Relevance: MEDIUM. Touch-conditioned action prediction, but commercial and closed; useful as a data-first peer.
- Sources: https://roboticsandautomationnews.com/2026/11/26/lute-raises-20-million-to-give-robots-a-sense-of-touch/107756/ (only seen in search results)

#### 10. Clone Robotics (Poland)
- City: not found on the opened site. Polish press (search) places it in Wrocław; not verified.
- Status: opened (clonerobotics.com).
- What the site shows: Clone (bipedal android companion, "Alpha edition"); Clone Hand (described as a step toward Clones); Neoclone "in development". Protoclone is not named on the site. Copyright range 2021 to 2026.
- Claims (search results, press): Protoclone V1 with about 1,000 "myofiber" artificial muscles, over 200 DoF, 500 sensors, hydraulic actuation (press; not on the opened site).
- Latest news on the site (dated): 15 Aug 2024 teleoperated hand (via a third-party article); 15 Jul 2024; 5 Jul 2024; 4 Mar 2023; 17 Jan 2023. Nothing dated 2025 or 2026 on the site.
- Open items: not found (site links to privacy and terms only).
- Relevance: LOW-MEDIUM. A biomimetic hand and muscle approach, but closed, undated on the site, and not a skill stack.
- Sources: https://www.clonerobotics.com/ (opened); https://www.futura-sciences.com/en/this-might-be-the-most-disturbing-humanoid-robot-yet-and-also-the-most-advanced_20361/ (only seen in search results)

#### 11. 1X Technologies (founded in Norway in 2014; headquarters in Palo Alto per press)
- City: Palo Alto, California (press); manufacturing in Norway and Hayward, California (press). The site does not give an HQ.
- Status: opened (1x.tech): NEO home robot, $200 deposit for ordering. News items with dates not found on the page.
- Hand news (search only): a 25-DoF tendon-driven hand with fingertip and surface tactile sensors (pressure, contact location, shear), unveiled 9 July 2026 (press; eWeek, TNW). Company says it builds motors, tendons, electronics, tactile sensors and skins in-house. A target of 10,000 hands in 2026 is reported as a plan, not a result.
- Pricing (press): $20,000 early-adopter price with a $499/month plan (search; company page shows a $200 deposit only).
- Open items: not found. No research or open-source release found on the page.
- Relevance: HIGH on capability (a tactile tendon hand on a humanoid shipping in volume), LOW on openness. Use as a reference only; it is a close design peer to the Dex3 class.
- Sources: https://www.1x.tech/ (opened); https://www.eweek.com/news/1x-neo-humanoid-robot-hands-2026/ (only seen in search results); https://thenextweb.com/news/1x-neo-robot-tendon-driven-hands (only seen in search results)

#### 12. Universal Robots (Odense, Denmark; owned by Teradyne)
- City: Odense, Denmark (UR and MiR joint HQ, per search).
- Status: opened (universal-robots.com physical AI page, Danish).
- What they have: UR AI Trainer for collecting high-resolution robot, force and vision data for imitation learning (company page); AI Accelerator for on-robot inference (company page). Partners named for the physical AI alliance: NVIDIA, Google DeepMind, Microsoft, Siemens (company page). Partners for AI Trainer specifically: not found.
- Open items: no licence stated for AI Trainer; platform described as "open, extensible" with ROS 2 and URCaps (company page).
- Latest news: Gen 7 platform (search: press dated 27 Aug 2026 in one result, September 2026 in a German result; exact date not confirmed). AI Trainer unveiled at GTC 2026 with Scale AI (search).
- Relevance: MEDIUM-LOW. Teleoperation and demonstration data tooling at industrial scale; no hands and not a humanoid.
- Sources: https://www.universal-robots.com/da/produkter/physical-ai/ (opened); https://www.universal-robots.com/de/nachrichten-und-medien/news-center/universal-robots-unveils-gen-7-new-platform-industrial-automation-physical-ai/ (only seen in search results)

#### 13. Enchanted Tools (Paris, France)
- City: Paris (18 rue de la Fontaine au Roi, 75011, per the site).
- Status: opened (enchanted.tools).
- What they have: Mirokaï social robot (healthcare, hospitality, airports); Explorer Suit variant unveiled at VivaTech 2025 (company).
- Hands, tactile, SDK, licence: not found on the site.
- Latest news (dated on site): January 2026 pilot at The Mather, Evanston, Illinois, and at LiveOak Day Care, San Jose; December 2025 APREH partnership; November-December 2025 trial at Lyon-Saint-Exupéry Airport.
- Relevance: LOW. Social service robot with no manipulation or touch-skill detail we could use.
- Sources: https://enchanted.tools/ (opened)

#### 14. Humanoid-skill research platforms: Oxford ORCA learning stack (2026)
- Note: this is a research platform, listed here because it is an open dexterity stack. Affiliations are not on the opened page.
- Status: opened (arXiv abstract page, arXiv 2606.14561, submitted 12 June 2026).
- What it is: "ORCA: A Platform for Open-Source Dexterity Research". Authors: Francesco Capuano, Maximilian Eberlein, Fabrice Bourquin, Clemens Claudio Christoph. Affiliation of Capuano as Oxford is from search only.
- Contents: low-level control, teleoperation and hand retargeting behind one interface, unified with simulation; in-hand reorientation demonstrated with VR teleoperation (page). Tactile sensing: not found. Dataset release: not named.
- Open items: the authors say they open-source the whole stack; no code or hardware licence stated on the page (only CC BY 4.0 for the paper).
- Relevance: MEDIUM-HIGH. Open simulation-plus-control-plus-retargeting stack for dexterity, close to our harness structure; check the code licence before any use.
- Sources: https://arxiv.org/abs/2606.14561 (opened)

### Research groups and open software

#### 15. Inria and LAAS-CNRS: Pinocchio and Crocoddyl
- City: Paris (Inria) and Toulouse (LAAS-CNRS), France. Edinburgh is a co-maintainer of Crocoddyl per search.
- Status: opened (GitHub stack-of-tasks/pinocchio and loco-3d/crocoddyl).
- What they have: Pinocchio, a C++ library with Python bindings for rigid-body dynamics and analytical derivatives (used by Crocoddyl and the Stack-of-Tasks controller framework). Crocoddyl, an optimal-control library for robots under contact sequences; the page names a quadruped gait example and "legged-robotics" as topics; whole-body or humanoid examples: not found on the page.
- Open items: Pinocchio BSD-2-Clause, maintainers Inria, LAAS-CNRS, NYU (page). Crocoddyl BSD-3-Clause (page). Latest release: not found on either page (Releases empty).
- Relevance: HIGH. Permissive, widely used physics and control layer; a candidate for checking balance and contact feasibility in our skill sandbox. G1 model support is not verified here.
- Sources: https://github.com/stack-of-tasks/pinocchio (opened); https://github.com/loco-3d/crocoddyl (opened)

#### 16. Bristol Robotics Laboratory: TacTip and DigiTac tactile sensors
- City: Bristol, UK.
- Status: opened: github.com/nlepora/digitac-design. The TacTip GitHub repo (nlepora/tactip) and softroboticstoolkit.com returned 404 or a certificate error; their content is search-only.
- What they have: DigiTac, a hybrid tactile sensor (a TacTip-style skin on a DIGIT sensor); design files for mounts and tips, a BOM and a fabrication document (page). TacTip is a 3D-printed optical tactile fingertip with internal pins tracked by a camera (search snippet).
- Open items: DigiTac design repo GPL-3.0; firmware and software: not found in that repo; last update: not found (page shows 2 commits).
- Relevance: HIGH for touch. A printable optical fingertip sensor with open files; the GPL-3.0 licence applies to the files; check it before reuse.
- Sources: https://github.com/nlepora/digitac-design (opened); https://www.softroboticstoolkit.com/tactip (failed TLS check; only seen in search results)

#### 17. University of Bristol and Imperial College: co-design of hardware and control (ARIA project)
- City: Bristol and London.
- Status: ARIA funded-projects page opened (project listed); the Imperial Manipulation and Touch Lab open-source page returned 403; its content is search-only.
- What the programme page says: "Democratising Co-Design of Hardware and Control for Robot Dexterity", led by Edward Johns (Imperial) and Nathan Lepora (Bristol), status Active (ARIA list).
- Search-only details: Imperial lab hardware includes D-PALI (in-hand manipulation gripper, about £150 per search) and E-TRoll (3-DoF tactile hand for rolling objects) (search snippets).
- Open items: not found on opened pages; check the Imperial lab's open-source page directly.
- Relevance: MEDIUM. Co-design of hardware and control with open aims; one of the few UK groups that links hand design to learning.
- Sources: https://www.aria.org.uk/opportunity-spaces/smarter-robot-bodies/robot-dexterity/funded-projects (opened); https://www.imperial.ac.uk/a-z-research/manipulation-touch/open-source/ (returned 403; only seen in search results)

#### 18. SDU BioRobotics: fluid-filled soft tactile surface (University of Southern Denmark, Odense)
- City: Odense, Denmark.
- Status: opened (sdu.dk news item, dated 25 June 2026).
- What they have: a touch-sensitive silicone surface with fluid-filled channels; touch displaces the fluid and two external pressure sensors estimate contact position and force. No electronics in the sensing surface. One touch point at a time at present; possible future use in humanoid fingertips (page).
- Paper: Nature Communications, article number s41467-026-72497-3 (linked on the page; paper not opened).
- Open items: code and licence not found.
- Relevance: MEDIUM-HIGH. Electronics-free soft tactile skin is a route to cheap touch on a hand or body; no multi-finger or skill layer yet.
- Sources: https://www.sdu.dk/en/forskning/sdu_biorobotics/ny-featurelist/sdu-forsker-udvikler-beroeringsfoelsom-robothud-uden-elektronik (opened); https://www.nature.com/articles/s41467-026-72497-3 (linked from the page; not opened)

#### 19. Czech Technical University, CIIRC: Interdisciplinary Center for Humanoid Robotics (ICHR)
- City: Prague, Czech Republic.
- Status: opened (ciirc.cvut.cz article, dated 25 March 2026).
- What they have: a new interdisciplinary centre linking humanoid research with safety, applications, public-sector deployment and skills; partners include Alza; uses RICAIP Testbed Prague. The Unitree G1 is named as the model of Alza's first batch, which sold out within six weeks (page wording).
- Open-source: not found on the page.
- Relevance: HIGH for us: a European group with G1 hardware in use and a stated mission for humanoids. Contact is not part of this task; read only.
- Sources: https://www.ciirc.cvut.cz/en/from-research-to-the-safe-deployment-of-humanoid-robots-in-practice-ciirc-ctu-establishes-a-new-interdisciplinary-center/ (opened)

#### 20. KTH: behaviour trees and the `behavior_trees` ROS library
- City: Stockholm, Sweden.
- Status: KTH research page returned 404 when fetched. The GitHub repo is opened: github.com/almc/behavior_trees. The repo owner is the account "almc"; its link to a named KTH researcher is from search only.
- What they have: a "Behavior Trees Library for ROS" (Python, about 21 stars, 9 forks; repo page). Other repos on the account: NAO basic actions, ar_tracker, humanoid_framework (no description).
- Licence: GPL-2.0 (repo page). Last update: not found (40 commits, no date; no releases). ROS version: not found.
- Latest news: a KTH calendar entry lists a talk on creating behaviour trees on 12 March 2026 (search only).
- Relevance: MEDIUM. Behaviour trees are a natural structure for a coordinator that hands over between per-body-part agents; the GPL-2.0 licence needs care for reuse.
- Sources: https://github.com/almc/behavior_trees (opened); https://github.com/almc (opened); https://www.kth.se/en/eecs/research/robotics-perception-and-learning (404 when fetched)

#### 21. UK funder: ARIA Robot Dexterity programme (funding body, not a company)
- City: London (ARIA).
- Status: opened (funded-projects page; article dated 30 July 2026).
- What it funds: 26 listed projects under TA1 "Novel Hardware", including Shadow Robot (UPWARD, Active; OGRES, Active), Touchlab (GRIT), Imperial with Bristol (co-design), EPFL (Josie Hughes, generative design of dexterous manipulators), Cambridge (tactile EIT sensing, Fumiya Iida; force and temperature skins, Tawfique Hasan), UCL (MagTecSkin, Lorenzo Jamone), Bath (soft manipulators), Ocado (closed), and others. Status labels as shown on the page: "Active" or "Closed".
- Amounts: programme £94m on the page; per-project amounts: not found on the page. (Search snippets quote £23.3M for three projects in May 2025 and £11M each for two Shadow projects; not verified.)
- Open calls: a request for proposals with an apply-by date of 16 December 2026 (search snippet) has passed as of 25 December 2026. No 2027 deadline found.
- Relevance: HIGH as a map of groups and as a funder for hand, skin and actuator work; the UK is outside the EU but is in our scope list.
- Sources: https://www.aria.org.uk/opportunity-spaces/smarter-robot-bodies/robot-dexterity/funded-projects (opened); https://www.aria.org.uk/insights/giving-robot-hands-a-sense-of-slip (opened)

### Adjacent entries (lower priority; one line each, status noted)

- **Universal Robots AI Trainer**: in entry 12.
- **THEKER (Barcelona, Spain)**: only seen in search results. Series A of €73M ($85M) announced 11 June 2026, led by CRV (press). Reconfigurable industrial robots, not humanoid; relevance LOW. https://techcrunch.com/2026/06/11/theker-just-raised-85m-to-build-the-factory-robot-that-doesnt-specialize-in-anything/
- **Blogic Holding, Project George (Czech)**: only seen in search results. A European humanoid project that uses third-party hands (WEISS, SCHUNK, OnRobot). Relevance LOW. Source: search snippet only.
- **iono Robotics (Linz, Austria)**: only seen in search results. WORKMATE humanoid, described as Austria's first autonomous humanoid. Hands not mentioned. Relevance LOW.
- **Physical Robotics AS (Finland)**: only seen in search results. Pi Robot, an upper-body workplace manipulator. Relevance LOW.
- **Motion (Belgium)**: only seen in search results. Founded 2026; leases humanoids on subscription and runs five pilots (press). Deployment business; relevance LOW.
- **Lacquey (Delft, Netherlands)**: only seen in search results. Underactuated "careful" hand for food handling, TU Delft spin-out; majority stake bought by FTNON (date not shown in results). Relevance LOW.
- **TU Delft Tactile Machines Lab**: 2026 job post (search) for a postdoc on a new high-resolution tactile sensor for grippers and multi-finger hands. Research only; relevance MEDIUM. Source: search only.
- **euROBIN (EU network of excellence)**: only seen in search results. No 2026 open call found; the 3rd Technology Exchange call ran 20 Nov 2024 to 19 Feb 2025 (search). The project microsite (eurobin-project.fundingbox.com) opened with no call text.

### Not included in the European list (checked, outside scope)
- MIDAS Hand (arXiv 2607.14487, submitted 16 July 2026): open-source anthropomorphic hand with 283 three-axis tactile taxels (abstract opened). Affiliations and the licence of the released design: not found on the opened page, so it is not counted as European. Note for the record.
- Tactilia Robotics (Munich, Schunk spin-off), Neura, Agile Robots, Sereact, Flexoo: German, covered by the other agent.
- Mimic (Swiss) already in the earlier file.

---

## Funding (open or recent calls; official pages and deadlines)

Dates are as found on the opened page or as stated in a search snippet. Today is 25 Dec 2026, so any deadline before this date has passed.

| Call | Open to a robotics startup? | Dates (source) | Status on 25 Dec 2026 |
|---|---|---|---|
| EIC Accelerator, Open (Horizon Europe) | Yes: single start-ups and SMEs established in an EU Member State or Associated Country; any field of technology | Full-proposal batch evaluation 5pm Brussels on 20/01/2027, 17/03/2027, 01/09/2027, 04/11/2027; short proposals any time. 2027 budget €428M (Open) and €150M (Challenges) (opened: https://eic.ec.europa.eu/eic-accelerator_en). 2026 dates: not found on that page; search lists six 2026 cut-offs (7 Jan, 4 Mar, 6 May, 8 Jul, 2 Sep, 4 Nov 2026), not opened | Next full-proposal batch 20 Jan 2027 |
| EIC Pathfinder Challenges 2026 | Yes if the topic fits | Deadline 28 Oct 2026 17:00 CEST; about €96M total (search: EIC news page not opened) | Passed |
| EIC Pathfinder Open 2026 | Yes | Deadline 12 May 2026; indicative €166M (search) | Passed |
| Horizon Europe HORIZON-CL4-2027-04: "Apply AI: AI-Driven Robotics for Industry: Enabling System Integration and Adoption (IA)" | Yes, as an industry-led consortium (single-stage; consortium rules not checked) | Opens 17 Nov 2026, deadline 18 Mar 2027, €18M (search: French NCP listing and an Austrian FFG page; official EU Funding & Tenders topic page did not load) | Open; check the official topic before use |
| Innosuisse Flagship (defence and mobility, joint with armasuisse) | Only in a consortium of at least three research partners with at least two implementation partners (search) | Pre-proposal 27 Oct 2026 12:00 CET; full proposal 4 May 2027 12:00 CET; about CHF 20M (search) | Pre-proposal passed; full proposal deadline 4 May 2027 |
| Innosuisse innovation projects | Yes (any field, startup can apply with a partner) | No fixed deadline found (search) | Rolling |
| ARIA Robot Dexterity (UK) | Yes, research and industry teams | Request for proposals, apply by 16 Dec 2026 (search snippet on the ARIA funded-projects page) | Passed; no 2027 call found |
| Innovate UK Robotics Adoption Hubs and Central Convening Body | UK organisations | Closed 15 Apr 2026 (search); re-run window 10 Jun to 8 Jul 2026 (search) | Closed |
| Dstl Novel Autonomy and Robotics (UK defence) | UK organisations | Stage 1 11 Aug 2026; Stage 2 15 Sep 2026 (search) | Passed |
| euROBIN open calls | Via the project microsite | No 2026 open call found (search; microsite opened with no call text) | Not found |

Not found: 2027 EIC Transition and Pathfinder dates (the next EIC Work Programme was not found); Horizon Europe topic budget and deadline checked on the official Funding & Tenders Portal (the portal page loaded without topic content).

---

## Corrections to 4-europe-india-others.md

- Entry 6 (mimic): the file gives "16 DoF per the mimic-one description". A search snippet on the M1 hand gives 15 active DoF across 21 joints. The two disagree; neither was checked on mimic's own page in this pass, so the file should show both as unresolved.
- Entry 24 (Generative Bionics): the file says "€70M raised December 2025 (search only)". Confirmed by a second search source (led by CDP Venture Capital). The file's "IIT spin-off founded July 2024" is also confirmed by search. The Robot Report's $81M headline is the same round in dollars. The open URDF for Gene.01 (company claim) is new.

---

## Not opened, failed, or conflicting

- gbionics.ai (Generative Bionics): HTTP 403.
- imperial.ac.uk Manipulation and Touch Lab open-source page: HTTP 403.
- Official EU Funding & Tenders topic page for HORIZON-CL4-2027-04: loaded with no topic content.
- EIC Accelerator 2026 and EIC Transition 2027 pages: no dates loaded.
- ffg.at Cluster 4 2027 topic page: HTTP 403.
- softroboticstoolkit.com (TacTip): TLS certificate mismatch.
- github.com/nlepora/tactip: HTTP 404.
- icub-tech-iit.github.io skin documentation: HTTP 404.
- github.com/robotology/ergocub-software: HTTP 404.
- kth.se RPL research page: HTTP 404.
- Faive hand: no primary page reached.
- Enact and Lute: no company site reached (Enact: search only; Lute: search only).
- Touchlab: no company site found in search.
- 1X: the HQ location and any hand technical page were not on the site opened.
- Oversonic Robotics (named in the brief): no company found in search. Not included.
- Edinburgh, Oxford (Robotics Institute) and Imperial release of tactile dexterity code in 2026: not found beyond the Oxford-affiliated ORCA stack entry and the Imperial lab's hardware snippets.
- Dexterous-hand start-ups in Sweden and the Netherlands: no 2026 Swedish start-up found; the Netherlands result is Lacquey (food handling).
- European G1 whole-body control code from a university: not found in search. The NVIDIA, Unitree and BIGAI stacks are not European.
- Performance claims (ORCA, mimic, Enact, Lute, Generative Bionics, 1X, Gene.01, Protoclone): all company or press claims; none verified.
