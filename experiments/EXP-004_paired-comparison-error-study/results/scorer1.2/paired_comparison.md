# Paired comparison (scorer 1.2 (2026-11-30) rules, main mode; bootstrap 2000 over patients)

## EXP-002 vs EXP-001, val (85 patients, 127 lesions)

| Metric | EXP-001 | EXP-002 | Difference (EXP-002 - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.752 | 0.719 | -0.033 | -0.133 to +0.033 | 0.477 |
| Sensitivity < 20 mm at 1 FP/case | 0.767 | 0.733 | -0.033 | -0.125 to +0.000 | 0.727 |
| FROC mean, all lesions | 0.872 | 0.858 | -0.013 | -0.048 to +0.025 | 0.490 |
| AP, all lesions | 0.864 | 0.848 | -0.016 | -0.047 to +0.020 | 0.406 |
| Patient AUROC | 0.994 | 0.995 | +0.001 | -0.014 to +0.015 | 1.000 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9875, EXP-002 0.9672):

| Lesions | n | found by both | only EXP-001 | only EXP-002 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 30 | 19 | 2 | 2 | 7 | 1.000 |
| all | 127 | 103 | 4 | 5 | 15 | 1.000 |

## EXP-003 vs EXP-001, val (85 patients, 127 lesions)

| Metric | EXP-001 | EXP-003 | Difference (EXP-003 - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.752 | 0.705 | -0.048 | -0.126 to +0.036 | 0.302 |
| Sensitivity < 20 mm at 1 FP/case | 0.767 | 0.700 | -0.067 | -0.135 to +0.000 | 0.237 |
| FROC mean, all lesions | 0.872 | 0.859 | -0.012 | -0.051 to +0.028 | 0.570 |
| AP, all lesions | 0.864 | 0.858 | -0.006 | -0.040 to +0.031 | 0.770 |
| Patient AUROC | 0.994 | 0.990 | -0.005 | -0.019 to +0.005 | 0.525 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9875, EXP-003 0.9926):

| Lesions | n | found by both | only EXP-001 | only EXP-003 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 30 | 17 | 4 | 0 | 9 | 0.125 |
| all | 127 | 101 | 6 | 1 | 19 | 0.125 |

## EXP-003 vs EXP-002, val (85 patients, 127 lesions)

| Metric | EXP-002 | EXP-003 | Difference (EXP-003 - EXP-002) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.719 | 0.705 | -0.014 | -0.112 to +0.106 | 0.850 |
| Sensitivity < 20 mm at 1 FP/case | 0.733 | 0.700 | -0.033 | -0.125 to +0.095 | 0.782 |
| FROC mean, all lesions | 0.858 | 0.859 | +0.001 | -0.036 to +0.041 | 0.945 |
| AP, all lesions | 0.848 | 0.858 | +0.009 | -0.029 to +0.049 | 0.630 |
| Patient AUROC | 0.995 | 0.990 | -0.006 | -0.027 to +0.012 | 0.627 |

Exact McNemar over lesions at each model's pass mark (EXP-002 0.9672, EXP-003 0.9926):

| Lesions | n | found by both | only EXP-002 | only EXP-003 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 30 | 17 | 4 | 0 | 9 | 0.125 |
| all | 127 | 100 | 8 | 2 | 17 | 0.109 |

## EXP-002 vs EXP-001, test (170 patients, 296 lesions)

| Metric | EXP-001 | EXP-002 | Difference (EXP-002 - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.764 | 0.642 | -0.122 | -0.217 to -0.044 | 0.001 |
| Sensitivity < 20 mm at 1 FP/case | 0.782 | 0.644 | -0.138 | -0.237 to -0.048 | 0.004 |
| FROC mean, all lesions | 0.859 | 0.832 | -0.027 | -0.063 to +0.002 | 0.067 |
| AP, all lesions | 0.852 | 0.821 | -0.031 | -0.064 to -0.000 | 0.049 |
| Patient AUROC | 0.968 | 0.991 | +0.023 | -0.001 to +0.065 | 0.099 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9875, EXP-002 0.9672):

| Lesions | n | found by both | only EXP-001 | only EXP-002 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 87 | 46 | 12 | 7 | 22 | 0.359 |
| all | 296 | 228 | 13 | 13 | 42 | 1.000 |

## EXP-003 vs EXP-001, test (170 patients, 296 lesions)

| Metric | EXP-001 | EXP-003 | Difference (EXP-003 - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.764 | 0.650 | -0.113 | -0.187 to -0.054 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.782 | 0.667 | -0.115 | -0.189 to -0.040 | 0.007 |
| FROC mean, all lesions | 0.859 | 0.813 | -0.046 | -0.082 to -0.017 | 0.004 |
| AP, all lesions | 0.852 | 0.798 | -0.054 | -0.084 to -0.023 | 0.002 |
| Patient AUROC | 0.968 | 0.962 | -0.006 | -0.027 to +0.011 | 0.502 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9875, EXP-003 0.9926):

| Lesions | n | found by both | only EXP-001 | only EXP-003 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 87 | 43 | 15 | 1 | 28 | 0.001 |
| all | 296 | 216 | 25 | 8 | 47 | 0.005 |

## EXP-003 vs EXP-002, test (170 patients, 296 lesions)

| Metric | EXP-002 | EXP-003 | Difference (EXP-003 - EXP-002) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.642 | 0.650 | +0.008 | -0.066 to +0.086 | 0.859 |
| Sensitivity < 20 mm at 1 FP/case | 0.644 | 0.667 | +0.023 | -0.068 to +0.122 | 0.707 |
| FROC mean, all lesions | 0.832 | 0.813 | -0.019 | -0.054 to +0.014 | 0.243 |
| AP, all lesions | 0.821 | 0.798 | -0.023 | -0.055 to +0.010 | 0.167 |
| Patient AUROC | 0.991 | 0.962 | -0.029 | -0.070 to -0.002 | 0.031 |

Exact McNemar over lesions at each model's pass mark (EXP-002 0.9672, EXP-003 0.9926):

| Lesions | n | found by both | only EXP-002 | only EXP-003 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 87 | 41 | 12 | 3 | 31 | 0.035 |
| all | 296 | 219 | 22 | 5 | 50 | 0.002 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
