# Denominator map: how six certify-or-abstain systems report certification error

Draft, 2026-12-17, extended 2026-12-18. Source: full-text reading of the six papers (four from `scan/fulltext/`, FactTest and Conformal Linguistic Calibration as arXiv PDFs read on 2026-12-18), not abstracts. This is Part 1 of the design in `protocol.md` and feeds gate G3. Figures are copied from the papers with the table or section named; the recomputed figures are marked as such.

## Summary

| System | Certification error as reported | Denominator | Coverage reported | Informativeness analog | FC recomputable |
|---|---|---|---|---|---|
| EG-VAR (Ren, arXiv:2607.12650) | semantic formalizer error 3.3% (Sonnet), 1.7% (Opus), Table 5 | all 120 claims of the Tier 2 run | indirect: six mutually exclusive classes as shares of 120 (Correct, Ambiguous claim, Benchmark gold error, Semantic formalizer error, Honest abstain, Solver gave up), Table 5 | none | partly, under an assumption (below) |
| Licensing Oracle (Emanuilov, Ackermann, arXiv:2511.06073) | FAR-NE 0.0; AP 1.0; LA 1.0, Table 5 | non-entailed questions (FAR-NE), abstentions (AP), licensed claims (LA); counts not given | not reported as a rate | none | no |
| FOL-Proof (Clark, Katz, arXiv:2611.33078) | selective accuracy 100.0% under strict gating, Table 3 | answered questions | yes: coverage 25.5%, 70.2%, 56.7%, Table 11 | none | yes, at question level |
| Clinical Z3 verifier (Singh et al., arXiv:2602.24111) | soundness and precision of impression diagnoses, Tables 2 and 3 | diagnoses in the generated impression | none (the verifier filters, it does not abstain) | completeness and recall deltas, Table 3 | no |
| FactTest (Nie et al., ICML 2025; read as arXiv:2411.02603v3) | Type I error (false positive rate) bounded by alpha with probability 1 - delta; measured 0.0 to 0.0694 at alpha = 0.05, Table 2 | question-answer pairs where the model's answer is wrong | answer rate only for the fine-tuned variant, 16% to 33% at alpha = 0.05, Table 6 | none; Type II error (correct answers refused) is defined and plotted in Figure 6, not tabulated | yes for the fine-tuned variant (1 minus accuracy over answered, with the answer rate); not for the other variants |
| Conformal Linguistic Calibration: Trading-off between Factuality and Specificity (Jiang, Liu, Van Durme, NeurIPS 2025; read as arXiv:2502.19110v4) | factuality of the rewritten claim at least 1 - alpha, with risk tolerance and error level via learn-then-test (Section 3.2); risk follows an admissibility loss | all test questions (the method answers every question with a claim of controlled specificity) | none: it does not abstain; an abstention baseline is compared at the same answer set coverage | yes: conditional pointwise mutual information (CPMI), Figure 4 | no: factuality is reported as a curve over the multiplicity threshold, not as counts |

Of the six systems, the four that certify or abstain in their final output (EG-VAR, Licensing Oracle, FOL-Proof, FactTest) use four different denominators for the same idea: all claims, non-entailed questions and licensed claims, answered questions, and wrong answers. This supports H1b as a reading of these papers; it does not test it, since the sample is six systems that I chose as nearest.

## EG-VAR

- **Mechanism.** A Lean 4 kernel mints `Verified` only through an attested tool call (Theorem 3.1). Other outputs are `Abstain`. The LLM proposes the formal goal at deployment time (Tier 2).
- **Tier 2 decomposition (Table 5, n = 120 TableBench claims, Sonnet and Opus).** Correct 84.2% and 87.5%; ambiguous claim 4.2% and 4.2%; benchmark gold error 1.7% and 1.7%; semantic formalizer error 3.3% and 1.7%; honest abstain 2.5% and 5.0%; solver gave up 4.2% and 0.0%.
- **Denominator.** All 120 claims. The paper does not report the share of certified claims that are wrong.
- **Recomputed under an assumption.** If only the Correct and the semantic-formalizer-error rows count as certified, FC is 3.3 / (84.2 + 3.3) = 3.8% for Sonnet and 1.7 / (87.5 + 1.7) = 1.9% for Opus. Whether the gold-error and ambiguous rows are certified is not stated in the passages read, so these are approximations.
- **What the 100% figures mean.** Tiers 1 and 1.5 load the gold goal from a frozen fixture, so semantic faithfulness holds by construction (Section 4). The headline "120/120" is the Tier 1 result with that bypass. The Tier 2 figures above are the ones without it.
- **Scope limits stated by the authors.** Tools, per-source lifts, and the adapter are trusted; a wrong audited lift can certify a wrong claim; all evaluations use single TableBench tables.
- **Sample.** One run per condition at temperature 0 (n = 120; the counterfactual panels n = 20).

