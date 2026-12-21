# Verified citations, 2026-12-21

Eight papers checked by the citation-verifier agent against arXiv abstract pages, full-text PDFs, and (for TabVer) the ACL Anthology. DBLP blocked automated access, so no DBLP record was pulled. Repeat the check through DBLP before any entry goes into a paper. The arXiv identifiers 2607, 2610 and 2611 postdate the agent's training data; the pages resolved and were internally consistent. The agent's report is model output, and I have not read the papers myself.

Each entry gives the claim the paper supports and the wording limit to respect.

## Reporting abstention with coverage

**HALLMARK: How to Diagnose LLM Citation Verifiers and When to Deploy Them.** Kayoon Kim, Wieland Brendel, Patrik Reizinger. arXiv 2607.18360 (v2, 11 Oct 2026). Preprint, no venue. DOI 10.48550/arXiv.2607.18360.
- Supports: the same abstentions are scored three ways (selective, conservative, aggressive), and coverage is reported beside the headline false-positive rate.
- Cite the full text (Sec. 4, App. E.2, Tab. 25), not the abstract. The task is citation verification, not tables.

**I-CALM: Incentivizing Confidence-Aware Abstention for LLM Selective Answering.** Haotian Zong, Binze Li, Yufei Long, Sinyin Chang, Jialong Wu, Gillian K. Hadfield. arXiv 2604.03904 (v2, 14 Aug 2026). Preprint, no venue. DOI 10.48550/arXiv.2604.03904.
- Supports: Sec. 2.2 defines the false-answer rate among answered questions and the overall rate, and states that a lower rate among answered questions is not by itself evidence of better abstention.
- Cite Sec. 2.2. The abstract only implies the point.

## Faithfulness of solver translations

**VERGE: Formal Refinement and Guidance Engine for Verifiable LLM Reasoning.** Vikash Singh, Darion Cassel, Nathaniel Weir, Nick Feng, Sam Bayless. arXiv 2601.20055 (v3, 11 Oct 2026). Preprint, no venue. DOI 10.48550/arXiv.2601.20055.
- Supports: names the risk of "verified hallucinations" in its Limitations and adds a round-trip semantic-alignment check.
- Limit: the paper does not describe syntactically valid but semantically wrong SMT code in those terms. My earlier summary overstated it.

**Beyond LLM Judge: Mechanical Verification for Agentic Autoformalization.** Anna Mei, Michael R. Douglas. arXiv 2610.20573 (v2, 21 Oct 2026). Preprint, no venue. DOI 10.48550/arXiv.2610.20573.
- Supports: combines an LLM semantic review with mechanical numerical and vacuity checks on Lean statements (abstract; Sec. 3).
- Limit: Lean, not SMT, and not table claims.

**FOL-Proof: Verifying LLM Text-to-Logic Translations via Deterministic Semantics.** Yisrael Clark, Guy Katz. arXiv 2611.33078 (v1, 24 Nov 2026). Preprint, no venue. DOI 10.48550/arXiv.2611.33078.
- Supports: derives independent readings with the English Resource Grammar and Minimal Recursion Semantics, checks equivalence with Z3, abstains on unsupported or inconclusive cases, and reports 100.0% selective accuracy under the strict policy at yields of 25.5%, 70.2% and 56.7% on ProofWriter, RuleTaker and PrOntoQA.
- Limit: synthetic reasoning sets, not table claims. Coverage is in the full text, not the abstract.

**Faithful Autoformalization via Roundtrip Verification and Repair.** Daneshvar Amrollahi, Jerry Lopez, Clark Barrett. arXiv 2604.25031 (v3, 21 Sep 2026). Preprint, no venue. DOI 10.48550/arXiv.2604.25031.
- Supports: roundtrip verification needs no ground-truth formalizations, is instantiated with SMT (Z3 for the equivalence check), and agreement is evidence of a faithful formalization.
- Limit: the authors call the check heuristic, not a proof.

## Table claims and label quality

**TabVer: Tabular Fact Verification with Natural Logic.** Rami Aly, Andreas Vlachos. Transactions of the Association for Computational Linguistics 12 (2024), 1648 to 1671. DOI 10.1162/tacl_a_00722 (from the ACL Anthology record 2024.tacl-1.89, not DBLP). arXiv 2411.01093.
- Supports: natural logic with set-theoretic treatment of numerals, and LLM-generated questions answered by functions over the table. No SMT. It is competitive on TabFact in domain transfer, with a 0.5-point lead (Table 2).

**Verifying the Verifiers: Unveiling Pitfalls and Potentials in Fact Verifiers.** Wooseok Seo, Seungju Han, Jaehun Jung, Benjamin Newman, Seungwon Lim, Seungbeen Lee, Ximing Lu, Yejin Choi, Youngjae Yu. arXiv 2506.13342 (v2, 5 Feb 2026). The arXiv page says "Accepted to COLM 2025"; not confirmed against a COLM or DBLP record. DOI 10.48550/arXiv.2506.13342.
- Supports: 12 LLMs and one specialized verifier on 14 benchmarks; about 16% of ambiguous or incorrectly labeled data substantially influences model rankings; manual inspection of 344 of 1,749 examples found 117 mislabeled (6.7%) and 159 ambiguous (9.1%).
- Limit: TabFact is not among the 14 audited benchmarks. CoverBench (arXiv 2408.03325) includes TabFact among its nine sources and is an audited benchmark, so TabFact claims may appear in the audited subset; that link is unconfirmed. Do not write that the paper audits TabFact.

## Not found

No paper found, in two searches, that (a) runs an SMT-solver arm against a reasoning-model baseline on table claims, or (b) re-annotates TabFact's refuted claims. Two searches are thin evidence for either.
