# Search strings, draft for protocol v2 item 7

Not a log. The string as executed goes in `searches.csv` after each run; edit nothing here after a run.

Blocks (protocol item 7):

- A (hallucination): hallucinat*, "factual error*", "factual consistency", factuality, unfaithful*, "unsupported claim*", confabulat*
- B (models): "language model*", LLM*, "text generation", "generative AI"
- C (contribution): metric*, measure*, evaluat*, benchmark*, detect*, mitigat*, reduc*, "retrieval-augmented", RAG, "self-correct*", verif*, ground*, abstain, abstention, refus*, uncertainty

Limit on every source: publication year 2018 onward. Title, abstract, and keywords only.

## Scopus

```
TITLE-ABS-KEY(
  (hallucinat* OR "factual error*" OR "factual consistency" OR factuality OR unfaithful* OR "unsupported claim*" OR confabulat*)
  AND ("language model*" OR LLM* OR "text generation" OR "generative AI")
  AND (metric* OR measure* OR evaluat* OR benchmark* OR detect* OR mitigat* OR reduc* OR "retrieval-augmented" OR RAG OR "self-correct*" OR verif* OR ground* OR abstain OR abstention OR refus* OR uncertainty)
) AND PUBYEAR > 2017
```

## Web of Science Core Collection

Advanced search, with TS replaced by the three fields so Keywords Plus is not searched.

```
(TI=(A) OR AB=(A) OR AK=(A)) AND (TI=(B) OR AB=(B) OR AK=(B)) AND (TI=(C) OR AB=(C) OR AK=(C)) AND PY=(2018-2026)
```

where A, B, and C are the OR-lists above, written out in full in each field. Set the year range to end at the search year.

## IEEE Xplore

Command search.

```
(("Document Title":A OR "Abstract":A OR "Author Keywords":A) AND ("Document Title":B OR "Abstract":B OR "Author Keywords":B) AND ("Document Title":C OR "Abstract":C OR "Author Keywords":C))
```

Year filter: 2018 to the search year, in the left panel. IEEE limits the number of wildcards per query. If it rejects the string, split block C into two searches and log both.

## ACM Digital Library

Advanced search with the fields Title, Abstract, and Keyword each holding the three blocks joined by AND. Year filter: 2018 to the search year. Restrict to the ACM Full-Text Collection, not the ACM Guide to Computing Literature.

## arXiv (run by Claude through the arXiv API)

Blocks A and B only (protocol item 7), on title and abstract, submitted 2018 onward.

## ACL Anthology (run by Claude on the Anthology metadata)

Blocks A and B on title and abstract, year 2018 onward.
