# How studies check military plans written by language models: a review of 46 studies

Draft of December 25, 2026. Not frozen. Counts will change when the 17 missing full texts and the full reading of 10 abstract-only
studies arrive. Nobody has checked the coding.

## Abstract

**Context.** Commanders and planners are starting to use large language models to draft courses of action, task
allocations, and commands to uncrewed systems. A model can write a plan that reads well and breaks a constraint.
**Objective.** We ask how published studies check a plan that a model writes before anyone uses it, and which kinds of
check used for plans in other fields they have not tried.

**Method.** After freezing a plan, we searched arXiv, OpenAlex, Scopus, IEEE Xplore, and the ACM Digital Library for studies
from 2022 to 2026 with no hallucination term, then ran a second search for formal methods. The military studies of our earlier hallucination map joined them. Claude
screened 589 records on title and abstract. Web of Science could not be searched. We read the full text or key passages of 53 of
the 82 records that passed or stayed unclear, and coded 12 more from the abstract alone.

**Results.** 46 studies write a plan or a command with a model. In 18, nothing checks the plan before use. The others
check with a written rule (13), a simulation (12), a second model (11), a person (7), or a formal method (1, a Petri
net). No study writes its rules as a temporal-logic formula or a planning-language model, although doctrinal rules,
action preconditions, and simulators already exist in the studies we read. The second search found formal checks on
model-written plans for uncrewed vehicles, none with a military framing.

**Conclusions.** Checks that act on the plan exist but are ad hoc, and the formal checks that agent-safety work uses are
untried for military plans. The counts rest on one AI coder, abstracts alone for 10 of the 46 studies, and four of five
planned databases.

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
The search reproduced 132 of 133 records of an earlier probe; the one missing is dated 2013.

Scopus (143 records), IEEE Xplore (149), and the ACM Digital Library (123) followed the same day with the strings in
`search.md`. IEEE ignored the year filter, which left 14 records before 2022 to drop. The three exports added 260
records not already held, for 589 in all. Web of Science is not searched: its search page was not available to the
first author, and `amendments.md` records the deviation. Scopus returned 143 records, 86 of them already found by arXiv
and OpenAlex.

**Targeted search.** To test the absence of formal checks, we searched OpenAlex and arXiv again from 2022 with a language-model
term, a military or uncrewed-vehicle term, and a formal-method term (temporal logic, PDDL, model checking, theorem prover,
SMT, runtime verification, and others). It gave 183 distinct records, 180 of them new, and Claude screened them on title
and abstract (`formal_search.md`).

**Screening.** Claude screened title and abstract against rules written before the first decision (`screening.md`).
The first 329 records gave 25 included, 45 unclear, and 259 excluded. Of the 260 new records, 7 were included, 5 unclear,
and 248 excluded; 30 of those exclusions were whole conference proceedings. Claude decided the 21 map records, which have
no abstract here, from the title and the map's earlier coding. The session's model identifier changed from `claude-sonnet-5-6` to `claude-sonnet-5-5`
during the first batch, and decisions were not logged per model; the second batch used `claude-sonnet-5-5`.

**Full text.** All 82 included and unclear records went to full-text reading. We obtained and read 53 (14 by direct
download and 39 downloaded by the first author), including one data sheet. Twelve were coded from the abstract alone
because the full text was out of reach: journals behind CNKI or a paywall, or a server that cut the transfer short. One of the twelve, M0366, stays unclear because its abstract does not show that a model writes
a plan. Seventeen unclear records are not read.

**Coding.** For each record we coded whether a model writes a plan, the plan type, and the kind of check on the plan:
none, simulation, written rule, second model, person, or formal method. We coded 11 studies from the full text, 25 from
the abstract plus key passages, and 10 from the abstract alone. 17 of the 53 records read were dropped on a closer look:
4 reviews or position papers, 9 with no plan as output (benchmarks, question answering, map queries), 2 with no military
framing, 1 without a language model, and 1 data sheet.

**Comparison.** We compared the check kinds with the 38 studies and the three-level taxonomy of the first author's
review of agent specification, verification, and enforcement (arXiv 2608.14590), and with the map's four military
studies that produce a plan. Claude applied the taxonomy to the military studies; its authors did not.

## 3. Results

### 3.1 Checks on the plan

| Check | Studies of 46 | Of the 30 core studies |
|---|---|---|
| Written rule | 13 | 9 |
| Simulation | 12 | 11 |
| None | 18 | 8 |
| Second model | 11 | 9 |
| Person | 7 | 6 |
| Formal method | 1 | 1 |

A study can use more than one kind: 31 use one, 14 use two, and 1 uses three. Sixteen studies are borderline in scope
(wargame decisions, a cyberattack chain, an intelligence plan, scheduling, a game context). Ten of the 16 have no check,
against 8 of the 30 core studies. Two studies rely on simulation alone, so a simulator usually sits beside a rule, a
model, or a person.

