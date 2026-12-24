# Amendments to plan version 1

Each entry has a number, a date, the change, the reason, and which labels or results had been seen when it was made.
A change to a hypothesis, measure, or threshold made after seeing labels is marked **post hoc**, and the result under
the original rule is reported too.

## Amendment 1, December 24, 2026

**Seen when made:** the extracted statements. No brief had been labeled and no pair had been drawn.

1. **Statements left out**, besides those confirmed elsewhere, because the extraction agents treated them differently or
   because the labels would have no clear meaning:
   - high confidence or near certainty: stating them as fact is a milder error than the one under study;
   - marked only as an estimate or as reported, with no other mark;
   - the claim itself still holds a hedge (may, might, could, would, possible, probable, potential, likely), so `fact`
     and `uncertain` cannot be told apart.
   `exclusion()` in `sample.py` applies the rule to all scenarios.
2. **Labelers also see the cue.** The mark is sometimes in a heading above the quote, such as "Assumptions".

**Recorded limits of the extraction**

- Five Claude Sonnet 5.6 agents did it, two scenarios each. The same model is one of the three labelers.
- The instructions capped each scenario at 40 statements. C4, C6, C7, C8, C9, and C10 reached it, and the agents chose
  what to keep. The list is therefore not a complete census of uncertain statements.
- After the rule, C2 has no soft statement and C3, C8, and C10 have one each, so H2 rests on fewer than two soft
  statements per scenario there.
- We read the usable statements and a sample of 22 of the 102 confirmations. Some confirmations are weak, which removes
  valid statements but adds no wrong ones.
