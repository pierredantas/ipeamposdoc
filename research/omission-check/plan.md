# Omission check: plan, December 25, 2026

Written before any failure rate by item type was computed. Seen so far: the item wording, and the results in the
MA-Bench paper (arXiv 2610.19138), which already reports that 60.2% of failures are omissions and that assumption items
pass at 42.3%.

**Question.** Do LLM briefs fail the rubric items about uncertain information more often than comparable items?

**Data.** The verdicts of the `gpt-5.6` judge on positive rubric items: 540 capped and 600 uncapped briefs. No new label.

**Uncertain item.** Its question, pass condition, or source fact holds one of: assum*, uncertain, unconfirmed, unverified,
assessed, suspected, "low/moderate/medium confidence", "not established", "not confirmed", "information gap", "intelligence gap".

**Comparison.** Uncertain minus other failure rate within the same scenario, tier (extraction, synthesis, inference), and
weight, averaged with the number of uncertain items as weights. Interval: 95% bootstrap over the ten scenarios.

**Pass mark.** Worth pursuing only if the difference is at least 10 points with an interval above zero, in capped and in
uncapped briefs, and stays at least 10 points in both without step S6 (assumptions). Otherwise the idea is dropped.

**Limits.** A failed item may be wrong instead of missing. The word list is a rough sign of uncertainty. One judge.
