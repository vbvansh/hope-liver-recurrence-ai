# Paired comparison (scorer 1.3 (2026-12-14) rules, main mode; bootstrap 2000 over patients)

## EXP-007b vs EXP-007a, cv (673 patients, 946 lesions)

| Metric | EXP-007a | EXP-007b | Difference (EXP-007b - EXP-007a) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.716 | 0.693 | -0.024 | -0.067 to +0.019 | 0.311 |
| Sensitivity < 20 mm at 1 FP/case | 0.760 | 0.734 | -0.027 | -0.080 to +0.026 | 0.479 |
| FROC mean, all lesions | 0.865 | 0.854 | -0.011 | -0.029 to +0.005 | 0.175 |
| AP, all lesions | 0.841 | 0.816 | -0.025 | -0.046 to -0.006 | 0.007 |
| Patient AUROC | 0.966 | 0.956 | -0.009 | -0.029 to +0.008 | 0.321 |

Exact McNemar over lesions at each model's pass mark (EXP-007a 0.9933, EXP-007b 0.9954):

| Lesions | n | found by both | only EXP-007a | only EXP-007b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 263 | 139 | 28 | 12 | 84 | 0.017 |
| all | 946 | 734 | 51 | 27 | 134 | 0.009 |

## EXP-007b vs EXP-007a, test (170 patients, 257 lesions)

| Metric | EXP-007a | EXP-007b | Difference (EXP-007b - EXP-007a) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.760 | 0.799 | +0.038 | -0.026 to +0.099 | 0.249 |
| Sensitivity < 20 mm at 1 FP/case | 0.795 | 0.821 | +0.026 | -0.030 to +0.099 | 0.371 |
| FROC mean, all lesions | 0.869 | 0.869 | +0.000 | -0.029 to +0.024 | 0.956 |
| AP, all lesions | 0.853 | 0.852 | -0.001 | -0.029 to +0.025 | 0.961 |
| Patient AUROC | 0.973 | 0.953 | -0.020 | -0.042 to -0.003 | 0.003 |

Exact McNemar over lesions at each model's pass mark (EXP-007a 0.9933, EXP-007b 0.9954):

| Lesions | n | found by both | only EXP-007a | only EXP-007b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 78 | 40 | 7 | 4 | 27 | 0.549 |
| all | 257 | 191 | 13 | 6 | 47 | 0.167 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
