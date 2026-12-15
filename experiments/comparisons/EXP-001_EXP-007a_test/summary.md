# Paired comparison (scorer 1.3 (2026-12-14) rules, main mode; bootstrap 2000 over patients)

## EXP-007a vs EXP-001, test (170 patients, 257 lesions)

| Metric | EXP-001 | EXP-007a | Difference (EXP-007a - EXP-001) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.740 | 0.760 | +0.020 | -0.048 to +0.089 | 0.617 |
| Sensitivity < 20 mm at 1 FP/case | 0.756 | 0.795 | +0.038 | -0.057 to +0.132 | 0.644 |
| FROC mean, all lesions | 0.853 | 0.869 | +0.017 | -0.023 to +0.050 | 0.424 |
| AP, all lesions | 0.842 | 0.853 | +0.012 | -0.025 to +0.046 | 0.541 |
| Patient AUROC | 0.968 | 0.973 | +0.004 | -0.008 to +0.016 | 0.468 |

Exact McNemar over lesions at each model's pass mark (EXP-001 0.9934, EXP-007a 0.9933):

| Lesions | n | found by both | only EXP-001 | only EXP-007a | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 78 | 45 | 3 | 2 | 28 | 1.000 |
| all | 257 | 197 | 5 | 7 | 48 | 0.774 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