## Licensing Oracle

- **Mechanism.** Claims are validated against an RDF knowledge graph with SHACL constraints (pySHACL). This is a rule validator, not an SMT or SAT solver.
- **Reported figures (Table 5).** Accuracy 89.1%, AP 1.0, CVRR 50%, FAR-NE 0.0, LA 1.0.
- **Denominators (Section 4.4).** AP is over abstentions; FAR-NE is over the non-entailed questions Q_NE; LA is over the licensed claims. The counts of each are not reported.
- **Correction to my earlier note.** The abstention recall of 63.7% and the abstention precision of 56.7% (Table 2) belong to the fine-tuned Gemma abstention baseline, not to the oracle. The oracle's recall is not reported.
- **Inconsistent counts.** The oracle's accuracy of 89.1% is computed over 16,626 questions in Table 4 and over 1,997 rivers questions in Table 6.
- **Reference and validator share a source.** "Appropriate abstention" and "non-entailed" are defined against the same knowledge graph the validator uses (Equations 2 and 4), and about 15% of graph attributes were LLM-augmented (Section 4.2). A false-answer rate of 0.0 therefore holds relative to that graph by construction; it is not an error rate against independent truth.
- **Sample.** One run per condition; no variance, no significance tests (Section 4.6). A second domain (595 philosophers questions) gives the same figures.

## FOL-Proof

- **Mechanism.** A translation is `Certified` only when an SMT solver establishes equivalence with an independently derived reading; otherwise `NotDerivable`, `Abstain`, or `InvalidCandidate`.
- **Downstream gate (Tables 3 and 11).** Yield is correct over all questions, selective accuracy is correct over answered, coverage is answered over all. Strict gating gives selective accuracy 100.0% on ProofWriter (N = 20,058), RuleTaker (N = 19,021), and PrOntoQA (N = 9,000), with coverage 25.5%, 70.2%, and 56.7%.
- **Recomputable.** Yes. FC at question level is 1 minus selective accuracy, and coverage is stated. The unit is a reasoning problem (all premises and the query must be certified), not an atomic claim.
- **Cost of coverage.** One uncertified premise blocks the whole problem, which explains the low coverage.
- **Caveats.** The "best raw single model" baseline is selected on evaluation data (stated in the Table 3 note). Repair results (Table 4) report a certification rate, not an error rate.
- **Not reported.** Informativeness loss and cost.

## Clinical Z3 verifier

- **Mechanism.** Z3 and a clinical knowledge base check whether each diagnosis in the impression is entailed by the findings. Unentailed diagnoses are removed. There is no abstention.
- **Reported figures.** Precision, recall, F1, soundness, completeness, and specificity per model (Table 2); filtered against raw impressions on CheXpert and NIH-CXR14 (Table 3), with recall deltas of about -0.01 to -0.09 and completeness deltas of about -0.001 to -0.019.
- **Reference.** Soundness and completeness measure consistency of the impression with the report's own findings; precision and recall on the labeled datasets use dataset labels.
- **Informativeness analog.** The completeness and recall deltas play the role of retained informativeness: what the filter removes from correct output.
- **Stated assumption.** Guarantees hold conditional on correct perception and faithful text-to-SMT translation. A manual check of 100 translations found no errors.

## FactTest

