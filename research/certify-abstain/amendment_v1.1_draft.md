# Amendment v1.1 (draft, not filed)

Status: draft. Nothing here is in force until Pierre approves it and the rows in Part C are appended to `amendments.md` with a snapshot `protocol_v1.1.md`. Source: the external methods review of `protocol_v1.md` (2026-12-17, `log.md`). State of the study at filing: gates G0, G1, G2 passed; no model run, no pilot data, no TableBench claim written.

## Part A. Five decisions that are Pierre's

Decided 2026-12-17: Pierre chose the recommended option for D1 to D5. The amendment text in Part B follows those choices. Each row keeps its alternative for the record.

| # | Decision | Chosen (recommended) | Alternative not taken |
|---|---|---|---|
| D1 | Input of the arms | Task V: each arm receives a table and one authored claim and returns a verdict. This matches the claims already frozen in Section 4. Task G (arm answers the question, the answer becomes a templated claim) is secondary and exploratory. | Task G as primary. It resembles the proposal page more closely, but labels then depend on matching model answers to gold. |
| D2 | Primary confirmatory test | S4 (2 rounds) against S1, FC under C0, Gemma 4 26B, one test. Everything else is exploratory. | Name a different pair, for example S4 against S2. |
| D3 | Detector for outside-schema claims | Keep SelfCheckGPT and MiniCheck as the two published detectors, and add a schema lookup (does the claim name a predicate in the schema) as the first filter. Report all three, and report detector precision and recall against `outside_schema`. | Replace the two detectors with the lookup alone. This departs from the 2026-12-17 choice. |
| D4 | Claims below the target | If supported S4 claims after the pilot fall below the computed need, ProofWriter becomes mandatory until the need is met. If it is still short, the primary result is reported as an estimate with an interval and is labeled not powered. | Drop the primary test and report estimates only. |
| D5 | Role of H1b, H2, H2b | H1b is descriptive (already observed). H2 and H2b are accounting checks, reported with their bounds and not as tested hypotheses. The testable form of RQ-B is "S4 has lower FC than S1 under C1 at equal coverage". | Delete H2b. |

## Part B. Amendment text

**B1. Arms and verdicts (Section 4, Part 2).** Task V. Every arm returns one verdict per claim: `supported`, `contradicted`, or `undetermined`. Inputs are the table, its schema, and the claim.
- S0: the model reads the table in context and returns a verdict.
- S1: the model reads the rows retrieved by the S1 retrieval corpus (the corpus holds the table rows as text, split per row) and returns a verdict.
- S2: S0, then one self-critique and a final verdict, with no external verifier.
- S3: S0 with five samples at temperature 0.7; the share of samples that agree with the modal verdict is the confidence, and a claim below the threshold `t` receives `undetermined`. `t` is fixed before the pilot.
- S4: the model translates the claim into predicates over the schema; the solver returns a verdict. When the translation fails (not well-formed, unknown predicate, solver error), the solver returns the error or the conflicting facts and the model repairs the translation. The round count is the number of repairs allowed.
- S4': the solver verdict from the first translation only, with no repair.

For S0 to S2, a verdict of `supported` is the system certifying the claim. Their coverage is the share of claims with a verdict other than `undetermined`.

**B2. FC and FK (Section 3).** FC = P(g ≠ true given verdict = supported). Report FC split into the share with g = false and the share with g = `outside_schema`. FK = P(g = true given verdict = contradicted); a contradicted claim with g = `outside_schema` is counted separately. Retained informativeness is computed only on claims the arm answered, and is reported as the share of claims with g = true that receive `supported`.

**B3. Response-level certification (Section 3).** Add a response-level false-certification rate: the share of certified responses that ship at least one claim with g ≠ true, whether that claim was supported or flagged unverified. A response with no in-schema claim is not certified. Report detector precision and recall against g = `outside_schema`.

**B4. Detector (Section 4, Items).** Order of filters: schema lookup first, then SelfCheckGPT and MiniCheck on claims the lookup passes. The two detectors are used for a purpose their authors did not build them for, and the protocol says so. The join rule: a claim the lookup marks outside the schema is flagged and never reaches the solver; a claim marked in-schema goes to the solver, and a conversion failure gives `undetermined`. The S1 corpus holds the table rows only.

**B5. Labels and claims (Section 4, Items).**
- Freeze the claim set and its labels before any solver run. The author who writes the claims and a second annotator who has not seen the pipeline both label the 100-claim check.
- Label code loads each table with its own loader, independent of the solver pipeline. Numeric claims use a stated tolerance (exact for integers, 0.5% relative for decimals) and the rounding in the benchmark answer.
- Add a near-miss stratum: at least 25% of false claims change the answer by a rounding step, a neighboring row, or a wrong aggregation, and not by an arbitrary value.
- Report FC separately for the near-miss stratum, because an easy negative set understates FC.

