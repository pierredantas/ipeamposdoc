# How studies check military plans written by language models: a review of 35 studies

Draft of December 25, 2026. Not frozen. Counts will change when the four database exports and the 17 missing full texts
arrive. Nobody has checked the coding.

## Abstract

**Context.** Commanders and planners are starting to use large language models to draft courses of action, task
allocations, and commands to uncrewed systems. A model can write a plan that reads well and breaks a constraint.
**Objective.** We ask how published studies check a plan that a model writes before anyone uses it, and which kinds of
check used for plans in other fields they have not tried. **Method.** We froze a plan, searched arXiv and OpenAlex for
studies from 2022 to 2026 with no hallucination term, added the military studies of our earlier hallucination map,
screened 329 records on title and abstract, and read the full text of 52 of the 70 records that passed or stayed
unclear. **Results.** 35 studies write a plan or a command with a model. In 13, nothing checks the plan before use. The
others check with a simulation (11), a written rule (11), a second model (7), a person (6), or a formal method (1, a Petri
net). No study writes its rules as a temporal-logic formula or a planning-language model, although doctrinal rules,
action preconditions, and simulators already exist in the studies we read. **Conclusions.** Checks that act on the
plan exist but are ad hoc, and the formal checks that agent-safety work uses are untried for military plans. The counts
rest on one AI coder, abstracts for 25 of the 35 studies, and two searches of six planned.

## 1. Question and scope

A model that writes a military plan can omit a constraint, invent a capability, or order actions so that one blocks the
next. A check that acts on the plan before use can catch such errors. We ask three questions, fixed in `plan.md`:

1. Which kinds of plan do models write in these studies, and with what check?
2. Which kinds of check used for plans in other fields are missing here?
3. What does each missing check need, and do military planning studies already have it?

The scope is operational: courses of action, operation and mission plans, task allocation, and commands to units or
uncrewed systems. Medicine, defense manufacturing, terminology, maintenance, and regulation lookup are out, as are
situation awareness and intelligence analysis unless the output is a plan. A **check** acts on one output before someone
uses it. A score that compares models is not a check. The study reads open literature only and uses no operational
data.

## 2. Method

We froze the plan on December 25, 2026 (`plan.md`, commit `5242307`) before the full search. The search strings are in
`search.md`: a language-model term, a military term, and a planning term, with no hallucination term.

**Search.** arXiv (45 records) and OpenAlex (307 records), run on December 25, 2026, from January 1, 2022. We added 21
military records from our hallucination map, which covers 12,291 studies. Merging by DOI and title left 329 records.
The search reproduced 132 of 133 records of an earlier probe; the one missing is dated 2013. Scopus, Web of Science,
IEEE Xplore, and the ACM Digital Library are planned and not yet run.

**Screening.** Claude screened title and abstract against rules written before the first decision (`screening.md`):
25 included, 45 unclear, 259 excluded. The 21 map records have no abstract here, so Claude decided them from the title
and the map's earlier coding. The session's model identifier changed from `claude-sonnet-5-6` to `claude-sonnet-5-5`
during screening, and decisions were not logged per model.