- **Mechanism.** A certainty score on a question and the model's sampled answers (vanilla entropy, semantic entropy, or kernel language entropy over k samples) is thresholded; a calibration set of wrong answers fixes the threshold so that the Type I error stays below alpha with probability at least 1 - delta (Theorem 1, Section 2.2). Below the threshold the model says it is uncertain, which is the abstention.
- **What the guarantee covers.** Type I error is the probability that a pair is classified certain given that it is uncertain, and a pair is uncertain when the model's answer does not align with the gold answer (Equations 1 to 3 and the definition of y). The denominator is wrong answers. This is a false positive rate; it is not the share of certified answers that are wrong.
- **Reported figures.** Table 2 (alpha = 0.05, 12 dataset and model rows, seven score variants, 78 cells): 9 cells lie above 0.05 (0.0513 to 0.0694). The paper's guarantee is probabilistic in the calibration draw, and the text reads Table 2 as confirming control. Accuracy over the questions the model is willing to answer (Equation 7) is reported against a pretrained baseline over all questions, Tables 1 and 4; for example OpenLLaMA-3B on ParaRel rises from 36.66% to 67.28% (vanilla entropy, 15 samples).
- **Coverage.** Appendix C.2, Table 6, gives answer rates for the fine-tuned variant (FactTest-t) in four dataset and model rows: at alpha = 0.05 the answer rate is 16% to 33% with accuracy 94.26% to 97.82%; at alpha = 0.15 it is 28% to 47%. These imply 1 minus accuracy of 2.2% to 5.7% among answered questions at alpha = 0.05, computed here from the table. For the other variants the answer rate is not reported in the tables read.
- **Informativeness analog.** None. Type II error (a correct answer refused) is defined in Section 2.3 and plotted against alpha for HotpotQA (Figure 6); it is not tabulated.
- **Sample and caveats.** One run per configuration; the base models are OpenLLaMA 3B, 7B, 13B and LLaMA 7B, 13B, plus GPT-4o mini through open-source scorers; four datasets (ParaRel, HotpotQA, WiCE, FEVER), none a table task. The preprint read is v3 (November 2024); the ICML 2025 version may differ.

## Conformal Linguistic Calibration

- **Mechanism.** The model samples 100 answers per question, an LLM clusters them, nested answer sets are built, and an LLM rewrites the claim to describe a larger set (a less specific claim). Learn-then-test picks the multiplicity threshold so that the rewritten claim stays factual with probability at least 1 - alpha (Section 3.2). It answers every question; specificity, not abstention, is traded for factuality.
- **Denominator.** All test questions (SimpleQA and Natural Questions). Factuality uses a modified admissibility judge that does not penalize a less specific claim (Section 3.2, Appendix B), so a vaguer claim counts as correct when it is consistent with the gold answer.
- **Abstention baseline.** Compared at equal marginal answer set coverage, using the multiplicity of the top answer as the confidence score (Section 4.1, Figure 3). This is the only place where coverage appears, and it is a coverage of the sampled answer set, not of answered items.
- **Informativeness.** CPMI, which falls as the multiplicity threshold rises (Figure 4). This is the closest analog to retained informativeness among the six systems.
- **Validation of the rewriting.** One author annotated 11 instances for each of five SimpleQA question types, with two Person questions excluded for subjective criteria: precision 0.81 and recall 0.91 (Section 3.1). FActScore evaluation of the amortized rewriter uses Core-filtered subclaims against BM25 retrieval over a Wikipedia dump (Section 4.3).
- **Not reported.** False certification as a count, cost in tokens or latency (the paper notes that oversampling and multiple LLM rounds are expensive), and any table task. The preprint read is v4 (August 2025).

## Three further solver systems that check natural-language claims

Read in the same way (method and evaluation sections of the PDFs). None of the three abstains in its final output, so none enters the certification-error comparison above.

| System | Verdicts | Evaluated as | Denominator | Coverage or FC |
|---|---|---|---|---|
| VERDICT (Q2-00625, clinical trial matching with SMT and MaxSMT) | per-criterion values with an unknown value; missing evidence is resolved by policy and marked IMPUTED or UNRESOLVED | binary eligibility decision against reference labels: F1 on 363 TREC 2021 pairs (Table 2), accuracy 0.838, 0.815, 0.697 by backbone; 552-pair SIGIR-derived set | all pairs | none; every pair gets a decision, and 10 of 363 decisions (2.8%) trace to semantic parsing errors |
| D-ALP (Q4-04804, process control, Galitsky and Rybalov) | hallucinated when the defeat probability exceeds 0.5 | F1 of hallucination detection on four derived datasets and a 500-scenario process-control set (Table 9), averaged over ten runs | all items, with perturbed items as positives | none; a detector, not a certifier |
| ValidLLP4LLM (Q4-04578, labeled logic programs, AAAI Spring Symposium 2026) | supported, defeated, uncertain per claim | F1 of hallucination detection (Table 2, captioned "accuracy" and described as F1 in the text) and a human study with 12 evaluators | all items | none; the `uncertain` label is not scored separately |

