# Verification of LLM outputs in military tasks: study plan

Draft of December 25, 2026. Not frozen: it needs Pierre's approval first. After that, changes go to `amendments.md`, as in
the hardening pilot.

## Objective

Show which checks are used on LLM outputs in military tasks, and which checks known from other fields have not been tried
there. This is a review study. It needs no new experiment.

## Questions

1. In which military tasks do studies check the output of an LLM, and with what kind of check?
2. Which kinds of check, common in the hallucination literature, are missing for each task?
3. What does each check need (a source text, a written rule, an executable model, a person), and which military tasks
   already have it?

Question 3 turns the empty cells into a ranked list. An empty cell is a lead only when the task has what the check needs.

## What we already know

**From the map.** Of 12,969 classified reports, 3,423 use verification or correction. A keyword search found 185 possible
military reports. We read the 82 with the stronger terms: 20 studies and one review concern military or defense tasks, 5
of the 20 with unclear scope. The rest are mostly civil drones, games, cybersecurity, and chapters of one book.

**First pass over the 20, abstracts only, one coder (an AI model), not checked by a person** (`first_pass.csv`). A study
can use two kinds of check.

| Task group | Studies | No check stated | Model | Rule | Formal | Simulation | Person |
|---|---|---|---|---|---|---|---|
| Situation awareness | 4 | 2 | 2 | 1 | 0 | 0 | 0 |
| Planning and command | 4 | 2 | 0 | 1 | 1 | 1 | 0 |
| Intelligence | 4 | 2 | 1 | 0 | 0 | 0 | 1 |
| Support | 5 | 4 | 0 | 1 | 0 | 0 | 1 |
| Medicine | 3 | 2 | 0 | 0 | 0 | 0 | 1 |

Twelve of the 20 state no check on the output, and most of those rely on retrieval. "Not stated" in an abstract does not
mean absent, so the full texts can change this table.

**From the web, abstracts only.** The map alone is not enough, because its search required a hallucination term.

| Work | Why it matters |
|---|---|
| Toward Safe LLM Agents, arXiv 2608.14590 (Dantas, Cordeiro, Nowroozi, Tihanyi) | Pierre's own review: 38 studies on specification, verification, and enforcement for agents. Reuse its taxonomy; do not repeat its question. |
| IFPV, arXiv 2605.14851 | Checks operational plans by adversarial simulation. In our records (Q11-07910), outside the map. |
| Multi-Aspect Runtime Verification, arXiv 2610.08928 | Checks agent actions in defense staff work against written policy. Closest to a formal check. |
| PA-LLM-RAG, arXiv 2604.09493 | A second model checks battlefield commands. |
| Testing and Evaluation of Agentic AI in Military C2, arXiv 2608.20597 | Reviews 240 test practices. Closest review; it studies test methods, not checks on each output. |

Three web searches found no review that crosses military tasks with kinds of check. That is thin evidence, not a
confirmed gap.

## Method

1. **Search.** Add one search with military and LLM terms and no hallucination term, in the sources of the map.
2. **Select.** Keep studies where an LLM produces output for a military or defense task. Keep those without a check,
   because they form the empty cells.
3. **Read** the full text of each kept study and record the task, the output, the kind of check, what the check needs,
   and any reported effect.
4. **Compare** with the kinds of check in the map's verification reports and in the 38 studies of arXiv 2608.14590.
5. **Report** the matrix of tasks and checks, and the ranked list of missing pairs.

Agents extract the data first. Pierre checks a sample before any count is published.

## When to stop

- The search finds a review that already crosses military tasks with kinds of check.
- Fewer than 25 studies remain after full-text reading.

## Decide before freezing

- What the article by Oyama and Frederico covers.
- Whether defense manufacturing, terminology, and military medicine stay in, or only operational tasks.
