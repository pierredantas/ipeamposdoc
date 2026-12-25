# How studies check military plans written by language models: a review of 37 studies

Draft of December 25, 2026. Not frozen. The search for full texts is closed. Nobody has checked the coding.

## Abstract

**Context.** Commanders and planners are starting to use large language models to draft courses of action, task
allocations, and commands to uncrewed systems. A model can write a plan that reads well and breaks a constraint.
**Objective.** We ask how published studies check a plan that a model writes before anyone uses it, and which kinds of
check used for plans in other fields they have not tried.

**Method.** After freezing a plan, we searched arXiv, OpenAlex, Scopus, IEEE Xplore, and the ACM Digital Library for studies
from 2022 to 2026 with no hallucination term, then ran a second search for formal methods. The military studies of our earlier hallucination map joined them. Claude
screened 589 records on title and abstract. Web of Science could not be searched. We read the full text or key passages of 53 of
the 82 records that passed or stayed unclear, and coded 12 more from the abstract alone.

**Results.** Of 37 studies in which a model writes a military plan or command, one applies a formal method: a Petri
net that checks a kill-chain model (M0312). No study writes its rules as a temporal-logic formula or in a
planning language, although doctrinal rules, legality masks, and simulators already exist in the studies we read.
Written rules appear in 13 studies, a second model in 10, a simulator in 7, and a person in 6. Fourteen studies check
nothing before use. A second search found formal checks on model-written plans for uncrewed vehicles, none with a
military framing.

**Conclusions.** The gap lies in the form of the check, not in checking itself. Military studies check plans, but none
writes its rules in a form a formal checker reads, and only one applies a formal method at all. The formal result rests
on one coder per study and five of six planned sources, so it describes the sources we searched. The check counts vary
by one or two studies with each coding decision and should be read as a range.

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
a plan. Seventeen unclear records are not read. We closed the search
for full texts on December 25, 2026, so 29 of the 82 records have none (`amendments.md`).

**Coding.** For each record we coded whether a model writes a plan, the plan type, and the kind of check on the plan:
none, simulation, written rule, second model, person, or formal method. Of the 53 records read, 17 were dropped on a
closer look and 6 more by the scope ruling below. The 23 are 13 with no plan as output, 4 reviews or position papers, 4
with no military framing, 1 without a language model, and 1 data sheet. The 37 studies left were coded from the full text
(12), the abstract plus key passages (18), or the abstract alone (7).

**Scope ruling.** Sixteen studies were borderline in scope. Claude recommended a ruling on each and the first author
approved them on December 25, 2026 (`scope_rulings.csv`): 7 kept, 6 dropped, and 3 held as unclear until someone reads
the full text (M0330, M0333, M0351). Three of the six dropped studies measure how models choose in a crisis and write no
plan (M0023, M0027, M0035). M0058 and M0079 have no military framing, and M0130 automates cyberattack chains. Because
the rulings came after the checks were coded, Section 3.1 reports what they change. A second pass through the 22 studies coded from abstracts changed seven codings, which the first author approved on December 25, 2026 (`coding_rulings.csv`). The rule check in M0076 acts during training, not before use; it is counted as a rule on that basis.

**Comparison.** We compared the check kinds with the 38 studies and the three-level taxonomy of the first author's
review of agent specification, verification, and enforcement (arXiv 2608.14590), and with the map's four military
studies that produce a plan. Claude applied the taxonomy to the military studies; its authors did not.

## 3. Results

### 3.1 Checks on the plan

| Check | Studies of 37 |
|---|---|
| None | 14 |
| Simulation | 7 |
| Second model | 10 |
| Written rule | 13 |
| Person | 6 |
| Formal method | 1 |

A study can use more than one kind: 27 use one or none, 7 use two, 2 use three, and 1 uses four. Two studies rely on simulation
alone (M0311 and M0359), so a simulator usually sits beside a rule, a model, or a person.

The scope ruling moves the share with no check from 18 of 46 (39%) to 14 of 37 (38%). Keeping the three crisis-decision
studies would make it 17 of 40 (43%). In every case the formal count is 1.

