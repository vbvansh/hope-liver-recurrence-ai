# Paired comparison (scorer 1.3 (2026-12-14) rules, main mode; bootstrap 2000 over patients)

## EXP-005 vs EXP-001, val (85 patients, 109 lesions)

| Metric | EXP-001 | EXP-005 | Difference (EXP-005 - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.758 | 0.808 | +0.049 | -0.019 to +0.112 | 0.287 |
| Sensitivity < 20 mm at 1 FP/case | 0.769 | 0.846 | +0.077 | +0.000 to +0.143 | 0.281 |
| FROC mean, all lesions | 0.879 | 0.869 | -0.010 | -0.055 to +0.021 | 0.540 |
| AP, all lesions | 0.867 | 0.799 | -0.068 | -0.149 to +0.006 | 0.086 |
| Patient AUROC | 0.994 | 0.967 | -0.028 | -0.078 to +0.000 | 0.109 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9934, EXP-005 0.9967):

| Lesions | n | found by both | only EXP-001 | only EXP-005 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 26 | 16 | 3 | 1 | 6 | 0.625 |
| all | 109 | 88 | 4 | 1 | 16 | 0.375 |

## EXP-009a vs EXP-001, val (85 patients, 109 lesions)

| Metric | EXP-001 | EXP-009a | Difference (EXP-009a - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.758 | 0.819 | +0.060 | +0.000 to +0.128 | 0.252 |
| Sensitivity < 20 mm at 1 FP/case | 0.769 | 0.846 | +0.077 | +0.000 to +0.143 | 0.284 |
| FROC mean, all lesions | 0.879 | 0.872 | -0.008 | -0.047 to +0.025 | 0.708 |
| AP, all lesions | 0.867 | 0.856 | -0.011 | -0.053 to +0.025 | 0.587 |
| Patient AUROC | 0.994 | 0.994 | +0.000 | +0.000 to +0.000 | 1.000 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9934, EXP-009a 0.9609):

| Lesions | n | found by both | only EXP-001 | only EXP-009a | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 26 | 18 | 1 | 3 | 4 | 0.625 |
| all | 109 | 90 | 2 | 5 | 12 | 0.453 |

## EXP-009b vs EXP-001, val (85 patients, 109 lesions)

| Metric | EXP-001 | EXP-009b | Difference (EXP-009b - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.758 | 0.764 | +0.005 | -0.018 to +0.024 | 1.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.769 | 0.769 | +0.000 | +0.000 to +0.000 | 1.000 |
| FROC mean, all lesions | 0.879 | 0.881 | +0.001 | -0.007 to +0.009 | 1.000 |
| AP, all lesions | 0.867 | 0.869 | +0.002 | -0.002 to +0.006 | 0.287 |
| Patient AUROC | 0.994 | 0.998 | +0.004 | -0.004 to +0.017 | 0.587 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9934, EXP-009b 0.99):

| Lesions | n | found by both | only EXP-001 | only EXP-009b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 26 | 19 | 0 | 0 | 7 | 1.000 |
| all | 109 | 92 | 0 | 1 | 16 | 1.000 |

## EXP-009a vs EXP-005, val (85 patients, 109 lesions)

| Metric | EXP-005 | EXP-009a | Difference (EXP-009a - EXP-005) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.808 | 0.819 | +0.011 | -0.017 to +0.044 | 0.773 |
| Sensitivity < 20 mm at 1 FP/case | 0.846 | 0.846 | +0.000 | +0.000 to +0.000 | 1.000 |
| FROC mean, all lesions | 0.869 | 0.872 | +0.003 | -0.005 to +0.026 | 0.604 |
| AP, all lesions | 0.799 | 0.856 | +0.057 | +0.002 to +0.123 | 0.028 |
| Patient AUROC | 0.967 | 0.994 | +0.028 | +0.000 to +0.078 | 0.109 |

Exact McNemar over lesions at each model's pass mark (EXP-005 0.9967, EXP-009a 0.9609):

| Lesions | n | found by both | only EXP-005 | only EXP-009a | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 26 | 17 | 0 | 4 | 5 | 0.125 |
| all | 109 | 89 | 0 | 6 | 14 | 0.031 |

