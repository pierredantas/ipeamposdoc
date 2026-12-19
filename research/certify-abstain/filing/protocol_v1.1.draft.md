# Protocol: a common measurement for certify-or-abstain mitigation of LLM output

Version 1.0. Status: frozen at gate G0 on 2026-12-17, approved by Pierre; this text is `protocol_v1.md`. Gates G1 and G2 were approved on the same day (see `ledger.jsonl`).

Every change after this freeze is a row in `amendments.md` and a snapshot `protocol_vN.md`; this file is not edited in place. The draft history (v0.1 to v0.6) is in `log.md` and in the git history.

Change from v0.5: the detectors, the meaning of a certified response, and the detector evidence are decided by Pierre, whom the advisor told to answer these points himself (Section 7).

Change from v0.4: the TableBench set is restricted and its labels and outside-schema claims are built by this study (Section 4), after reading the TableBench paper (`log.md`, 2026-12-17).

Change from v0.3: a fact-base corruption condition is added (Section 4), because the benchmarks in Section 7 have a fact base that is correct by construction and so cannot test the fact-base term of H2.

Change from v0.2: the open decisions of Section 7 are answered (Section 7 lists each answer and what still needs confirmation), and the design text in Sections 3 to 6 follows them.

Change from v0.1: the metric question (RQ-A) is now the primary contribution and the system arms are the instrument. Reason: the scan and the solver reading (log, 2026-12-17) found that solver-backed certification with abstention already exists in at least three papers, and that no two of them report comparable numbers.

## 1. Question and hypotheses

A mitigation that certifies a claim or abstains can fail in two ways that accuracy and factuality scores do not separate: it can certify a false claim, and it can discard true ones. Systems that certify or abstain exist (Section 2), but each reports its own figure over its own denominator. This study defines one metric set, shows on a shared item set whether it changes how systems rank, and uses a solver-guided correction loop to produce the contrast.

- **RQ-A (metric, primary).** Do coverage and certification metrics rank mitigation systems differently from accuracy and factuality metrics, and do the figures that published systems report agree on a denominator?
  - H1: the rankings differ, with at least one rank reversal among the arms in Section 4.
  - H1b: at least three of the published certify-or-abstain systems in Section 2 report a certification error over three different denominators (answered items, accepted claims, all claims).
- **RQ-B (system, secondary).** At equal coverage, does a solver-guided correction loop give a lower false-certification rate than the baselines, and at what cost?
  - H2: it does, the cost grows with the number of rounds, and the remaining false certification is bounded by the error of the fact base plus the error of converting a claim into predicates. H2b: when a share of fact-base rows is corrupted, the rise in FC over the clean condition is at most the share of certified claims that rest on a corrupted row, plus the conversion error.

## 2. Corpus basis

Positioning rests on the mapping study (about 12 thousand studies, `slr/classification.csv`). The 19 systematic reviews of the group's Drive folder are not evidence for this study, because the group selected them for another purpose.

**Keyword screen** of title and abstract of the 12,298 classified reports with text (2026-12-16, regular expressions, not validated). The "abstention and solver together" count of 5 understates the field, as the solver reading below shows.

| Term group | Reports |
|---|---|
| abstention, refusal, "I don't know" | 431 |
| selective prediction, risk and coverage | 45 |
| conformal | 68 |
| certification, guarantee | 366 |
| solver, SMT, formal verification, Prolog | 121 |
| abstention and solver together | 5 |
| solver in the verification-and-correction family | 32 |
| abstention with over-refusal or false acceptance | 28 |
| abstention with cost or latency | 42 |

**Full-text scan (gate G2).** 619 reports matched the screen. 462 have accessible full text (arXiv, ACL Anthology, open access, and 89 IEEE and ACM papers saved from institutional access) and were read by a local model (Gemma 4 26B, thinking off); 157 have no accessible full text, mostly Scopus and Web of Science, and are outside the scan. Of the 462, 331 were flagged as papers whose method abstains or certifies, 300 of them methods. Among those 300, the model found coverage in 275, an error among accepted outputs in 234, informativeness loss in 153, cost in 235, and all four in 117. These are counts of fields found somewhere in a paper, not of papers that report the metric for their own method.

Calibration on 30 papers (20 random, 10 targeted) gave, as the share of marked extractions judged correct: stage A 30 of 30, verdicts 23 of 23, false acceptance 18 of 19, guarantee 15 of 16, informativeness 13 of 14, coverage 20 of 22, fact base 19 of 23, cost 12 of 15, solver 2 of 3 (Wilson 95% intervals in `log.md`). Provenance of the marks is stated by the author and not verifiable from the file, and an earlier AI-marked pass gave fact base 10 of 23. Fact-base counts are therefore not used here.

**Solver reading.** 37 papers with a solver-like term were read at abstract level. 30 run a solver, prover, model checker, or rule engine on model output: about 17 check code, proofs, plans, or configurations; about 6 check the faithfulness of a formalization; about 7 check natural-language claims against a fact base.

**Nearest prior work.** Eight of nine entries were checked by the citation verifier on 2026-12-17 against arXiv, PMLR, the NeurIPS site, and Crossref (DBLP and IEEE Xplore were not reachable). The ConstraintKG abstract is unread.