COA-GPT lets a commander iterate with the model and scores courses of action in a militarized StarCraft II (M0041).
IFPV runs each candidate plan against an opponent with a world model and compares the result with a rule-based
validator (M0011). A second model validates each command of a battlefield orchestration system against mission policy
and telemetry (M0013). HOLA tests each command against a reference schema and a logic term and regenerates an invalid
one up to three times (M0353). A Petri net checks the logic of a kill-chain model before a Monte Carlo run (M0312).

The 7 abstract-only studies show a check in 4 (M0348, M0349, M0352, M0359) and none in the other 3 (M0335, M0338,
M0385). Abstracts undercount checks, so those 3 are the likeliest to change.

### 3.2 Abstracts against full text

Four military studies of the map produce a plan. Three change code when read in full: M0313 gains a second model and a
simulation, M0311 gains a simulation and a rule, and M0325 turns out to use a person. An earlier probe of 22 abstracts
found no check in 12; the 30 studies read beyond the abstract find none in 11 (37%). Abstracts undercount checks.

### 3.3 Against the agents review

The review's text contains none of the terms military, battlefield, wargame, or combat, so its 38 studies lie outside
this domain. Mapped to its categories, the military studies use a model as critic or judge (10), rule-based checks
before or during execution (13), and model checking once (1). None uses a temporal-logic specification, a planning-language
validator, theorem proving, static analysis, probabilistic monitoring, or alignment-based enforcement. Simulation (7)
and a person checking the plan (6) have no category in the review's taxonomy.

### 3.4 What the missing checks need

| Missing check | Needs | In the 37 studies |
|---|---|---|
| Temporal-logic monitor | Rules written as formulas | Rules exist as prompts or code: doctrinal rules (M0159), line-of-sight and combat rules (M0083), engagement policies (M0013), a legality mask (M0085), a reference schema with a logic term (M0353). None is a formula. |
| Planning-language validator | A domain model | A legality mask says when each action is allowed (M0085). Two studies outside the scope use action preconditions (M0130, M0058). None is written in a planning language. |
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

The formal gap is the more stable result. One study in 37 applies a formal method, and both coders agreed on it. The
share with no check is less stable: it moved between 35% and 38% as the coding changed, so we report it as a range.
Most inputs that a formal check needs are already in these studies, including doctrinal rules, a legality mask, and
simulators. What is missing is the translation of those rules into a form a checker reads.

The targeted search is the less certain part. It rests on five of six sources and on abstracts that name the method, and
a formal check could sit in a study whose abstract our strings did not match. The same search found formal checks on
drone commands outside a military framing, so the gap is the move to military plans, not the absence of the method.

An earlier probe of 22 abstracts
found no check in 12; the 30 studies read beyond the abstract find none in 11 (37%). Abstracts undercount checks.

### 3.3 Against the agents review

The review's text contains none of the terms military, battlefield, wargame, or combat, so its 38 studies lie outside
this domain. Mapped to its categories, the military studies use a model as critic or judge (10), rule-based checks
before or during execution (13), and model checking once (1). None uses a temporal-logic specification, a planning-language
validator, theorem proving, static analysis, probabilistic monitoring, or alignment-based enforcement. Simulation (7)
and a person checking the plan (6) have no category in the review's taxonomy.

### 3.4 What the missing checks need

| Missing check | Needs | In the 37 studies |
|---|---|---|
| Temporal-logic monitor | Rules written as formulas | Rules exist as prompts or code: doctrinal rules (M0159), line-of-sight and combat rules (M0083), engagement policies (M0013), a legality mask (M0085), a reference schema with a logic term (M0353). None is a formula. |
| Planning-language validator | A domain model | A legality mask says when each action is allowed (M0085). Two studies outside the scope use action preconditions (M0130, M0058). None is written in a planning language. |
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

A model's plan often reaches use with no check on it: 14 of 37 studies. The stronger checks
of agent-safety work, which prove a property of a plan, are absent apart from one Petri net. Some inputs they need are
present: doctrinal rules, a legality mask, and simulators exist in the studies we read. What is missing is the translation into a
form a checker reads.

The second finding is the less certain one. It rests on five of six sources, a targeted search, and 37 studies, and a
formal check could sit in a study whose abstract our strings did not match. The targeted search lowers that risk and
does not remove it. The same search found formal checks on drone commands outside a military framing, so the gap is
the move to military plans, not the absence of the method.

