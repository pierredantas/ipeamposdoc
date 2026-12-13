# Known-papers check for the paid databases

Working note, not a log. After running the item 7 string on a platform, look for each paper below in the results before exporting. Write "found" or "missing" next to each platform in your message to Claude. A missing paper means the string needs a platform-specific change, logged as run.

Titles come from arXiv records read by the API on December 3, 2026 (items 1 to 6) and from the ACL Anthology metadata (items 7 to 9). Where a paper is published in a journal or proceedings, the platform lists that version.

| # | Paper | Expected on |
|---|---|---|
| 1 | Survey of Hallucination in Natural Language Generation (Ji et al., ACM Computing Surveys 2023) | ACM DL, Scopus, Web of Science |
| 2 | A Survey on Hallucination in Large Language Models: Principles, Taxonomy, Challenges, and Open Questions (Huang et al., ACM TOIS 2025) | ACM DL, Scopus, Web of Science |
| 3 | Large Language Models Hallucination: A Comprehensive Survey (Alansari and Luqman, 2025) | only if the platform indexes arXiv preprints (Scopus and Web of Science may not) |
| 4 | Loki's Dance of Illusions: A Comprehensive Survey of Hallucination in Large Language Models (Li et al., 2025) | same as item 3 |
| 5 | On Faithfulness and Factuality in Abstractive Summarization (Maynez et al., ACL 2020) | Scopus, Web of Science |
| 6 | FActScore: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation (Min et al., EMNLP 2023) | Scopus, Web of Science |
| 7 | HaluEval (Li et al., EMNLP 2023) | Scopus, Web of Science |
| 8 | Chain-of-Verification Reduces Hallucination in Large Language Models (Dhuliawala et al., ACL Findings 2024) | Scopus, Web of Science |
| 9 | Retrieval Augmentation Reduces Hallucination in Conversation (Shuster et al., 2021) | not expected: abstract has no block B term; a hit here would be a bonus |

Items 1 and 2 are the main test, because both are in ACM journals. If either is missing on ACM DL, Scopus, or Web of Science, stop and tell Claude before exporting. Items 3 and 4 are preprints, so a "missing" there only shows what the platform indexes.

Also record, per platform: the exact string as entered, the date, any filter you set, and the hit count shown before export.
