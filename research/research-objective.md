# Research objective: formal checks for model-written military plans

## Objective

Test whether formal checks catch errors that ad hoc checks miss in operational military plans written by language models, and whether a model can write the formal specification those checks need.

## Gap

Language models write operational military plans, such as courses of action and task allocations. Those plans often reach use without a formal check. In the 46 studies we coded, 18 (39%) have no check before use, and one applies a formal method (M0312, a Petri-net and temporal-logic check). No study writes doctrinal rules as formal specifications. Formal checks on LLM plans already exist in robotics, UAV, manufacturing, and precision agriculture. The open part is the military setting and the step from rules to specifications.

## Research questions

1. Does a formal check catch errors in model-written military plans that ad hoc checks miss?
2. Can a model write the formal specification from rules stated in plain text?

## Hypotheses (from the frozen pilot plan, `research/formal-check-pilot/plan_v1.md`)

| | Hypothesis | Rejected if | Status |
|---|---|---|---|
| H1 | A model can write the specification | below 50% of rules match the gold specification | not run |
| H2 | A formal check beats a second model on detection | the gap is under 15 points | not rejected on the pilot numbers; the second model fails its false-alarm limit, so the gap is not a fair comparison |
| H3 | Ad hoc rules miss what formal rules catch | ad hoc detects more than 50% of uncovered rule types | not rejected: 0 of 75 uncovered errors |
| H4 | Natural plans contain errors to catch | below 20% of natural plans have a violation | not run |

## Evidence so far

- **Military review:** 46 studies; 18 with no check; one formal method; the targeted search found no military formal check on model-written plans in the abstracts it covered.
- **Pilot (synthetic plans only):** the formal checker (Z3) catches all 105 injected errors and flags no valid plan. The ad hoc checker catches 30 of 105, and none of the 75 errors of the rule types it does not cover.

## Contributions

- A coded evidence base on checks for model-written military plans, with a stated gap.
- A frozen, auditable pilot comparing formal and ad hoc checks, with its simulator and analysis.

## Scope limits

- The pilot uses synthetic scenarios and injected errors. It does not show effects on real plans.
- The gold specification has not had a line-by-line review.
- H1 and H4 are untested. The study cannot yet claim that models write usable specifications or that natural plans contain errors.
- The military review rests on one AI coder with no human check, and on two search sources read mainly through abstracts.
- The registered INPLASY protocol on UAV fleets is close to this question. Its citation is unverified.

## What would falsify the objective

- H1 below 50%: the model-written specification route fails, and formal checks need a human author.
- H4 below 20%: natural plans rarely break rules, and the pilot stops at the injected set.
- A military formal study found in a full search: the gap narrows to validation and scope.

## Next steps

1. Line-by-line review of the gold specification.
2. Approval for the natural-plan step (30 plans from three models) and for H1.
3. Human check of the military coding and the duplicate-section fix in the military report.
4. Citation check on the INPLASY record and the defence runtime-monitor preprint.
