# Protocol: a common measurement for certify-or-abstain mitigation of LLM output

Version 0.2, draft. Status: not frozen, no gate approved. Last edit: 2026-12-17 (citations verified).

Until gate G0 passes, edit this file and note the edit in `log.md`. After G0, every change is a row in `amendments.md` and a snapshot `protocol_vN.md`.

Change from v0.1: the metric question (RQ-A) is now the primary contribution and the system arms are the instrument. Reason: the scan and the solver reading (log, 2026-12-17) found that solver-backed certification with abstention already exists in at least three papers, and that no two of them report comparable numbers.

## 1. Question and hypotheses

A mitigation that certifies a claim or abstains can fail in two ways that accuracy and factuality scores do not separate: it can certify a false claim, and it can discard true ones. Systems that certify or abstain exist (Section 2), but each reports its own figure over its own denominator. This study defines one metric set, shows on a shared item set whether it changes how systems rank, and uses a solver-guided correction loop to produce the contrast.

- **RQ-A (metric, primary).** Do coverage and certification metrics rank mitigation systems differently from accuracy and factuality metrics, and do the figures that published systems report agree on a denominator?
  - H1: the rankings differ, with at least one rank reversal among the arms in Section 4.
  - H1b: at least three of the published certify-or-abstain systems in Section 2 report a certification error over three different denominators (answered items, accepted claims, all claims).
- **RQ-B (system, secondary).** At equal coverage, does a solver-guided correction loop give a lower false-certification rate than the baselines, and at what cost?
  - H2: it does, the cost grows with the number of rounds, and the remaining false certification is bounded by the error of the fact base plus the error of converting a claim into predicates.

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

An atomic claim is one statement that can be true or false on its own. The system returns a verdict per claim: `supported`, `contradicted`, or `undetermined`. The reference label `g` is `true`, `false`, or `outside_schema`, taken from a fact base with a fixed predicate schema.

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

**Part 1, denominator map.** Read the four to six published systems of Section 2 that certify or abstain, fill the denominator map, and state which figures are comparable to FC and coverage. This part needs no model runs and tests H1b.

**Part 2, shared item set and arms.** Each arm runs on the same items (paired design):

1. S0, no mitigation.
2. S1, retrieval-augmented generation.
3. S2, self-correction without an external verifier.
4. S3, abstention by a confidence threshold.
5. S4, solver-guided correction with 1, 2, and 3 rounds. The solver returns the conflicting facts and rules, the model rewrites, the solver rechecks, and the answer is certified or the system abstains.
6. S4', the solver used as a filter only, without rewriting.

The arms S0 to S3 are the baselines that the published systems also face. S4 and S4' produce certified and abstained outputs, which gives the contrast the metrics must detect. Whether to add a reimplementation of one published system as an arm is an open decision.

**Items.** Questions over a structured fact base (table plus rules, fixed schema). About half of the claims fall inside the schema and half outside. The detector for outside claims is fixed in this protocol and used as published. A second set comes from a benchmark that the mapping study counts as common; the choice is open.

**Models.** Open-weight models run locally: Gemma 4 26B and a second family. Temperature 0, plus a sampled run for the uncertainty baseline. Solver: an SMT solver.

**Sample size.** For a two-proportion comparison, n per arm = (z(1-a/2) + z(1-b))^2 (p1 q1 + p2 q2) / (p1 - p2)^2. With p1 = 0.08, p2 = 0.04, alpha 0.05, and power 0.80, n is about 550 claims per arm. At about four claims per question and a clustering effect, the plan is 500 questions (about 2,000 claims). The values p1 and p2 are planning assumptions, not predictions. Recompute after the pilot.

**Human audit.** Two annotators label 200 verdicts. Report Cohen's kappa and the agreement of each metric with the human labels.

**Analysis.** Paired bootstrap intervals for FC, FK, coverage, and retained informativeness. Risk-coverage curves per arm. Kendall's tau between the ranking by factuality and the ranking by certified precision at fixed coverage (tests H1). No significance test without a stated correction for the number of comparisons.

## 5. Threats to validity

- Claim decomposition errors change the unit of analysis.
- Conversion of a claim into predicates can fail silently; measure its error on the audit sample.
- An incomplete fact base inflates `undetermined`.
- Open-world versus closed-world reading of predicates is undecided.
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
| G3 | Denominator map (Part 1) complete | yes |
| G4 | Pilot on 50 questions, arms S0, S1, S4 | yes |
| G5 | Main run, all arms | yes |
| G6 | Human audit | yes |
| G7 | Analysis and report | yes |

The scan at G2 extracts per report: the verdict set, whether it reports coverage, false acceptance or over-refusal, cost, and the type of fact base.

## 7. Open decisions

- Open or closed world for predicates.
- Number of correction rounds (1, 2, 3 are the working values).
- Size of the question set after the pilot.
- Term for the unit: atomic claim or elementary claim.
- Benchmark for the second item set.
- The detector for outside-schema claims.
- Whether to reimplement one published system (EG-VAR or FOL-Proof, subject to code availability) as an extra arm.
- Which of the nine papers enter the denominator map.
- Registration venue and date.
