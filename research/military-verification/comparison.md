# Military plan checks compared with the map and the agents review

December 25, 2026. Data: `fulltext_coding.csv` (35 included studies read, plus M0082 at abstract level). One AI coder,
nobody has checked the coding. 25 of the 35 were coded from the abstract and a few key passages, not a full read.

## What the 35 studies check

| Check on the plan | Studies | Of the 22 core studies |
|---|---|---|
| Simulation | 11 | 10 |
| Written rule | 11 | 8 |
| None | 13 | 5 |
| Second model | 7 | 5 |
| Person | 6 | 6 |
| Formal method | 1 | 1 |

A study can use more than one kind: 22 use one, 12 use two, 1 uses three. The 13 borderline studies (wargame
decisions, a cyberattack chain, an intelligence plan, scheduling) hold 8 of the 13 with no check. The one formal
method is a Petri net (M0312).

## The map and the first probe: abstract against full text

Four of the map's military studies produce a plan or command. Their abstract-level codes in `first_pass.csv` and the
full-text codes here:

| Record | Abstract | Full text |
|---|---|---|
| M0312 | formal; simulation | formal; simulation |
| M0313 | rule | model; rule; simulation |
| M0311 | none | simulation; rule |
| M0325 | none | person |

Three of four change. The earlier probe table (22 records, abstracts only) had 12 of 22 with no check; the full-text
set has 13 of 35. Abstracts undercount checks, the same effect as the full-text check in the map's own paper.

## The agents review (arXiv 2608.14590)

Its 38 studies cover specification, verification, and enforcement for LLM agent plans. We searched its full text for
military, battlefield, wargame, and combat: no match. Its categories against ours, with the mapping done by Claude:

| Category in the review | Military studies here |
|---|---|
| VERIF-LLM (a model critic or judge) | 7 (second model) |
| ENF-RT and pre-execution rule checks | 11 (written rule) |
| VERIF-MC (model checking) | 1 (Petri net) |
| Temporal-logic specification (LTL, STL) | 0 |
| PDDL or HTN plan validation | 0 |
| Theorem proving, static analysis | 0 |
| Probabilistic monitoring, system guardrails | 0 |
| Alignment-based enforcement | 0 |
| Simulation, person (no category in the review) | 11, 6 |

The zeros hold for these 35 studies and two open searches, so they are leads. Simulation and a person checking the plan
are common in the military studies and absent from the review's taxonomy.

## Missing checks and whether their needs exist

| Missing check | What it needs | In the 35 studies |
|---|---|---|
| Temporal-logic monitor | Rules written as formulas | Rules exist as prompts or code: doctrinal rules (M0159), line-of-sight and combat rules (M0083), engagement policies (M0013), a legality mask (M0085). None is a formula. |
| PDDL plan validator | A domain model | Action sets with preconditions exist (M0130, M0058, M0085). None is PDDL. |
| Model checking beyond one Petri net | An executable model of the plan | Simulators exist: AFSIM (M0313), ACTS (M0011), StarCraft II, a tank simulator. |
| Static analysis, theorem proving | Plans as code or a workflow graph | Plans are mostly text or action lists. Not met. |

The inputs for the first three exist in military planning work. No study writes its rules in a form a checker reads.

## Limits

One coder; 25 studies coded from abstract and key passages; 13 borderline in scope; 17 unclear records and the four
database exports are still outstanding; the review's taxonomy was applied by Claude, not by its authors.
