# A model judge checking model-written plans: pilot plan, version 2, judge only

Frozen December 26, 2026, by the commit that adds this file. It replaces `plan_v2.md` for this study. `plan_v1.md`, `plan_v2.md` and `results.md` are not changed by this plan.

## Question

For each local model used as a judge, how often does it miss a violation and how often does it reject a valid plan, by rule type and per plan, with and without showing its working?

## What changes from `plan_v2.md`

The model-written script and specification are dropped, so this study no longer asks whether a model can write a check. The hand-written Z3 specification of version 1 stays as a formal reference.

## What exploration showed (version 1 plans, one rule per call)

| Judge | Missed of 105, no working / working | Wrong alarms of 240, no working / working | Valid plans rejected of 20, working |
|---|---|---|---|
| Gemma 4 26B | 26 / 4 | 103 / 12 | 10 |
| Gemma 4 12B | 26 / 5 | 107 / 2 | 2 |
| Qwen 2.5 14B | 85 / 40 | 11 / 72 | 19 |

These runs chose the method and suggested the thresholds below. They are not evidence for any hypothesis.

## Scope

Invented scenarios, units, places, and 12 rule types. No doctrine and no operational data.

## Checks

| | Check | Conditions |
|---|---|---|
| J | Model judge, one rule per call, three local models | no working; working shown |
| F | Z3 specification, version 1, hand-written, not reviewed by a person | one |

## Truth

The simulator decides. It is deterministic code for the invented rules, written before any check was run, and no judge sees it. No person labels plans. F and the simulator have the same author and rules, so F agreeing with the simulator is close to certain by design. We report F as a reference and read every disagreement.

## Data sets

| Set | Source | Plans | Rule checks per plan |
|---|---|---|---|
| Natural | 10 new scenarios, 3 plan-writing models, 2 plans each | 60 | all 12 |
| Valid | solver-built plans, first 4 per new scenario | 40 | all 12 |
| Injected | one broken rule per plan, new scenarios | up to 120 | the broken rule |

A model judges a natural plan only if it did not write it.

Plan writers run at temperature 0.7 with seeds 1 and 2. A JSON schema fixes the shape of the reply and none of its choices. A reply the simulator cannot read is dropped and counted, with no retry, so the natural set can end below 60. Actions the simulator ignores, such as a strike away from its objective, are blanked before judging, so judge and simulator read the same plan; rows are sorted by hour. We report attempts, dropped replies and blanked actions per writer. The analysis refuses a run with a check missing or repeated, and leaves out natural-plan rates if H3 is rejected. All three models judge the valid and injected sets. Each judge therefore runs about 1,080 checks per condition. At the rates seen in exploration, the full run takes about 22 hours of model time, about 20 of them with working.

## Rule text

`v2/rules_v2.txt` rewords six rules of version 1 so that the text states what the simulator checks: capacity (no unloading beyond what is carried), fuel (cost, refueling, zero allowed), corridor (all cells of a corridor count together), reserve (no action before the reserve hour), comm (which actions need a relay), and order (every action on the earlier objective comes first). The exploration runs used the older text.

## Replies

Temperature 0, one reply per check. A reply cut off at the length limit has no readable verdict. A reply with no readable verdict counts as wrong: a miss on a violated check, a wrong alarm on a valid one. We also report these counts apart.

## Hypotheses

Each is tested for each judge model. We do not average across models.

| | Hypothesis | Rejected for a model if |
|---|---|---|
| H1 | Showing the working reduces misses | on the injected set, the miss rate falls by less than 15 points |
| H2 | A judge that shows its working still rejects too many valid plans to gate on its own | it rejects 5% of the solver-built valid plans or fewer |
| H3 (tested once, on the plans) | Natural plans contain errors to catch | fewer than 20% of natural plans have a violation |

We report the change in wrong alarms without a hypothesis, since its direction differed between models.

## Analysis

Miss rate by rule type and set, and wrong-alarm rate per rule check and per plan, with Wilson 95% intervals. Injected results are reported apart as labeled by construction. A rule type with fewer than 10 violations is reported as counts only. Checks on one plan are not independent, so per-plan figures lead.

## Stopping rule

If H3 is rejected, the natural set cannot support rates, and we report the injected and valid sets only.

## Freezing

Prompts, rule text, models, and code are committed before any test scenario is generated. No paid API runs.

- Models, through LM Studio with a context of 8,192 tokens: `google/gemma-4-26b-a4b-qat`, `google/gemma-4-12b-qat`, `qwen2.5-14b-instruct-mlx`. Each writes plans and judges.
- Test scenarios: `generate.main('data_v2', n_scenarios=10, base_seed=3000)`, then `inject.main('data_v2')`. Version 1 used seeds 2026 to 2035.
- Plans: `v2/natural_plans.py MODEL data_v2 data_v2/natural`, once per model.
- Judging: `v2/run_judge.py MODEL direct|working data_v2 data_v2/natural OUT.csv`, one output file per model and condition.
- Results: `v2/analyze_judge.py data_v2 data_v2/natural` with the six output files.

Any change after this commit is recorded as a dated amendment in this file, with its reason.

## Code, and what the trial showed

