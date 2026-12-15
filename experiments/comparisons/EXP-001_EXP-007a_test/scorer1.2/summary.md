# Paired comparison (scorer 1.2 (2026-11-30) rules, main mode; bootstrap 2000 over patients)

## EXP-007a vs EXP-001, test (170 patients, 296 lesions)

| Metric | EXP-001 | EXP-007a | Difference (EXP-007a - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.764 | 0.782 | +0.018 | -0.040 to +0.079 | 0.574 |
| Sensitivity < 20 mm at 1 FP/case | 0.782 | 0.816 | +0.034 | -0.049 to +0.119 | 0.644 |
| FROC mean, all lesions | 0.859 | 0.878 | +0.019 | -0.013 to +0.050 | 0.271 |
| AP, all lesions | 0.852 | 0.866 | +0.014 | -0.019 to +0.044 | 0.437 |
| Patient AUROC | 0.968 | 0.973 | +0.004 | -0.008 to +0.016 | 0.468 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9875, EXP-007a 0.9834):

| Lesions | n | found by both | only EXP-001 | only EXP-007a | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 87 | 52 | 6 | 3 | 26 | 0.508 |
| all | 296 | 232 | 9 | 8 | 47 | 1.000 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
