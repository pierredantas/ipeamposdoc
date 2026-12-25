# Verification of military plans written by LLMs: study plan

Draft of December 25, 2026, second version. Not frozen: it needs Pierre's approval first. After that, changes go to
`amendments.md`, as in the hardening pilot.

## Objective

Show how studies check a military plan that a large language model (LLM) writes or changes, and which kinds of check
they have not tried. This is a review study. It needs no new experiment.

## Scope

Operational tasks only: courses of action, operation and mission plans, task allocation, and commands to units or
uncrewed systems. Medicine, defense manufacturing, terminology, maintenance, and regulation lookup are out. So are
situation awareness and intelligence analysis, unless the output is a plan.

A **check** acts on one output before someone uses it. A test score that compares models is not a check.

## Questions

1. Which kinds of plan do LLMs write in these studies, and with what check: simulation, written rules, a second model, a
   formal method, or a person?
2. Which kinds of check used for plans in other fields are missing for military plans?
3. What does each missing check need (a written rule, an executable model, a simulator, a person), and do military
   planning studies already have it?

## Relation to the group's other review

We read the folder that Pierre pointed to on December 25: a review of reviews on LLM reliability and a taxonomy of
methods for detection, evaluation, and mitigation. We saw no military scope in it and no manuscript draft. Our study
reads primary studies on one task, so the two do not overlap. We can use the detection codes of that taxonomy (D1 to D7)
to label the checks, which keeps both studies in one vocabulary.

## What we already know

**From the map.** Four of the 20 military studies in the first pass produce a plan or command (`first_pass.csv`). One
checks it with a Petri net and Monte Carlo runs, one with rules, and two state no check.

**From one added search** of OpenAlex and arXiv without a hallucination term (December 25, `probe_first_pass.csv`): 133
distinct titles. One AI coder picked the plausible ones by title and coded 22 records from abstracts. Nobody has checked
this coding, and 4 records have unclear scope.

| Check on the output | Studies |
|---|---|
| None stated or tested | 12 |
| Person | 5 |
| Second model or self-reflection | 3 |
| Simulation | 2 |
| Written rule | 2 |
| Formal method | 0 |

A study can use two kinds. The search was narrow and the sources were two, so the zero is a lead and not a finding.

**Nearby work, abstracts only.**

| Work | Why it matters |
|---|---|
| Toward Safe LLM Agents, arXiv 2608.14590 (Dantas, Cordeiro, Nowroozi, Tihanyi) | Pierre's own review: 38 studies on specification, verification, and enforcement for agents. Reuse its taxonomy; do not repeat its question. |
| Practice and Development of LLMs in Command and Control, doi:10.1145/3811238.3811547 | Shi et al., 8 pages, read in full on December 25. A narrative survey with no search method and no count of studies. It asks for traceable and verifiable output but compares no checks, and reports little empirical validation in the field. Some citations do not match the claims they support, so verify any claim at its source. |
| Generation and evaluation of courses of action, doi:10.58254/viti.10.2026.02.25.367 | Redziuk and Ustynov, in Ukrainian. Discusses a few LLM methods for courses of action, with no count by kind of check. Recommends a deterministic validator, not an LLM agent, for feasibility limits. |
| Testing and Evaluation of Agentic AI in Military C2, arXiv 2608.20597 | Reviews 240 test practices; studies test methods, not checks on each output. |
| Multi-Aspect Runtime Verification, arXiv 2610.08928 | Checks agent actions in defense staff work against written policy. |
| MA-Bench, arXiv 2610.19138 | Measures planning quality; reports that most failures are omissions. |

## Method

1. **Search.** Military, planning, and LLM terms, with no hallucination term, in ACM, IEEE Xplore, Scopus, Web of
   Science, arXiv, and OpenAlex. Add the military reports of the map.
2. **Select.** Keep studies where an LLM writes or changes a plan within the scope above, with or without a check.
3. **Read** each full text and record the plan type, the check, what the check needs, and any reported effect.
4. **Compare** with the checks in the map's verification reports on planning and in the 38 studies of arXiv 2608.14590.
5. **Report** the matrix of plan types and checks, and the missing pairs ranked by whether their needs are met.

Agents extract the data first. Pierre checks a sample before any count is published.

## When to stop

- A review turns up that already crosses military plan types with kinds of check.
- Fewer than 25 studies remain after full-text reading. The probe has 22 records before that reading, so this can
  happen. In that case the result is a short position paper on the gap, not a review.
