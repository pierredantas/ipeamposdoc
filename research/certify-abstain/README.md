# Research record: certify-or-abstain correction of LLM output

Local record of the study, updated as the research runs. It follows the conventions of the mapping study in `slr/`: a frozen protocol, numbered amendments, an append-only log, and a hash-chained ledger of gates.

| File | Role | How it changes |
|---|---|---|
| `protocol.md` | Current protocol (v0.1, draft) | Free edits before gate G0, then only through an amendment |
| `protocol_vN.md` | Snapshot of the protocol at each amendment | Created at G0 and at each amendment, never edited |
| `protocol_v1.1.md` | Text in force after amendment v1.1 (filed 2026-12-19, ledger entry 8, gate A1): `protocol.md` followed by the amendment text | Never edited |
| `protocol_v1.2.md` | Text in force after amendment v1.2 (filed 2026-12-20, ledger gate A2): `protocol_v1.1.md` followed by the v1.2 text | Never edited |
| `amendments.md` | One row per change after G0: item, change, reason, state of the study | Append only |
| `log.md` | One entry per action or decision, with date and actor | Append only |
| `ledger.jsonl` | One entry per gate, with file hashes and the previous entry's hash | Written by `ledger.py` only |
| `ledger.py` | `init`, `gate`, `verify` | |

## Working rules

1. **Decide in the log.** Write each decision and its reason in `log.md` on the day it is made, including decisions to drop an option.
2. **Freeze at G0.** When the author approves the protocol, copy it to `protocol_v1.md` and run `python3 -I ledger.py gate G0 --files protocol.md protocol_v1.md --note "protocol frozen"`.
3. **Amend, do not rewrite.** After G0, a change to the protocol is a new row in `amendments.md` that says what changed, why, and which gates had passed and which data had been seen. Save the new text as `protocol_v2.md`, `protocol_v3.md`, and so on. Record the amendment in the ledger as a gate named `A1`, `A2`, and so on.
4. **Run `gate` only after approval.** Each gate in the protocol (G0 to G7) needs the author's approval before the ledger entry exists.
5. **Verify before reporting.** `python3 -I ledger.py verify` checks the chain, flags a rewritten `log.md` or `amendments.md`, and notes any frozen file that differs from its state at the gate.

## Corpus and inputs

The study uses the mapping study corpus in `slr/` (`classification.csv`, `screening_input.csv`, `records.csv`). The 19 systematic reviews of the group's Drive folder are outside this study.

## Status

Draft. No gate approved. See `protocol.md` section 6 for the gates and section 7 for open decisions.