Observations:
- Two of the three label their score "accuracy" or "logical accuracy" while reporting F1 (Q4-04578 Table 2; Q4-04804 Section 8.2). A reader cannot recompute coverage or FC from either.
- All three build positives by injecting inconsistencies or by pairing a correct and a hallucinated explanation, so the reference label comes from the construction of the item and not from an independent fact base.
- VERDICT's treatment of missing information (impute by policy, record the assumption) is an alternative to abstention. A comparison arm for the study could use it, but that is outside the current protocol.
- The scan flagged these three as "solver, abstains or certifies"; the reading shows they detect or decide. Stage A was right to mark them as methods and wrong on the abstains-or-certifies reading. This matches the two stage A errors found in calibration, which were also non-abstaining papers.

## What this means for the protocol

1. H1b holds across the four certify-or-abstain systems read: all claims (EG-VAR), non-entailed questions and licensed claims (Licensing Oracle), answered questions (FOL-Proof), wrong answers (FactTest). FOL-Proof lets a reader recompute coverage and FC from its tables; FactTest does so only for its fine-tuned variant.
2. Two of the four define correctness against the same source the verifier uses. The protocol already requires `g` to come from a fact base and measures fact-base error separately; this reading makes that requirement a design constraint, not a precaution.
3. None reports coverage, false certification, informativeness loss, and cost together. The Licensing Oracle, FOL-Proof and FactTest (for one variant) report coverage-related figures; the clinical verifier and Conformal Linguistic Calibration report an informativeness analog; no system reports tokens or latency.
4. The solver-backed systems differ in unit (claim, problem, diagnosis), so a shared item set needs a stated unit, which is the open decision "atomic claim or elementary claim".

## Limits of this map

- Six systems are compared above: four certify or abstain, Conformal Linguistic Calibration rewrites claims without abstaining, and the clinical verifier filters. Three further solver systems are summarized in their own section. All nine were chosen from the scan flags and the nearest-work list, not sampled from the literature.
- Page numbers are not recorded; each figure is tied to a table or section name.
- Appendices of the four earlier papers were read only where they held coverage or comparison tables. For FactTest, Appendices C.1 to C.3 were read for the tables; the proofs and the score-function details in Appendices A and B were not. For Conformal Linguistic Calibration the appendices (prompts, proofs, examples) were not read.
- FactTest and Conformal Linguistic Calibration were read as arXiv preprints (v3 and v4). The proceedings versions were not compared.

## Neighbors added after the novelty check (2026-12-18)

Source: arXiv abstract pages and paper text checked by the citation-verifier agent; DBLP was unreachable, so no DBLP record was used. None of these four entered the six-system comparison above.

- **VeriFin** (Hall, Shome, Eiers; arXiv:2608.10213). An LLM proposes verification plans over XBRL financial facts, Z3 checks them, and the verdict is accept, reject, or abstain. The paper defines false accepts, precision TA / (TA + FA), and coverage (n - Abs) / n. Across 12 settings (four answer models, three datasets) VeriFin records zero observed false accepts, with exact 95% intervals. A keyword search of the text found no condition that corrupts or perturbs the XBRL fact base; the full paper was not read for this. This is the nearest prior work on the verdict structure and the metrics.
- **VERGE** (Singh, Cassel, Weir, Feng, Bayless; arXiv:2601.20055). Atomic claims are translated to first-order logic and checked with SMT solvers; logical claims go to solvers and commonsense claims to LLM ensembles; error localization uses Minimal Correction Subsets.
- **NSF-CoT** (Pramanik et al.; Findings of ACL 2026, pp. 10645-10663). Z3 combined with an LLM entailment judge, so a hybrid checker. The knowledge base is built per instance from context facts with ConceptNet relation names, not from ConceptNet.
- **Strong yet Controllable LLM Abstention without Learning to Abstain** (Zhang et al.; arXiv:2610.16318). Argues that overall accuracy, hallucination rate, and accuracy over answered questions alone misrepresent the abstention trade-off. Keeps coverage and risk separate and compares methods by risk at matched coverage (Risk@C) and AURC. This is prior art for reporting risk with coverage, so the contribution claimed for this study is limited to the effect of the denominator choice on solver verifiers.

## Open checks from the novelty check

- ConstraintKG: the abstract was not retrievable by the agent; the description rests on the full-text reading logged on 2026-12-18.
- The clinical Z3 verifier and VERGE share a first author, Vikash Singh; whether they are the same person was not checked.
- The arXiv-only entries have no venue DOI.
