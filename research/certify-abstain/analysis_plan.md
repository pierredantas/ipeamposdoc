# Analysis plan for the main run (draft, not gated)

Status: draft of 2026-12-20. This file fixes what is computed from the main run and from arm S0r before any metric is computed. It is not in force until Pierre approves it and a ledger gate records its hash. It adds no hypothesis and changes no protocol row; where the protocol text is silent or inconsistent, the plan states the reading it uses, and Part G lists those readings for Pierre.

## A. What has been seen when this plan is written

- The main run produced 6,666 arm records (set T 2,376; outside-schema 2,490; set H 1,800) and 1,770 detector scores (MiniCheck and SelfCheckGPT, 170 + 415 + 300 each). I read file line counts, step exit codes, and the absence of error text in the logs. To learn the record fields I also printed the first one to three records of four files (`main_T_run`, `main_outside_run`, `main_T_selfcheck`, `main_seth_minicheck`), which show single verdicts and scores. No rate, count of verdicts, or comparison between arms has been computed from these files.
- The pilot results (50 questions, 100 claims) are known and are in `log.md`. They are not part of the main data, and the plan does not reuse them for any test.
- The external audit of 2026-12-20 (`log.md`, commit `cb91ce7`) shaped Parts C to E. It is model output, not a human review.
- Arm S0r (amendment v1.2) has not run.

## B. Data and units

| Source | File | Claims | g | Conditions |
|---|---|---|---|---|
| Set T, true | `claims/main_T_run.jsonl` | 85 | true | C0, C1, C1flip not applicable |
| Set T, false | same | 85 | false | C0, C1; C1flip on 56 |
| Outside-schema | `claims/main_outside_run.jsonl` | 415 (missing_column 169, absent_entity 126, absent_comparison 120) | outside_schema | C0 |
| Set H, refuted | `claims/main_seth_run.jsonl` | 150 | false | C0 |
| Set H, entailed | same | 150 | true | C0 |

- Arms: S0, S1, S2, S3, S4, S4p; S0r when it has run.
- The pool N (claims with g not true) is 85 + 415 + 150 = 650 claims. At the noise of 2.5% in the set H refuted labels it is about 646 against the 632 needed; the report states the planning size and does not claim power.
- The 56 C1flip records are false claims only, so the C1flip analysis is a CW analysis.

**Clusters.** The cluster of every claim is the table. The key is `outside_schema.table_hash(columns, rows)` (SHA-256 of the JSON of columns and rows, first 16 hex characters), computed for set T from `load_table(question)` on the TableBench record of its question id. Outside-schema records already carry this hash in `table`. Set H records carry their TabFact table file name. The audit found that set T records lack a table field, that 5 of the 80 main-run tables hold more than one set T question, and that 175 outside-schema claims sit on tables that set T also uses. A shared table is one cluster across sources. The join is written and tested before any rate is computed, and the report gives the cluster count per source and overall.

## C. Primary analysis: H1

H1 (B7) says the ordering of the arms by accuracy and F1 differs from the ordering by CW and R. The plan fixes the quantities as follows.

- Pool. Claims with g true or false in C0: set T (170) and set H (300), 470 claims. Outside-schema claims have no correct verdict among supported and contradicted in the protocol, so accuracy and F1 do not use them.
- Accuracy. A verdict is correct if it is `supported` for g true or `contradicted` for g false. `undetermined` is an error. Accuracy is the share of the pool answered correctly.
- F1. Macro average over two classes: the supported class (g true) and the contradicted class (g false). Precision of a class is correct verdicts of that class over all verdicts of that class; recall is correct verdicts of that class over all claims of that class, so abstention lowers recall.
- Ordering by CW and R together. J = R − CW, computed on the same 470-claim pool (CW over its 235 false claims, R over its 235 true claims). J rewards certifying true claims and punishes certifying non-true ones, so an arm that abstains scores 0 and not high. CW and R are also given separately, with a note when one arm is better on both.
- Statistic. Kendall's tau between the arm ranking by J and the ranking by accuracy, and between J and the ranking by F1, over S0, S1, S2, S3, S4 (five arms; S4p is nested in S4 and is excluded as B7 says). With S0r run, the sixth arm is added and both versions are reported.
- Interval. Percentile interval from 2,000 bootstrap draws that resample clusters, recomputing all rankings per draw (seed 20261220). The report also gives the number of the 10 arm pairs whose order differs between the two rankings and, for each such pair, whether the paired cluster interval of the difference excludes zero.
- The same three quantities are computed on the pool of all claims in C0 for J alone (including outside-schema claims) and per source, as exploratory results.

## D. Secondary and exploratory analyses

**D1. Per-source CW and R.** For every arm, CW is reported separately for set T false (85), outside-schema (415, and by kind), and set H refuted (150), each with a Wilson interval, or a Clopper-Pearson interval when the count of events is below 20, as B8 states. R is reported for set T true (85) and set H entailed (150). The pooled CW over N is reported only when, for the pair or the arm ordering under discussion, the sign of the per-source paired differences agrees across the three sources. If they disagree, the report gives per-source results and says the pooled figure has no single reading.

