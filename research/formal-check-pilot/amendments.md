# Amendments to plan_v1.md

| Date | Change | Reason | State of the study |
|---|---|---|---|
| 2026-12-25 | Detector D1 covers the schema, grid bounds, and three rule types: window, precedence, and budget. The plan leaves the three open ("3 of the 12 rule types"). | Pierre approved the choice in the chat on December 25, 2026, so D1 needs no other rule types. | D1 built on feat/formal-check-pilot: 30 of 30 injected plans of its three types flagged, 0 of 75 of the other types, 0 false alarms on 100 valid plans. Z3 5.5.0 installed. |
| 2026-12-25 | D2 was run with three local models, not one. Reasoning is off in the request. Qwen 3 Coder 30B could not load under the LM Studio memory guardrail and was not run. | The first Gemma run timed out with reasoning on. Pierre asked for the models he has; all three run locally with no paid API. | Results in results/d2_*.csv. Injected errors detected: Gemma 26B 69/105, Qwen 2.5 14B 58/105, Gemma 12B 70/105. All three flag 100 of 100 valid plans. |