`v2/natural_plans.py`, `v2/run_judge.py`, `v2/analyze_judge.py` and `v2/test_judge_study.py` exist and were tried on version 1 scenarios only. Without the schema, the two Gemma models produced no readable plan in four attempts; with it, all six trial plans were readable. All six broke at least one rule.

That last figure matters for the design. If nearly every natural plan breaks a rule, the natural set measures misses well and says little about rejecting valid plans, which rests on the solver-built set.

## What this cannot show

Invented rules are cleaner than doctrine, so the results do not transfer to real military plans without a further study. The judges are three local models; larger hosted models may behave differently. A misreading shared by the rule text and the simulator goes unnoticed. That step-by-step reasoning helps a model is already known, so H1 supports the method and is not a finding of its own.

## Amendments

- **2026-12-27, injected set.** The run used 101 injected plans, not the 120 this plan asks for: 10 each for seven rule types, and 3 for order, 4 for corridor, and 8 each for zone, support and window. The mechanism is recorded in `amendments.md` (2026-12-25 row) for the generator run; it was not checked separately for this run. Rule types with fewer than 10 plans are reported as counts only.
- **2026-12-27, natural set.** Two Qwen 2.5 14B replies could not be read and were dropped, as this plan allows. Qwen has 18 usable natural plans; the other writers have 20.
- **2026-12-27, hypotheses.** H1 and H2 are applied to each judge separately. H3 concerns the natural set and is tested once.
- **2026-12-27, reporting order.** The results report per-check rates first. The share of valid plans with a false alarm is reported alongside them, as the per-plan figure this plan asks to lead.
- **2026-12-27, budget control.** A third condition, `budget`, gives each judge the working condition's 3,000-token output budget and its one-line JSON answer, with no step-by-step checking. It separates the reasoning effect from the budget and answer format. It runs on the same checks as the direct and working conditions. Run with `v2/run_judge.py MODEL_ID budget ...`. The direct and working results are not changed.
- **2026-12-28, sampled repeats.** Two repeats of the working condition, `working_s1` and `working_s2`, use temperature 0.7 with seeds 1 and 2 on the same checks. They test how far the working verdicts move with sampling. The direct, working and budget results are not changed. Run with `v2/run_judge.py MODEL_ID working_s1|working_s2 ...`.
- **2026-12-28, repeat subset.** The sampled repeats run on a subset of 108 checks: the first three injected plans of each rule type (36) and the first valid plan of scenarios S01 to S06 (72). They are compared with the working run on the same checks, read from `data_v2/judge/*_working.csv`. Natural checks are not repeated. Run with `v2/repeat_subset.py MODEL_ID working_s1|working_s2 OUT_CSV`.
- **2026-12-30, scenario intervals (exploratory).** Checks on one scenario are not independent, so we add 95% percentile intervals from 10,000 resamples of the 10 scenarios (seed 2026), beside the Wilson intervals. No verdict or point estimate changes. Script: `v2/bootstrap.py`.
- **2026-12-28, closed-loop study (planned, not run).** A planner model proposes a plan for each task from the scenario and its rules. The checker, one judge in one condition, accepts the plan or returns it with its flagged rules. A returned plan goes back to the planner for one revision, up to a limit of two revisions. The simulator scores every plan in the loop, as in the judge-only study. Measures: the share of plans that reach units with a violation (escape rate); the share of valid plans rejected at least once; the number of revision rounds before acceptance; and, for each flagged violation, whether the next revision removes it without adding another. The checker conditions come from the judge-only results, so the loop uses only settings already measured. Open before the run: the planner model, the task count, and the revision limit of two, which is a proposal. This amendment freezes these choices before any loop run. The loop is a separate analysis, so the judge-only results and hypotheses are not changed.

**2026-12-29, analyses added after the run (exploratory).** After the preregistered results were
known, we added four analyses of the saved verdicts, with no new model calls: an exact McNemar test
of direct against working on the injected checks, a plan gate on the natural plans, combinations of
the working judges on the injected and valid checks, and error counts by rule type. Script:
`v2/gate_analysis.py`. The closed-loop study moves to future work in the paper.

**2026-12-29, a hosted judge (planned before the run).** We add `claude-opus-5-6` as a fourth
judge, in the working condition only, on the 101 injected checks and the 480 valid checks. The
question is what a judge that must run locally loses against a strong hosted judge. The analysis is
exploratory and tests no new hypothesis.

- Prompt: `run_judge.build_prompt('working', ...)`, the same text the local judges received.
- Access: the Claude Code command line (`claude -p`) with no tools, settings or project files, and
  the system prompt "You check plans against rules. Follow the instructions in the message exactly."
- Differences from the local judges: that system prompt; temperature and reply budget cannot be set.
- Blocked checks: a reply stopped by the provider's safety filter, or served by another model, is
  recorded with finish `refused`. It is not retried, reworded or sent elsewhere. We count it as
  wrong, as for other unreadable replies, and also report every rate without the blocked checks.
- Stop rule: the run stops after 10 refusals in a row or 60 in total.
- Prior exposure: an exploratory pilot already showed this model 12 of the injected plans (one per
  rule). It flagged 11 and the safety filter blocked 1. No valid plan was shown to it as a judge.
- The natural plans and the direct condition are not run.
