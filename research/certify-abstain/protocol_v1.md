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
