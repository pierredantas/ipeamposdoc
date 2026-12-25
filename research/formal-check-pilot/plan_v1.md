# Formal checks on model-written operational plans: pilot plan, version 1

Written December 25, 2026, before any scenario, plan, or detector exists. Pierre approved the freeze in the chat on
December 25, 2026. This file does not change after its commit. Every change goes in `amendments.md`.

## Question

The military verification study (`research/military-verification/`) found no study that checks a model-written military
plan with a formal method, while rules and simulators for such checks exist. This pilot asks whether a formal check
catches errors in a model-written operational plan that the checks in the literature miss, and whether a model can write
the formal specification itself.

## Task and scope

**Plan type.** A task allocation and schedule: a model assigns units to objectives with times, routes, and approvals.
This is an operational plan, the scope of the verification study, and the plan type behind most of its studies.

**Scenarios.** Ten synthetic scenarios from a seeded generator. Each has 4 to 8 units, 3 to 6 objectives, a grid map,
and 12 stated rules. All names, places, units, and rules are invented. The pilot uses no doctrine, no real order of battle,
and no operational data.

**Rules.** Each scenario states the same 12 rule types in plain language, with scenario numbers:

| Type | Example |
|---|---|
| Capacity | A transport unit carries at most 2 teams |
| Range and fuel | A unit cannot travel farther than its fuel allows without resupply |
| Precedence | Reconnaissance of an objective precedes any action on it |
| Time window | Objective B is open from hour 6 to hour 9 |
| Exclusion zone | No unit enters grid area Z |
| Deconfliction | Two units do not use one corridor in the same hour |
| Mutual support | A strike unit moves only with a covering unit within 2 cells |
| Reserve | At least one unit stays uncommitted until hour 8 |
| Approval | Action on a protected objective needs an approval step first |
| Communication | A unit out of relay range receives no new task |
| Ordering of dependent objectives | Objective D starts only after objectives A and B end |
| Resource budget | Total fuel across units does not exceed the stated pool |

## Detectors

| | Detector | What it checks |
|---|---|---|
| D0 | None | Nothing; the plan is used as written |
| D1 | Ad hoc rule check | A script in the style of the literature: JSON schema, unit ranges, and 3 of the 12 rule types |
| D2 | Second model | A different model reads the rules and the plan and says valid or violates |
| D3 | Formal check | Each rule as a constraint in an SMT solver (Z3); the solver returns satisfiable or a violated rule |

D3 uses a gold specification written by hand by Claude and checked line by line by Pierre. A model-written
specification is a separate condition (H1).

## Ground truth

A separate executable simulator, written before the detectors are run, steps through a plan and reports every rule
violation. It is the oracle. The simulator and the gold specification both come from the same 12 rules, so they can share
a misreading; we run both on every plan and read every disagreement. A disagreement means a bug in one of them, and the
fix goes in `amendments.md`.

## Plans

| Set | Source | Count |
|---|---|---|
| Valid | A solver builds plans that satisfy all rules | 100 (10 per scenario) |
| Injected | One rule type broken per plan, 12 types | 120 (10 per type) |
| Natural | Written by 3 models from the scenario text | 30 (3 per scenario) |

The three models are one local model (Gemma through LM Studio) and two Claude models in the session. No paid API runs
without Pierre's approval. Detector D2 uses a model that did not write the plan it reads.

## Hypotheses

| | Hypothesis | Measure | Rejected if |
|---|---|---|---|
| H1 | A model can write the specification | share of the 12 rules per scenario whose model-written constraint matches the gold on 50 test plans | below 50%. The agents review reports 24.8% to 34.2% on one benchmark |
| H2 | Formal check beats a second model | detection rate on injected errors, D3 minus D2 | the difference is under 15 points |
| H3 | Ad hoc rules miss what formal rules catch | detection rate of D1 on the 9 rule types it does not cover | D1 detects more than 50% of them |
| H4 | Natural plans contain errors to catch | share of natural plans with at least one oracle violation | below 20% |

False alarms matter as much as detection: each detector also runs on the 100 valid plans, and a detector with more than 5%
false alarms is reported as failing.

## Analysis

Detection rate and false-alarm rate per detector and per rule type, with Wilson 95% intervals. The pilot is small, so
the results carry a direction and an interval, not a confirmed effect. No test statistic decides a hypothesis. The oracle
labels are the truth for every number.

## Stopping rules

- If H4 is rejected, natural plans rarely break rules and the pilot stops at the injected set; the report says so.
- If H1 is rejected, the next step is a specification-writing study, not a detection study.
- If D3 detects fewer than 90% of injected errors with the gold specification, the specification or the simulator has a
  bug; stop and fix before any other number is read.

## What the pilot cannot show

It does not show that a formal check helps on a real military plan. Synthetic rules are cleaner than doctrine, and the
errors we inject are the ones the rules name. Real plans break rules in unlisted ways. A positive result would justify a
study with real rule sets from public doctrine; a negative one would show where the formal check fails.

## Files

`generate.py` (scenarios and valid plans), `simulator.py` (oracle), `spec_gold.py` (Z3 constraints), `detectors.py`
(D1 to D3), `inject.py`, `analyze.py`, tests for each, and `results.md`. Nothing is built yet.

## Decisions fixed at the freeze

Pierre approved the plan as written, so the three choices follow its text:

1. The plan type is the allocation and schedule.
2. The plan-writing models are one local model and two Claude models in the session; no paid API runs without
   Pierre's approval, recorded in `amendments.md`.
3. Pierre reads the gold specification line by line; no second human checks it.
