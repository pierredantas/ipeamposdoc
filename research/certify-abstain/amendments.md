# Protocol amendments

Append-only. Rows are added after gate G0 passes. Before G0, protocol edits go in `log.md`.

Each amendment names the protocol item it changes, the reason, and the state of the study when it was made (which gates had passed and which data had been seen). Save the protocol text in force as `protocol_vN.md` at each amendment.

| date | version | item | change | reason | study state |
|---|---|---|---|---|---|
| 2026-12-18 | 1.1 | Arms, verdict mapping (Section 4) | Task V defined; verdict mapping for S0 to S4'; S1 retrieval of 5 rows; S4 repairs as rounds | pipeline from claims to arms was undefined | G0 to G3 passed; claim set built, feasibility and smoke runs done, no pilot |
| 2026-12-18 | 1.1 | FC, FK, response-level FC (Section 3) | FC counts g not true; response-level rate and detector precision and recall added | outside-schema claims were not counted as errors | same |
| 2026-12-18 | 1.1 | Detector (Section 4) | schema lookup added before the two detectors; join rule | the two detectors do not measure schema membership | same |
| 2026-12-18 | 1.1 | Labels and claims (Section 4) | LLM in claim and code writing recorded as a departure; human check of 100; executed g_false; one parsed table; claim set frozen with hash | v1.0 text and the build differ; label noise | same |
| 2026-12-18 | 1.1 | Primary endpoint, sample size (Section 4) | CW over a fixed pool of non-true claims, McNemar with table clusters; need 632 claims in that pool; max(500) rule removed; claims per question reconciled | S4 supply of supported claims could not reach 632 | same |
| 2026-12-18 | 1.1 | H1, H1b, H2, H2b, main claim (Sections 1 and 4) | metrics first; H1 an accounting expectation with effect size; H1b descriptive; H2, H2b accounting; RQ-B characterized | hypotheses could not fail; coverage confound between arms | same |
| 2026-12-18 | 1.1 | Item source, held-out split (Section 4) | set H of human-written claims; 99 development questions excluded | claims written by the evaluated model; prompts tuned on the pool | same |
| 2026-12-18 | 1.1 | Condition C1 (Section 4) | trace-based corruption, flip mode, S0 included | smoke test: C1 changed 1 verdict in 20 | same |
| 2026-12-18 | 1.1 | Translator, cost, analysis, audit, specification (Sections 3 and 4) | prompt v4 and table definitions; token and call counts; multiplicity; audit stratification; model and solver specification | underspecified; would force later amendments | same |
| 2026-12-19 | 1.1 | Labels and claims, restriction (Section 4) | claim set restricted to cross-check agreements; defect filters; screen by one reader; blind audit of 70 claims as the gate; outside-schema blind sample of 28; claim set of 135 questions frozen with hash after a recorded deviation: the audit failed one criterion (annotator 2, false claims, 29 of 35) | label checks found claim and gold defects in 10% to 15% of true claims; failure traced to annotator arithmetic by recomputation; no frame left for a redraw | audit scored with two annotators; claim set built, ledger entry not yet made |
| 2026-12-19 | 1.1 | Detector (Section 4) | schema lookup dropped from the order of filters; detectors scored on all claims | a lexical lookup flagged 69% and a model lookup 35% of in-schema held-out claims against a bar of 10% | same, plus G3b and G3c passed |
| 2026-12-19 | 1.1 | Response-level certification (Section 3) | response-level rate defined and not computed; detector precision and recall stay per claim | claims are authored, so a response is a bundle and the rate follows the bundling rule | same |
| 2026-12-20 | 1.2 | Arms (Section 4) | seventh arm S0r: S0 prompt with reasoning on; cap and setting fixed on 20 pilot claims; same 1,111 claims and conditions as S0; reading rule for comparison with S4 | S0 to S2 ran with reasoning off and a 20-token cap, which handicaps them against S4 (external audit, model output) | G0 to G5 passed; main run of six arms done, no metric computed |
