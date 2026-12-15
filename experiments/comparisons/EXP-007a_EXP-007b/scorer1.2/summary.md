# Paired comparison (scorer 1.2 (2026-11-30) rules, main mode; bootstrap 2000 over patients)

## EXP-007b vs EXP-007a, cv (673 patients, 1108 lesions)

| Metric | EXP-007a | EXP-007b | Difference (EXP-007b - EXP-007a) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.694 | 0.686 | -0.008 | -0.047 to +0.035 | 0.789 |
| Sensitivity < 20 mm at 1 FP/case | 0.750 | 0.740 | -0.010 | -0.057 to +0.044 | 0.980 |
| FROC mean, all lesions | 0.858 | 0.851 | -0.006 | -0.023 to +0.009 | 0.464 |
| AP, all lesions | 0.840 | 0.828 | -0.012 | -0.031 to +0.005 | 0.167 |
| Patient AUROC | 0.966 | 0.956 | -0.009 | -0.029 to +0.008 | 0.321 |

Exact McNemar over lesions at each model's pass mark (EXP-007a 0.9834, EXP-007b 0.9686):

| Lesions | n | found by both | only EXP-007a | only EXP-007b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 308 | 175 | 20 | 30 | 83 | 0.203 |
| all | 1108 | 894 | 33 | 47 | 134 | 0.146 |

## EXP-007b vs EXP-007a, test (170 patients, 296 lesions)

| Metric | EXP-007a | EXP-007b | Difference (EXP-007b - EXP-007a) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.782 | 0.814 | +0.033 | -0.027 to +0.085 | 0.304 |
| Sensitivity < 20 mm at 1 FP/case | 0.816 | 0.839 | +0.023 | -0.026 to +0.087 | 0.366 |
| FROC mean, all lesions | 0.878 | 0.878 | +0.000 | -0.026 to +0.022 | 0.918 |
| AP, all lesions | 0.866 | 0.867 | +0.001 | -0.024 to +0.025 | 0.933 |
| Patient AUROC | 0.973 | 0.953 | -0.020 | -0.042 to -0.003 | 0.003 |

Exact McNemar over lesions at each model's pass mark (EXP-007a 0.9834, EXP-007b 0.9686):

| Lesions | n | found by both | only EXP-007a | only EXP-007b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 87 | 51 | 4 | 13 | 19 | 0.049 |
| all | 296 | 231 | 9 | 21 | 35 | 0.043 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