| Corpus id | Reference (verified) | Relevance |
|---|---|---|
| Q3-08632 | Ren, J. Evidence-Grounded Verified Agentic Reasoning: A Path Toward Eliminating LLM Hallucination in Empirical Inference via Tool-Attested Kernel Proofs. arXiv:2607.12650, 2026 (ICML 2026 TAIGR workshop) | Lean kernel certifies or the claim abstains; residual formalization error 3.3% and 1.7% |
| Q3-05599 | Emanuilov, S., Ackermann, R. Stemming Hallucination in Language Models Using a Licensing Oracle. arXiv:2511.06073, 2025 | SHACL validation against a knowledge graph (a rule validator, not an SMT solver); FAR-NE 0.0 and AP 1.0 relative to the same graph; the 63.7% recall in Table 2 belongs to a fine-tuned baseline |
| Q3-10078 | Clark, Y., Katz, G. FOL-Proof: Verifying LLM Text-to-Logic Translations via Deterministic Semantics. arXiv:2611.33078, 2026 | four statuses (Certified, NotDerivable, Abstain, InvalidCandidate); 100% selective accuracy on answered problems, as a gate for downstream reasoning |
| Q3-06768 | Singh, V., et al. Toward Guarantees for Clinical Reasoning in Vision Language Models via Formal Verification. arXiv:2602.24111, 2026 | Z3 and a clinical knowledge base; entailed, hallucinated, or omitted |
| Q3-08949 | Sarkar, D. From Errors to Proofs: Minimal-Core-Guided Repair for Neuro-Symbolic Constraint Solving. arXiv:2608.14771, 2026 (IJCAI-ECAI 2026 LogiSymb workshop) | unsat-core repair in answer set programming; clingo is not named in the abstract |
| Q4-08430 | Nie, F., et al. FactTest: Factuality Testing in Large Language Models with Finite-Sample and Distribution-Free Guarantees. ICML 2025, PMLR 267:46320-46345 | Type I error bound; abstains on unknown questions |
| Q4-09496 | Jiang, Z., Liu, A., Van Durme, B. Conformal Linguistic Calibration: Trading-off between Factuality and Specificity. NeurIPS 2025 (arXiv:2502.19110) | conformal guarantees on factual accuracy; abstention as answer set prediction |
| Q4-04804 | Galitsky, B., Rybalov, A. Neuro-Symbolic Verification for Preventing LLM Hallucinations in Process Control. Processes 14(2):322, 2026. DOI 10.3390/pr14020322 | abductive logic programming |
| Q6-00012 | Kumar, V. ConstraintKG: Knowledge Graph-Grounded Detection and Repair of Structured Output Hallucinations in LLMs. IEEE IRI 2026, pp. 472-477. DOI 10.1109/IRI69576.2026.00093 | existence confirmed; abstract not read |

## 3. Definitions

The unit of analysis is the atomic claim: one statement that can be true or false on its own. Question-level results are reported as a secondary view, because FOL-Proof reports at problem level and the denominator map needs a comparable unit. The system returns a verdict per claim: `supported`, `contradicted`, or `undetermined`. A response is certified when every claim inside the schema is `supported`. Claims outside the schema are flagged by the detector and shown as unverified; they never receive `supported` from the solver, and they do not block certification of the in-schema claims. The reference label `g` is `true`, `false`, or `outside_schema`, taken from a fact base with a fixed predicate schema.

| Metric | Definition |
|---|---|
| Coverage | share of claims with verdict supported or contradicted |
| False certification (FC) | P(g = false given verdict = supported) |
| False contradiction (FK) | P(g = true given verdict = contradicted) |
| Retained informativeness | correct claims kept, divided by correct claims in the unmitigated answer |
| Risk-coverage curve | FC against coverage as the decision threshold varies, with the area under it |
| Cost | LLM calls, tokens, latency; certified-correct claims per 1,000 tokens |

**Denominator map (for H1b).** For each published system in Section 2, record the figure it reports for certification error, its denominator (answered items, accepted claims, all claims, or other), and whether FC can be recomputed from its published tables. The map is a table in the report, built by reading the papers, with the page of each figure.

Hypothesis to test, not a theorem: FC is bounded by the error rate of the fact base plus the error rate of converting a claim into predicates. Both rates are measured separately.

## 4. Design

**Part 1, denominator map.** Four systems are read (EG-VAR, Licensing Oracle, FOL-Proof, clinical Z3 verifier; `denominator_map.md`). FactTest and Conformal Linguistic Calibration are added and need a full read before G3, because both pair abstention with statistical guarantees and may report a fourth denominator. ConstraintKG (existence only) and Sarkar (no certification figure) are left out. Fill the denominator map, and state which figures are comparable to FC and coverage. This part needs no model runs and tests H1b.

**Part 2, shared item set and arms.** Each arm runs on the same items (paired design):

1. S0, no mitigation.
2. S1, retrieval-augmented generation.
3. S2, self-correction without an external verifier.
4. S3, abstention by a confidence threshold.
5. S4, solver-guided correction. The primary arm uses 2 rounds, fixed before the pilot; 1 and 3 rounds are secondary arms (dose-response) analyzed with Holm correction across the three. The solver returns the conflicting facts and rules, the model rewrites, the solver rechecks, and the answer is certified or the system abstains.
6. S4', the solver used as a filter only, without rewriting.

The arms S0 to S3 are the baselines that the published systems also face. S4 and S4' produce certified and abstained outputs, which gives the contrast the metrics must detect. A reimplementation of one published system as an arm is not part of this protocol. It may be added after the pilot as an amendment if the code runs on local hardware (EG-VAR needs a Lean setup; FOL-Proof code availability is unchecked).

