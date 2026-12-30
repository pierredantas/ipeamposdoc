# A model judge checking plans: scale run, version 3a

Frozen December 30, 2026, by the commit that adds this file with its code. It runs item 1 of `plan_v3_extension.md` in the reduced form below. No test scenario existed when it was committed. `plan_v2_judge.md` and its results stay unchanged.

## Question

On new scenarios with 30 injected cases per rule, do the two round 1 findings hold: showing the working reduces misses, and a working judge still rejects valid plans?

## Data

- 30 main scenarios, seeds 4000 to 4029. Valid plans: 2 from each of the first 10 and 1 from each of the other 20, 40 plans and 480 checks.
- Injected plans: 30 per rule type, 360 in total, at most one per scenario and rule. When the main scenarios give fewer than 30 for a rule, top-up scenarios from seeds 5000 to 5199 supply that rule only. A rule still short is reported with its count, and the analysis is adjusted by a dated amendment.
- No model writes plans in this run.

## Judges and conditions

The three local models of round 1, direct and working, with the same prompts, rule text, 8,192-token context, temperature 0 and reply budgets. 840 checks per judge and condition, 5,040 in all. An unreadable reply counts as wrong. No budget control and no hosted judge.

A trial on development seeds (20 checks per model and condition) took 3.5 and 25.5 seconds per check for Gemma 12B (direct and working), 1.9 and 9.1 for Gemma 26B, and 3.5 and 29.2 for Qwen 14B, about 17 hours for the run.

## Hypotheses, tested for each judge

| | Hypothesis | Rejected if |
|---|---|---|
| E1 | Showing the working reduces misses | the miss rate falls by less than 15 points from direct to working |
| E2 | A working judge rejects more than 5% of valid plans | it rejects 5% or fewer of the 40 |

## Analysis

`v3/analyze_v3.py`: misses, flagged valid checks and rejected plans with Wilson intervals and scenario-bootstrap intervals (10,000 resamples, seed 2026), an exact McNemar test on the injected checks, and counts by rule with main and top-up scenarios apart. Round 1 data are not pooled with these.

## Run

`python3 v3/generate_v3.py data_v3`, then `v3/run_v3.sh data_v3`, then `python3 v3/analyze_v3.py data_v3`. The run resumes from its last complete row if interrupted.

## Limits

Same invented domain and rule authors as round 1. Top-up scenarios are selected for admitting an edit. 40 valid plans are few.

## Amendments

- **2026-12-30, run moves to a cloud GPU server.** The author chose not to run on the laptop. The run uses one AWS EC2 `g6e.xlarge` server and these GGUF builds from the `lmstudio-community` repositories: `gemma-4-12B-it-QAT-GGUF` (Q4_0, same file size as the round 1 file), `gemma-4-26B-A4B-it-QAT-GGUF` (Q4_0) and `Qwen2.5-14B-Instruct-GGUF` (Q4_K_M). Round 1 used MLX 4-bit builds of Gemma 26B and Qwen, so those two differ from round 1 in format or quantization. The server runtime replaces LM Studio on macOS and is named in the run log with its version. Data, prompts, conditions, budgets, hypotheses and analysis do not change. 234 direct checks of Gemma 12B had run on the laptop; they are discarded and all 5,040 checks run on the server.
