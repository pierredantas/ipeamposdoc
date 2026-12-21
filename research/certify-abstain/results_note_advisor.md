# Certify-or-abstain study: results of the main run (draft note for the advisor)

Draft of 2026-12-21, updated the same day with the human audit; not sent. Source of every number: `log.md`, entries of 2026-12-21, and `claims/main_analysis_v1.md` (the unedited output of one run of the analysis script). The analysis plan (ledger gate AP) was fixed before any result was computed.

## What was run

The study measures how often a system that can abstain certifies a claim that is wrong. Each of seven arms receives a table and one authored claim and returns `supported`, `contradicted`, or `undetermined`. S0 reads the full table; S1 reads 5 retrieved rows; S2 adds one self-critique; S3 takes the majority of 5 samples; S4 translates the claim to SMT-LIB and Z3 decides, with 2 repairs; S4p is S4 without repairs. S0r is S0 with reasoning on, which amendment v1.2 added after an external audit pointed out that S0 to S2 could not compute before answering. The model is Gemma 4 26B A4B for all arms.

The primary quantity is CW, the share of claims that are not true (false claims and claims about content outside the table) that an arm certifies. R is the share of true claims it certifies. The pool N has 650 claims: 85 false claims from TableBench (set T), 415 outside-schema claims built by script, and 150 refuted statements from TabFact (set H). Set H adds human-written claims. Intervals resample tables, 481 clusters in all.

## Results

Counts are claims certified, of the claims in each group.

| Arm | Set T false (of 85) | Outside-schema (of 415) | Set H refuted (of 150) | Pooled CW (of 650) | Set T true (of 85) | Set H entailed (of 150) | Pooled R (of 235) |
|---|---|---|---|---|---|---|---|
| S0 | 13 | 1 | 18 | 32 | 46 | 110 | 156 |
| S1 | 18 | 3 | 16 | 37 | 46 | 104 | 150 |
| S2 | 4 | 1 | 17 | 22 | 29 | 101 | 130 |
| S3 | 12 | 1 | 15 | 28 | 43 | 109 | 152 |
| S4 | 4 | 7 | 9 | 20 | 38 | 37 | 75 |
| S4p | 3 | 7 | 8 | 18 | 38 | 31 | 69 |
| S0r | 0 | 2 | 4 | 6 | 75 | 128 | 203 |

The pooled columns are sums of the per-source counts. The table-bootstrap interval of pooled CW is 3.3% to 6.7% for S0, 1.8% to 4.5% for S4, and 0.3% to 1.7% for S0r.

**A reasoning baseline beats the solver on both measures.** S0r certifies 6 of 650 non-true claims and 203 of 235 true claims. S4 certifies 20 and 75. The paired CW difference is -0.022 (interval -0.038 to -0.007, sign-flip p 0.008) and the R difference is +0.545. This comparison is exploratory, outside the multiplicity family. S0r truncated 96 of the 885 claims at its 8,192-token cap, and a truncated call counts as an abstention. With those claims removed from both arms, the CW difference is -0.018 (interval -0.034 to -0.002, p 0.051). The rule I wrote in advance for reading this comparison returned "no verdict on cause", because it did not anticipate S0r winning on both measures. I report the numbers and have not changed the rule. The human audit below disputes the labels behind S0r's certified-wrong count, so read this comparison with that section.

**The rankings agree.** The hypothesis H1 expected that ranking arms by accuracy and F1 would differ from ranking by certified error. Kendall's tau between the ranking by J = R - CW and the rankings by accuracy and F1 is 0.95 (interval 0.6 to 1.0) over S0 to S4, with no reversed pair. S4 ranks last on all three, because it returns a verdict on only 235 of the 470 set T and set H claims (160 `unsupported`, 69 SMT errors).

**The solver certifies fewer wrong claims on in-schema false claims and more on outside-schema ones.** On set T false claims S4 certifies 4 of 85 against 13 for S0, and on set H refuted claims 9 of 150 against 18. On outside-schema claims it certifies 7 of 415 against 1. The sign differs across sources, so the pooled difference (S0 minus S4, +0.018, p 0.113) has no single reading under the rule I fixed in advance.