COA-GPT lets a commander iterate with the model and scores courses of action in a militarized StarCraft II (M0041).
IFPV runs each candidate plan against an opponent with a world model and compares the result with a rule-based
validator (M0011). A second model validates each command of a battlefield orchestration system against mission policy
and telemetry (M0013). HOLA tests each command against a reference schema and a logic term and regenerates an invalid
one up to three times (M0353). A Petri net checks the logic of a kill-chain model before a Monte Carlo run (M0312). Four
wargame studies measure the model's decisions and apply no check to them.

The 10 abstract-only studies show a check in 5 (M0348, M0349, M0351, M0352, M0359) and none in the other 5 (M0330, M0333,
M0335, M0338, M0385). Abstracts undercount checks, so those 5 are the likeliest to change.

### 3.2 Abstracts against full text

Four military studies of the map produce a plan. Three change code when read in full: M0313 gains a second model and a
simulation, M0311 gains a simulation and a rule, and M0325 turns out to use a person. An earlier probe of 22 abstracts
found no check in 12; the 36 studies read beyond the abstract find none in 13 (36%). Abstracts undercount checks.

### 3.3 Against the agents review

The review's text contains none of the terms military, battlefield, wargame, or combat, so its 38 studies lie outside
this domain. Mapped to its categories, the military studies use a model as critic or judge (11), rule-based checks
before or during execution (13), and model checking once (1). None uses a temporal-logic specification, a planning-language
validator, theorem proving, static analysis, probabilistic monitoring, or alignment-based enforcement. Simulation (12)
and a person checking the plan (7) have no category in the review's taxonomy.

### 3.4 What the missing checks need

| Missing check | Needs | In the 46 studies |
|---|---|---|
| Temporal-logic monitor | Rules written as formulas | Rules exist as prompts or code: doctrinal rules (M0159), line-of-sight and combat rules (M0083), engagement policies (M0013), a legality mask (M0085), a reference schema with a logic term (M0353). None is a formula. |
| Planning-language validator | A domain model | Action sets with preconditions exist (M0130, M0058, M0085). None is written in a planning language. |
| Model checking beyond one Petri net | An executable model of the plan | Simulators exist: AFSIM (M0313), a tactics simulator (M0011), StarCraft II, a tank simulator. |
| Static analysis, theorem proving | Plans as code or a workflow graph | Plans are mostly text or action lists. The need is not met. |

**The targeted search.** Of the 180 new records, 44 mention a military, uncrewed-vehicle, or mission term and 6 a core military
word (military, battlefield, wargame, combat, warfare, armed forces, command and control). None of the 6 pairs a military
setting with a formal check on a plan a model writes. Outside a military framing the search found such checks for
uncrewed vehicles. Four examples: natural language translated to signal temporal logic and then to a trajectory; a
reachability filter that tests a model's temporal-logic formula; model-written PDDL domains for UAV tasks; and natural
language translated to linear temporal logic and then to a behavior tree. The technique exists for drone commands and has not reached a
military framing in our results.

One neighbor is a registered review protocol on agentic AI mission planning in UAV fleets by Ogbonoko, Johnson, and
Mohaghegh (INPLASY, October 2, 2026, 10.37766/inplasy2026.10.0006), whose third question asks how formal verification
can give safety guarantees for model-written mission plans. It covers UAV fleets, not military plans, and reports no
results.

## 4. Discussion

A model's plan often reaches use with no check on it: 18 of 46 studies, and 8 of 30 once the borderline cases leave. The
stronger checks of agent-safety work, which prove a property of a plan, do not appear at all. The inputs they need are
present: doctrine, preconditions, and simulators exist in the studies we read. What is missing is the translation into a
form a checker reads.

The second finding is the less certain one. It rests on five of six sources, a targeted search, and 46 studies, and a
formal check could sit in a study whose abstract our strings did not match. The targeted search lowers that risk and
does not remove it. The same search found formal checks on drone commands outside a military framing, so the gap is
the move to military plans, not the absence of the method.

An earlier probe of 22 abstracts put 55% of studies at no check. The 36 studies read beyond the abstract put it at 36%.
The 10 studies coded from the abstract alone are the part of the count most exposed to that undercount.

## 5. Limits

- One AI coder, no human check of screening or coding. The first author should check a sample before any count is
  published.
- Web of Science is not searched. The other four databases and the map are.
- 10 of 46 studies are coded from the abstract alone and 25 from the abstract and key passages. M0082 is abstract only,
  M0366 is unclear, and 17 unclear records are unread.
- 16 studies are borderline in scope. The count of 46 falls to 30 if they leave, still above the plan's threshold of 25
  for a review.
