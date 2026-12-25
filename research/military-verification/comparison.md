# Military plan checks compared with the map and the agents review

December 25, 2026. Data: `fulltext_coding.csv` (37 included studies, plus M0082 at abstract level). One AI coder,
nobody has checked the coding. 12 were coded from the full text, 18 from the abstract and key passages, and 7 from the abstract alone.

## What the 37 studies check

| Check on the plan | Studies |
|---|---|
| None | 14 |
| Simulation | 7 |
| Second model | 10 |
| Written rule | 13 |
| Person | 6 |
| Formal method | 1 |

A study can use more than one kind: 27 use one or none, 7 use two, 2 use three, 1 uses four. The one formal method is a Petri net
(M0312). Of the 16 studies with borderline scope, 7 stay, 6 leave, and 3 wait for a full text (`scope_rulings.csv`). The
ruling moves the share with no check from 18 of 46 (39%) to 14 of 37 (38%). The 7 abstract-only studies show a check in 4
and none in 3; abstracts undercount checks, so those 3 may change.

## The map and the first probe: abstract against full text

Four of the map's military studies produce a plan or command. Their abstract-level codes in `first_pass.csv` and the
full-text codes here:

| Record | Abstract | Full text |
|---|---|---|
| M0312 | formal; simulation | formal; simulation |
| M0313 | rule | model; rule; simulation |
| M0311 | none | simulation; rule |
| M0325 | none | person |

Three of four change. The earlier probe table (22 records, abstracts only) had 12 of 22 with no check; the 30 studies
read beyond the abstract have 11 (37%). Abstracts undercount checks, the same effect as the full-text check in the map's own paper.

## The agents review (arXiv 2608.14590)

Its 38 studies cover specification, verification, and enforcement for LLM agent plans. We searched its full text for
military, battlefield, wargame, and combat: no match. Its categories against ours, with the mapping done by Claude:

| Category in the review | Military studies here |
|---|---|
| VERIF-LLM (a model critic or judge) | 10 (second model) |
| ENF-RT and pre-execution rule checks | 13 (written rule) |
| VERIF-MC (model checking) | 1 (Petri net) |
| Temporal-logic specification (LTL, STL) | 0 |
| PDDL or HTN plan validation | 0 |
| Theorem proving, static analysis | 0 |
| Probabilistic monitoring, system guardrails | 0 |
| Alignment-based enforcement | 0 |
| Simulation, person (no category in the review) | 7, 6 |

The zeros hold for these 37 studies and five sources, so they are leads. Simulation and a person checking the plan
are common in the military studies and absent from the review's taxonomy.

## Missing checks and whether their needs exist

| Missing check | What it needs | In the 37 studies |
|---|---|---|
| Temporal-logic monitor | Rules written as formulas | Rules exist as prompts or code: doctrinal rules (M0159), line-of-sight and combat rules (M0083), engagement policies (M0013), a legality mask (M0085), a reference schema with a logic term (M0353). None is a formula. |
| PDDL plan validator | A domain model | A legality mask says when each action is allowed (M0085). Two studies outside the scope use action preconditions (M0130, M0058). None is PDDL. |
| Model checking beyond one Petri net | An executable model of the plan | Simulators exist: AFSIM (M0313), ACTS (M0011), StarCraft II, a tank simulator. |
| Static analysis, theorem proving | Plans as code or a workflow graph | Plans are mostly text or action lists. Not met. |

Inputs for the first and third exist in these studies; for the second there is one legality mask. No study writes its rules in a form a checker reads.

## The targeted search for formal checks

Second search, December 25, 2026 (`formal_search.md`): OpenAlex and arXiv, language-model term AND military or
uncrewed-vehicle term AND formal-method term. 183 distinct records, 180 new. None of the 6 with a core military word pairs
a military setting with a formal check on a plan a model writes. Four hits outside a military framing do check
model-written commands for uncrewed vehicles formally: natural language to signal temporal logic with trajectory
synthesis, a reachability filter on a model's temporal-logic formula, model-written PDDL domains for UAVs, and natural
language to linear temporal logic with behavior trees. The zeros in the table above therefore hold for a military
framing and the method exists next to it.

A registered review protocol by Ogbonoko, Johnson, and Mohaghegh (INPLASY, 2026, 10.37766/inplasy2026.10.0006) asks how
formal verification supports agent-written UAV mission plans. It covers UAV fleets and has no results.

## Limits

One coder; 7 studies coded from the abstract alone, 18 from abstract and key passages, and 12 from the full text; the scope ruling came after
the checks were coded; 17 records unread, 4 unclear, and Web of Science not searched; the review's taxonomy was applied by Claude, not
by its authors; the targeted search rests on two sources and on abstracts that name the method.