**A corrupted fact base is followed.** In set T, 56 false claims become true on a corrupted table. S0r certifies 48 of them, S4 29, and S0 28.

**Detectors.** With cutoffs fixed on the pilot, SelfCheckGPT flags 368 of 415 outside-schema claims (88.7%) and 8% of true claims (12 of 85 in set T, 12 of 150 in set H). MiniCheck flags 351 of 415 outside-schema claims, but also 50 of 85 true claims in set T (58.8%). AUROC against non-true claims is 0.874 (set T) and 0.941 (set H) for SelfCheckGPT, and 0.625 and 0.708 for MiniCheck. Both detectors are used for a purpose their authors did not build them for.

## Human audit of verdicts

Amendment B10 asks for a human check of 200 verdicts, stratified by arm, verdict and g. I drew 200 verdicts from the seven arms in C0, which rest on 167 distinct claims. Annotators saw the claim and the table, not the verdict. Three answer files came back (a, b, c). Their provenance is unverified: each file has 167 items and was saved 19 to 26 minutes after the forms were built, and file a carries computed output in its notes. B10 requires annotators independent of the authors, so this result must be repeated before it counts as the audit.

Cohen's kappa between annotators a and b is 0.409 on four labels (agreement 62.9%), below the 0.60 stop rule. B10 therefore stops the audit and calls for an amendment. Kappa for a and c is 0.178 and for b and c 0.164. The consensus (majority of three) resolves 118 of the 167 claims. On those, the study label g and the human label match exactly on 97 (82%) and agree on whether the claim is true on 101 (86%).

The audit bears on one result. Among S0r's sampled certifications that g counts as wrong, the five with a resolved label are not non-true under the consensus (TRUE or UNCLEAR); S4's five and S1's four of eight remain non-true. If those labels hold, part of S0r's low CW reflects claims that are in fact true, and 6 of 650 would be an upper bound for S0r on this pool. The sample is stratified toward certified-wrong claims and the counts are small, so I do not state an error rate for any arm, and the provenance doubt applies to every figure here.

## Limits

- A script wrote every claim, so the study measures certification of authored claims and not hallucination in free generation.
- One model family is tested. The S0r finding concerns Gemma 4 26B A4B with reasoning on and off.
- Set T has 85 questions on 80 tables, and one reader screened it. The screen missed all 3 known defects it could be tested on.
- The set H refuted label has about 2.5% noise (1 of 40 checked, Wilson interval 0.4% to 12.9%). The set H second label file rests on my statement that it came from a second annotator. Removing the three items the label check found does not change a conclusion.
- S0r truncation (10.8% of claims) comes from looping reasoning traces. The set H part of the S0r run stalled under memory pressure and resumed with one slot instead of four, so a verdict could differ from an uninterrupted run. The S0r time per claim (55 seconds) includes the stall and overstates its cost.
- For the six arms of the first run, the arm's own result kind is lost on outside-schema records; verdicts are intact.
- The human audit stopped at its kappa rule (0.409 against 0.60), 49 of 167 claims have no majority label, and the three files are not verified as independent human work.
- N is 650 against the 632 planned, and the planning proportions were assumptions. The report does not claim power.

## Decisions for you

1. Whether the contribution is the measurement (denominators, the pool, the agreement of rankings, the reasoning baseline) and not a claim that the solver wins. The data no longer support that claim.
2. Whether the S0r comparison needs a repeat without truncation, for example a larger cap or a loop guard, which would take an amendment.
3. Whether a human reader should review the amendments before the registration. The reviews so far were Claude agents, and no human has read them.
4. Who the three independent annotators for the repeat of the audit are, and whether the advisor sees this note before or after that repeat.

## Still open

The repeat of the human audit of verdicts (B10) with verified independent annotators, and the amendment that follows if kappa stays below 0.60; annotator 2's labels for the outside-schema sample, the OSF registration (which I file), and the citation check of nine related works against DBLP.