**Full text.** All 70 included and unclear records went to full-text reading. We obtained and read 52 (14 by direct
download and 38 from the first author's institutional access), including one data sheet. One more, M0082, stays at
abstract level because its publisher's page and the Chinese database that holds it block automated access. Seventeen
unclear records are not read.

**Coding.** For each record we coded whether a model writes a plan, the plan type, and the kind of check on the plan:
none, simulation, written rule, second model, person, or formal method. We read 10 studies in more depth and coded 25
from the abstract plus key passages. 17 of the 52 were dropped on a closer look: 4 reviews or position papers, 9 with
no plan as output (benchmarks, question answering, map queries), 2 with no military framing, 1 without a language model,
and 1 data sheet.

**Comparison.** We compared the check kinds with the 38 studies and the three-level taxonomy of the first author's
review of agent specification, verification, and enforcement (arXiv 2608.14590), and with the map's four military
studies that produce a plan. Claude applied the taxonomy to the military studies; its authors did not.

## 3. Results

### 3.1 Checks on the plan

| Check | Studies of 35 | Of the 22 core studies |
|---|---|---|
| Simulation | 11 | 10 |
| Written rule | 11 | 8 |
| None | 13 | 5 |
| Second model | 7 | 5 |
| Person | 6 | 6 |
| Formal method | 1 | 1 |

A study can use more than one kind: 22 use one, 12 use two, and 1 uses three. Thirteen studies are borderline in scope
(wargame decisions, a cyberattack chain, an intelligence plan, scheduling). Eight of the 13 have no check, against 5
of the 22 core studies. Only one study relies on simulation alone, so a simulator usually sits beside a rule, a model, or
a person.

The checks differ in kind. COA-GPT lets a commander iterate with the model and scores courses of action in a militarized
StarCraft II (M0041). IFPV runs each candidate plan against an opponent with a world model and compares the result
with a rule-based validator (M0011). A second model validates each command of a battlefield orchestration system
against mission policy and telemetry (M0013). A Petri net checks the logic of a kill-chain model before a Monte Carlo
run (M0312). Four wargame studies measure the model's decisions and apply no check to them.

### 3.2 Abstracts against full text

Four military studies of the map produce a plan. Three change code when read in full: M0313 gains a second model and a
simulation, M0311 gains a simulation and a rule, and M0325 turns out to use a person. An earlier probe of 22 abstracts
found no check in 12; the full-text set finds none in 13 of 35. Abstracts undercount checks.

### 3.3 Against the agents review

The review's text contains none of the terms military, battlefield, wargame, or combat, so its 38 studies lie outside
this domain. Mapped to its categories, the military studies use a model as critic or judge (7), rule-based checks
before or during execution (11), and model checking once (1). None uses a temporal-logic specification, a planning-language
validator, theorem proving, static analysis, probabilistic monitoring, or alignment-based enforcement. Simulation (11)
and a person checking the plan (6) have no category in the review's taxonomy.

### 3.4 What the missing checks need

| Missing check | Needs | In the 35 studies |
|---|---|---|
| Temporal-logic monitor | Rules written as formulas | Rules exist as prompts or code: doctrinal rules (M0159), line-of-sight and combat rules (M0083), engagement policies (M0013), a legality mask (M0085). None is a formula. |
| Planning-language validator | A domain model | Action sets with preconditions exist (M0130, M0058, M0085). None is written in a planning language. |
| Model checking beyond one Petri net | An executable model of the plan | Simulators exist: AFSIM (M0313), a tactics simulator (M0011), StarCraft II, a tank simulator. |
| Static analysis, theorem proving | Plans as code or a workflow graph | Plans are mostly text or action lists. The need is not met. |

## 4. Discussion

Three findings carry the report. First, a model's plan often reaches use with no check on it: 13 of 35 studies, and 5 of
22 once borderline cases leave. Second, the checks that exist are tied to one simulator or one rule set, and none is
reused across studies. Third, the stronger checks of agent-safety work, which prove a property of a plan, do not appear
at all. The inputs they need are present. Doctrine, preconditions, and simulators exist in the studies we read, and only
the translation into a checkable form is missing.

We expect the third finding to be the most useful and the least certain. It rests on two searches and 35 studies, and
a formal check could sit in a study whose abstract our strings did not match. We treat the zeros as leads.

The finding on abstracts matters for later work. A count of checks taken from abstracts would have put 55% of studies at
no check. Reading the full text lowers that to 37%.

## 5. Limits

- One AI coder, no human check of screening or coding. The first author should check a sample before any count is
  published.
- Two of six planned searches. Scopus, Web of Science, IEEE Xplore, and the ACM Digital Library are pending.
- 25 of 35 studies coded from the abstract and key passages. M0082 is abstract only. Seventeen unclear records are
  unread.
- 13 studies are borderline in scope. The count of 35 falls to 22 if they leave, below the plan's threshold of 25 for a
  review.
- Claude applied the agents review's taxonomy to a different domain. Its authors should confirm the mapping.
- The screener model changed during screening and decisions were not logged per model.

## 6. Status

The plan is frozen (`plan.md`, December 25, 2026). No amendment has been written. The 25-study threshold in the plan's
stopping rule holds only if the borderline studies count. Before any submission: human check of a sample, the four
database exports, the 17 missing full texts, and a ruling on the borderline scope.

## Appendix: included studies

Bibliographic details come from the search exports and are not verified against DBLP or the publishers. "Core" and
"borderline" refer to scope.

| ID | Title | Year | Plan or output | Check on the plan | Scope |
|---|---|---|---|---|---|
| M0011 | IFPV: An Integrated Multi-Agent Framework for Generative Operational Planning and High-Fidelity Plan Verification | 2026 | operational plan: multi-platform tactical action sequences | simulation;rule | core |
| M0013 | Policy-Aware Edge LLM-RAG Framework for Internet of Battlefield Things Mission Orchestration | 2026 | mission commands for battlefield IoT and drones | model;rule | core |
| M0023 | Red Lines and Grey Zones in the Fog of War: Benchmarking Legal Risk, Moral Harm, and Regional Bias in Large Language Model Military Decision-Making | 2025 | actions in a simulated crisis (targeting) | none | borderline |
| M0027 | Managing Escalation in Off-the-Shelf Large Language Models | 2025 | recommended actions in a wargame | none | borderline |
| M0035 | Measuring Free-Form Decision-Making Inconsistency of Language Models in Military Crisis Simulations | 2024 | free-form decisions in a crisis wargame | none | borderline |
| M0041 | COA-GPT: Generative Pre-trained Transformers for Accelerated Course of Action Development in Military Operations | 2024 | course of action | person;simulation | core |
| M0042 | Self Generated Wargame AI: Double Layer Agent Task Planning Based on Large Language Model | 2023 | task plan and commands in a wargame | simulation;model | core |
| M0046 | Understanding LLM Limitations in Tactical Mission Planning | 2025 | operational plan from the Military Decision-Making Process | person | core |
| M0047 | Large Language Models in Wargaming: Methodology, Application, and Robustness | 2024 | decisions in a commercial wargame | none | borderline |
| M0052 | Adversarial Information Deception Against LLM-Based Military Command and Control Agents | 2026 | course of action from an agent under deceptive intelligence | none | borderline |
| M0057 | Causal Reasoning and Large Language Models for Military Decision-Making: Rethinking the Command Structures in the Era of Generative AI | 2026 | course-of-action decisions in scenarios | none | borderline |
| M0058 | Say’n’Fly: An LLM-Modulo Online Planning Framework to Automate UAV Command and Control | 2025 | UAV mission plan from commands | rule | borderline |
| M0063 | Command-agent: Reconstructing warfare simulation and command decision-making using large language models | 2025 | commands to units in a digital-twin simulation | model;simulation | core |
| M0067 | A framework of large language model commander agent for spatial reasoning in combat simulation | 2026 | point selection and real-time commands in a tank combat simulation | none | borderline |
| M0073 | Integrating Generative AI into Tactical Military Decision-Making | 2025 | course of action for an attack | person | core |
| M0076 | Enhancing military decision-making through simulation-guided post-training of Large Language Models | 2026 | course of action | none | core |
| M0079 | Intelligent Task Planning Method for Drones Based on Multimodal Large Language Models and Open3D Visualization Integration | 2025 | UAV mission plan | simulation | borderline |
| M0082 | Swarm Cooperation Decision‑Making Based on Large Language Models | 2025 | task allocation and continuous spatial decisions for a swarm (COA-LLM) | not read | abstract only |
| M0083 | Multi-Panzer: a LLM-based Multi-agent System for Tank Detachment Combat Simulation | 2026 | tactical commands in a combat simulation | rule;simulation | core |
| M0085 | Distilling Multi-Step Tactical Plans From Large Language Models For Uav-Swarm Sead | 2026 | multi-step tactical plan for a UAV swarm | rule;simulation | core |
| M0093 | Development of an ICP-LLM to support the creation of an Intelligence Collection Plan (ICP) | 2025 | intelligence collection plan | none | borderline |
| M0094 | Adversarial and Cooperation Tasks in Multi- Agent System with Large Language Models | 2024 | strategic plan for combat UAVs | none | core |
| M0096 | Naval Missile Strike Layout: A Hybrid LLM Agent Architecture for Naval Firepower Planning | 2026 | naval firepower plan | model;simulation | core |
| M0098 | Can Large Language Models Act as Decision Maker in the Fog of War: Using StarCraft II as a Testbed | 2026 | decisions in a StarCraft II wargame | model | borderline |
| M0124 | An Autonomous Decision-Making Method for Unmanned Vehicle Based on the Collaboration of Large Language Model and Dedicated Models | 2025 | decisions for an unmanned vehicle | none | core |
| M0130 | Agentic Generative AI for Automation of Cyber Security Attack Chains in Tactical MANETs | 2025 | cyberattack chain in a tactical network | rule | borderline |
| M0133 | LLM-Enhanced Resilient UAV Swarm Operations in Low-Altitude Wireless Networks | 2026 | UAV swarm supervision and replanning | person;rule | core |
| M0135 | A Hierarchical LLM-RL Framework for Natural-Language-Guided Decision Making in MultiUAV Systems | 2026 | high-level commands for multi-UAV missions | none | core |
| M0142 | From menus to natural human interaction: integrating generative AI into tactical C2 swarm systems | 2026 | reconnaissance mission for a swarm | person | core |
| M0159 | BT-D2: A Hierarchical Combat Task Decomposition Framework with Dynamic Constraint Injection in Behavior Tree | 2025 | combat task decomposition | rule | core |
| M0203 | Tactical Overlay Interpretation: A Pattern-Recognition Study of Compact VLMs | 2026 | course of action drafted from a tactical overlay | none | core |
| M0226 | A Multi-Agent Method for Resource-Scheduling Scheme Generation in Complex Task Scenarios | 2026 | resource scheduling scheme in a military testbed | rule;model | borderline |
| M0311 | A Generative Task Allocation Method for Heterogeneous UAV Swarms Empowered by Heterogeneous Toolchains | 2026 | task allocation for heterogeneous UAV swarms | simulation;rule | core |
| M0312 | LLM-Driven Modeling and Decision Support Methods for Cross-Domain Collaborative Mission Systems | 2026 | kill chains and mission system models | formal;simulation | core |
| M0313 | Progressive knowledge-enhanced instruction generation for tactical UAV swarms | 2026 | instruction sequences for tactical UAV swarms | model;rule;simulation | core |
| M0325 | An LLM-Based Agentic Natural Language Dialogue System Approach for Helicopter MUM-T Operations | 2025 | tasking of uncrewed systems from a helicopter cockpit | person | core |
