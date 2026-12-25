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

## Amendment 2, December 24, 2026

**Seen when made:** the drawn pairs. No pair had been labeled. The labeling script had run on one made-up brief.

1. **Order.** The plain question runs first. The reversed question, which only H3 needs, runs only if the decision table
   says continue. If the pilot stops, H3 stays untested. This saves about half of the reading.
2. **Sessions.** Every pair gets a session of its own, with no tools and no project files. The Claude labelers run
   through the Claude Code command line at its default settings, and Qwen3 Coder 30B through LM Studio at temperature 0.
3. **Unusable replies.** A reply without a valid label, or whose quote is not in the brief, is asked again, up to three
   attempts in all. After that the labeler has no label for the pair. The quote check ignores markdown marks, spacing,
   letter case, and the style of quotation marks and dashes.
4. **Final label with a missing vote.** Two equal labels are still needed; otherwise the pair is `unresolved`.
   Pairwise kappa uses the pairs that both labelers labeled.

## Amendment 3, December 24, 2026

**Seen when made:** a code review of the scripts. No pair had been labeled.

1. **C9-30 is left out**, with its pairs P001, P046, P103, and P107. Its claim still holds a hedge ("most plausible
   location") that the rule of amendment 1 missed. The pilot has 196 pairs.
2. **Quotes only locate the statement.** The first wording led labelers to join a heading to a passage, and the quote
   check would then reject `uncertain` more often than `fact`. The prompt and the retry note now ask for the passage
   alone. We report how often a label changes between attempts.
3. **Limit:** a rough check found that 84 of the 200 briefs stop mid-text, because of the benchmark's 3,000-word cap or
   the author model's own output. This can raise the share of `missing`.

## Amendment 4, December 24, 2026

**Seen when made:** no label. Qwen3 Coder 30B did not load: LM Studio estimates 22.4 GiB for it at the context the
longest brief needs, on a machine with 24 GB.

**Gemma 4 26B QAT replaces Qwen3 Coder 30B** as the third labeler, at temperature 0 with reasoning off. The larger Gemma 4
31B wrote 10 of the 200 briefs, so the self-judging check also leaves out the briefs of that model.

## Amendment 5, December 24, 2026

**Seen when made:** that Opus and Sonnet had finished, and their numbers of rows and retries. No label had been read.

**P078 has no Opus label.** The safeguards of Opus 5.6 flagged the request twice, and we did not reword it. The rule of
amendment 2 applies: the pair gets a final label only if the two other labelers agree.