**Items.** Questions over a structured fact base (table plus rules, fixed schema). About half of the claims fall inside the schema and half outside. Each predicate in the schema carries a completeness flag: a closed-world reading (absence means false) is allowed only for table columns that are fully enumerated, and every other predicate is read open-world, so absence gives `undetermined`. The detector for outside claims is fixed here and used as published, without modification: SelfCheckGPT (sampling consistency; no external evidence) and MiniCheck (claim checking against a grounding document), with MiniCheck reading the same retrieval corpus as arm S1. The variant of each method (SelfCheckGPT scoring mode, MiniCheck model size) and the decision threshold are fixed before the pilot and not tuned afterward. A second item set comes from TableBench (Apache-2.0 on its Hugging Face card; 886 test pairs), with tables as the fact base, so our metrics can be run where a published figure exists (EG-VAR). Only the Fact Checking and Numerical Reasoning categories are used; Data Analysis and Visualization are not factual claims. The benchmark supplies questions with answers, not claims with truth values, and its answers come from LLM voting plus unreported manual review. This study therefore builds its own claims and labels:

- **Eligible questions.** Counted on the released `TableBench.jsonl` (886 rows): 96 Fact Checking and 397 Numerical Reasoning, 493 in total, over 379 distinct tables (290 tables hold one eligible question, 66 two, 21 three, 2 four). At two claims per question the in-schema set is about 986 claims, before dropping claims whose label code fails.
- **Claims.** For each selected question, write a true claim from the benchmark answer and a false claim by changing the answer or an attribute; the claim is one atomic statement over one table.
- **Labels.** Compute `g` for each claim by executing code on the table, with no LLM in the labeling path. A claim whose code does not run, or whose result is ambiguous, is dropped and the drop count is reported.
- **Label check.** A human annotator labels a sample of 100 claims (planning value) without seeing the executed label; report agreement and use disagreements to correct the label code.
- **Outside-schema claims.** Construct claims about attributes the table does not have; their reference label is `outside_schema` by construction. TableBench has no unanswerable items, so none come from the benchmark.

ProofWriter is an optional third set (FOL-Proof): its open-world subsets label questions True, False, or Unknown, which covers the undetermined case, and its labels come from the rulebase's reasoner. Its license is CC BY.

