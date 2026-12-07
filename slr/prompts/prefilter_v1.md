# Prefilter rule, version 1 (prompt_id: prefilter_v1)

Applied by `scripts/prefilter.py`, a script without a language model. Claude ran it; the rule below is the whole decision.

A pending record is removed before screening when its title, abstract, and author keywords together contain no block A term, or no block B term, of protocol item 7. The match is case-insensitive and a hyphen counts as a space.

- Block A: hallucinat*, factual error*, factual consistency, factuality, unfaithful*, unsupported claim*, confabulat*.
- Block B: language model*, LLM*, text generation, generative AI.

Author keywords come from the Scopus, Web of Science, IEEE Xplore, and ACM exports. arXiv and the ACL Anthology have none, so their records are judged on title and abstract.

The records removed are those that a platform returned through stemming or through index keywords, which the search string of item 7 does not use. Each removal is an `auto` row in `screening.csv` with the missing block in the note and no reason code.
