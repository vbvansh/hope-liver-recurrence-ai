# Paired comparison (scorer 1.4 (2026-12-18) rules, main mode; bootstrap 2000 over patients)

## EXP-012 vs EXP-011b-B, appears (73 patients, 355 lesions)

| Metric | EXP-011b-B | EXP-012 | Difference (EXP-012 - EXP-011b-B) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.584 | 0.583 | -0.001 | -0.032 to +0.055 | 0.708 |
| Sensitivity < 20 mm at 1 FP/case | 0.610 | 0.606 | -0.004 | -0.053 to +0.073 | 0.938 |
| FROC mean, all lesions | 0.532 | 0.538 | +0.006 | -0.025 to +0.054 | 0.477 |
| AP, all lesions | 0.560 | 0.589 | +0.029 | -0.005 to +0.074 | 0.096 |
| Patient AUROC | nan | nan | +nan | +nan to +nan | nan |

Exact McNemar over lesions at each model's pass mark (EXP-011b-B 0.9919, EXP-012 0.9851):

| Lesions | n | found by both | only EXP-011b-B | only EXP-012 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 282 | 157 | 12 | 14 | 99 | 0.845 |
| all | 355 | 181 | 15 | 21 | 138 | 0.405 |

## EXP-012 vs EXP-011b-B, extrapair (234 patients, 355 lesions)

| Metric | EXP-011b-B | EXP-012 | Difference (EXP-012 - EXP-011b-B) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.546 | 0.551 | +0.005 | -0.029 to +0.049 | 0.595 |
| Sensitivity < 20 mm at 1 FP/case | 0.599 | 0.599 | +0.000 | -0.047 to +0.062 | 0.989 |
| FROC mean, all lesions | 0.496 | 0.506 | +0.010 | -0.021 to +0.047 | 0.404 |
| AP, all lesions | 0.406 | 0.419 | +0.013 | -0.034 to +0.056 | 0.599 |
| Patient AUROC | 0.748 | 0.759 | +0.012 | -0.021 to +0.044 | 0.477 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-B 0.9919, EXP-012 0.9851):

| Lesions | n | found by both | only EXP-011b-B | only EXP-012 | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 282 | 157 | 12 | 14 | 99 | 0.845 |
| all | 355 | 181 | 15 | 21 | 138 | 0.405 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
