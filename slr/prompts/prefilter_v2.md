# Prefilter rule for the citation stream, version 2 (prompt_id: prefilter_v2)

Applied by `scripts/load_citations.py`, a script without a language model. The rule is the whole decision.

A record from citation searching is removed before screening when its title and abstract contain no block A term of protocol item 7 (hallucinat*, factual error*, factual consistency, factuality, unfaithful*, unsupported claim*, confabulat*; case-insensitive, a hyphen counts as a space). A block B term is not required: the database searches required one, and citation searching is the route to papers that never use one.

OpenAlex gives no author keywords, so the title and the abstract rebuilt from its inverted index are the only text. A record with no abstract is judged on its title. Each removal is an `auto` row with the note "no block A term". Records with a year before 2018 are removed as R6.
