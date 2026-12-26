# Paired comparison (scorer 1.4 (2026-12-18) rules, main mode; bootstrap 2000 over patients)

## EXP-012 vs EXP-011b-B, val (138 patients, 399 lesions)

| Metric | EXP-011b-B | EXP-012 | Difference (EXP-012 - EXP-011b-B) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.660 | 0.644 | -0.016 | -0.036 to +0.011 | 0.250 |
| Sensitivity < 20 mm at 1 FP/case | 0.722 | 0.719 | -0.003 | -0.040 to +0.024 | 0.668 |
| FROC mean, all lesions | 0.646 | 0.631 | -0.015 | -0.035 to +0.010 | 0.236 |
| AP, all lesions | 0.671 | 0.665 | -0.006 | -0.023 to +0.013 | 0.499 |
| Patient AUROC | 0.797 | 0.804 | +0.007 | -0.040 to +0.052 | 0.773 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-B 0.9919, EXP-012 0.9851):

| Lesions | n | found by both | only EXP-011b-B | only EXP-012 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 360 | 238 | 11 | 15 | 96 | 0.557 |
| all | 399 | 258 | 12 | 17 | 112 | 0.458 |

## EXP-012 vs EXP-011b-B, test (222 patients, 744 lesions)

| Metric | EXP-011b-B | EXP-012 | Difference (EXP-012 - EXP-011b-B) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.726 | 0.712 | -0.014 | -0.034 to +0.006 | 0.171 |
| Sensitivity < 20 mm at 1 FP/case | 0.795 | 0.800 | +0.004 | -0.015 to +0.027 | 0.601 |
| FROC mean, all lesions | 0.713 | 0.699 | -0.014 | -0.035 to +0.006 | 0.166 |
| AP, all lesions | 0.749 | 0.742 | -0.007 | -0.022 to +0.008 | 0.351 |
| Patient AUROC | 0.859 | 0.868 | +0.009 | -0.020 to +0.037 | 0.554 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-B 0.9919, EXP-012 0.9851):

| Lesions | n | found by both | only EXP-011b-B | only EXP-012 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 674 | 477 | 20 | 36 | 141 | 0.044 |
| all | 744 | 517 | 24 | 39 | 164 | 0.077 |

## EXP-012 vs EXP-011b-B, testpair (188 patients, 744 lesions)

| Metric | EXP-011b-B | EXP-012 | Difference (EXP-012 - EXP-011b-B) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.729 | 0.714 | -0.016 | -0.038 to +0.006 | 0.140 |
| Sensitivity < 20 mm at 1 FP/case | 0.783 | 0.798 | +0.015 | -0.016 to +0.028 | 0.599 |
| FROC mean, all lesions | 0.716 | 0.701 | -0.015 | -0.038 to +0.005 | 0.151 |
| AP, all lesions | 0.760 | 0.753 | -0.007 | -0.022 to +0.008 | 0.358 |
| Patient AUROC | 0.910 | 0.912 | +0.001 | -0.022 to +0.031 | 0.929 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-B 0.9919, EXP-012 0.9851):

| Lesions | n | found by both | only EXP-011b-B | only EXP-012 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 674 | 477 | 20 | 36 | 141 | 0.044 |
| all | 744 | 517 | 24 | 39 | 164 | 0.077 |

## EXP-012 vs EXP-011b-B, testv1 (33 patients, 65 lesions)

| Metric | EXP-011b-B | EXP-012 | Difference (EXP-012 - EXP-011b-B) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.655 | 0.668 | +0.013 | -0.008 to +0.107 | 0.320 |
| Sensitivity < 20 mm at 1 FP/case | 0.736 | 0.774 | +0.038 | -0.023 to +0.119 | 0.465 |
| FROC mean, all lesions | 0.574 | 0.604 | +0.031 | +0.000 to +0.151 | 0.082 |
| AP, all lesions | 0.541 | 0.560 | +0.019 | -0.008 to +0.139 | 0.197 |
| Patient AUROC | 0.915 | 0.952 | +0.038 | -0.058 to +0.159 | 0.393 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-B 0.9919, EXP-012 0.9851):

| Lesions | n | found by both | only EXP-011b-B | only EXP-012 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 53 | 34 | 2 | 5 | 12 | 0.453 |
| all | 65 | 37 | 2 | 6 | 20 | 0.289 |

## EXP-012 vs EXP-011b-B, testv2 (189 patients, 679 lesions)

| Metric | EXP-011b-B | EXP-012 | Difference (EXP-012 - EXP-011b-B) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.734 | 0.715 | -0.019 | -0.040 to +0.003 | 0.095 |
| Sensitivity < 20 mm at 1 FP/case | 0.799 | 0.802 | +0.003 | -0.025 to +0.024 | 0.999 |
| FROC mean, all lesions | 0.728 | 0.708 | -0.020 | -0.043 to -0.001 | 0.044 |
| AP, all lesions | 0.775 | 0.765 | -0.011 | -0.026 to +0.006 | 0.206 |
| Patient AUROC | 0.845 | 0.849 | +0.004 | -0.028 to +0.035 | 0.837 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-B 0.9919, EXP-012 0.9851):

| Lesions | n | found by both | only EXP-011b-B | only EXP-012 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 621 | 443 | 18 | 31 | 129 | 0.085 |
| all | 679 | 480 | 22 | 33 | 144 | 0.177 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