**B6. Sample size and primary test (Section 4).** Replace the sample-size paragraph.
- Primary test: D2. Cluster-robust paired comparison with tables as clusters; the interval comes from a bootstrap that resamples tables.
- The formula gives about 550 supported claims per arm for p1 = 0.08 and p2 = 0.04 (alpha 0.05, power 0.80). These two values are the smallest difference of interest, chosen by Pierre, and are not predictions. With a design effect of 1.15 (about 2.5 claims per table and an assumed intraclass correlation of 0.10), the need is about 632 supported claims.
- False certification is conditional on the arm certifying a claim, so the 632 counts supported claims for each arm, not claims in the pool. The pool is the 493 eligible questions, of which 387 kept a true claim and 372 kept both a true and a false claim (build log, 2026-12-17). A supported claim is a true claim the arm certifies, or a false claim it certifies wrongly. For S4 the supply is therefore at most 386 / (1 - 0.04) = 402 supported claims, even if S4 certified every true claim, which is below 632. Observed S4 supply: 77 of 386 true claims supported under prompt v2 (20%, classification run of 2026-12-18), so about 80 supported claims, and 9 of 30 true claims under prompt v4 on the feasibility sample. The need of 632 is not reachable with this claim set at any coverage. The pilot estimates S4 coverage on true claims, and rule D4 applies.
- The rule "larger of 500 and the computed size" is removed. The set is all eligible questions after drops.

**B7. Hypotheses (Section 1).**
- H1: restated as "the arms ordered by named factuality metrics and by certified-claim metrics differ". The factuality metrics are accuracy of the verdict and the claim-level F1 of the verdict against `g`. The certified-claim metrics are FC at 50% coverage and the area under the risk-coverage curve. Kendall's tau is reported with a bootstrap interval, and H1 holds if tau is at most 0.6 over the six arms. S4' is excluded from tau because it is nested in S4.
- H1b: descriptive. The map reports what three systems report; it does not test a prediction. The extraction rule is: the figure each system calls its error, its denominator, and whether FC is recomputable from its tables.
- H2 and H2b: accounting checks (D5). The bound is stated and the observed FC is compared to it. The testable claim is the RQ-B sentence in D5, under C1.

**B8. Multiplicity (Section 4, Analysis).** One primary endpoint (B6). All others are exploratory, with Benjamini-Hochberg control at 0.10 across the family of 15 arm pairs and 5 metrics. The three S4 round counts keep Holm correction. Intervals for FC use Wilson or Clopper-Pearson, and not the percentile bootstrap, when the count of false certifications is below 20.

**B9. Specification (Section 4, Models).**
- Primary model: Gemma 4 26B A4B, QAT, as served by LM Studio (`google/gemma-4-26b-a4b-qat` in the scan). The exact quantization file and its checksum are recorded at filing `[checksum]`.
- Second family: Qwen2.5-14B-Instruct, 4-bit MLX (`lmstudio-community`), already installed locally; checksum recorded at filing `[checksum]`. Qwen2.5 is an older generation than Gemma 4, so differences between the two models mix family and age. A newer general Qwen model replaces it only by amendment before the pilot.
- Solver: Z3, version as printed by the installed binary (`z3 --version`, recorded at filing `[version string]`), called on SMT-LIB files and not through Python bindings. Theories: integer and real arithmetic for numeric columns, string literals for text columns, and one uninterpreted function per column over row numbers 1 to n_rows, with the table asserted as ground facts. The prompt allows bounded quantifiers over row numbers, so the logic is not quantifier-free. A claim is `supported` when the facts and rules with the negated claim are unsatisfiable, `contradicted` when the facts and rules with the claim are unsatisfiable, and `undetermined` otherwise.
- Timeout: a Z3 resource limit (`rlimit`) for repeatability, plus a 10 second wall-clock cap. Both values are planning values, calibrated in the pilot and then frozen. A timeout gives `undetermined` and is counted separately from other `undetermined` results.
- Translator: for S4 and S4', the arm's own model translates the claim at temperature 0, with the prompt in `prompts/translate_v1.txt` (SHA-256 `f9002174fc5feb6925dba057dfb85903c5de8161742985405b0cbbadebbc48a4`, version of 2026-12-17; frozen before the pilot). The prompt covers lookup, comparison, highest or lowest row, and sums, minima, maxima and averages over whole columns. It outputs `UNSUPPORTED` for conditional counts or sums, date differences, text patterns, and columns outside the schema; such claims receive `undetermined` as a conversion failure, so the pilot will show how much coverage this limit costs.
- SelfCheckGPT: the NLI variant, which the repository recommends; it needs no external API and runs locally. N = 20 sampled responses at temperature 1.0, with the main response at temperature 0, as in Section 7 of the paper. Scores are per sentence in [0, 1], and a higher score means more likely hallucinated. The paper and the repository state no flagging threshold, so the cutoff is set on the 50-question pilot, then frozen before G5. Repository license: MIT. The Prompt variant scores highest in the paper (Table 2) but calls gpt-3.5-turbo, so it is not used.
- MiniCheck: MiniCheck-Flan-T5-Large (770M), the variant the repository names as the best model under 1B parameters; model card license MIT, repository license Apache-2.0. Decision threshold 0.5, the paper's default. Each claim is one atomic sentence, so no claim splitting is needed. The 7B Bespoke variant is not used: its card license is CC BY-NC 4.0 and its documented runtime is a Linux GPU stack.
- Load test (2026-12-17, this machine, Python 3.12, torch 2.15.0 with MPS available): MiniCheck-Flan-T5-Large loads in 62 s and scores 3 claims in 0.6 s, after `pip install accelerate`, which the package needs and does not declare. The checkpoint is 5.8 GB. The test shows the model runs, not that its scores are right: on one toy table the true claim scored 0.311 (below the 0.5 threshold), and the two unsupported claims scored 0.014 and 0.013. `transformers` printed a warning that `shared.weight` and `lm_head.weight` differ in the checkpoint and are not tied. The 20-claim check (`checks/minicheck_20.py`, claims and scores in `checks/`, `transformers` 5.27.1, torch 2.15.0, `minicheck` 0.1.0, `accelerate` 1.16.0) used a synthetic six-row table, 10 true claims, 8 false claims, and 2 outside the schema, written and labeled by construction. At the 0.5 threshold, with the table written as sentences, 7 of 10 true claims and 2 of 10 non-true claims were marked supported; with the table as a markdown grid, 5 of 10 and 1 of 10. The area under the ROC curve was 0.80 in both formats. It marks outside-schema claims correctly (scores 0.009 and 0.009) but fails on aggregates (the row count scored 0.03, the sum of wins 0.02, both true) and passes near-miss numbers (a budget of 2.57 against 2.75 scored 0.82). The threshold of 0.5 is therefore not frozen: the pilot sets it, and B4 keeps MiniCheck behind the schema lookup.
- The 1-, 2- and 3-round runs are independent runs with a fixed seed. The pilot of 50 questions is not reused in the main run. The pilot may change prompts, thresholds `t`, and the solver limits; it may not change arms, metrics, or the claim set.

