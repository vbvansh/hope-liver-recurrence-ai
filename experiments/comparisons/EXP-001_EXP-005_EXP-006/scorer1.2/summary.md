# Paired comparison (scorer 1.2 (2026-11-30) rules, main mode; bootstrap 2000 over patients)

## EXP-005 vs EXP-001, val (85 patients, 127 lesions)

| Metric | EXP-001 | EXP-005 | Difference (EXP-005 - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.752 | 0.752 | -0.000 | -0.114 to +0.084 | 1.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.767 | 0.800 | +0.033 | -0.095 to +0.121 | 0.776 |
| FROC mean, all lesions | 0.872 | 0.867 | -0.004 | -0.047 to +0.028 | 0.718 |
| AP, all lesions | 0.864 | 0.831 | -0.034 | -0.088 to +0.019 | 0.219 |
| Patient AUROC | 0.994 | 0.967 | -0.028 | -0.078 to +0.000 | 0.109 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9875, EXP-005 0.9967):

| Lesions | n | found by both | only EXP-001 | only EXP-005 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 30 | 16 | 5 | 1 | 8 | 0.219 |
| all | 127 | 100 | 7 | 2 | 18 | 0.180 |

## EXP-006 vs EXP-001, val (85 patients, 127 lesions)

| Metric | EXP-001 | EXP-006 | Difference (EXP-006 - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.752 | 0.724 | -0.029 | -0.147 to +0.045 | 0.553 |
| Sensitivity < 20 mm at 1 FP/case | 0.767 | 0.767 | +0.000 | -0.158 to +0.129 | 1.000 |
| FROC mean, all lesions | 0.872 | 0.866 | -0.006 | -0.039 to +0.019 | 0.577 |
| AP, all lesions | 0.864 | 0.856 | -0.008 | -0.044 to +0.024 | 0.592 |
| Patient AUROC | 0.994 | 0.998 | +0.004 | -0.004 to +0.017 | 0.587 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9875, EXP-006 0.9864):

| Lesions | n | found by both | only EXP-001 | only EXP-006 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 30 | 20 | 1 | 1 | 8 | 1.000 |
| all | 127 | 106 | 1 | 3 | 17 | 0.625 |

## EXP-006 vs EXP-005, val (85 patients, 127 lesions)

| Metric | EXP-005 | EXP-006 | Difference (EXP-006 - EXP-005) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.752 | 0.724 | -0.029 | -0.119 to +0.068 | 0.563 |
| Sensitivity < 20 mm at 1 FP/case | 0.800 | 0.767 | -0.033 | -0.143 to +0.095 | 0.787 |
| FROC mean, all lesions | 0.867 | 0.866 | -0.001 | -0.039 to +0.039 | 0.948 |
| AP, all lesions | 0.831 | 0.856 | +0.025 | -0.029 to +0.081 | 0.397 |
| Patient AUROC | 0.967 | 0.998 | +0.032 | +0.000 to +0.091 | 0.091 |

Exact McNemar over lesions at each model's pass mark (EXP-005 0.9967, EXP-006 0.9864):

| Lesions | n | found by both | only EXP-005 | only EXP-006 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 30 | 16 | 1 | 5 | 8 | 0.219 |
| all | 127 | 100 | 2 | 9 | 16 | 0.065 |

## EXP-005 vs EXP-001, test (170 patients, 296 lesions)

| Metric | EXP-001 | EXP-005 | Difference (EXP-005 - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.764 | 0.788 | +0.025 | -0.041 to +0.085 | 0.588 |
| Sensitivity < 20 mm at 1 FP/case | 0.782 | 0.816 | +0.034 | -0.038 to +0.119 | 0.547 |
| FROC mean, all lesions | 0.859 | 0.861 | +0.003 | -0.037 to +0.036 | 0.955 |
| AP, all lesions | 0.852 | 0.834 | -0.018 | -0.060 to +0.022 | 0.381 |
| Patient AUROC | 0.968 | 0.933 | -0.036 | -0.077 to -0.004 | 0.013 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9875, EXP-005 0.9967):

| Lesions | n | found by both | only EXP-001 | only EXP-005 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 87 | 45 | 13 | 3 | 26 | 0.021 |
| all | 296 | 214 | 27 | 9 | 46 | 0.004 |

## EXP-006 vs EXP-001, test (170 patients, 296 lesions)

| Metric | EXP-001 | EXP-006 | Difference (EXP-006 - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.764 | 0.731 | -0.033 | -0.107 to +0.028 | 0.260 |
| Sensitivity < 20 mm at 1 FP/case | 0.782 | 0.770 | -0.011 | -0.105 to +0.080 | 0.855 |
| FROC mean, all lesions | 0.859 | 0.855 | -0.003 | -0.035 to +0.020 | 0.652 |
| AP, all lesions | 0.852 | 0.845 | -0.007 | -0.037 to +0.021 | 0.671 |
| Patient AUROC | 0.968 | 0.980 | +0.012 | -0.002 to +0.034 | 0.163 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9875, EXP-006 0.9864):

| Lesions | n | found by both | only EXP-001 | only EXP-006 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 87 | 53 | 5 | 4 | 25 | 1.000 |
| all | 296 | 234 | 7 | 8 | 47 | 1.000 |

## EXP-006 vs EXP-005, test (170 patients, 296 lesions)

| Metric | EXP-005 | EXP-006 | Difference (EXP-006 - EXP-005) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.788 | 0.731 | -0.057 | -0.143 to +0.031 | 0.180 |
| Sensitivity < 20 mm at 1 FP/case | 0.816 | 0.770 | -0.046 | -0.139 to +0.045 | 0.372 |
| FROC mean, all lesions | 0.861 | 0.855 | -0.006 | -0.042 to +0.030 | 0.664 |
| AP, all lesions | 0.834 | 0.845 | +0.011 | -0.026 to +0.053 | 0.578 |
| Patient AUROC | 0.933 | 0.980 | +0.047 | +0.004 to +0.103 | 0.018 |

Exact McNemar over lesions at each model's pass mark (EXP-005 0.9967, EXP-006 0.9864):

| Lesions | n | found by both | only EXP-005 | only EXP-006 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 87 | 45 | 3 | 12 | 27 | 0.035 |
| all | 296 | 217 | 6 | 25 | 48 | 0.001 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