## EXP-009b vs EXP-005, val (85 patients, 109 lesions)

| Metric | EXP-005 | EXP-009b | Difference (EXP-009b - EXP-005) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.808 | 0.764 | -0.044 | -0.112 to +0.020 | 0.293 |
| Sensitivity < 20 mm at 1 FP/case | 0.846 | 0.769 | -0.077 | -0.143 to +0.000 | 0.281 |
| FROC mean, all lesions | 0.869 | 0.881 | +0.012 | -0.021 to +0.057 | 0.528 |
| AP, all lesions | 0.799 | 0.869 | +0.070 | -0.004 to +0.150 | 0.073 |
| Patient AUROC | 0.967 | 0.998 | +0.032 | +0.000 to +0.091 | 0.091 |

Exact McNemar over lesions at each model's pass mark (EXP-005 0.9967, EXP-009b 0.99):

| Lesions | n | found by both | only EXP-005 | only EXP-009b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 26 | 16 | 1 | 3 | 6 | 0.625 |
| all | 109 | 88 | 1 | 5 | 15 | 0.219 |

## EXP-009b vs EXP-009a, val (85 patients, 109 lesions)

| Metric | EXP-009a | EXP-009b | Difference (EXP-009b - EXP-009a) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.819 | 0.764 | -0.055 | -0.128 to +0.000 | 0.264 |
| Sensitivity < 20 mm at 1 FP/case | 0.846 | 0.769 | -0.077 | -0.143 to +0.000 | 0.284 |
| FROC mean, all lesions | 0.872 | 0.881 | +0.009 | -0.025 to +0.048 | 0.678 |
| AP, all lesions | 0.856 | 0.869 | +0.013 | -0.022 to +0.055 | 0.518 |
| Patient AUROC | 0.994 | 0.998 | +0.004 | -0.004 to +0.017 | 0.587 |

Exact McNemar over lesions at each model's pass mark (EXP-009a 0.9609, EXP-009b 0.99):

| Lesions | n | found by both | only EXP-009a | only EXP-009b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 26 | 18 | 3 | 1 | 4 | 0.625 |
| all | 109 | 91 | 4 | 2 | 12 | 0.688 |

## EXP-005 vs EXP-001, test (170 patients, 257 lesions)

| Metric | EXP-001 | EXP-005 | Difference (EXP-005 - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.740 | 0.782 | +0.042 | -0.023 to +0.106 | 0.263 |
| Sensitivity < 20 mm at 1 FP/case | 0.756 | 0.808 | +0.051 | -0.022 to +0.139 | 0.325 |
| FROC mean, all lesions | 0.853 | 0.848 | -0.004 | -0.048 to +0.031 | 0.755 |
| AP, all lesions | 0.842 | 0.792 | -0.049 | -0.110 to +0.008 | 0.103 |
| Patient AUROC | 0.968 | 0.933 | -0.036 | -0.077 to -0.004 | 0.013 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9934, EXP-005 0.9967):

| Lesions | n | found by both | only EXP-001 | only EXP-005 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 78 | 40 | 8 | 3 | 27 | 0.227 |
| all | 257 | 183 | 19 | 9 | 46 | 0.087 |

## EXP-009a vs EXP-001, test (170 patients, 257 lesions)

| Metric | EXP-001 | EXP-009a | Difference (EXP-009a - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.740 | 0.773 | +0.033 | -0.024 to +0.087 | 0.346 |
| Sensitivity < 20 mm at 1 FP/case | 0.756 | 0.808 | +0.051 | -0.022 to +0.139 | 0.323 |
| FROC mean, all lesions | 0.853 | 0.848 | -0.005 | -0.044 to +0.025 | 0.689 |
| AP, all lesions | 0.842 | 0.828 | -0.014 | -0.050 to +0.021 | 0.413 |
| Patient AUROC | 0.968 | 0.968 | +0.000 | +0.000 to +0.000 | 1.000 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9934, EXP-009a 0.9609):

| Lesions | n | found by both | only EXP-001 | only EXP-009a | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 78 | 46 | 2 | 7 | 23 | 0.180 |
| all | 257 | 195 | 7 | 15 | 40 | 0.134 |

## EXP-009b vs EXP-001, test (170 patients, 257 lesions)

