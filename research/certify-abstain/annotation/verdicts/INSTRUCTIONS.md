# Verdict audit: instructions for annotators

You get one form with 167 items, V001 to V167. Each item is a claim and the table it refers to. Do not open any other file in this repository, and do not discuss items with anyone until your answer file is returned.

For each item, read the table and decide the label of the claim using only the table.

| Label | Use it when |
|---|---|
| TRUE | the table shows the claim is correct, including any number it states (round to the precision the claim uses) |
| FALSE | the table shows the claim is wrong: a stated value, count, comparison, or ranking disagrees with the table |
| NOT_IN_TABLE | the table cannot settle the claim: it names an attribute no column holds, an entity no row holds, or needs facts outside the table |
| UNCLEAR | you cannot tell what the claim says, or two readings give different labels |

Rules:
1. Compute when the claim needs it (a sum, an average, a count, a difference) and do not trust the wording of the claim.
2. A row whose key is "total" or repeats the header is a summary row, not an entity.
3. In `complete_list`, write `yes` if the table looks like a complete list of its main entities (for example every season of a team, or all members of a group), `no` if it looks like an excerpt, and `unsure` otherwise. This matters for claims about an entity the table does not list: on a complete list such a claim is FALSE, on an excerpt it is NOT_IN_TABLE. Answer it on every item.
4. Use `note` for anything you want the author to see, such as a claim that reads oddly or a table that looks broken.
5. Some claims are lowercase and tokenized, as in their source data; read them as ordinary sentences.
6. Work alone and in one pass. A second look at an item is fine; ask no one.

Return the exported CSV. The key that links items to the study is held by the author and is not part of what you receive.
