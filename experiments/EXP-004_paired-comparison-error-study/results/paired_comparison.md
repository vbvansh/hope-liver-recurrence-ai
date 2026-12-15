# Paired comparison (scorer 1.3 (2026-12-14) rules, main mode; bootstrap 2000 over patients)

## EXP-002 vs EXP-001, val (85 patients, 109 lesions)

| Metric | EXP-001 | EXP-002 | Difference (EXP-002 - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.758 | 0.725 | -0.033 | -0.143 to +0.025 | 0.623 |
| Sensitivity < 20 mm at 1 FP/case | 0.769 | 0.731 | -0.038 | -0.143 to +0.000 | 0.727 |
| FROC mean, all lesions | 0.879 | 0.856 | -0.024 | -0.058 to +0.013 | 0.211 |
| AP, all lesions | 0.867 | 0.844 | -0.023 | -0.053 to +0.010 | 0.172 |
| Patient AUROC | 0.994 | 0.995 | +0.001 | -0.014 to +0.015 | 1.000 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9934, EXP-002 0.9903):

| Lesions | n | found by both | only EXP-001 | only EXP-002 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 26 | 17 | 2 | 1 | 6 | 1.000 |
| all | 109 | 88 | 4 | 4 | 13 | 1.000 |

## EXP-003 vs EXP-001, val (85 patients, 109 lesions)

| Metric | EXP-001 | EXP-003 | Difference (EXP-003 - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.758 | 0.698 | -0.060 | -0.143 to +0.041 | 0.280 |
| Sensitivity < 20 mm at 1 FP/case | 0.769 | 0.692 | -0.077 | -0.152 to +0.000 | 0.239 |
| FROC mean, all lesions | 0.879 | 0.856 | -0.024 | -0.064 to +0.024 | 0.352 |
| AP, all lesions | 0.867 | 0.853 | -0.014 | -0.051 to +0.026 | 0.518 |
| Patient AUROC | 0.994 | 0.990 | -0.005 | -0.019 to +0.005 | 0.525 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9934, EXP-003 0.996):

| Lesions | n | found by both | only EXP-001 | only EXP-003 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 26 | 16 | 3 | 0 | 7 | 0.250 |
| all | 109 | 86 | 6 | 2 | 15 | 0.289 |

## EXP-003 vs EXP-002, val (85 patients, 109 lesions)

| Metric | EXP-002 | EXP-003 | Difference (EXP-003 - EXP-002) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.725 | 0.698 | -0.027 | -0.124 to +0.122 | 0.800 |
| Sensitivity < 20 mm at 1 FP/case | 0.731 | 0.692 | -0.038 | -0.139 to +0.118 | 0.782 |
| FROC mean, all lesions | 0.856 | 0.856 | +0.000 | -0.041 to +0.046 | 0.913 |
| AP, all lesions | 0.844 | 0.853 | +0.009 | -0.034 to +0.055 | 0.668 |
| Patient AUROC | 0.995 | 0.990 | -0.006 | -0.027 to +0.012 | 0.627 |

Exact McNemar over lesions at each model's pass mark (EXP-002 0.9903, EXP-003 0.996):

| Lesions | n | found by both | only EXP-002 | only EXP-003 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 26 | 15 | 3 | 1 | 7 | 0.625 |
| all | 109 | 86 | 6 | 2 | 15 | 0.289 |

## EXP-002 vs EXP-001, test (170 patients, 257 lesions)

| Metric | EXP-001 | EXP-002 | Difference (EXP-002 - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.740 | 0.630 | -0.110 | -0.213 to -0.021 | 0.006 |
| Sensitivity < 20 mm at 1 FP/case | 0.756 | 0.628 | -0.128 | -0.237 to -0.027 | 0.022 |
| FROC mean, all lesions | 0.853 | 0.824 | -0.029 | -0.068 to +0.001 | 0.058 |
| AP, all lesions | 0.842 | 0.811 | -0.030 | -0.066 to +0.001 | 0.055 |
| Patient AUROC | 0.968 | 0.991 | +0.023 | -0.001 to +0.065 | 0.099 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9934, EXP-002 0.9903):

| Lesions | n | found by both | only EXP-001 | only EXP-002 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 78 | 39 | 9 | 6 | 24 | 0.607 |
| all | 257 | 192 | 10 | 13 | 42 | 0.678 |

## EXP-003 vs EXP-001, test (170 patients, 257 lesions)

| Metric | EXP-001 | EXP-003 | Difference (EXP-003 - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.740 | 0.630 | -0.110 | -0.192 to -0.047 | 0.001 |
| Sensitivity < 20 mm at 1 FP/case | 0.756 | 0.641 | -0.115 | -0.197 to -0.030 | 0.015 |
| FROC mean, all lesions | 0.853 | 0.803 | -0.049 | -0.087 to -0.020 | 0.002 |
| AP, all lesions | 0.842 | 0.782 | -0.059 | -0.091 to -0.026 | 0.000 |
| Patient AUROC | 0.968 | 0.962 | -0.006 | -0.027 to +0.011 | 0.502 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9934, EXP-003 0.996):

| Lesions | n | found by both | only EXP-001 | only EXP-003 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 78 | 36 | 12 | 1 | 29 | 0.003 |
| all | 257 | 183 | 19 | 8 | 47 | 0.052 |

## EXP-003 vs EXP-002, test (170 patients, 257 lesions)

| Metric | EXP-002 | EXP-003 | Difference (EXP-003 - EXP-002) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.630 | 0.630 | +0.000 | -0.079 to +0.085 | 0.969 |
| Sensitivity < 20 mm at 1 FP/case | 0.628 | 0.641 | +0.013 | -0.085 to +0.120 | 0.941 |
| FROC mean, all lesions | 0.824 | 0.803 | -0.021 | -0.057 to +0.016 | 0.255 |
| AP, all lesions | 0.811 | 0.782 | -0.029 | -0.062 to +0.006 | 0.120 |
| Patient AUROC | 0.991 | 0.962 | -0.029 | -0.070 to -0.002 | 0.031 |

Exact McNemar over lesions at each model's pass mark (EXP-002 0.9903, EXP-003 0.996):

| Lesions | n | found by both | only EXP-002 | only EXP-003 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 78 | 34 | 11 | 3 | 30 | 0.057 |
| all | 257 | 186 | 19 | 5 | 47 | 0.007 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