An earlier probe of 22 abstracts put 55% of studies at no check. The 30 studies read beyond the abstract put it at 37%.
The 7 studies coded from the abstract alone are the part of the count most exposed to that undercount.

## 5. Limits

- One AI coder, no human check of screening or coding. The first author should check a sample before any count is
  published.
- Web of Science is not searched. The other five sources and the map are.
- 7 of 37 studies are coded from the abstract alone, 18 from the abstract and key passages, and 12 from the full text. M0082 is abstract only and
  not counted, 4 records stay unclear (M0330, M0333, M0351, M0366), and 17 are unread. The search for
  these texts is closed. Without the 7 abstract-only studies, 11 of 30 have no check and the formal count is still 1.
- The scope ruling came after the checks were coded. Section 3.1 gives the counts with and without it.
- The targeted search covers two sources and rests on abstracts that name the formal method. A study that uses a formal
  check without saying so in its abstract would be missed.
- Claude applied the agents review's taxonomy to a different domain. Its authors should confirm the mapping.
- A registered review protocol on UAV mission planning (INPLASY, October 2, 2026) asks a related question about formal
  verification of model-written plans. Its results may close part of the gap before this report is published.
- The screener model changed during the first screening batch and decisions were not logged per model.

## 6. Status

The plan is frozen (`plan.md`, December 25, 2026), with two amendments in `amendments.md`: Web of Science and the
missing full texts. The
37 studies stay above the 25-study threshold in the plan's stopping rule. A human check of a
sample comes before any submission.

## Appendix: included studies

Bibliographic details come from the search exports and are not verified against DBLP or the publishers. M0082 is listed
but not counted, because its check is not known.

