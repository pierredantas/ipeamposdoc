# Log

Append-only. One entry per action: date, actor, what and why. Actors: `pierre` for decisions, `assistant` for drafting and scripts.

2026-12-16 pierre: decided that the 19 systematic reviews of the group's Drive folder are not evidence for this study, because the group selected them for another purpose. The study uses the mapping study corpus (`slr/classification.csv`, about 12 thousand studies).

2026-12-16 assistant: drafted `protocol.md` v0.1 from the design discussion: RQ-A (metrics), RQ-B (solver-guided loop), six arms, metrics, sample size, gates G0 to G6. Status: draft, nothing frozen.

2026-12-16 assistant: keyword scan of title and abstract of 12,298 classified reports (`slr/screening_input.csv` joined to `slr/classification.csv`). Counts are in `protocol.md` section 2. The pattern list is: abstention and refusal terms; selective prediction and risk-coverage; conformal; certification and guarantee; solver, SMT, theorem prover, formal verification, Prolog, first-order logic, answer set; neuro-symbolic; over-refusal and false acceptance; latency, overhead, and cost. Regular expressions, not validated, so the counts bound the gap and do not measure it.

2026-12-16 assistant: listed six nearest prior works from the corpus titles (`protocol.md` section 2) for the novelty check at G1. The citations are unverified.

2026-12-16 assistant: created `ledger.py` and `ledger.jsonl` with an `init` entry. The entry records the record's creation, not an approval.

2026-12-16 pierre: asked for the G2 scan to run on the local Gemma in LM Studio, to save tokens. Working language of the record is English from now on.

2026-12-16 assistant: built the G2 candidate list: 619 reports match at least one of the abstention, selective-prediction, conformal, and solver patterns. By source: arXiv 235, Scopus 215, IEEE Xplore 82, ACM Digital Library 46, ACL Anthology 30, Web of Science 11. The fetch script retrieves open full text from arXiv and ACL Anthology only, so 265 reports can be scanned and 354 cannot without institutional access. The scan therefore covers 43% of the candidates and is not a sample of the 619.

2026-12-16 assistant: `scan/scan_extract.py` runs Gemma 4 26B (thinking off) in two stages: stage A reads the first 4,000 characters and decides whether the method abstains or certifies; stage B reads only the relevant papers in 8,000-character chunks and extracts verdict labels, coverage, false acceptance, informativeness loss, cost, fact base, solver, and guarantee type, each with a verbatim quote that a script checks against the chunk. Test on two papers: the fields `coverage` and `false_acceptance` still pick up span coverage and detector false positives, so the extraction needs the 30-item recalibration planned for G2 before any count is reported. Downloads and outputs are in `scan/` (full texts are gitignored).

2026-12-16 assistant: of the 354 candidates outside arXiv and the ACL Anthology, 271 have a DOI. An OpenAlex lookup by DOI (no personal data sent) found a free PDF link for 134; `scan/fetch_oa.py` downloads them. The remaining 220 need institutional access: Scopus 123, IEEE Xplore 67, ACM Digital Library 22, Web of Science 8; 83 of the 220 have no DOI.

2026-12-16 pierre: has institutional access. Decision: download by hand, not by script, because IEEE, ACM, and Elsevier prohibit automated bulk download. IEEE and ACM first (89 papers, 5 without a DOI); `scan/manual_ieee_acm.html` lists them with links.

2026-12-16 assistant: wrote `scan/ingest_manual.py`. It matches PDFs saved in `scan/manual/` to candidate records by DOI, then title, and logs them in `fulltext_manifest.csv` with source "institutional". Dry run on 12 PDFs from the corpus: 12 matched by title. The test used the same titles as the records, so publisher PDFs with variant titles may fall to `manual_unmatched.txt`.

2026-12-16 assistant: the extraction run started on the papers downloaded so far (174 at start). A duplicate download process was stopped. Papers that finish downloading after the start need a second run of `scan_extract.py`.

2026-12-16 assistant: ingested the first manual downloads: 48 of 50 PDFs in `scan/manual/` matched a candidate record (43 by DOI, 5 by title). One file (`3716662.3716748.pdf`, an AIES 2024 paper on copyright memorization) matches no candidate and one more is ambiguous; both are in `scan/manual_unmatched.txt`. `scan/gen_manual_html.py` rebuilds `manual_ieee_acm.html`: 41 of the 89 IEEE and ACM papers are pending, 48 saved. These 48 enter the scan in the second pass.

2026-12-17 assistant: the G2 scan finished. 462 papers with full text were read (arXiv, ACL Anthology, OpenAlex open access, and 89 IEEE and ACM papers that Pierre saved by hand). The scan covers 462 of the 619 candidates; the 157 others lack accessible full text, mostly Scopus and Web of Science. Raw counts exist but are not reported: the extraction is uncalibrated.

2026-12-17 assistant: built `scan/calibration/form.html` for the 30-paper calibration: 20 papers drawn at random from all 462 outputs (seed 20261217, so stage A misses show up) and 10 methods that report both coverage and false acceptance. Pierre marks each extracted field correct, wrong, or partly right, and each stage A verdict. Sample ids are in `scan/calibration/sample.json`.

2026-12-17 assistant: two operational notes. `caffeinate` processes were killed repeatedly by something outside the scan, so `scan_extract.py` now holds its own macOS sleep assertion. The scan also had two crashes (a malformed model reply, then a stopped LM Studio server), fixed with a type check and retries.
