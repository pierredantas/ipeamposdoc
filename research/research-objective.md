# Research objective: formal checks for model-written military plans

Status: under revision, December 25, 2026. An audit disproved the first gap statement; see `gap-note.md`. Replacement gaps are being tested.

## Objective (provisional)

Test whether a model can write correct formal specifications from military rules in plain text, and whether checking whole plans against them catches errors that other checks miss.

## Gap (provisional)

Of 38 studies in which a model writes a military plan or command, two apply a formal method. In neither does a model write the specification, and neither derives it from published doctrine. Formal monitoring of single agent actions against military policy already exists (Kekatos et al., arXiv 2610.08928).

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

- **Military review:** 38 studies; 14 with no check; two formal methods.
- **Pilot (synthetic plans, invented rules):** the formal checker (Z3) catches all 105 injected errors and flags no valid plan. The ad hoc checker catches 30 of 105, and none of the 75 errors of the rule types it does not cover.

## Contributions

- A coded evidence base on checks for model-written military plans, with a stated gap.
- A frozen, auditable pilot comparing formal and ad hoc checks, with its simulator and analysis.

## Scope limits

- The pilot uses synthetic scenarios and injected errors. It does not show effects on real plans.
- The gold specification has not had a line-by-line review.
- H1 and H4 are untested. The study cannot yet claim that models write usable specifications or that natural plans contain errors.
- The military review rests on one AI coder with no human check, and a targeted search that was screened once and missed a study.
- The UAV mission-planning review by Ogbonoko et al. (10.3390/ai7120518) is a neighbor.

## What would falsify the objective

- H1 below 50%: the model-written specification route fails, and formal checks need a human author.
- H4 below 20%: natural plans rarely break rules, and the pilot stops at the injected set.
- A military study in which a model writes specifications from doctrine: this gap is closed.

## Next steps

1. Line-by-line review of the gold specification.
2. Approval for the natural-plan step (30 plans from three models) and for H1.
3. Human check of the military coding and the a rescreen for British spellings.
4. Full read of FalconCopilot.