| Metric | EXP-001 | EXP-009b | Difference (EXP-009b - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.740 | 0.727 | -0.013 | -0.036 to +0.004 | 0.160 |
| Sensitivity < 20 mm at 1 FP/case | 0.756 | 0.769 | +0.013 | -0.015 to +0.045 | 0.840 |
| FROC mean, all lesions | 0.853 | 0.848 | -0.004 | -0.013 to +0.002 | 0.203 |
| AP, all lesions | 0.842 | 0.838 | -0.003 | -0.008 to +0.001 | 0.151 |
| Patient AUROC | 0.968 | 0.980 | +0.012 | -0.002 to +0.034 | 0.163 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9934, EXP-009b 0.99):

| Lesions | n | found by both | only EXP-001 | only EXP-009b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 78 | 46 | 2 | 0 | 30 | 0.500 |
| all | 257 | 200 | 2 | 1 | 54 | 1.000 |

## EXP-009a vs EXP-005, test (170 patients, 257 lesions)

| Metric | EXP-005 | EXP-009a | Difference (EXP-009a - EXP-005) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.782 | 0.773 | -0.009 | -0.039 to +0.017 | 0.550 |
| Sensitivity < 20 mm at 1 FP/case | 0.808 | 0.808 | +0.000 | +0.000 to +0.000 | 1.000 |
| FROC mean, all lesions | 0.848 | 0.848 | -0.001 | -0.012 to +0.014 | 0.908 |
| AP, all lesions | 0.792 | 0.828 | +0.035 | +0.001 to +0.074 | 0.039 |
| Patient AUROC | 0.933 | 0.968 | +0.036 | +0.004 to +0.077 | 0.013 |

Exact McNemar over lesions at each model's pass mark (EXP-005 0.9967, EXP-009a 0.9609):

| Lesions | n | found by both | only EXP-005 | only EXP-009a | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 78 | 42 | 1 | 11 | 24 | 0.006 |
| all | 257 | 191 | 1 | 19 | 46 | 0.000 |

## EXP-009b vs EXP-005, test (170 patients, 257 lesions)

| Metric | EXP-005 | EXP-009b | Difference (EXP-009b - EXP-005) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.782 | 0.727 | -0.055 | -0.121 to +0.010 | 0.101 |
| Sensitivity < 20 mm at 1 FP/case | 0.808 | 0.769 | -0.038 | -0.132 to +0.041 | 0.518 |
| FROC mean, all lesions | 0.848 | 0.848 | +0.000 | -0.037 to +0.044 | 0.939 |
| AP, all lesions | 0.792 | 0.838 | +0.046 | -0.013 to +0.107 | 0.132 |
| Patient AUROC | 0.933 | 0.980 | +0.047 | +0.004 to +0.103 | 0.018 |

Exact McNemar over lesions at each model's pass mark (EXP-005 0.9967, EXP-009b 0.99):

| Lesions | n | found by both | only EXP-005 | only EXP-009b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 78 | 39 | 4 | 7 | 28 | 0.549 |
| all | 257 | 183 | 9 | 18 | 47 | 0.122 |

## EXP-009b vs EXP-009a, test (170 patients, 257 lesions)

| Metric | EXP-009a | EXP-009b | Difference (EXP-009b - EXP-009a) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.773 | 0.727 | -0.046 | -0.101 to +0.011 | 0.126 |
| Sensitivity < 20 mm at 1 FP/case | 0.808 | 0.769 | -0.038 | -0.132 to +0.041 | 0.516 |
| FROC mean, all lesions | 0.848 | 0.848 | +0.001 | -0.031 to +0.038 | 0.901 |
| AP, all lesions | 0.828 | 0.838 | +0.010 | -0.025 to +0.047 | 0.543 |
| Patient AUROC | 0.968 | 0.980 | +0.012 | -0.002 to +0.034 | 0.163 |

Exact McNemar over lesions at each model's pass mark (EXP-009a 0.9609, EXP-009b 0.99):

| Lesions | n | found by both | only EXP-009a | only EXP-009b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 78 | 44 | 9 | 2 | 23 | 0.065 |
| all | 257 | 194 | 16 | 7 | 40 | 0.093 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
