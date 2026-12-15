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

## EXP-006 vs EXP-001, val (85 patients, 109 lesions)

| Metric | EXP-001 | EXP-006 | Difference (EXP-006 - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.758 | 0.780 | +0.022 | -0.020 to +0.071 | 0.712 |
| Sensitivity < 20 mm at 1 FP/case | 0.769 | 0.808 | +0.038 | +0.000 to +0.111 | 0.741 |
| FROC mean, all lesions | 0.879 | 0.886 | +0.007 | -0.024 to +0.028 | 0.884 |
| AP, all lesions | 0.867 | 0.870 | +0.003 | -0.029 to +0.034 | 0.947 |
| Patient AUROC | 0.994 | 0.998 | +0.004 | -0.004 to +0.017 | 0.587 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9934, EXP-006 0.9864):

| Lesions | n | found by both | only EXP-001 | only EXP-006 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 26 | 19 | 0 | 1 | 6 | 1.000 |
| all | 109 | 92 | 0 | 4 | 13 | 0.125 |

## EXP-006 vs EXP-005, val (85 patients, 109 lesions)

| Metric | EXP-005 | EXP-006 | Difference (EXP-006 - EXP-005) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.808 | 0.780 | -0.027 | -0.084 to +0.018 | 0.464 |
| Sensitivity < 20 mm at 1 FP/case | 0.846 | 0.808 | -0.038 | -0.100 to +0.000 | 0.755 |
| FROC mean, all lesions | 0.869 | 0.886 | +0.017 | -0.015 to +0.051 | 0.362 |
| AP, all lesions | 0.799 | 0.870 | +0.071 | +0.000 to +0.143 | 0.049 |
| Patient AUROC | 0.967 | 0.998 | +0.032 | +0.000 to +0.091 | 0.091 |

Exact McNemar over lesions at each model's pass mark (EXP-005 0.9967, EXP-006 0.9864):

| Lesions | n | found by both | only EXP-005 | only EXP-006 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 26 | 16 | 1 | 4 | 5 | 0.375 |
| all | 109 | 88 | 1 | 8 | 12 | 0.039 |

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

## EXP-006 vs EXP-001, test (170 patients, 257 lesions)

| Metric | EXP-001 | EXP-006 | Difference (EXP-006 - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.740 | 0.707 | -0.033 | -0.117 to +0.035 | 0.305 |
| Sensitivity < 20 mm at 1 FP/case | 0.756 | 0.744 | -0.013 | -0.118 to +0.089 | 0.850 |
| FROC mean, all lesions | 0.853 | 0.844 | -0.008 | -0.044 to +0.016 | 0.451 |
| AP, all lesions | 0.842 | 0.829 | -0.012 | -0.046 to +0.016 | 0.452 |
| Patient AUROC | 0.968 | 0.980 | +0.012 | -0.002 to +0.034 | 0.163 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9934, EXP-006 0.9864):

| Lesions | n | found by both | only EXP-001 | only EXP-006 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 78 | 46 | 2 | 3 | 27 | 1.000 |
| all | 257 | 200 | 2 | 7 | 48 | 0.180 |

## EXP-006 vs EXP-005, test (170 patients, 257 lesions)

| Metric | EXP-005 | EXP-006 | Difference (EXP-006 - EXP-005) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.782 | 0.707 | -0.075 | -0.167 to +0.013 | 0.107 |
| Sensitivity < 20 mm at 1 FP/case | 0.808 | 0.744 | -0.064 | -0.163 to +0.032 | 0.235 |
| FROC mean, all lesions | 0.848 | 0.844 | -0.004 | -0.041 to +0.035 | 0.799 |
| AP, all lesions | 0.792 | 0.829 | +0.037 | -0.018 to +0.099 | 0.217 |
| Patient AUROC | 0.933 | 0.980 | +0.047 | +0.004 to +0.103 | 0.018 |

Exact McNemar over lesions at each model's pass mark (EXP-005 0.9967, EXP-006 0.9864):

| Lesions | n | found by both | only EXP-005 | only EXP-006 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 78 | 40 | 3 | 9 | 26 | 0.146 |
| all | 257 | 187 | 5 | 20 | 45 | 0.004 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
