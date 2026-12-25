# Title and abstract screening

Rules written before the first decision. The screener is Claude. The session reported `claude-sonnet-5-6` when these rules were written and
`claude-sonnet-5-5` before the last records were screened; decisions were not logged per model. Nobody has checked a
decision yet. Scope comes from `plan.md`.

**Include** (`I`) when both hold:

1. A large language model, including a vision-language model, writes or changes a plan: a course of action, an
   operation or mission plan, a task allocation, or commands to units or uncrewed systems.
2. The paper frames the task as military. A wargame counts when it stands for military operations. A commercial game
   with no military framing does not.

**Unclear** (`U`): the title and abstract do not settle 1 or 2, or the record has no abstract and the title suggests
both. These go to full-text reading.

**Exclude**, with the first code that applies:

| Code | Reason |
|---|---|
| X1 | No large language model |
| X2 | No military framing |
| X3 | Medicine, defense manufacturing, terminology, maintenance, or regulation lookup |
| X4 | Review, survey, position paper, or a book or volume with no study of its own; kept aside as related work |
| X5 | No plan as output: question answering, situation awareness, intelligence analysis, benchmark of knowledge |
| X6 | Not a study: front matter, call for papers, dataset entry with no description |
| X7 | Another version of a record already listed (added when the first one appeared) |

## Result, December 25, 2026

329 records, decisions in `screening.csv`, one pass, title and abstract only.

| Decision | Records |
|---|---|
| Include | 25 |
| Unclear | 45 |
| Exclude | 259 |

Exclusions by first code: X1 4, X2 123, X3 16, X4 47, X5 41, X6 24, X7 4. The 21 records from the map carry no
abstract here, so Claude decided them from the title and the earlier coding in `first_pass.csv`. About 30 include and
unclear decisions rest on a title alone or on a short abstract. All 70 include and unclear records go to full-text
reading, so a wrong include costs reading time and a wrong exclude is lost. Claude read the exclusions of type X2 and
X5 most quickly; those are the codes to sample.

## Second batch, December 25, 2026

260 new records from Scopus, IEEE Xplore, and the ACM Digital Library (M0330 to M0589), same rules, title and
abstract, one pass, screener `claude-sonnet-5-5`. Fourteen IEEE records before 2022 were dropped before screening
(`exports/out_of_window.txt`). Web of Science was not searched (`amendments.md`).

| Decision | Records |
|---|---|
| Include | 7 |
| Unclear | 5 |
| Exclude | 248 |

Exclusions by first code: X1 2, X2 191, X4 13, X5 12, X6 30. The 30 X6 records are whole conference proceedings
or workshop entries, which the databases return as one record each; 191 X2 records have no military framing, mostly
from the loose ACM abstract search. Records dated 2027 (M0141, M0309, M0360, M0367, M0375, M0544) were screened on content. The X2 exclusions that mention unmanned vehicles or cyber defense without a military setting (for example M0381, M0382, M0388, M0452, M0510) are the ones to sample.

Both batches together: 589 records, 32 include, 50 unclear, 507 exclude.
