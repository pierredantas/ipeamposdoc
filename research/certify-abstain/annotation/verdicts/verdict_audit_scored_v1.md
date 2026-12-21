
## annotator agreement
| pair | n | agreement | kappa | pabak | kappa_true_vs_rest | agreement_true_vs_rest |
|---|---|---|---|---|---|---|
| ab | 167 | 0.629 | 0.409 | 0.505 | 0.380 | 0.701 |
| ac | 167 | 0.299 | 0.178 | 0.066 | 0.358 | 0.743 |
| bc | 167 | 0.305 | 0.164 | 0.074 | 0.168 | 0.623 |

## B10 stop rule: kappa(a,b) = 0.409; below 0.60, the audit stops and an amendment is due

## consensus labels {'FALSE': 54, 'TRUE': 46, 'NOT_IN_TABLE': 10, None: 49, 'UNCLEAR': 8}

## human label against g: resolved 118 of 167; strict agreement 97; agreement on non-true 101

## g by consensus label
| g | TRUE | FALSE | NOT_IN_TABLE | UNCLEAR |
|---|---|---|---|---|
| true | 42 | 5 | 0 | 3 |
| false | 3 | 45 | 0 | 3 |
| outside_schema | 1 | 4 | 10 | 2 |

## arms on the sample (counts)
| arm | verdicts | unresolved | supported | g_non_true | g_non_true_supported | h_non_true | h_non_true_supported | g_true | g_true_supported | h_true | h_true_supported | differ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S0 | 29 | 12 | 7 | 11 | 4 | 11 | 3 | 6 | 3 | 5 | 4 | 2 |
| S0r | 29 | 7 | 7 | 15 | 5 | 13 | 0 | 7 | 2 | 7 | 6 | 7 |
| S1 | 28 | 7 | 12 | 14 | 8 | 9 | 4 | 7 | 4 | 9 | 6 | 2 |
| S2 | 28 | 8 | 10 | 12 | 5 | 11 | 4 | 8 | 5 | 8 | 5 | 3 |
| S3 | 28 | 10 | 9 | 11 | 5 | 9 | 4 | 7 | 4 | 8 | 5 | 3 |
| S4 | 29 | 10 | 9 | 10 | 5 | 10 | 5 | 9 | 4 | 8 | 4 | 1 |
| S4p | 29 | 6 | 9 | 12 | 4 | 11 | 4 | 11 | 5 | 12 | 5 | 1 |
