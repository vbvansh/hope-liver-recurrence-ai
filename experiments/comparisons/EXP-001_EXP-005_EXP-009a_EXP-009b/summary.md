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

## EXP-009a vs EXP-001, val (85 patients, 127 lesions)

| Metric | EXP-001 | EXP-009a | Difference (EXP-009a - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.752 | 0.762 | +0.010 | -0.098 to +0.100 | 0.793 |
| Sensitivity < 20 mm at 1 FP/case | 0.767 | 0.800 | +0.033 | -0.095 to +0.121 | 0.781 |
| FROC mean, all lesions | 0.872 | 0.867 | -0.004 | -0.038 to +0.031 | 0.890 |
| AP, all lesions | 0.864 | 0.860 | -0.005 | -0.043 to +0.032 | 0.801 |
| Patient AUROC | 0.994 | 0.994 | +0.000 | +0.000 to +0.000 | 1.000 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9875, EXP-009a 0.9602):

| Lesions | n | found by both | only EXP-001 | only EXP-009a | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 30 | 20 | 1 | 3 | 6 | 0.625 |
| all | 127 | 105 | 2 | 5 | 15 | 0.453 |

## EXP-009b vs EXP-001, val (85 patients, 127 lesions)

| Metric | EXP-001 | EXP-009b | Difference (EXP-009b - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.752 | 0.757 | +0.005 | -0.029 to +0.026 | 1.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.767 | 0.800 | +0.033 | +0.000 to +0.118 | 1.000 |
| FROC mean, all lesions | 0.872 | 0.873 | +0.001 | -0.008 to +0.009 | 1.000 |
| AP, all lesions | 0.864 | 0.865 | +0.001 | -0.003 to +0.006 | 0.518 |
| Patient AUROC | 0.994 | 0.998 | +0.004 | -0.004 to +0.017 | 0.587 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9875, EXP-009b 0.99):

| Lesions | n | found by both | only EXP-001 | only EXP-009b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 30 | 20 | 1 | 0 | 9 | 1.000 |
| all | 127 | 106 | 1 | 0 | 20 | 1.000 |

## EXP-009a vs EXP-005, val (85 patients, 127 lesions)

| Metric | EXP-005 | EXP-009a | Difference (EXP-009a - EXP-005) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.752 | 0.762 | +0.010 | -0.013 to +0.050 | 0.444 |
| Sensitivity < 20 mm at 1 FP/case | 0.800 | 0.800 | +0.000 | +0.000 to +0.000 | 1.000 |
| FROC mean, all lesions | 0.867 | 0.867 | +0.000 | -0.006 to +0.023 | 0.657 |
| AP, all lesions | 0.831 | 0.860 | +0.029 | +0.000 to +0.065 | 0.050 |
| Patient AUROC | 0.967 | 0.994 | +0.028 | +0.000 to +0.078 | 0.109 |

Exact McNemar over lesions at each model's pass mark (EXP-005 0.9967, EXP-009a 0.9602):

| Lesions | n | found by both | only EXP-005 | only EXP-009a | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 30 | 17 | 0 | 6 | 7 | 0.031 |
| all | 127 | 102 | 0 | 8 | 17 | 0.008 |

## EXP-009b vs EXP-005, val (85 patients, 127 lesions)

| Metric | EXP-005 | EXP-009b | Difference (EXP-009b - EXP-005) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.752 | 0.757 | +0.005 | -0.086 to +0.110 | 1.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.800 | 0.800 | +0.000 | -0.118 to +0.148 | 1.000 |
| FROC mean, all lesions | 0.867 | 0.873 | +0.006 | -0.029 to +0.049 | 0.739 |
| AP, all lesions | 0.831 | 0.865 | +0.035 | -0.018 to +0.091 | 0.202 |
| Patient AUROC | 0.967 | 0.998 | +0.032 | +0.000 to +0.091 | 0.091 |

Exact McNemar over lesions at each model's pass mark (EXP-005 0.9967, EXP-009b 0.99):

| Lesions | n | found by both | only EXP-005 | only EXP-009b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 30 | 16 | 1 | 4 | 9 | 0.375 |
| all | 127 | 100 | 2 | 6 | 19 | 0.289 |

## EXP-009b vs EXP-009a, val (85 patients, 127 lesions)

| Metric | EXP-009a | EXP-009b | Difference (EXP-009b - EXP-009a) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.762 | 0.757 | -0.005 | -0.101 to +0.094 | 0.796 |
| Sensitivity < 20 mm at 1 FP/case | 0.800 | 0.800 | +0.000 | -0.115 to +0.150 | 1.000 |
| FROC mean, all lesions | 0.867 | 0.873 | +0.006 | -0.030 to +0.039 | 0.901 |
| AP, all lesions | 0.860 | 0.865 | +0.006 | -0.030 to +0.045 | 0.743 |
| Patient AUROC | 0.994 | 0.998 | +0.004 | -0.004 to +0.017 | 0.587 |

Exact McNemar over lesions at each model's pass mark (EXP-009a 0.9602, EXP-009b 0.99):

| Lesions | n | found by both | only EXP-009a | only EXP-009b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 30 | 19 | 4 | 1 | 6 | 0.375 |
| all | 127 | 104 | 6 | 2 | 15 | 0.289 |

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

