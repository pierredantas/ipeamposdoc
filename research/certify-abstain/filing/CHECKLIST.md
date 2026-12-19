# Filing checklist for amendment v1.1 (prepared 2026-12-19, nothing filed)

Filing is irreversible: `amendments.md` is append-only and the ledger hashes its prefix. Run nothing below until Pierre approves.

## Prepared in this folder

- `rows_for_amendments.md`: the 10 rows of Part C, dated 2026-12-18 and 2026-12-19.
- `protocol_v1.1.draft.md`: `protocol.md` unchanged, followed by Part B of the draft as the amendment text in force. On filing it is copied to `protocol_v1.1.md` in the record folder.

## Done since the draft was written

- B9 blanks filled: Z3 version string, SHA-256 of `claims/feasibility_translate.py`, SHA-256 of the five model weight files (Gemma 4 26B A4B QAT MLX 4-bit, Qwen2.5-14B-Instruct MLX 4-bit). The link between the LM Studio name and the Gemma folder is by name and size.
- Claim set frozen (ledger entry 6, gate G3b): `claims/claim_set_v1.jsonl`, hash in the manifest.
- Pilot drawn (`claims/pilot_ids.txt`, 50 ids; not in the ledger).
- Set H supply drawn (`claims/set_h_v0.jsonl`, 300 statements, hash in `log.md`).
- Metric code and tests (`claims/metrics.py`, `claims/test_metrics.py`).

## Needs Pierre before filing

1. Confirm E1 to E4 and the wording of B6 and B7.
2. Approve the deviation in B5: the audit failed one fixed criterion (annotator 2, false claims, 29 of 35); the claim set is frozen anyway, with the reason stated.
3. B13: the license of the Wikipedia tables under TabFact is not checked.
4. B6: N is 650 against 632, with a refuted-label noise near 10% not subtracted; decide whether a label check of set H runs before the pilot or the result is reported as not powered if N falls short.
5. Read the amendment as the independent human reader (both reviews so far were Claude agents), or name another reader.

## Needs a person or a check by someone else

- B11 related work named from memory and not verified (Logic-LM, SatLM, LINC, FActScore, SAFE, conformal factuality by claim removal, Kamath, Jia and Liang, knowledge-conflict work for C1): run the citation verifier before any of them enters the text.
- Second annotator's labels for the outside-schema sample O001 to O028 and the record of which annotator wrote which answer file.
- ConstraintKG abstract unread (recorded in the ledger note of G1); the open check on whether the two Singh authors are the same person.

## Not built, and not needed to file

Arms S2 and S3, the schema lookup, MiniCheck inside S1, the response-level rate and detector precision and recall (B3), the multiplicity code (B8), the flip mode for set H.

## Commands after approval (not run)

1. Copy `filing/rows_for_amendments.md` rows (not the heading) into the table of `amendments.md`.
2. Copy `filing/protocol_v1.1.draft.md` to `protocol_v1.1.md`.
3. `python3 -I ledger.py gate G3c --files protocol_v1.1.md --note "amendment v1.1 filed, approved by Pierre <date>"`.
4. Update `README.md` (state of the study) and commit.