| ID | Title | Year | Plan or output | Check on the plan | Read |
|---|---|---|---|---|---|
| M0011 | IFPV: An Integrated Multi-Agent Framework for Generative Operational Planning and High-Fidelity Plan Verification | 2026 | operational plan: multi-platform tactical action sequences | simulation;rule | full text |
| M0013 | Policy-Aware Edge LLM-RAG Framework for Internet of Battlefield Things Mission Orchestration | 2026 | mission commands for battlefield IoT and drones | model;rule | full text |
| M0041 | COA-GPT: Generative Pre-trained Transformers for Accelerated Course of Action Development in Military Operations | 2024 | course of action | person | full text |
| M0042 | Self Generated Wargame AI: Double Layer Agent Task Planning Based on Large Language Model | 2023 | task plan and commands in a wargame | model | full text |
| M0046 | Understanding LLM Limitations in Tactical Mission Planning | 2025 | operational plan from the Military Decision-Making Process | none | abstract and key passages |
| M0047 | Large Language Models in Wargaming: Methodology, Application, and Robustness | 2024 | decisions in a commercial wargame | none | full text |
| M0052 | Adversarial Information Deception Against LLM-Based Military Command and Control Agents | 2026 | course of action from an agent under deceptive intelligence | none | full text |
| M0057 | Causal Reasoning and Large Language Models for Military Decision-Making: Rethinking the Command Structures in the Era of Generative AI | 2026 | course-of-action decisions in scenarios | none | full text |
| M0063 | Command-agent: Reconstructing warfare simulation and command decision-making using large language models | 2025 | commands to units in a digital-twin simulation | none | abstract and key passages |
| M0067 | A framework of large language model commander agent for spatial reasoning in combat simulation | 2026 | point selection and real-time commands in a tank combat simulation | none | full text |
| M0073 | Integrating Generative AI into Tactical Military Decision-Making | 2025 | course of action for an attack | none | abstract and key passages |
| M0076 | Enhancing military decision-making through simulation-guided post-training of Large Language Models | 2026 | course of action | rule | full text |
| M0082 | Swarm Cooperation Decision‑Making Based on Large Language Models | 2025 | task allocation and continuous spatial decisions for a swarm (COA-LLM) | not read | abstract only |
| M0083 | Multi-Panzer: a LLM-based Multi-agent System for Tank Detachment Combat Simulation | 2026 | tactical commands in a combat simulation | none | abstract and key passages |
| M0085 | Distilling Multi-Step Tactical Plans From Large Language Models For Uav-Swarm Sead | 2026 | multi-step tactical plan for a UAV swarm | rule;simulation | abstract and key passages |
| M0093 | Development of an ICP-LLM to support the creation of an Intelligence Collection Plan (ICP) | 2025 | intelligence collection plan | none | abstract and key passages |
| M0094 | Adversarial and Cooperation Tasks in Multi- Agent System with Large Language Models | 2024 | strategic plan for combat UAVs | none | abstract and key passages |
| M0096 | Naval Missile Strike Layout: A Hybrid LLM Agent Architecture for Naval Firepower Planning | 2026 | naval firepower plan | rule;model;simulation | abstract and key passages |
| M0098 | Can Large Language Models Act as Decision Maker in the Fog of War: Using StarCraft II as a Testbed | 2026 | decisions in a StarCraft II wargame | model | abstract and key passages |
| M0124 | An Autonomous Decision-Making Method for Unmanned Vehicle Based on the Collaboration of Large Language Model and Dedicated Models | 2025 | decisions for an unmanned vehicle | person | abstract and key passages |
| M0133 | LLM-Enhanced Resilient UAV Swarm Operations in Low-Altitude Wireless Networks | 2026 | UAV swarm supervision and replanning | person;rule | abstract and key passages |
| M0135 | A Hierarchical LLM-RL Framework for Natural-Language-Guided Decision Making in MultiUAV Systems | 2026 | high-level commands for multi-UAV missions | rule | abstract and key passages |
| M0142 | From menus to natural human interaction: integrating generative AI into tactical C2 swarm systems | 2026 | reconnaissance mission for a swarm | person | abstract and key passages |
| M0159 | BT-D2: A Hierarchical Combat Task Decomposition Framework with Dynamic Constraint Injection in Behavior Tree | 2025 | combat task decomposition | rule | abstract and key passages |
| M0203 | Tactical Overlay Interpretation: A Pattern-Recognition Study of Compact VLMs | 2026 | course of action drafted from a tactical overlay | none | abstract and key passages |
| M0226 | A Multi-Agent Method for Resource-Scheduling Scheme Generation in Complex Task Scenarios | 2026 | resource scheduling scheme in a military testbed | rule;model | abstract and key passages |
| M0311 | A Generative Task Allocation Method for Heterogeneous UAV Swarms Empowered by Heterogeneous Toolchains | 2026 | task allocation for heterogeneous UAV swarms | simulation | full text |
| M0312 | LLM-Driven Modeling and Decision Support Methods for Cross-Domain Collaborative Mission Systems | 2026 | kill chains and mission system models | formal;simulation;person;rule | full text |
| M0313 | Progressive knowledge-enhanced instruction generation for tactical UAV swarms | 2026 | instruction sequences for tactical UAV swarms | model;rule;simulation | abstract and key passages |
| M0325 | An LLM-Based Agentic Natural Language Dialogue System Approach for Helicopter MUM-T Operations | 2025 | tasking of uncrewed systems from a helicopter cockpit | person;rule | abstract and key passages |
| M0335 | Self generated wargame AI: Double layer agent task planning based on large language model | 2024 | task plan and commands in a wargame | none | abstract only |
| M0338 | LLM-Based Prompt for Group Selection in Combat System Unexpected Situation Management | 2024 | replanning group and task allocation after unexpected combat events | none | abstract only |
| M0348 | Decision Technology Based on Large Language Model for Wargame | 2025 | team-level task plan and individual task decomposition in a wargame | model | abstract only |
| M0349 | Dynamic Task Planning for Wargaming Based on Large Language Models | 2026 | global task plan for wargaming | model | abstract only |
| M0352 | Method for Generating Operational Action Plans Based on Large Language Model Guided by Chain-of-Thought | 2026 | operational action plan | model | abstract only |
| M0353 | HOLA: Hierarchical OODA-LLM Agent Architecture With Commander-Like Cognition | 2026 | campaign strategy, tactical course of action, and execution commands in air-sea wargame scenarios | rule;model | full text |
| M0359 | COA Generation Based on Pre-trained Large Language Models | 2025 | course of action | simulation | abstract only |
| M0385 | Order-based, LLM-augmented Kill-chain for Time-sensitive Target Engagement | 2026 | firepower schedule for time-sensitive strike | none | abstract only |
