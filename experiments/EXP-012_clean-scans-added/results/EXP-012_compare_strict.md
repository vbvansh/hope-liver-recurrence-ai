# Paired comparison (scorer 1.4 (2026-12-18) rules, main mode; bootstrap 2000 over patients)

## EXP-012 vs EXP-011b-B, val (138 patients, 399 lesions)

| Metric | EXP-011b-B | EXP-012 | Difference (EXP-012 - EXP-011b-B) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.612 | 0.587 | -0.025 | -0.049 to +0.004 | 0.086 |
| Sensitivity < 20 mm at 1 FP/case | 0.703 | 0.647 | -0.056 | -0.092 to +0.005 | 0.080 |
| FROC mean, all lesions | 0.599 | 0.574 | -0.024 | -0.046 to +0.003 | 0.069 |
| AP, all lesions | 0.628 | 0.604 | -0.024 | -0.044 to +0.002 | 0.063 |
| Patient AUROC | 0.797 | 0.804 | +0.007 | -0.040 to +0.052 | 0.773 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-B 0.9919, EXP-012 0.9851):

| Lesions | n | found by both | only EXP-011b-B | only EXP-012 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 360 | 238 | 11 | 15 | 96 | 0.557 |
| all | 399 | 258 | 12 | 17 | 112 | 0.458 |

## EXP-012 vs EXP-011b-B, test (222 patients, 744 lesions)

| Metric | EXP-011b-B | EXP-012 | Difference (EXP-012 - EXP-011b-B) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.666 | 0.629 | -0.037 | -0.056 to -0.011 | 0.003 |
| Sensitivity < 20 mm at 1 FP/case | 0.755 | 0.699 | -0.056 | -0.109 to -0.002 | 0.049 |
| FROC mean, all lesions | 0.654 | 0.617 | -0.037 | -0.055 to -0.012 | 0.001 |
| AP, all lesions | 0.699 | 0.667 | -0.032 | -0.053 to -0.013 | 0.003 |
| Patient AUROC | 0.859 | 0.868 | +0.009 | -0.020 to +0.037 | 0.554 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-B 0.9919, EXP-012 0.9851):

| Lesions | n | found by both | only EXP-011b-B | only EXP-012 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 674 | 477 | 20 | 36 | 141 | 0.044 |
| all | 744 | 517 | 24 | 39 | 164 | 0.077 |

## EXP-012 vs EXP-011b-B, testpair (188 patients, 744 lesions)

| Metric | EXP-011b-B | EXP-012 | Difference (EXP-012 - EXP-011b-B) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.663 | 0.632 | -0.030 | -0.057 to -0.006 | 0.009 |
| Sensitivity < 20 mm at 1 FP/case | 0.754 | 0.699 | -0.055 | -0.111 to -0.001 | 0.050 |
| FROC mean, all lesions | 0.650 | 0.620 | -0.030 | -0.056 to -0.008 | 0.006 |
| AP, all lesions | 0.713 | 0.684 | -0.029 | -0.050 to -0.010 | 0.001 |
| Patient AUROC | 0.910 | 0.912 | +0.001 | -0.022 to +0.031 | 0.929 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-B 0.9919, EXP-012 0.9851):

| Lesions | n | found by both | only EXP-011b-B | only EXP-012 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 674 | 477 | 20 | 36 | 141 | 0.044 |
| all | 744 | 517 | 24 | 39 | 164 | 0.077 |

## EXP-012 vs EXP-011b-B, testv1 (33 patients, 65 lesions)

| Metric | EXP-011b-B | EXP-012 | Difference (EXP-012 - EXP-011b-B) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.604 | 0.617 | +0.013 | -0.032 to +0.113 | 0.445 |
| Sensitivity < 20 mm at 1 FP/case | 0.736 | 0.755 | +0.019 | -0.089 to +0.125 | 0.903 |
| FROC mean, all lesions | 0.530 | 0.556 | +0.026 | -0.018 to +0.149 | 0.224 |
| AP, all lesions | 0.497 | 0.510 | +0.013 | -0.024 to +0.142 | 0.393 |
| Patient AUROC | 0.915 | 0.952 | +0.038 | -0.058 to +0.159 | 0.393 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-B 0.9919, EXP-012 0.9851):

| Lesions | n | found by both | only EXP-011b-B | only EXP-012 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 53 | 34 | 2 | 5 | 12 | 0.453 |
| all | 65 | 37 | 2 | 6 | 20 | 0.289 |

## EXP-012 vs EXP-011b-B, testv2 (189 patients, 679 lesions)

| Metric | EXP-011b-B | EXP-012 | Difference (EXP-012 - EXP-011b-B) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.672 | 0.630 | -0.042 | -0.063 to -0.016 | 0.002 |
| Sensitivity < 20 mm at 1 FP/case | 0.757 | 0.694 | -0.063 | -0.120 to -0.004 | 0.040 |
| FROC mean, all lesions | 0.666 | 0.622 | -0.044 | -0.065 to -0.020 | 0.000 |
| AP, all lesions | 0.723 | 0.685 | -0.037 | -0.060 to -0.015 | 0.000 |
| Patient AUROC | 0.845 | 0.849 | +0.004 | -0.028 to +0.035 | 0.837 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-B 0.9919, EXP-012 0.9851):

| Lesions | n | found by both | only EXP-011b-B | only EXP-012 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 621 | 443 | 18 | 31 | 129 | 0.085 |
| all | 679 | 480 | 22 | 33 | 144 | 0.177 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
