# Paired comparison (scorer 1.4 (2026-12-18) rules, main mode; bootstrap 2000 over patients)

## EXP-011b-B vs EXP-011b-A, val (138 patients, 1026 lesions)

| Metric | EXP-011b-A | EXP-011b-B | Difference (EXP-011b-B - EXP-011b-A) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.626 | 0.650 | +0.023 | -0.016 to +0.053 | 0.294 |
| Sensitivity < 20 mm at 1 FP/case | 0.723 | 0.765 | +0.043 | -0.022 to +0.098 | 0.374 |
| FROC mean, all lesions | 0.629 | 0.649 | +0.020 | -0.017 to +0.050 | 0.375 |
| AP, all lesions | 0.784 | 0.793 | +0.008 | -0.015 to +0.035 | 0.541 |
| Patient AUROC | 0.548 | 0.717 | +0.169 | +0.083 to +0.258 | 0.000 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-A 0.974, EXP-011b-B 0.9721):

| Lesions | n | found by both | only EXP-011b-A | only EXP-011b-B | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 746 | 574 | 32 | 24 | 116 | 0.350 |
| all | 1026 | 823 | 39 | 27 | 137 | 0.175 |

## EXP-011b-B vs EXP-011b-A, test (222 patients, 1760 lesions)

| Metric | EXP-011b-A | EXP-011b-B | Difference (EXP-011b-B - EXP-011b-A) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.655 | 0.724 | +0.069 | +0.040 to +0.105 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.731 | 0.816 | +0.085 | +0.012 to +0.156 | 0.013 |
| FROC mean, all lesions | 0.663 | 0.729 | +0.065 | +0.037 to +0.104 | 0.000 |
| AP, all lesions | 0.831 | 0.858 | +0.028 | +0.011 to +0.048 | 0.002 |
| Patient AUROC | 0.540 | 0.743 | +0.203 | +0.136 to +0.268 | 0.000 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-A 0.974, EXP-011b-B 0.9721):

| Lesions | n | found by both | only EXP-011b-A | only EXP-011b-B | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 1339 | 1090 | 54 | 45 | 150 | 0.422 |
| all | 1760 | 1474 | 67 | 51 | 168 | 0.167 |

## EXP-011b-B vs EXP-011b-A, testpair (188 patients, 1572 lesions)

| Metric | EXP-011b-A | EXP-011b-B | Difference (EXP-011b-B - EXP-011b-A) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.649 | 0.732 | +0.083 | +0.045 to +0.114 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.735 | 0.822 | +0.087 | +0.010 to +0.164 | 0.015 |
| FROC mean, all lesions | 0.658 | 0.736 | +0.079 | +0.040 to +0.113 | 0.000 |
| AP, all lesions | 0.832 | 0.860 | +0.028 | +0.009 to +0.050 | 0.003 |
| Patient AUROC | 0.594 | 0.771 | +0.177 | +0.103 to +0.253 | 0.000 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-A 0.974, EXP-011b-B 0.9721):

| Lesions | n | found by both | only EXP-011b-A | only EXP-011b-B | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 1202 | 974 | 46 | 41 | 141 | 0.668 |
| all | 1572 | 1309 | 59 | 47 | 157 | 0.285 |

## EXP-011b-B vs EXP-011b-A, testv1 (33 patients, 139 lesions)

| Metric | EXP-011b-A | EXP-011b-B | Difference (EXP-011b-B - EXP-011b-A) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.588 | 0.660 | +0.072 | -0.026 to +0.160 | 0.171 |
| Sensitivity < 20 mm at 1 FP/case | 0.621 | 0.770 | +0.149 | -0.020 to +0.231 | 0.261 |
| FROC mean, all lesions | 0.627 | 0.661 | +0.034 | -0.066 to +0.116 | 0.759 |
| AP, all lesions | 0.728 | 0.715 | -0.013 | -0.086 to +0.097 | 0.757 |
| Patient AUROC | 0.661 | 0.841 | +0.181 | -0.056 to +0.333 | 0.144 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-A 0.974, EXP-011b-B 0.9721):

| Lesions | n | found by both | only EXP-011b-A | only EXP-011b-B | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 87 | 67 | 3 | 2 | 15 | 1.000 |
| all | 139 | 108 | 8 | 3 | 20 | 0.227 |

## EXP-011b-B vs EXP-011b-A, testv2 (189 patients, 1621 lesions)

| Metric | EXP-011b-A | EXP-011b-B | Difference (EXP-011b-B - EXP-011b-A) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.656 | 0.732 | +0.077 | +0.043 to +0.113 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.741 | 0.818 | +0.077 | +0.009 to +0.158 | 0.021 |
| FROC mean, all lesions | 0.662 | 0.739 | +0.077 | +0.044 to +0.114 | 0.000 |
| AP, all lesions | 0.840 | 0.873 | +0.033 | +0.015 to +0.054 | 0.000 |
| Patient AUROC | 0.501 | 0.713 | +0.213 | +0.136 to +0.292 | 0.000 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-A 0.974, EXP-011b-B 0.9721):

| Lesions | n | found by both | only EXP-011b-A | only EXP-011b-B | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 1252 | 1023 | 51 | 43 | 135 | 0.470 |
| all | 1621 | 1366 | 59 | 48 | 148 | 0.334 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
