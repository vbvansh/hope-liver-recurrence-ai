# Paired comparison (scorer 1.4 (2026-12-18) rules, main mode; bootstrap 2000 over patients)

## EXP-011b-B vs EXP-011b-A, appears (73 patients, 355 lesions)

| Metric | EXP-011b-A | EXP-011b-B | Difference (EXP-011b-B - EXP-011b-A) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.372 | 0.584 | +0.212 | +0.117 to +0.297 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.390 | 0.610 | +0.220 | +0.120 to +0.339 | 0.000 |
| FROC mean, all lesions | 0.322 | 0.532 | +0.211 | +0.127 to +0.285 | 0.000 |
| AP, all lesions | 0.335 | 0.560 | +0.225 | +0.124 to +0.314 | 0.000 |
| Patient AUROC | nan | nan | +nan | +nan to +nan | nan |

Exact McNemar over lesions at each model's pass mark (EXP-011b-A 0.9835, EXP-011b-B 0.9919):

| Lesions | n | found by both | only EXP-011b-A | only EXP-011b-B | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 282 | 88 | 24 | 81 | 89 | 0.000 |
| all | 355 | 95 | 29 | 101 | 130 | 0.000 |

## EXP-011b-B vs EXP-011b-A, extrapair (234 patients, 355 lesions)

| Metric | EXP-011b-A | EXP-011b-B | Difference (EXP-011b-B - EXP-011b-A) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.350 | 0.546 | +0.196 | +0.105 to +0.280 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.348 | 0.599 | +0.252 | +0.141 to +0.363 | 0.000 |
| FROC mean, all lesions | 0.302 | 0.496 | +0.194 | +0.115 to +0.265 | 0.000 |
| AP, all lesions | 0.176 | 0.406 | +0.230 | +0.150 to +0.318 | 0.000 |
| Patient AUROC | 0.660 | 0.748 | +0.088 | +0.006 to +0.168 | 0.033 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-A 0.9835, EXP-011b-B 0.9919):

| Lesions | n | found by both | only EXP-011b-A | only EXP-011b-B | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 282 | 88 | 24 | 81 | 89 | 0.000 |
| all | 355 | 95 | 29 | 101 | 130 | 0.000 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
