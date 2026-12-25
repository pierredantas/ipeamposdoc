# Search strings

Fixed on December 25, 2026, before the full search. Publication dates from 2022-01-01. No hallucination term. A record
must match all three blocks in title or abstract (title, abstract, or keywords where the database offers no narrower
field).

- **LLM:** "language model", "language models", LLM, LLMs, "generative AI"
- **MIL:** military, warfare, battlefield, wargame, wargaming, combat, "command and control", "armed forces"
- **PLAN:** planning, "course of action", "courses of action", "operation order", "operations order", "operation plan",
  "operational plan", "operational plans", "mission plan", "mission plans", "battle plan", "plan generation",
  "task allocation", "kill chain", "commander's intent", "decision-making process"

The PLAN block is wider than the probe's: it adds `planning`, plan phrases, and `task allocation`, which the scope
includes. "Defense" alone is left out because it matches work on defenses against attacks. A study of commands to
uncrewed systems that uses no MIL term is missed.

## Scopus

```
TITLE-ABS-KEY(("language model" OR "language models" OR LLM OR LLMs OR "generative AI") AND (military OR warfare OR battlefield OR wargame OR wargaming OR combat OR "command and control" OR "armed forces") AND (planning OR "course of action" OR "courses of action" OR "operation order" OR "operations order" OR "operation plan" OR "operational plan" OR "operational plans" OR "mission plan" OR "mission plans" OR "battle plan" OR "plan generation" OR "task allocation" OR "kill chain" OR "commander's intent" OR "decision-making process")) AND PUBYEAR > 2021
```

Export: CSV with citation information, abstract, and keywords.

## Web of Science (Core Collection, advanced search)

```
TS=(("language model" OR "language models" OR LLM OR LLMs OR "generative AI") AND (military OR warfare OR battlefield OR wargame OR wargaming OR combat OR "command and control" OR "armed forces") AND (planning OR "course of action" OR "courses of action" OR "operation order" OR "operations order" OR "operation plan" OR "operational plan" OR "operational plans" OR "mission plan" OR "mission plans" OR "battle plan" OR "plan generation" OR "task allocation" OR "kill chain" OR "commander's intent" OR "decision-making process")) AND PY=(2022-2026)
```

Export: tab-delimited or Excel, full record.

## IEEE Xplore (command search)

```
("All Metadata":"language model" OR "All Metadata":"language models" OR "All Metadata":LLM OR "All Metadata":LLMs OR "All Metadata":"generative AI") AND ("All Metadata":military OR "All Metadata":warfare OR "All Metadata":battlefield OR "All Metadata":wargame OR "All Metadata":wargaming OR "All Metadata":combat OR "All Metadata":"command and control" OR "All Metadata":"armed forces") AND ("All Metadata":planning OR "All Metadata":"course of action" OR "All Metadata":"courses of action" OR "All Metadata":"operation order" OR "All Metadata":"operational plan" OR "All Metadata":"mission plan" OR "All Metadata":"battle plan" OR "All Metadata":"plan generation" OR "All Metadata":"task allocation" OR "All Metadata":"kill chain" OR "All Metadata":"commander's intent" OR "All Metadata":"decision-making process")
```

Set the year filter to 2022-2026. Export: CSV.

## ACM Digital Library (advanced search, ACM Full-Text Collection)

```
Abstract:(("language model" OR "language models" OR LLM OR LLMs OR "generative AI") AND (military OR warfare OR battlefield OR wargame OR wargaming OR combat OR "command and control" OR "armed forces") AND (planning OR "course of action" OR "courses of action" OR "operation order" OR "operations order" OR "operation plan" OR "operational plan" OR "mission plan" OR "battle plan" OR "plan generation" OR "task allocation" OR "kill chain" OR "commander's intent" OR "decision-making process"))
```

Set the publication date from January 2022. Export: BibTeX.

## arXiv and OpenAlex

`scripts/search.py` holds the two queries and saves each raw response in `exports/`.
