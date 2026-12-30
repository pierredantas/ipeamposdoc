# A model judge checking model-written plans: extension plan, version 3

**Draft, not frozen.** Written December 29, 2026. No test scenario for this plan exists, and no judge or planner has run under it. The plan becomes frozen at the commit that adds it together with its code. `plan_v2_judge.md` and its results stay unchanged.

## Why

The first round used 10 scenarios, at most 10 injected plans per rule type, and one rule set that we wrote. Of its 58 model-written plans, 57 broke a rule. This extension addresses those three limits for a journal version.

| Item | Limit in round 1 | Change |
|---|---|---|
| 1. Scale | at most 10 injected cases per rule | 30 per rule, on new scenarios |
| 2. Second domain | one domain, with rules and simulator by one author | a public planning domain with a third-party validator |
| 3. Valid model-written plans | 1 of 58 | up to 100, produced by a repair loop |

With no errors observed, the upper end of a 95% Wilson interval is 28% for 10 cases and 11% for 30.

## What stays fixed

The judges are the same three local models, through LM Studio with an 8,192-token context. Prompts, the three conditions (direct, working, budget control), temperature 0, the reply budgets, and the rule that an unreadable reply counts as wrong all carry over from round 1. No person labels a plan, and no paid API runs.

Round 2 results are reported on new data only. The 10 old scenarios are not pooled with the new ones and appear in the paper as the pilot.

## Item 1: scale

- **Main scenarios.** 30 scenarios from seeds 4000 to 4029, with 4 valid plans each: 120 valid plans, 1,440 checks.
- **Injected plans.** 30 per rule type, 360 in total, at most one per scenario and rule type.
- **Top-up scenarios.** Some rules admit no single-rule edit in many scenarios. A trial on 40 development scenarios (seeds 90000 to 90039) found an edit for `order` in 9, `corridor` in 25, and `zone` in 29; the other nine rule types reached 38 to 40. When the main scenarios give fewer than 30 cases for a rule, we take scenarios from seed 5000 upward and keep only the injected plan for that rule. We stop at seed 5199. A rule still below 30 is reported with the count it reached.

The top-up scenarios for `order` and `corridor` are selected for admitting the edit, so they are not a random draw from the generator. We report main and top-up cases apart for each rule.

## Item 2: a second domain

**Domain.** The Logistics domain of the International Planning Competition: trucks move packages inside a city and airplanes move them between airports. It has a public domain file and plans can be validated with VAL. Stechly et al. already report verification results for Blocksworld, so we do not use it.

**Rule types.** Six, each tied to a precondition or the goal of the domain file: a package is loaded only where the vehicle is; a package is unloaded only from the vehicle that holds it; a vehicle departs from where it is; a truck stays inside one city; an airplane flies between airports; and every package ends at its destination. The final list is fixed after reading the domain file and before the freeze.

**Truth.** VAL reports whether a plan is valid and where it first fails. To assign truth to every rule type, we write a checker that continues past the first failure. Before any judge runs, VAL and our checker must agree on the validity of every plan and on the first failing step of every invalid one.

**Data.** 30 problem instances, 4 valid plans each (120 plans, 720 checks), and 30 injected plans per rule type (180 checks).

**What this does not remove.** We still write the English rule text and the checker that goes past the first failure. Domain, goal semantics and validity come from outside.

## Item 3: valid plans written by models

Round 1 planners almost never wrote a valid plan in one attempt. Here each of the three local models writes plans for the 30 main scenarios. A plan that breaks a rule goes back to its writer with the names and texts of the broken rules, for at most five revisions. The simulator alone decides when a plan is valid.

- **Target.** 100 valid plans, spread over the writers, and 100 broken first drafts from the same scenarios.
- **Cap.** 300 starting attempts.
- **Stop rule.** If fewer than 30 plans become valid at the cap, we report that the set could not be built and run no judge on it.
- **Reporting.** Attempts, revisions per valid plan, and the yield of each writer.

These plans are shaped by simulator feedback, so they are not the same as plans valid on the first attempt. The paper must say so. A judge checks only plans written by the other two models, in the direct and working conditions.

## Hypotheses

Each is tested for each judge separately, in the working condition unless stated.

| | Hypothesis | Rejected for a judge if |
|---|---|---|
| E1 | H1 replicates: showing the working reduces misses on new injected plans (direct against working) | the miss rate falls by less than 15 points |
| E2 | H2 replicates: the judge rejects more than 5% of valid generator plans | it rejects 5% or fewer |
| E3 | E1 holds in Logistics | the miss rate falls by less than 15 points |
| E4 | E2 holds in Logistics | it rejects 5% or fewer |
| E5 | The false-alarm rate per check differs between model-written valid plans and generator valid plans | the difference is under 5 points in either direction |

The thresholds of E1 to E4 repeat round 1. The 5 points of E5 is a choice made here, without earlier data.

## Analysis

- Miss and false-alarm rates per rule type and per plan. Per-rule results are estimates with intervals, with no hypothesis attached.
- Intervals come from a bootstrap that resamples scenarios, because checks on one scenario are not independent. Wilson intervals are reported beside them.
- E1 and E3 also report an exact McNemar test on the paired injected checks.
- The budget control is reported as in round 1.
- Exploratory, on saved verdicts: plan gate, judge combinations, and the label-free estimators with the same pass mark as before.

## Cost

| Set | Checks over three judges |
|---|---|
| Scenarios, injected and valid, three conditions | 16,200 |
| Logistics, injected and valid, three conditions | 8,100 |
| Model-written plans, two conditions (about 200 plans) | about 9,600 |
| Total | about 33,900 |

Round 1 ran its 6,300 direct and working checks in about 12 hours, judging from file times. At that rate this plan needs about three days of model time, plus planner time for item 3. The trial below replaces this estimate with a measured one.

## Steps before the freeze

1. Build VAL and read the Logistics domain file.
2. Write the code: top-up generation, the Logistics generator, checker and injector, the repair loop, and the analysis. Add tests.
3. Run a timed trial on development seeds only: 100 checks per judge and condition, and the repair loop on 10 scenarios.
4. Revise the sample sizes and the time estimate from the trial, then commit plan, code, prompts and rule text.

Development seeds start at 90000. Test seeds are 4000 to 4029 and 5000 to 5199, and no code generates them before the freeze. Changes after the freeze go in a dated amendment in this file.

## Open choices for the author

1. **A hosted judge.** This plan has none. Adding one costs money or subscription use, and round 1 lost 49 of 581 checks to a safety filter.
2. **The rule-type list for Logistics**, after step 1.
3. **Run order.** Item 1 first is the cheapest to build, because its code mostly exists.

## What this still cannot show

Both domains are synthetic. The results will not transfer to operational military planning, or to rules that exist only as prose that nobody can check by code.
