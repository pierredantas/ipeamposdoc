# Deduplication rule, version 1 (prompt_id: dedup_v1)

Applied by `scripts/load_records.py`, a script without a language model. The rows it writes name claude as the actor because Claude ran the script; the rule below is the whole decision.

A record is a duplicate of another when one of these holds. The script keeps one record per group and writes a `dup` row for each of the others with `kept_id`.

1. Both records have the same DOI after lowercasing and removing the doi.org prefix.
2. Both records come from the same database and carry the same database identifier (Scopus EID, Web of Science UT, arXiv identifier).
3. Both records come from different databases, have the same title after lowercasing and removing every character that is not a letter or a digit, and have the same publication year.

Records with the same normalized title of at least 30 characters, from different databases, with years that differ by 1 to 3, are not duplicates. They stay as separate records and share a `study_id`, because a preprint and its published version are one study (screening_v1).

Records with a publication year before 2018 are removed by an `auto` row with reason R6, and no `dup` row is written for them.

Kept record: the record from the first database in this order: ACM Digital Library, IEEE Xplore, Scopus, Web of Science, ACL Anthology, arXiv; a record with an abstract wins over one without; the lowest `id` breaks a tie.
