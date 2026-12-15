# Paired comparison (scorer 1.3 (2026-12-14) rules, main mode; bootstrap 2000 over patients)

## EXP-008b vs EXP-005, val (85 patients, 109 lesions)

| Metric | EXP-005 | EXP-008b | Difference (EXP-008b - EXP-005) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.808 | 0.670 | -0.137 | -0.248 to -0.018 | 0.031 |
| Sensitivity < 20 mm at 1 FP/case | 0.846 | 0.769 | -0.077 | -0.263 to +0.083 | 0.322 |
| FROC mean, all lesions | 0.869 | 0.775 | -0.094 | -0.160 to -0.017 | 0.016 |
| AP, all lesions | 0.799 | 0.700 | -0.099 | -0.184 to -0.014 | 0.023 |
| Patient AUROC | 0.967 | 0.923 | -0.043 | -0.124 to +0.011 | 0.232 |

Exact McNemar over lesions at each model's pass mark (EXP-005 0.9967, EXP-008b 0.9926):

| Lesions | n | found by both | only EXP-005 | only EXP-008b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 26 | 14 | 3 | 3 | 6 | 1.000 |
| all | 109 | 85 | 4 | 4 | 16 | 1.000 |

## EXP-008b vs EXP-005, test (170 patients, 257 lesions)

| Metric | EXP-005 | EXP-008b | Difference (EXP-008b - EXP-005) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.782 | 0.696 | -0.086 | -0.150 to -0.028 | 0.001 |
| Sensitivity < 20 mm at 1 FP/case | 0.808 | 0.756 | -0.051 | -0.124 to +0.000 | 0.121 |
| FROC mean, all lesions | 0.848 | 0.790 | -0.058 | -0.108 to -0.013 | 0.014 |
| AP, all lesions | 0.792 | 0.739 | -0.053 | -0.119 to +0.004 | 0.073 |
| Patient AUROC | 0.933 | 0.906 | -0.026 | -0.085 to +0.020 | 0.321 |

Exact McNemar over lesions at each model's pass mark (EXP-005 0.9967, EXP-008b 0.9926):

| Lesions | n | found by both | only EXP-005 | only EXP-008b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 78 | 42 | 1 | 7 | 28 | 0.070 |
| all | 257 | 188 | 4 | 16 | 49 | 0.012 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
