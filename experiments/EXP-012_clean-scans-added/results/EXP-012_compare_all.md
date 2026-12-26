# Paired comparison (scorer 1.4 (2026-12-18) rules, main mode; bootstrap 2000 over patients)

## EXP-012 vs EXP-011b-B, val (138 patients, 1026 lesions)

| Metric | EXP-011b-B | EXP-012 | Difference (EXP-012 - EXP-011b-B) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.650 | 0.606 | -0.044 | -0.072 to -0.015 | 0.002 |
| Sensitivity < 20 mm at 1 FP/case | 0.765 | 0.745 | -0.020 | -0.089 to +0.018 | 0.245 |
| FROC mean, all lesions | 0.649 | 0.599 | -0.050 | -0.084 to -0.021 | 0.000 |
| AP, all lesions | 0.793 | 0.770 | -0.022 | -0.039 to -0.009 | 0.002 |
| Patient AUROC | 0.717 | 0.798 | +0.081 | +0.021 to +0.143 | 0.007 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-B 0.9721, EXP-012 0.9631):

| Lesions | n | found by both | only EXP-011b-B | only EXP-012 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 746 | 581 | 17 | 29 | 119 | 0.104 |
| all | 1026 | 830 | 20 | 32 | 144 | 0.126 |

## EXP-012 vs EXP-011b-B, test (222 patients, 1760 lesions)

| Metric | EXP-011b-B | EXP-012 | Difference (EXP-012 - EXP-011b-B) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.724 | 0.660 | -0.064 | -0.090 to -0.043 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.816 | 0.810 | -0.006 | -0.079 to +0.017 | 0.472 |
| FROC mean, all lesions | 0.729 | 0.650 | -0.079 | -0.106 to -0.055 | 0.000 |
| AP, all lesions | 0.858 | 0.824 | -0.034 | -0.049 to -0.020 | 0.000 |
| Patient AUROC | 0.743 | 0.856 | +0.113 | +0.062 to +0.169 | 0.001 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-B 0.9721, EXP-012 0.9631):

| Lesions | n | found by both | only EXP-011b-B | only EXP-012 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 1339 | 1112 | 23 | 48 | 156 | 0.004 |
| all | 1760 | 1500 | 25 | 55 | 180 | 0.001 |

## EXP-012 vs EXP-011b-B, testpair (188 patients, 1572 lesions)

| Metric | EXP-011b-B | EXP-012 | Difference (EXP-012 - EXP-011b-B) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.732 | 0.672 | -0.060 | -0.088 to -0.037 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.822 | 0.811 | -0.011 | -0.058 to +0.018 | 0.486 |
| FROC mean, all lesions | 0.736 | 0.663 | -0.074 | -0.106 to -0.048 | 0.000 |
| AP, all lesions | 0.860 | 0.831 | -0.029 | -0.044 to -0.015 | 0.000 |
| Patient AUROC | 0.771 | 0.896 | +0.125 | +0.063 to +0.195 | 0.000 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-B 0.9721, EXP-012 0.9631):

| Lesions | n | found by both | only EXP-011b-B | only EXP-012 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 1202 | 994 | 21 | 42 | 145 | 0.011 |
| all | 1572 | 1333 | 23 | 49 | 167 | 0.003 |

## EXP-012 vs EXP-011b-B, testv1 (33 patients, 139 lesions)

| Metric | EXP-011b-B | EXP-012 | Difference (EXP-012 - EXP-011b-B) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.660 | 0.632 | -0.028 | -0.068 to +0.023 | 0.330 |
| Sensitivity < 20 mm at 1 FP/case | 0.770 | 0.782 | +0.011 | -0.103 to +0.055 | 0.728 |
| FROC mean, all lesions | 0.661 | 0.622 | -0.039 | -0.091 to +0.041 | 0.434 |
| AP, all lesions | 0.715 | 0.688 | -0.026 | -0.059 to +0.036 | 0.275 |
| Patient AUROC | 0.841 | 0.925 | +0.083 | +0.004 to +0.204 | 0.043 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-B 0.9721, EXP-012 0.9631):

| Lesions | n | found by both | only EXP-011b-B | only EXP-012 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 87 | 66 | 3 | 2 | 16 | 1.000 |
| all | 139 | 108 | 3 | 5 | 23 | 0.727 |

## EXP-012 vs EXP-011b-B, testv2 (189 patients, 1621 lesions)

| Metric | EXP-011b-B | EXP-012 | Difference (EXP-012 - EXP-011b-B) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.732 | 0.658 | -0.074 | -0.098 to -0.050 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.818 | 0.804 | -0.014 | -0.099 to +0.016 | 0.337 |
| FROC mean, all lesions | 0.739 | 0.648 | -0.091 | -0.115 to -0.064 | 0.000 |
| AP, all lesions | 0.873 | 0.838 | -0.035 | -0.051 to -0.021 | 0.000 |
| Patient AUROC | 0.713 | 0.835 | +0.122 | +0.059 to +0.192 | 0.000 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-B 0.9721, EXP-012 0.9631):

| Lesions | n | found by both | only EXP-011b-B | only EXP-012 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 1252 | 1046 | 20 | 46 | 140 | 0.002 |
| all | 1621 | 1392 | 22 | 50 | 157 | 0.001 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