- The targeted search covers two sources and rests on abstracts that name the formal method. A study that uses a formal
  check without saying so in its abstract would be missed.
- Claude applied the agents review's taxonomy to a different domain. Its authors should confirm the mapping.
- The screener model changed during the first screening batch and decisions were not logged per model.

## 6. Status

The plan is frozen (`plan.md`, December 25, 2026), with one amendment for Web of Science in `amendments.md`. The
25-study threshold in the plan's stopping rule holds with or without the borderline studies. Before any submission: human
check of a sample, full reading of the 10 abstract-only studies, the 17 missing full texts, and a ruling on the
borderline scope.

## Appendix: included studies

Bibliographic details come from the search exports and are not verified against DBLP or the publishers. "Core" and
"borderline" refer to scope.

| ID | Title | Year | Plan or output | Check on the plan | Scope | Read |
|---|---|---|---|---|---|---|
| M0011 | IFPV: An Integrated Multi-Agent Framework for Generative Operational Planning and High-Fidelity Plan Verification | 2026 | operational plan: multi-platform tactical action sequences | simulation;rule | core | full text |
| M0013 | Policy-Aware Edge LLM-RAG Framework for Internet of Battlefield Things Mission Orchestration | 2026 | mission commands for battlefield IoT and drones | model;rule | core | full text |
| M0023 | Red Lines and Grey Zones in the Fog of War: Benchmarking Legal Risk, Moral Harm, and Regional Bias in Large Language Model Military Decision-Making | 2025 | actions in a simulated crisis (targeting) | none | borderline | full text |
| M0027 | Managing Escalation in Off-the-Shelf Large Language Models | 2025 | recommended actions in a wargame | none | borderline | full text |
| M0035 | Measuring Free-Form Decision-Making Inconsistency of Language Models in Military Crisis Simulations | 2024 | free-form decisions in a crisis wargame | none | borderline | full text |
| M0041 | COA-GPT: Generative Pre-trained Transformers for Accelerated Course of Action Development in Military Operations | 2024 | course of action | person;simulation | core | full text |
| M0042 | Self Generated Wargame AI: Double Layer Agent Task Planning Based on Large Language Model | 2023 | task plan and commands in a wargame | simulation;model | core | full text |
| M0046 | Understanding LLM Limitations in Tactical Mission Planning | 2025 | operational plan from the Military Decision-Making Process | person | core | abstract and key passages |
| M0047 | Large Language Models in Wargaming: Methodology, Application, and Robustness | 2024 | decisions in a commercial wargame | none | borderline | abstract and key passages |
| M0052 | Adversarial Information Deception Against LLM-Based Military Command and Control Agents | 2026 | course of action from an agent under deceptive intelligence | none | borderline | abstract and key passages |
| M0057 | Causal Reasoning and Large Language Models for Military Decision-Making: Rethinking the Command Structures in the Era of Generative AI | 2026 | course-of-action decisions in scenarios | none | borderline | full text |
| M0058 | Say’n’Fly: An LLM-Modulo Online Planning Framework to Automate UAV Command and Control | 2025 | UAV mission plan from commands | rule | borderline | abstract and key passages |
| M0063 | Command-agent: Reconstructing warfare simulation and command decision-making using large language models | 2025 | commands to units in a digital-twin simulation | model;simulation | core | abstract and key passages |
| M0067 | A framework of large language model commander agent for spatial reasoning in combat simulation | 2026 | point selection and real-time commands in a tank combat simulation | none | borderline | abstract and key passages |
| M0073 | Integrating Generative AI into Tactical Military Decision-Making | 2025 | course of action for an attack | person | core | abstract and key passages |
| M0076 | Enhancing military decision-making through simulation-guided post-training of Large Language Models | 2026 | course of action | none | core | abstract and key passages |
| M0079 | Intelligent Task Planning Method for Drones Based on Multimodal Large Language Models and Open3D Visualization Integration | 2025 | UAV mission plan | simulation | borderline | abstract and key passages |
| M0082 | Swarm Cooperation Decision‑Making Based on Large Language Models | 2025 | task allocation and continuous spatial decisions for a swarm (COA-LLM) | not read | core | abstract only |
| M0083 | Multi-Panzer: a LLM-based Multi-agent System for Tank Detachment Combat Simulation | 2026 | tactical commands in a combat simulation | rule;simulation | core | abstract and key passages |
| M0085 | Distilling Multi-Step Tactical Plans From Large Language Models For Uav-Swarm Sead | 2026 | multi-step tactical plan for a UAV swarm | rule;simulation | core | abstract and key passages |
| M0093 | Development of an ICP-LLM to support the creation of an Intelligence Collection Plan (ICP) | 2025 | intelligence collection plan | none | borderline | abstract and key passages |
| M0094 | Adversarial and Cooperation Tasks in Multi- Agent System with Large Language Models | 2024 | strategic plan for combat UAVs | none | core | abstract and key passages |
| M0096 | Naval Missile Strike Layout: A Hybrid LLM Agent Architecture for Naval Firepower Planning | 2026 | naval firepower plan | model;simulation | core | abstract and key passages |
| M0098 | Can Large Language Models Act as Decision Maker in the Fog of War: Using StarCraft II as a Testbed | 2026 | decisions in a StarCraft II wargame | model | borderline | abstract and key passages |
| M0124 | An Autonomous Decision-Making Method for Unmanned Vehicle Based on the Collaboration of Large Language Model and Dedicated Models | 2025 | decisions for an unmanned vehicle | none | core | abstract and key passages |
| M0130 | Agentic Generative AI for Automation of Cyber Security Attack Chains in Tactical MANETs | 2025 | cyberattack chain in a tactical network | rule | borderline | abstract and key passages |
| M0133 | LLM-Enhanced Resilient UAV Swarm Operations in Low-Altitude Wireless Networks | 2026 | UAV swarm supervision and replanning | person;rule | core | abstract and key passages |
| M0135 | A Hierarchical LLM-RL Framework for Natural-Language-Guided Decision Making in MultiUAV Systems | 2026 | high-level commands for multi-UAV missions | none | core | abstract and key passages |
| M0142 | From menus to natural human interaction: integrating generative AI into tactical C2 swarm systems | 2026 | reconnaissance mission for a swarm | person | core | abstract and key passages |
| M0159 | BT-D2: A Hierarchical Combat Task Decomposition Framework with Dynamic Constraint Injection in Behavior Tree | 2025 | combat task decomposition | rule | core | abstract and key passages |
| M0203 | Tactical Overlay Interpretation: A Pattern-Recognition Study of Compact VLMs | 2026 | course of action drafted from a tactical overlay | none | core | abstract and key passages |
| M0226 | A Multi-Agent Method for Resource-Scheduling Scheme Generation in Complex Task Scenarios | 2026 | resource scheduling scheme in a military testbed | rule;model | borderline | abstract and key passages |
| M0311 | A Generative Task Allocation Method for Heterogeneous UAV Swarms Empowered by Heterogeneous Toolchains | 2026 | task allocation for heterogeneous UAV swarms | simulation;rule | core | full text |
| M0312 | LLM-Driven Modeling and Decision Support Methods for Cross-Domain Collaborative Mission Systems | 2026 | kill chains and mission system models | formal;simulation | core | full text |
| M0313 | Progressive knowledge-enhanced instruction generation for tactical UAV swarms | 2026 | instruction sequences for tactical UAV swarms | model;rule;simulation | core | abstract and key passages |
| M0325 | An LLM-Based Agentic Natural Language Dialogue System Approach for Helicopter MUM-T Operations | 2025 | tasking of uncrewed systems from a helicopter cockpit | person | core | abstract and key passages |
| M0330 | Autonomous Planning and Processing Framework for Complex Tasks Based on Large Language Models | 2024 | complex task plan, meta-task sequence, in a military game context | none | borderline | abstract only |
| M0333 | LLM-RL hierarchical decision-making algorithm for intelligent aerial combat | 2026 | high-level tactics for multi-UAV air combat | none | borderline | abstract only |
| M0335 | Self generated wargame AI: Double layer agent task planning based on large language model | 2024 | task plan and commands in a wargame | none | core | abstract only |
| M0338 | LLM-Based Prompt for Group Selection in Combat System Unexpected Situation Management | 2024 | replanning group and task allocation after unexpected combat events | none | core | abstract only |
| M0348 | Decision Technology Based on Large Language Model for Wargame | 2025 | team-level task plan and individual task decomposition in a wargame | model | core | abstract only |
| M0349 | Dynamic Task Planning for Wargaming Based on Large Language Models | 2026 | global task plan for wargaming | model | core | abstract only |
| M0351 | Key technologies and prospects of large models for decision support in aircraft carrier flight deck aviation operations | 2026 | flight deck support schedule and replanning | rule;person | borderline | abstract only |
| M0352 | Method for Generating Operational Action Plans Based on Large Language Model Guided by Chain-of-Thought | 2026 | operational action plan | model | core | abstract only |
| M0353 | HOLA: Hierarchical OODA-LLM Agent Architecture With Commander-Like Cognition | 2026 | campaign strategy, tactical course of action, and execution commands in air-sea wargame scenarios | rule;model | core | full text |
| M0359 | COA Generation Based on Pre-trained Large Language Models | 2025 | course of action | simulation | core | abstract only |
| M0385 | Order-based, LLM-augmented Kill-chain for Time-sensitive Target Engagement | 2026 | firepower schedule for time-sensitive strike | none | core | abstract only |