## EXP-009a vs EXP-001, test (170 patients, 296 lesions)

| Metric | EXP-001 | EXP-009a | Difference (EXP-009a - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.764 | 0.782 | +0.018 | -0.039 to +0.069 | 0.692 |
| Sensitivity < 20 mm at 1 FP/case | 0.782 | 0.816 | +0.034 | -0.038 to +0.119 | 0.546 |
| FROC mean, all lesions | 0.859 | 0.859 | +0.000 | -0.034 to +0.029 | 0.928 |
| AP, all lesions | 0.852 | 0.849 | -0.003 | -0.036 to +0.028 | 0.788 |
| Patient AUROC | 0.968 | 0.968 | +0.000 | +0.000 to +0.000 | 1.000 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9875, EXP-009a 0.9602):

| Lesions | n | found by both | only EXP-001 | only EXP-009a | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 87 | 54 | 4 | 7 | 22 | 0.549 |
| all | 296 | 232 | 9 | 12 | 43 | 0.664 |

## EXP-009b vs EXP-001, test (170 patients, 296 lesions)

| Metric | EXP-001 | EXP-009b | Difference (EXP-009b - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.764 | 0.750 | -0.013 | -0.033 to +0.003 | 0.147 |
| Sensitivity < 20 mm at 1 FP/case | 0.782 | 0.793 | +0.011 | -0.011 to +0.040 | 0.818 |
| FROC mean, all lesions | 0.859 | 0.854 | -0.004 | -0.011 to +0.003 | 0.226 |
| AP, all lesions | 0.852 | 0.849 | -0.003 | -0.007 to +0.001 | 0.193 |
| Patient AUROC | 0.968 | 0.980 | +0.012 | -0.002 to +0.034 | 0.163 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9875, EXP-009b 0.99):

| Lesions | n | found by both | only EXP-001 | only EXP-009b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 87 | 53 | 5 | 0 | 29 | 0.062 |
| all | 296 | 234 | 7 | 0 | 55 | 0.016 |

## EXP-009a vs EXP-005, test (170 patients, 296 lesions)

| Metric | EXP-005 | EXP-009a | Difference (EXP-009a - EXP-005) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.788 | 0.782 | -0.007 | -0.035 to +0.019 | 0.662 |
| Sensitivity < 20 mm at 1 FP/case | 0.816 | 0.816 | +0.000 | +0.000 to +0.000 | 1.000 |
| FROC mean, all lesions | 0.861 | 0.859 | -0.002 | -0.014 to +0.011 | 0.628 |
| AP, all lesions | 0.834 | 0.849 | +0.014 | -0.002 to +0.035 | 0.092 |
| Patient AUROC | 0.933 | 0.968 | +0.036 | +0.004 to +0.077 | 0.013 |

Exact McNemar over lesions at each model's pass mark (EXP-005 0.9967, EXP-009a 0.9602):

| Lesions | n | found by both | only EXP-005 | only EXP-009a | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 87 | 47 | 1 | 14 | 25 | 0.001 |
| all | 296 | 220 | 3 | 24 | 49 | 0.000 |

## EXP-009b vs EXP-005, test (170 patients, 296 lesions)

| Metric | EXP-005 | EXP-009b | Difference (EXP-009b - EXP-005) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.788 | 0.750 | -0.038 | -0.099 to +0.031 | 0.320 |
| Sensitivity < 20 mm at 1 FP/case | 0.816 | 0.793 | -0.023 | -0.110 to +0.053 | 0.735 |
| FROC mean, all lesions | 0.861 | 0.854 | -0.007 | -0.040 to +0.032 | 0.769 |
| AP, all lesions | 0.834 | 0.849 | +0.015 | -0.025 to +0.060 | 0.468 |
| Patient AUROC | 0.933 | 0.980 | +0.047 | +0.004 to +0.103 | 0.018 |

Exact McNemar over lesions at each model's pass mark (EXP-005 0.9967, EXP-009b 0.99):

| Lesions | n | found by both | only EXP-005 | only EXP-009b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 87 | 44 | 4 | 9 | 30 | 0.267 |
| all | 296 | 212 | 11 | 22 | 51 | 0.080 |

## EXP-009b vs EXP-009a, test (170 patients, 296 lesions)

| Metric | EXP-009a | EXP-009b | Difference (EXP-009b - EXP-009a) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.782 | 0.750 | -0.031 | -0.082 to +0.030 | 0.369 |
| Sensitivity < 20 mm at 1 FP/case | 0.816 | 0.793 | -0.023 | -0.110 to +0.053 | 0.734 |
| FROC mean, all lesions | 0.859 | 0.854 | -0.005 | -0.033 to +0.029 | 0.870 |
| AP, all lesions | 0.849 | 0.849 | +0.001 | -0.031 to +0.033 | 0.940 |
| Patient AUROC | 0.968 | 0.980 | +0.012 | -0.002 to +0.034 | 0.163 |

Exact McNemar over lesions at each model's pass mark (EXP-009a 0.9602, EXP-009b 0.99):

| Lesions | n | found by both | only EXP-009a | only EXP-009b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 87 | 50 | 11 | 3 | 23 | 0.057 |
| all | 296 | 226 | 18 | 8 | 44 | 0.076 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
