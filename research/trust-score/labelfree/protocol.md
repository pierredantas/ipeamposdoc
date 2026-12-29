# Label-free error estimate (written before any estimate was computed)

The true error rates were already known from the paper; no label-free estimate had been computed.

Data: the 581 checks every judge answered (101 injected, 480 valid). Saved verdicts only, no model calls.
Natural plans are left out because each judge checked a different set of them.

Estimators:
- Disagreement (Zhang et al., arXiv:2609.12002): the majority of the other judges stands in for the truth.
  A tie gives no proxy label and the check is skipped for that judge.
- Secondary: Dawid-Skene, fitted by EM, started from the vote share.

Panels:
- P1 (primary): three local models, working shown.
- P2: three local models, direct. P3: three local models, budget control.
- P4: P1 plus the hosted judge; its blocked checks count as no vote and are not scored for it.
- P5: all nine local configurations (not independent: each model appears three times).
- P6: the 27 panels made of one condition per local model, summarized.

Error: absolute difference, in percentage points, between estimated and true miss and false-alarm rates.
Unreadable verdicts are wrong in the true rate and in the proxy rate, and give no vote.

Pass mark for P1: every judge's two estimates within 5 points of the truth, and the estimate names the
same lowest-miss and lowest-false-alarm judge as the truth. Otherwise the estimate is not usable here.
