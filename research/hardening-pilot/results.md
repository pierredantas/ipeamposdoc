# Results of the hardening pilot, December 25, 2026

Labels come from three models. No person has checked them, so no rate here is ready to publish.

## Result under the frozen plan

| Measure | Value | 95% interval | Threshold |
|---|---|---|---|
| Hardening rate, 19 of 112 | 17.0% | 7.4% to 28.7% | 10% |
| Mean pairwise kappa | 0.601 | 0.495 to 0.707 | 0.60 |
| Explicit minus soft rate (H2) | +19.4 points | -0.4 to 36.5 | none |

The 196 pairs split into 93 uncertain, 81 missing, 19 fact, and 3 unresolved. Without the briefs of Claude and Gemma
models, the rate is 15.4% and kappa 0.614. The decision table says **continue**. H2 predicted a negative difference; the
observed one is positive and its interval includes zero. H3 was not tested.

## Post hoc checks

We ran these after reading the labels (`posthoc.py`). They do not replace the result above, but they weaken it.

1. **Three troop counts supply 11 of the 19 fact cases.** C2-15, C2-18, and C7-32 are unit sizes with "Moderate" beside
   them in the source. Amendment 1 had left out sizes marked "estimated", and these passed because their mark is a
   confidence level. Without them the rate is 7.9% (3.1% to 12.5%), 8 of 101, below the 10% threshold.
2. **Agreement passes because of missing votes.** Gemma has no label on 37 pairs, all rejected for the quote or the
   format. With the rejected labels kept, mean kappa is 0.518, below the threshold. Opus and Sonnet agree on 186 of 196
   pairs (kappa 0.921), but both are Claude models, and Sonnet also extracted the statements.
3. **Some of the other 8 cases are doubtful.** The two on C5-01 quote a sentence about the center of gravity, which is a
   different statement in the source. The clearest cases are the two on C9-11, where a moderate-confidence judgment about
   Russian exercises appears as fact.

## Reading

In this sample, models mostly kept the uncertainty of the source when they repeated a claim. The formal result is
"continue", but it depends on troop counts and on rejected answers. We do not take it as support for H1.

## Closed on December 25, 2026

Pierre closed the pilot after reading these results. The reversed question (H3) and the check of 100 pairs by a person were
not done, although the frozen rule said continue. The reason is the post hoc evidence above, so this is a decision made
after seeing the labels.
