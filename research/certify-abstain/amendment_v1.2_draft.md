# Amendment v1.2 (draft, not filed)

Status: draft of 2026-12-20. Nothing here is in force until Pierre approves it and the row in Part C is appended to `amendments.md` with a snapshot `protocol_v1.2.md`. No gate is recorded and no model call is made by this draft.

## State of the study at drafting

Amendment v1.1 is filed (ledger entry 8). Gate G5 is recorded (entry 10). The main run finished on 2026-12-20 at 15:52 with all nine steps at exit code 0: arms S0, S1, S2, S3, S4 and S4p on set T (85 questions, 170 claims), on 415 outside-schema claims, and on set H (300 claims), plus MiniCheck and SelfCheckGPT scores. The nine output files are on disk and untracked. No metric has been computed from them and no result file has been opened. The analysis plan has not been written (open item, see `log.md`).

The amendment adds a seventh arm that was not planned. Its existence is driven by the external audit of 2026-12-20 (`log.md`, commit `cb91ce7`), which is model output and not a human review. The audit's point: S0, S1 and S2 run with reasoning off and a 20-token cap, so they cannot add a column or count rows before answering, and the gap between them and S4 may reflect that handicap more than the solver.

## Part A. Decision that is Pierre's

| # | Decision | Chosen | Alternative not taken |
|---|---|---|---|
| F1 | Seventh arm | Add S0r, the S0 prompt with reasoning on, on the same claims and conditions as S0. | Report the reasoning-off handicap as a limit and add no arm. |

If Pierre takes the alternative, no amendment is filed, and the limit goes in the report with the audit's wording.

## Part B. Amendment text

**B15. Arm S0r (Section 4, Part 2).** Replaces nothing in B1; adds a seventh arm.
- Definition. S0r uses the S0 prompt (`PROMPT_V` in `claims/smoke_arms.py`, unchanged), the full table in context, temperature 0, and the model of v1.1 (Gemma 4 26B A4B, QAT). It differs from S0 in two settings: reasoning is on, and the output cap is raised from 20 tokens to a value fixed in B16. The verdict is read from the final answer only, with the S0 parser; the reasoning text is stored and not parsed.
- Claims and conditions. S0r runs on every claim and condition on which S0 ran in the main run: set T in C0 (170), C1 (170) and C1flip (56); the 415 outside-schema claims in C0; set H in C0 (300). Total 1,111 calls.
- Scoring. S0r is scored with the same metrics as the other arms (coverage, CW, R, FC, FK, risk-coverage), on the same pool N, paired by claim, with tables as clusters. MiniCheck and SelfCheckGPT are not rerun for it: the detectors score the claim and its evidence, not the arm.
- Truncation. A call whose final answer is empty because the cap was reached receives the verdict `undetermined` with kind `truncated`. Truncation counts as abstention, so it lowers CW. The report gives the number of truncated calls per source, and CW and R with the truncated claims removed from both arms of each paired comparison.
- Status. S0r is a baseline for the comparison with S4, not a replacement of S0. S0 stays in every table. Neither S0r nor S0 is called the fair baseline in advance; the report shows both.

**B16. Calibration of the S0r settings.** The reasoning setting and the cap are fixed on a calibration sample before the 1,111 calls.
- Sample. 20 claims from the 50 pilot questions (`claims/pilot_ids.txt`), none from the main pools. The pilot claims are not used for any later test.
- Rule. The cap is the smallest value in {1024, 2048, 4096, 8192} at which at most 1 of the 20 calls truncates. If 8192 still truncates more than 1 of 20, 8192 is used and the truncation share is reported as a limit. The reasoning setting is the highest value the server accepts for this model. Both values and the 20 calibration records are written to the log before the main S0r call.
- Time. The main run took 376 s for 1,111 S0 calls with reasoning off. Reasoning adds generated tokens per call that this draft cannot measure, so a total time is not stated here. The calibration gives tokens per call and seconds per call, and the log reports the projected total before the run starts. An earlier chat estimate of about an hour had no measurement behind it, and this draft replaces it.

**B17. What S0r is allowed to show.** The comparison is descriptive, as in E1.
- Reported: CW and R of S0r, S0 and S4 per source (set T false, outside-schema by kind, set H refuted) and in C1 on effectively corrupted claims, each with an interval from a bootstrap that resamples tables.
- Reading rule, fixed here. If the CW interval of S0r overlaps the CW interval of S4 and R of S0r is not below R of S4, the report says that S4's advantage over S0 is not separable from the effect of reasoning and computation. If the CW interval of S0r lies above the CW interval of S4, the report says the solver certifies fewer wrong claims than a reasoning model on this claim set. Any other result is reported as a number with no verdict on cause. No arm is ranked against another when the intervals overlap.
- H1 is unchanged. S0r does not enter the multiplicity family of v1.1 (B8) as a new confirmatory test; its pairs are exploratory and labeled so.

**B18. Limits stated in advance.**
- Reasoning changes the cost per claim by a factor the calibration measures. A comparison of CW without a comparison of cost is incomplete, so the report gives tokens and seconds per claim for S0r and S4.
- The claims are authored by a script. S0r on authored claims does not measure hallucination in free generation.
- The main-run data of the six arms exist when this amendment is filed. S0r adds an arm. It does not change any claim, label, cutoff, pool or earlier arm, and no earlier result is recomputed because of it.
- Both arms use one model family. The finding concerns Gemma 4 26B A4B with and without reasoning.

## Part C. Row for `amendments.md` (not appended)

| date | version | item | change | reason | study state |
|---|---|---|---|---|---|
| 2026-12-20 | 1.2 | Arms (Section 4) | seventh arm S0r: S0 prompt with reasoning on; cap and setting fixed on 20 pilot claims; same 1,111 claims and conditions as S0; reading rule for comparison with S4 | S0 to S2 ran with reasoning off and a 20-token cap, which handicaps them against S4 (external audit, model output) | G0 to G5 passed; main run of six arms done, no metric computed |

## Order of work if Pierre approves

1. Pierre approves the draft; I append the row, save `protocol_v1.2.md`, record ledger gate A2, and commit named files.
2. The calibration of B16 runs on 20 pilot claims; the log records the values and the projected time. Pierre sees the projection before the 1,111 calls start.
3. The 1,111 calls run in the background with a status file, as in the main run.
4. The analysis plan is written and logged before any metric is computed from the main run or from S0r.

## Open items

- A human reader of this amendment. Reviews so far are Claude agents.
- Whether the analysis plan is filed in the same amendment or as `analysis_plan.md` with its own ledger gate. This draft assumes the second.
