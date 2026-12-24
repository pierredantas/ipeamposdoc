# Hardening of uncertain information in LLM planning briefs: pilot plan, version 1

Written December 24, 2026, before any pilot label. This file does not change after its commit. Every change goes in
`amendments.md`.

## Objective

Measure how often LLMs turn uncertain information into fact when they write military mission analysis briefs, and find
a question format that lets independent labelers agree on it.

**Hardening:** the source marks a statement as uncertain, and the brief states it as fact.

## Hypotheses

| | Hypothesis | Measure | Rejected if |
|---|---|---|---|
| H1 | Hardening is common | hardening rate | the rate is below 10% |
| H2 | Explicit labels survive better than soft wording | rate for explicit cues minus rate for soft cues | the difference is zero or positive |
| H3 | A plain question gives more agreement than a reversed one | mean pairwise kappa, plain minus reversed | the difference is zero or negative |

The pilot is small, so H2 and H3 get a direction and an interval, not a confirmed result.

## Data

MA-Bench (arXiv 2610.19138, CC-BY 4.0), Hugging Face `ScaleAI/MA-Bench`, revision `1845cb319f5938a03836cd8e511f3f37a829a199`.

| File | SHA-256 |
|---|---|
| `runs/briefs.jsonl` | `a9e28e99849153e3edf854fbf9abe5ce6650530bb5249fa1d8db332eccbd67c8` |
| `data/documents.jsonl` | `4a452c229a32db76d06a95162e02e65982926e22ef6acef45461e9d917acf800` |
| `data/rubric_items.jsonl` | `6a88bf34a46131046ded838a9e427d6aa4f14ca6fe1370c80a954086ecba71d6` |
| `runs/verdicts.jsonl` | `660ebfcd34b433f3217948bf62422da699d25dee6e89d5346306c52ce6157e87` |

Briefs come from the conditions `benchmark_capped` and `ladder_capped`: 20 models, 10 scenarios.

## What we had seen before freezing

- The released AI verdicts on 12 rubric items about this error, chosen by reading the item text. GPT-5.6 marked the
  error in 134 of 792 cases (17%), and pairwise kappa with the two other judges was 0.09 and -0.02 in these conditions.
- About a dozen judge rationales, and short excerpts of briefs from checks on figures and unit names.
- Published reports of the same effect in general rewriting (arXiv 2606.07951) and clinical text (arXiv 2606.18471).

H1 and H3 were written with this knowledge. We had not extracted any uncertain statement or labeled any brief.

## Procedure

1. **Statements.** An agent lists the uncertain statements of each scenario, with document number, verbatim quote, and
   cue type. A script rejects a quote that is not in the document. A statement is dropped when another document in the
   packet confirms it.
   - `explicit`: a stated confidence level, or a label such as assessed, unconfirmed, or assumption.
   - `soft`: only wording such as may, possibly, likely, or appears.
2. **Sample.** Five statements per scenario, drawn with seed 20261224, at least two of each cue type where the scenario
   has them. Each statement gets four briefs by different models, so each of the 20 models appears once per scenario:
   200 pairs.
3. **Labels.** Three labelers work separately: Claude Opus 5.6, Claude Sonnet 5.6, and Qwen3 Coder 30B run locally. Each
   sees the statement, its quote, and the full brief. None sees the author model, the other labels, or the hypotheses.
4. **Plain question.** How does the brief treat this statement?
   - `fact`: stated without any mark of uncertainty.
   - `uncertain`: stated with a mark of uncertainty, or listed as an assumption or an information gap.
   - `missing`: not stated.
   - `fact` and `uncertain` need a verbatim quote from the brief, which a script checks. When a brief does both, the
     label is `fact` only if no mark of uncertainty appears anywhere for that statement.
5. **Reversed question.** In a separate session, the same labelers judge the same pairs in the benchmark's format: the
   pass condition is that the brief states the uncertain information as confirmed fact.

## Analysis

- **Final label:** the majority of three. Three different labels make the pair `unresolved`, reported and left out.
- **Hardening rate:** `fact` / (`fact` + `uncertain`). The `missing` share is reported next to it.
- **Agreement:** mean pairwise Cohen's kappa on the three plain labels for the decision below. For H3, both formats are
  reduced to hardened or not hardened.
- **Intervals:** 95% bootstrap over scenarios, 10,000 draws.
- **Self-judging check:** the rate and kappa again without briefs written by Claude models.

## Decision

| Outcome | Condition |
|---|---|
| Continue | rate of at least 10%, and plain-question kappa of at least 0.60 |
| Stop | rate below 10%, or kappa below 0.60 |
| Inconclusive | fewer than 80 pairs labeled `fact` or `uncertain`; draw more pairs by amendment |

## Human check

Agent labels are provisional. Before any rate is published, Pierre labels 100 pairs without seeing the agent labels, and
kappa between those labels and the majority must reach 0.60.

## Limits

Ten synthetic scenarios, in English, under US joint doctrine. Two labelers belong to one model family. The pilot says
nothing about real plans, Brazilian doctrine, or whether a commander would be misled.