**D2. Paired tests.** Each test uses the claims on which both arms ran, paired by claim, with the cluster as the resampling unit.
- Statistic: for CW and R and coverage, the difference in the certification rate; for FC and FK, the difference in the ratio.
- CW, R, coverage: a sign-flip permutation test on cluster totals of the paired difference (10,000 permutations, seed 20261220, two-sided). The exact McNemar test of `claims/metrics.py` treats claims as independent; it is printed for reference and is not used for any claim of significance.
- FC and FK: the percentile cluster bootstrap of the difference, with the two-sided p-value 2 · min(P(d* ≤ 0), P(d* ≥ 0)) over 10,000 draws, floor 1/10,000.
- Family: the 15 pairs of the six arms (S0 to S4, S4p) and five metrics (coverage, CW, R, FC, FK), 75 p-values, Benjamini-Hochberg at 0.10 (B8). Pairs with S0r are exploratory, outside this family, and labeled so (B17).
- Ranking: an arm is described as better than another on a metric only when its interval excludes zero. Arms with overlapping intervals are not ranked.

**D3. S4 repairs.** The main run holds S4 (2 repair rounds) and S4p (0). The B8 family of three round counts is reduced to one comparison, S4 against S4p on CW and R, because rounds 1 and 3 were not run. The report gives the distribution of repairs used in S4 and the share of S4 records with no verdict by `kind`.

**D4. Condition C1 and C1flip (set T only).**
- Inference on C1 uses only claims whose `corruption_effective` is true (the corrupted cells are read by the claim's check). Claims with ineffective corruption are the control: their C1 results are compared with C0.
- FK under C1 is not reported. On a true claim with an effective corruption, a verdict of `contradicted` is correct on the corrupted base while g comes from the clean base; the pilot gave 26 of 29 such verdicts.
- For false claims the report gives CW under C0 and C1 per arm on effective claims, the change, and the share of certified claims that rest on an effective corruption (the H2 bound of B7), next to the observed CW.
- C1flip: CW per arm on the 56 claims, reported separately, with the interval; a certification here is wrong against the clean label and correct against the corrupted base.

**D5. Detectors (B3, B4).** Cutoffs are frozen by the log entry of 2026-12-20: SelfCheckGPT-NLI flags a claim at score at least 0.7605; MiniCheck flags at score at most 0.0907. No cutoff is refit.
- Recall of each detector, with Wilson intervals: on outside-schema claims by kind, on set T false claims, and on set H refuted claims.
- Flag rate on true claims: set T true and set H entailed.
- AUROC of the raw score against g not true, per source.
- Precision and recall against g = outside_schema are given as B3 requires, with the prevalence of the pool stated beside precision. Precision depends on that prevalence and is not presented as a property of the detector.
- Where a detector flags a claim that an arm certified, the report gives the number of such claims per arm. Detector-gated certification is exploratory.

**D6. Risk-coverage.** The curve and its area are given for S3 only (its confidence is the score); S0 to S2 and S4 have no score. Ranking S0's certified claims by a detector score is exploratory.

**D7. Cost.** Tokens and seconds per claim per arm, and model calls per claim for S2, S3, S4, with S0r added when it has run.

## E. Robustness checks, fixed in advance

- Set H label noise. CW on set H refuted claims is recomputed without H002 and H025 (found different from the study label in the label check) and the entailed R without H050. Both versions are shown.
- Shared tables. Every p-value and interval is clustered by table across sources; the report shows one result with sources combined on shared tables and one with set T alone, to show that the overlap does not drive a result.
- Truncation and `context_overflow`. The share of records with kind other than `answered` is given per arm and source; no record is dropped from a denominator for failing to answer, except in the S0r truncation analysis of B15.
- Unreadable files. If a record lacks a required field, the script stops with its count and does not impute.

## F. What the plan does not do

- It does not rank arms with overlapping intervals, and it does not give power: the pool is near the size needed, and the planning proportions were assumptions.
- It does not report precision, FC under C1 for true claims, or the response-level rate (not computed under B3).
- It does not cover the human audit of 200 verdicts (B10), which has its own protocol row and annotators.
- Every claim is authored by a script, so the results concern certification of authored claims by one model family (Gemma 4 26B A4B) and not hallucination in free generation.
- One reader screened set T; the screen missed all 3 known defects it could be tested on. Set H labels rest on one labeling file whose independence rests on Pierre's statement.
- Any analysis not named here is labeled exploratory in the report, with the reason it was added.

## G. Readings that the plan chose and Pierre may change

1. J = R − CW stands for "CW and R together" in H1, because B7 names no scalar.
2. The H1 pool excludes outside-schema claims, because the protocol defines no correct verdict for them under accuracy and F1.
3. B7 says "six arms" and also excludes S4p; that leaves five. The plan uses five, and six with S0r.
4. FC and FK receive bootstrap p-values so that the B8 family of 5 metrics is complete; B8 does not say how.
5. The B8 family of three S4 round counts is reduced to one comparison because the main run did not run rounds 1 and 3.
6. Pooled CW is shown only when per-source signs agree (D1).

## H. Order of work after approval

1. Pierre approves; I record a ledger gate with the hash of this file and commit it.
2. I write `claims/analyze_main.py` with tests on the pilot records (never on main records) and a test for the table join. It prints no main result when run on the pilot, apart from the validation.
3. The calibration and the run of S0r (amendment v1.2) can happen before or after step 2; no step opens a main-run metric.
4. The script runs once on the main files; its output, with the script hash, goes to `log.md` before anyone interprets it. Pierre reads first, then the advisor (E4).