**B10. Human audit (Section 4).** 200 verdicts are stratified by arm, verdict and g (not fewer than 12 per arm). Two annotators independent of the authors; the third resolves disagreements. Report Cohen's kappa, percent agreement, and prevalence-adjusted kappa. A kappa below 0.60 stops the audit and triggers an amendment.

**B11. Positioning (Sections 1 and 2).** Replace "no published system reports comparable figures" with "among the seven systems read, with the sampling frame in `denominator_map.md`, none reports FC and coverage over a common denominator". Cite the selective-prediction literature, verified 2026-12-17 against the NeurIPS proceedings, JMLR, and arXiv: El-Yaniv, R., Wiener, Y., "On the Foundations of Noise-free Selective Classification", Journal of Machine Learning Research 11(53):1605-1641, 2010, which defines the risk-coverage trade-off for classification with a reject option; and Geifman, Y., El-Yaniv, R., "Selective Classification for Deep Neural Networks", Advances in Neural Information Processing Systems 30, 2017 (arXiv:1705.08500), which brings selective classification to deep networks and builds on the 2010 paper. Neither entry carries a DOI on its source page. Add S5, an abstention arm calibrated with a conformal or FactTest-style threshold, as an optional arm, fixed before the pilot if used.

**B12. Housekeeping (Section 6).** The G1 row says the nine works were read in full; G1 was approved on 2026-12-17 with the ConstraintKG abstract unread, which stays recorded in the ledger note.

## Part C. Rows for `amendments.md`

| date | version | item | change | reason | study state |
|---|---|---|---|---|---|
| 2026-12-17 | 1.1 | Arms, verdict mapping (Section 4) | Task V defined; verdict mapping for S0 to S4' | pipeline from claims to arms was undefined | G0 to G2 passed; no model run |
| 2026-12-17 | 1.1 | FC, FK, response-level FC (Section 3) | FC counts g ≠ true; response-level rate and detector precision and recall added | outside-schema claims were not counted as errors | same |
| 2026-12-17 | 1.1 | Detector (Section 4) | schema lookup added before the two detectors; join rule | the two detectors do not measure schema membership | same |
| 2026-12-17 | 1.1 | Labels and claims (Section 4) | claim set frozen before runs; independent loader; tolerance; near-miss stratum | leakage and easy negatives | same |
| 2026-12-17 | 1.1 | Sample size and primary test (Section 4) | one primary test; cluster-robust; supported-claim count; fallback; removed max(500) rule | power did not match design; 493 eligible | same |
| 2026-12-17 | 1.1 | H1, H1b, H2, H2b (Section 1) | H1 operationalized; H1b descriptive; H2 and H2b accounting checks | not falsifiable or already observed | same |
| 2026-12-17 | 1.1 | Analysis, audit, specification (Sections 4 and 6) | multiplicity, intervals, audit stratification, model and solver specification, pilot rules | underspecified; would force later amendments | same |

## Open before filing
- D1 to D5 are decided (Part A).
- B9: model, solver, timeout, and translator are chosen (Pierre confirmed the suggestions, 2026-12-17). Detector settings are chosen (Section B9). Still blank: the checksums, the solver version string, and the prompt hash recorded at filing, and the Apple silicon check for MiniCheck.
- Selective-prediction citations in B11 are verified (2026-12-17).
- An independent human reader checks the amendment; the review that prompted it was another Claude agent.