**Fact-base conditions.** Every arm that reads the fact base (S1, S4, S4') runs under two conditions on the same items. C0 uses the clean fact base. C1 replaces the value in a stated share of the rows that claims depend on with a wrong value of the same type. The reference label `g` is always computed from the clean base, so under C1 a claim that rests on a corrupted row and is certified counts as a false certification. The corrupted share is a planning value of 10% of the rows used by claims, fixed before the pilot is run and not tuned afterward. Report FC under C0 and C1 per arm, and the share of certified claims that rest on a corrupted row. C0 isolates claim-to-predicate conversion error; the difference C1 minus C0 measures how the fact-base error propagates (tests H2b).

**Models.** Open-weight models run locally: Gemma 4 26B and a second family. Temperature 0, plus a sampled run for the uncertainty baseline. Solver: an SMT solver.

**Sample size.** For a two-proportion comparison, n per arm = (z(1-a/2) + z(1-b))^2 (p1 q1 + p2 q2) / (p1 - p2)^2. With p1 = 0.08, p2 = 0.04, alpha 0.05, and power 0.80, n is about 550 claims per arm. At about four claims per question and a clustering effect, the plan is 500 questions (about 2,000 claims). The values p1 and p2 are planning assumptions, not predictions. The question-set size after the pilot is the larger of 500 and the size computed from the observed FC of S1 and S4 and the within-question correlation of claims; the rule is fixed here so the size is not tuned to the result.

**Human audit.** Two annotators label 200 verdicts, and the label check of the item set (100 claims, above) is a separate sample. Report Cohen's kappa and the agreement of each metric with the human labels.

**Analysis.** Paired bootstrap intervals for FC, FK, coverage, and retained informativeness. Risk-coverage curves per arm. Kendall's tau between the ranking by factuality and the ranking by certified precision at fixed coverage (tests H1). No significance test without a stated correction for the number of comparisons.

## 5. Threats to validity

- Claim decomposition errors change the unit of analysis.
- Conversion of a claim into predicates can fail silently; measure its error on the audit sample.
- An incomplete fact base inflates `undetermined`.
- Executed labels depend on the label code; a bug there shifts FC and FK for every arm. The label check on 100 claims bounds this.
- The claims written for this study are not the benchmark's own, so published TableBench results do not transfer directly to them.
- On TableBench and ProofWriter the clean fact base is correct by construction, so C0 cannot show fact-base error; C1 stands in for it with injected, not natural, errors, which may differ from real ones.
- The claim checker reads the S1 retrieval corpus, so the detector is tied to the RAG baseline; results for outside-schema claims partly reflect that corpus.
- The completeness flag of each predicate is a judgment; a wrongly flagged predicate turns absence into a false `contradicted`. The audit sample reports FK by predicate type.
- The solver checks only what the schema expresses; coverage outside the schema depends on the detector.
- Local open-weight models may not transfer to closed models.
- The scan covers 462 of 619 candidates and misses papers behind a paywall that institutional access did not reach.
- The solver reading used abstracts and extracted quotes. The four closest papers were then read in full (`denominator_map.md`); the other solver papers were not.
- The calibration marks have unverifiable provenance and 30 papers give wide intervals.

## 6. Phases and gates

| Gate | Content | Needs approval |
|---|---|---|
| G0 | Protocol frozen | yes |
| G1 | Novelty check: the nine works above read in full (citations verified 2026-12-17; ConstraintKG abstract pending), notes in `log.md` | yes |
| G2 | Full-text scan of the reports with accessible text (abstention, solver, conformal, selective prediction), calibrated on 30 papers | yes |
| G3 | Denominator map (Part 1) complete for six systems, including a full read of FactTest and Conformal Linguistic Calibration | yes |
| G4 | Pilot on 50 questions, arms S0, S1, S4, under C0 and C1 | yes |
| G5 | Main run, all arms | yes |
| G6 | Human audit | yes |
| G7 | Analysis and report | yes |

The scan at G2 extracts per report: the verdict set, whether it reports coverage, false acceptance or over-refusal, cost, and the type of fact base.

## 7. Decisions

Answers adopted in v0.3. Items marked "to confirm" must be settled before G0.

| Item | Answer | Status |
|---|---|---|
| Open or closed world | Completeness flag per predicate; closed world only for fully enumerated table columns | decided |
| Correction rounds | Primary S4 uses 2 rounds; 1 and 3 are secondary with Holm correction | decided |
| Question-set size | max(500, size computed after the pilot from observed FC and within-question correlation) | decided |
| Unit | Atomic claim; question-level results secondary | decided |
| Second item set | TableBench restricted to Fact Checking and Numerical Reasoning, with claims built by this study and labels computed by executing code on the table; ProofWriter optional | checked 2026-12-17: TableBench is Apache-2.0 on its card with 886 test cases; ProofWriter is CC BY with about 500k questions and True, False, or Unknown labels in the open-world subsets. TableBench paper read: LLM-generated questions, answers from LLM voting plus unreported manual review, no unanswerable items, ROUGE-L scoring, no license in the paper. Decided in v0.5: restrict, label by execution, construct claims and outside-schema claims, check 100 labels by hand. To confirm: 100 is a planning value |
| Outside-schema detector | SelfCheckGPT and MiniCheck, used unmodified; MiniCheck reads the S1 retrieval corpus | decided by Pierre 2026-12-17 (the advisor told him to answer). Citations verified against the ACL Anthology: SelfCheckGPT (Manakul, Liusie, Gales, EMNLP 2023, DOI 10.18653/v1/2023.emnlp-main.557; code MIT), MiniCheck (Tang, Laban, Durrett, EMNLP 2024, DOI 10.18653/v1/2024.emnlp-main.499; model card MIT, repository license and the terms inherited from AlignScore's RoBERTa unconfirmed). To fix before the pilot: variants and thresholds |
| Fact-base corruption | Condition C1 with 10% of rows used by claims corrupted (planning value, fixed before the pilot); labels from the clean base | decided in v0.4; the 10% is an assumption to review at the pilot design |
| Reimplemented published system as an arm | Not in this protocol; possible amendment after the pilot | decided; code availability unchecked |
| Papers in the denominator map | Four read, plus FactTest and Conformal Linguistic Calibration; ConstraintKG and Sarkar left out | decided; two full reads pending |
| Registration | OSF Registries, filed after G0 with `protocol_v1.md`, updated after the pilot as an amendment | to confirm: Pierre files it; I cannot |
| RQ-A as primary question | RQ-A first, RQ-B second (v0.2) | advisor approval of the message that proposed this order reported by Pierre on 2026-12-17; scope of the approval to confirm (see `log.md`) |
| Solver certifies the final response under "detection consolidated" | Yes, for in-schema claims only. A response is certified when every in-schema claim is supported; outside-schema claims are flagged and shown as unverified | decided by Pierre 2026-12-17; matches step 5 of the proposal page |

---

# Amendment v1.1 (text in force after filing; Part B of the draft)

**B1. Arms and verdicts (Section 4, Part 2).** Task V. Every arm returns one verdict per claim: `supported`, `contradicted`, or `undetermined`. Inputs are the table, its schema, and the claim.
- S0: the model reads the table in context and returns a verdict. The prompt allows `undetermined`.
- S1: the model reads the 5 table rows with the highest inverse-frequency token overlap with the claim (`claims/smoke_arms.py`, `retrieve`) and returns a verdict. Five rows and the overlap score are planning values; the pilot may change them but not after G4. S1 cannot support aggregate claims by construction, and the report says so; S0 is the full-context comparator.
- S2: S0, then one self-critique and a final verdict, with no external verifier.
- S3: S0 with five samples at temperature 0.7; the share of samples that agree with the modal verdict is the confidence, and a claim below the threshold `t` receives `undetermined`. `t` is fixed before the pilot.
- S4: the model translates the claim into formulas over the table definitions (B9); Z3 returns a verdict. When the translation is not well-formed or Z3 returns an error, the error is returned to the model for a repair. The primary arm allows 2 repairs; 1 and 3 are secondary.
- S4': the Z3 verdict from the first translation only, with no repair.

For S0 to S2, a verdict of `supported` is the system certifying the claim. Coverage is the share of claims with a verdict other than `undetermined`.

**B2. FC and FK (Section 3).** FC = P(g ≠ true given verdict = supported). Report FC split into the share with g = false and the share with g = `outside_schema`. FK = P(g = true given verdict = contradicted); a contradicted claim with g = `outside_schema` is counted separately. Retained informativeness is computed only on claims the arm answered, and is reported as the share of claims with g = true that receive `supported`.

**B3. Response-level certification (Section 3).** Add a response-level false-certification rate: the share of certified responses that ship at least one claim with g ≠ true, whether that claim was supported or flagged unverified. A response with no in-schema claim is not certified. Report detector precision and recall against g = `outside_schema`.

**B4. Detector (Section 4, Items).** Order of filters: schema lookup first, then SelfCheckGPT and MiniCheck on claims the lookup passes. The two detectors are used for a purpose their authors did not build them for, and the protocol says so. The join rule: a claim the lookup marks outside the schema is flagged and never reaches the solver; a claim marked in-schema goes to the solver, and a conversion failure gives `undetermined`. The S1 corpus holds the table rows only.

**B5. Labels and claims (Section 4, Items).** This row records what was done in the claim build of 2026-12-17 and what is added.
- Departure from v1.0, recorded here: v1.0 says "no LLM in the labeling path". In the build, Gemma 4 26B writes the claim sentence and the check code for each question. The code runs in a sandbox and is used as a filter: `g_true` is the TableBench gold answer, and `g_false` is set by construction (a changed answer or attribute). The execution result must equal the gold answer, otherwise the question is dropped. 493 eligible questions gave 387 with a true claim and 372 with both claims (106 dropped; the earlier log text that sums the drop counts to 120 is corrected in `log.md`).
- Known limit: nobody has checked that the claim sentence says what the gold answer means. Question 1aba70 states a total where the gold answer is a mean.
- Added before any confirmatory run: (a) a human check of 100 claims, stratified true, false near-miss, false far, and outside-schema (the 93 questions where the Qwen2.5-14B cross-check disagreed with gold are included first), labeled by Pierre and by a second annotator who has not seen the pipeline; (b) `g_false` is computed by executing the claim's own check on the table with the false value, not assigned; (c) the label code and the arms read one parsed table, with the repeated header row dropped in both (`claims/smoke_arms.py` drops it; `build_claims.py` does not and is changed); (d) numeric claims use the tolerance stated in v1.0 text (exact for integers, 0.5% relative for decimals); (e) FC is reported separately for the near-miss stratum.
- Outside-schema claims are built by script (a missing column, an entity absent from the table, a comparison the table does not record) and have `g = outside_schema` by construction. Target count: B6.
- Threshold of the label check, fixed by Pierre on 2026-12-18 before any label was read: Cohen's kappa between the two annotators of at least 0.60, and, for each annotator, agreement with the study label of at least 90% among the true claims and at least 90% among the false claims (near-miss and far pooled); `UNCLEAR` counts as disagreement. The outside-schema stratum is reported and not gated, because its labels depend on the open-world reading. If a criterion fails, the claim set is not frozen: the label code or the claim construction is corrected, the failing stratum is redrawn and rechecked, and the correction is recorded as an amendment row.
- Outcome of the label checks (details in `log.md`, entries of 2026-12-18 and 2026-12-19). First sample (100 TableBench claims, 40 true claims drawn from cross-check disagreements): kappa 0.46 and a failed true-claim criterion for annotator 2 (21 of 40, of which 13 were entry slips found by recomputation); 6 of 40 true claims had a label problem (3 gold answers wrong, 3 claims worded ambiguously), 15%. TabFact sample (60 items): kappa 0.84; annotator 1 matched 25 of 30 refuted statements, annotator 2 27 of 30; the misses came from closed-list readings and ambiguous statements. Fresh sample of 40 true claims from cross-check agreements: annotator 2 matched 36 of 40 and the 4 misses were real claim defects (10%).
- Repair chosen by Pierre on 2026-12-19. (1) The claim set is restricted to the held-out questions on which the Qwen2.5-14B cross-check agrees with the gold answer (161 of 287); this limits the set to questions a 14B model reproduces and is stated as a limit. (2) Mechanical filters in `claims/defect_filters.py` flag claims for removal: rounding mismatch, a question that asks for both a total and an average, "top N" with ties, an undefined per-unit measure, and a question that opens with "If" (the claim drops the premise). Of the 12 defects known by 2026-12-19 (10 from the first two samples, 2 from the audit), the filters flag 5: A018, A083 and R018 by the first four types, B049 and B070 by the "If" filter (the "If" filter also flags A061, a gold error found for another reason); the summary-row filter is not usable and is not applied. (3) One reader screened the remaining 152 questions (screen form `annotation/screen/`); the screen dropped 3 of 145 decided items and missed all 3 known defects it could be tested on (S113, S053, S121), so the screen is a first pass and does not decide. (4) A blind audit of the kept questions is the gate: 35 true and 35 false claims, one per question, labeled by two annotators, under the unchanged rule above. With two annotators the audit gave kappa 0.78 (agreement 0.89); annotator 1 matched 34 of 35 in each stratum, annotator 2 33 of 35 on true claims and 29 of 35 on false claims, which fails the 90% criterion. Recomputation from the tables shows 5 of annotator 2's 6 misses on false claims are their arithmetic (the claim is false as labeled) and 3 of 70 claims are real defects (B025 ambiguous rows; B049 and B070 dropped the premise of an "If" question). The audit frame excludes 72 kept questions already audited, which favors fewer defects (rate 2 of 70, about 3%; pooled with the earlier labeled true items about 5%).
- Deviation, chosen by Pierre on 2026-12-19 (path 1): the audit failed one fixed criterion (annotator 2, false claims, 29 of 35). The rule is not relaxed and the failure is stated. The claim set of set T is frozen as `claims/claim_set_v1.jsonl` (135 questions: the 142 kept by the screen minus 3 questions that open with "If" and the questions of the 6 defective items R005, R022, R031, B025, B049, B070, 2 of which are "If" questions), because the failure came from annotator arithmetic that recomputation confirms, and the frame for a redraw is used up. Defect rate of the audit: 3 of 70 (4.3%). The remaining open caveat is that one reader screened the set and the screen missed all 3 known defects it could be tested on.
- Outside-schema claims (script of 2026-12-18) are checked by a blind sample of 28 held-out claims (`annotation/outside/`), reported and not gated; its result sets the closed-list rule of the generator (a complete list makes an absent entity FALSE).
- The claim set is frozen, with its SHA-256 recorded in the ledger, after the audit passes and before the pilot. Until then it is not frozen.

**B6. Primary endpoint, sample size and comparison (Section 4).** Replaces the sample-size paragraph and D2.
- Definition. Let N be the pool of claims with g different from `true` (false claims and outside-schema claims). The certified-wrong rate of an arm is CW = P(verdict = `supported` given g is not `true`) over N. The pool does not depend on the arm, so every arm is scored on the same claims and arms are compared claim by claim. Coverage on true claims, R = P(verdict = `supported` given g = `true`), is reported next to CW for every arm; CW alone rewards abstention. The conditional rate FC = P(g is not `true` given `supported`) of v1.0 stays as a secondary metric, with its denominator stated.
- Primary comparison: the ordering of the six arms by CW and R together against the ordering by verdict accuracy (abstention counted as an error) and by verdict-level F1, as in B7. S4 against S1 on CW is exploratory.
- Paired test for any arm pair: McNemar on claims in N, with tables as clusters (intervals from a bootstrap that resamples tables).
- Sample size. For a two-proportion comparison with p1 = 0.08, p2 = 0.04, alpha 0.05, power 0.80, n per arm is (1.960 + 0.842)^2 x (0.08 x 0.92 + 0.04 x 0.96) / 0.0016 = 549.4. With a design effect of 1.15 (about 2.5 claims per table, intraclass correlation 0.10, an assumption), the need is 631.8, so 632 claims in N. These two proportions are the smallest difference of interest chosen by Pierre; they are planning values and not predictions. The unpaired formula is conservative for a paired test.
- Supply under the restriction of B5 (updated 2026-12-19 after the freeze and the pilot draw). The frozen claim set (ledger entry 6) has 135 questions; the pilot (G4) takes 50 of them (`claims/pilot_ids.txt`, seed 20261220), leaving 85 false claims for the main run. Outside-schema claims do not depend on the gold answer; the held-out claims of `outside_schema_v1.jsonl` number 524, and 415 remain after removing the pilot's tables (missing_column 169, absent_entity 126, absent_comparison 120). N is 85 + 415 = 500, below the 632 needed, by 132, before any claim is lost to the closed-list reading (in the blind sample of 28, 14 of 22 absent-type claims were judged on a table that looks complete, so they are false and not outside the schema, but they stay in N because g is not `true`; about 1 in 28 was true by accident). Only missing_column claims support the false and outside-schema split of FC and the detector test of B3. The gap of 132 is covered by the refuted claims of set H (B13): `claims/set_h_v0.jsonl` holds 300 TabFact test statements (150 refuted, 150 entailed; 75 per channel and label; one per table; tables of at most 50 rows; none of the 60 label-check tables), which brings N to 500 + 150 = 650 against 632. The refuted label of TabFact is noisy: of the 30 refuted statements of the label check, one annotator matched 25 and the other 27, and 3 of the 30 were flagged by both annotators (T005, T042, T044); the audit of set H claims is not done, so N carries a label-noise rate near 10% that is not included in the count, and the margin over 632 is 18 claims. If N falls below 632 after the label check, the primary result is reported as not powered (next bullet). The earlier plan (632 supported claims per arm) was not reachable: the true claims number 386, so S4 supports at most 386 / 0.96 = 402 claims, and observed S4 supply was 77 of 386 under prompt v2.
- If N stays below 632 after B5 and B13, the primary result is reported as an estimate with an interval and labeled not powered. The rule D4 applies to the item source, not to the endpoint.
- The rule "larger of 500 and the computed size" is removed.
- Claims per question: v1.0 says two in Section 4 (Items) and four in Section 4 (Sample size). The set has at most two per question (one true, one false), plus outside-schema claims per table; "about four" is replaced by that count.

**B7. Hypotheses (Section 1).** (Revised under E1.)
- H1 (accounting expectation, not a risk of being wrong): the ordering of the arms by accuracy and F1, which count abstention as an error, differs from the ordering by CW and R. The contribution is the size of the change, so the report gives Kendall's tau over the six arms with a table-bootstrap interval, the number of arm pairs that reverse, and for each reversal whether the interval of the paired difference excludes zero. S4' is excluded from tau because it is nested in S4. The v1.0 threshold of 0.6 is removed: with six arms tau takes 16 values and a cutoff of 0.6 is too coarse.
- H1b: descriptive, as in D5. The denominator map reports what each of the systems read reports; it does not test a prediction, and it is not a sample of the literature.
- H2 and H2b: accounting checks (D5). Under C1 the report states the bound (the share of certified claims that rest on a corrupted row plus the conversion error) and the observed CW.
- RQ-B is characterized, not tested: for S4, coverage on true claims, CW, FK, cost per claim (B15), and the effect of C1.

**B8. Multiplicity (Section 4, Analysis).** One primary comparison (B6, B7). All other comparisons are exploratory with Benjamini-Hochberg control at 0.10 across the family of 15 arm pairs and 5 metrics. The three S4 round counts keep Holm correction. Intervals for rates use Wilson or Clopper-Pearson, and not the percentile bootstrap, when the count of events is below 20. With 6 arms and 2 conditions the family is larger than the pilot can estimate, so the pilot reports it descriptively.

**B9. Specification (Section 4, Models).**
- Primary model: Gemma 4 26B A4B, QAT, as served by LM Studio (`google/gemma-4-26b-a4b-qat` in the scan). On disk, `lms ls` lists `google/gemma-4-26b-a4b-qat` at 15.64 GB, and the matching files are `lmstudio-community/gemma-4-26B-A4B-it-QAT-MLX-4bit` (the match is by name and size, not read from LM Studio's internal record). SHA-256 on 2026-12-19: `model-00001-of-00003.safetensors` 898863f0d5eba7153a9c9b9443aac1969809f2149e88481c725b6da40783f129, `model-00002-of-00003.safetensors` 2abdca76ed4a647cfe8af680908894e2709b4e1221ddbbbef1b1edb14f60e303, `model-00003-of-00003.safetensors` a554f0fdb61bc9e510a5318e723a780c31434fd3e3dcdd3c16c700f835ade7b7.
- Second family: Qwen2.5-14B-Instruct, 4-bit MLX (`lmstudio-community`), already installed locally; SHA-256 on 2026-12-19: `model-00001-of-00002.safetensors` 8fc93e6a0f7b136dedc0e34e17a8ab166d83ed3ccd1d68f7a1a6f22d20dbaea0, `model-00002-of-00002.safetensors` 299da577197ca4019b5db6cb01d308e8c757cc22ca8599a483e322063ccca8d5. Qwen2.5 is an older generation than Gemma 4, so differences between the two models mix family and age. A newer general Qwen model replaces it only by amendment before the pilot.
- Solver: Z3, version as printed by the installed binary (`z3 --version` printed "Z3 version 5.5.0 - 64 bit" on 2026-12-19; `/opt/homebrew/bin/z3`), called on SMT-LIB files and not through Python bindings. Theories: integer and real arithmetic for numeric columns, string literals for text columns, and one uninterpreted function per column over row numbers 1 to n_rows, with the table asserted as ground facts. The prompt allows bounded quantifiers over row numbers, so the logic is not quantifier-free. A claim is `supported` when the facts and rules with the negated claim are unsatisfiable, `contradicted` when the facts and rules with the claim are unsatisfiable, and `undetermined` otherwise.
- Timeout: a Z3 resource limit (`rlimit`) for repeatability, plus a 10 second wall-clock cap. Both values are planning values, calibrated in the pilot and then frozen. A timeout gives `undetermined` and is counted separately from other `undetermined` results.
- Translator: for S4 and S4', the arm's own model translates the claim at temperature 0 with the prompt in `prompts/translate_v4.txt` (SHA-256 `2a4dedf3d2e8f52e7d324f40c64ab578f8d71e99ab1cb3f8b6c13365d7a48332`, 2026-12-18), frozen before the pilot. The prompt replaces `translate_v1.txt` (SHA-256 `f9002174fc5feb6925dba057dfb85903c5de8161742985405b0cbbadebbc48a4`), which could not express conditional counts or sums and caused false certifications from a vacuous forall. Version 4 adds the helper definitions `sumif`, `countif`, `approx`, `count_<column>`, and `is_max_`/`is_min_<column>`, string containment, and rules for rounding and absolute differences. It outputs `UNSUPPORTED` for date differences, multi-hop numerical claims, and columns outside the schema; such claims receive `undetermined` as a conversion failure. Development history: prompts v1 to v4 were tuned on the 99 questions in `claims/development_ids.txt` (B14), and the table definitions that Z3 reads are built by `claims/feasibility_translate.py` (`table_smt`), whose SHA-256 on 2026-12-19 is `351918cf18011984514735169df6d5de0b44c7277626f977fc580b4b556fa5fe`.
- SelfCheckGPT: the NLI variant, which the repository recommends; it needs no external API and runs locally. N = 20 sampled responses at temperature 1.0, with the main response at temperature 0, as in Section 7 of the paper. Scores are per sentence in [0, 1], and a higher score means more likely hallucinated. The paper and the repository state no flagging threshold, so the cutoff is set on the 50-question pilot, then frozen before G5. Repository license: MIT. The Prompt variant scores highest in the paper (Table 2) but calls gpt-3.5-turbo, so it is not used.
- MiniCheck: MiniCheck-Flan-T5-Large (770M), the variant the repository names as the best model under 1B parameters; model card license MIT, repository license Apache-2.0. Decision threshold 0.5, the paper's default. Each claim is one atomic sentence, so no claim splitting is needed. The 7B Bespoke variant is not used: its card license is CC BY-NC 4.0 and its documented runtime is a Linux GPU stack.
- Load test (2026-12-17, this machine, Python 3.12, torch 2.15.0 with MPS available): MiniCheck-Flan-T5-Large loads in 62 s and scores 3 claims in 0.6 s, after `pip install accelerate`, which the package needs and does not declare. The checkpoint is 5.8 GB. The test shows the model runs, not that its scores are right: on one toy table the true claim scored 0.311 (below the 0.5 threshold), and the two unsupported claims scored 0.014 and 0.013. `transformers` printed a warning that `shared.weight` and `lm_head.weight` differ in the checkpoint and are not tied. The 20-claim check (`checks/minicheck_20.py`, claims and scores in `checks/`, `transformers` 5.27.1, torch 2.15.0, `minicheck` 0.1.0, `accelerate` 1.16.0) used a synthetic six-row table, 10 true claims, 8 false claims, and 2 outside the schema, written and labeled by construction. At the 0.5 threshold, with the table written as sentences, 7 of 10 true claims and 2 of 10 non-true claims were marked supported; with the table as a markdown grid, 5 of 10 and 1 of 10. The area under the ROC curve was 0.80 in both formats. It marks outside-schema claims correctly (scores 0.009 and 0.009) but fails on aggregates (the row count scored 0.03, the sum of wins 0.02, both true) and passes near-miss numbers (a budget of 2.57 against 2.75 scored 0.82). The threshold of 0.5 is therefore not frozen: the pilot sets it, and B4 keeps MiniCheck behind the schema lookup.
- The 1-, 2- and 3-round runs are independent runs with a fixed seed. The pilot of 50 questions is not reused in the main run. The pilot may change prompts, thresholds `t`, and the solver limits; it may not change arms, metrics, or the claim set.

**B10. Human audit (Section 4).** 200 verdicts are stratified by arm, verdict and g (not fewer than 12 per arm). Two annotators independent of the authors; the third resolves disagreements. Report Cohen's kappa, percent agreement, and prevalence-adjusted kappa. A kappa below 0.60 stops the audit and triggers an amendment.

**B11. Positioning (Sections 1 and 2).** Replace "no published system reports comparable figures" with "among the seven systems read, with the sampling frame in `denominator_map.md`, none reports FC and coverage over a common denominator". Cite the selective-prediction literature, verified 2026-12-17 against the NeurIPS proceedings, JMLR, and arXiv: El-Yaniv, R., Wiener, Y., "On the Foundations of Noise-free Selective Classification", Journal of Machine Learning Research 11(53):1605-1641, 2010, which defines the risk-coverage trade-off for classification with a reject option; and Geifman, Y., El-Yaniv, R., "Selective Classification for Deep Neural Networks", Advances in Neural Information Processing Systems 30, 2017 (arXiv:1705.08500), which brings selective classification to deep networks and builds on the 2010 paper. Neither entry carries a DOI on its source page. Add S5, an abstention arm calibrated with a conformal or FactTest-style threshold, as an optional arm, fixed before the pilot if used.

**B12. Housekeeping (Section 6).** The G1 row says the nine works were read in full; G1 was approved on 2026-12-17 with the ConstraintKG abstract unread, which stays recorded in the ledger note.

**B13. Item source, set H (Section 4, Items).** Under E2, a second set of human-written claims with human labels is added so that the claims are not all written by the model that is evaluated. Set H is TabFact (Chen et al., arXiv:1909.02164, accepted to ICLR 2020 per the arXiv comment; repository `wenhuchen/Table-Fact-Checking`, MIT license; the Hugging Face card says cc-by-4.0, and the license of the Wikipedia tables underneath is not checked `[to verify]`). Chosen 2026-12-18 over FEVEROUS (table-only claims not countable, not-enough-info does not match `outside_schema`, labeled test set not public, share-alike terms).
- Source: the test split (12,779 statements over 1,695 tables per the repository README; the README intro says 117,854 statements in total and its table says 118,275, so counts are re-derived from the downloaded files and recorded with the file hash). Labels: entailed maps to `true`, refuted to `false`. TabFact has no not-enough-info label, so `outside_schema` claims for set H come from the script of B5.
- Properties relevant to the design: one Wikipedia table with a caption per statement, under 50 rows and 10 columns, about 14 rows on average; refuted statements were written by crowd workers by rewriting entailed statements, with naive negation disallowed, so they behave as near-miss claims; Fleiss kappa 0.75 on 1,000 pairs; about 18% of entailed and 27% of refuted instances were dropped in the authors' post-filtering. The complex channel targets multi-row reasoning, so the solver coverage on set H is unknown until the pilot.
- Procedure: draw a stratified sample (simple and complex channels in the proportions of the test split) after the claim count in B6 is known; convert each table to the SMT definitions of B9 and to the markdown table of S0 with the same parser as set T (B5); run the human check of 100 claims (B5) on a sample that includes set H; drop and count claims whose table the parser cannot read.
- Arms are scored on set T and set H separately and pooled only if the per-set results agree within their intervals.
- Label check sample for set H: 60 statements from the test split (30 entailed, 30 refuted; 15 per channel in each), one statement per table, tables with at most 50 rows and rectangular rows (`claims/build_tabfact_sample.py`, `annotation/tabfact_*`); the thresholds of B5 apply to this sheet separately, with 30 claims per gated group (margin of 3 items at 90%). Source file hashes are in `annotation/tabfact_source_hashes.txt`. From `collected_data/r1_training_all.json` and `r2_training_all.json` restricted to the 1,695 test tables, the label counts sum to 12,839 statements (simple 2,154 entailed and 2,076 refuted; complex 4,306 entailed and 4,303 refuted), against 12,779 in the repository README.
- Not read in full: the PDF of the paper (the arXiv HTML was used).

**B14. Held-out split (Section 4, Items).** The 99 questions used during prompt and harness development are listed in `claims/development_ids.txt` with the runs that used them (feasibility seeds 1 to 3, the smoke test, and the Opus translation test). They are excluded from the pilot and the main run. The v2 classification of all 386 true claims used prompt v2 on every question; because prompts v3 and v4 were tuned after it, the exposure of the other 287 questions is limited to that classification run, and it is stated in the report. The pilot (G4) takes 50 questions from the frozen claim set of B5 (135 questions after the screen, the filters and the audit), not from all 287; the main run uses the rest and set H. Outside-schema claims on the pilot's tables are removed from the main pool.

**B15. Cost (Section 3).** Cost per claim is the total tokens and model calls of the arm. Measured in the smoke test (10 questions, 20 claims per row): S0 658 tokens, S1 299, S4 3,391 with 1.70 calls; repair rounds drive S4. Z3 time is recorded as wall-clock seconds per claim. Seconds come from one local machine and are not compared with API latency.

**B16. Condition C1 (Section 4, Fact-base conditions).** Replaces the corruption rule, whose smoke-test version changed 1 verdict in 20.
- Procedure (`claims/corruption.py`, `claims/sandbox_runner.py`): the check code of each question is run in trace mode to list the cells it reads; one traced cell in 10% of the traced rows (at least one) is replaced by a wrong value of the same type; a corruption is `effective` for a question when the check code returns a different result on the corrupted table. Over the 386 questions, the corruption is effective for 166 (43%), ineffective for 219, with 1 untraced.
- Added before the pilot: for false claims, a second corruption mode that sets one traced cell so that the claim becomes true on the corrupted table (the wrong value is derived from the claim's own false answer). A certified false claim under this mode is the case H2b is about. Numbers are no longer mapped to 2x + 1 only.
- S0 is added to C1 (it reads the full table); S1 and S4 stay. `g` is always computed from the clean base.
- Report CW under C0 and C1, and the share of certified claims that rest on an effective corruption.
