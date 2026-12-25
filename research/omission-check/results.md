# Omission check: results, December 25, 2026

**Decision under plan.md: dropped.** Briefs do not fail items about uncertain information more often than comparable
items. Every estimate is slightly negative and every interval includes zero.

| Briefs | Items | Uncertain minus other failure rate | 95% interval |
|---|---|---|---|
| 540 capped | all steps, 160 uncertain items | -5.1 points | -10.4 to +2.2 |
| 540 capped | without S6, 83 uncertain items | -5.3 points | -12.5 to +0.8 |
| 600 uncapped | all steps, 160 uncertain items | -2.2 points | -7.2 to +4.6 |
| 600 uncapped | without S6, 83 uncertain items | -3.6 points | -10.0 to +4.4 |

Of 165 uncertain items, 5 had no comparable item in the same scenario, tier, and weight.

The broader claim, that LLM briefs leave out content that matters, is already in the MA-Bench paper (arXiv 2610.19138):
60.2% of failed positive items are omissions, and "Critically important" items pass at 56.9%.

The limits in plan.md apply. The word list is rough, a failed item may be wrong instead of missing, and we used one judge.
