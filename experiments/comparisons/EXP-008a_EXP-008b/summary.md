# Paired comparison (scorer 1.2 (2026-11-30) rules, main mode; bootstrap 2000 over patients)

## EXP-008b vs EXP-008a, cvtest (68 patients, 256 lesions)

| Metric | EXP-008a | EXP-008b | Difference (EXP-008b - EXP-008a) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.146 | 0.445 | +0.299 | +0.200 to +0.407 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.149 | 0.503 | +0.354 | +0.197 to +0.496 | 0.000 |
| FROC mean, all lesions | 0.325 | 0.551 | +0.225 | +0.128 to +0.317 | 0.000 |
| AP, all lesions | 0.320 | 0.582 | +0.262 | +0.152 to +0.363 | 0.000 |
| Patient AUROC | nan | nan | +nan | +nan to +nan | nan |

Exact McNemar over lesions at each model's pass mark (EXP-008a 0.9967, EXP-008b 0.9926):

| Lesions | n | found by both | only EXP-008a | only EXP-008b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 175 | 8 | 0 | 59 | 108 | 0.000 |
| all | 256 | 58 | 0 | 79 | 119 | 0.000 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
