# Paired comparison (scorer 1.4 (2026-12-18) rules, main mode; bootstrap 2000 over patients)

## EXP-011b-B vs EXP-011b-A, val (138 patients, 399 lesions)

| Metric | EXP-011b-A | EXP-011b-B | Difference (EXP-011b-B - EXP-011b-A) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.363 | 0.612 | +0.248 | +0.172 to +0.323 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.278 | 0.703 | +0.425 | +0.268 to +0.493 | 0.000 |
| FROC mean, all lesions | 0.344 | 0.599 | +0.255 | +0.186 to +0.326 | 0.000 |
| AP, all lesions | 0.314 | 0.628 | +0.314 | +0.229 to +0.391 | 0.000 |
| Patient AUROC | 0.720 | 0.797 | +0.077 | -0.028 to +0.196 | 0.146 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-A 0.9835, EXP-011b-B 0.9919):

| Lesions | n | found by both | only EXP-011b-A | only EXP-011b-B | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 360 | 191 | 18 | 58 | 93 | 0.000 |
| all | 399 | 200 | 18 | 70 | 111 | 0.000 |

## EXP-011b-B vs EXP-011b-A, test (222 patients, 744 lesions)

| Metric | EXP-011b-A | EXP-011b-B | Difference (EXP-011b-B - EXP-011b-A) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.350 | 0.666 | +0.316 | +0.265 to +0.363 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.260 | 0.755 | +0.496 | +0.396 to +0.564 | 0.000 |
| FROC mean, all lesions | 0.331 | 0.654 | +0.323 | +0.273 to +0.371 | 0.000 |
| AP, all lesions | 0.322 | 0.699 | +0.377 | +0.325 to +0.436 | 0.000 |
| Patient AUROC | 0.731 | 0.859 | +0.128 | +0.062 to +0.196 | 0.002 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-A 0.9835, EXP-011b-B 0.9919):

| Lesions | n | found by both | only EXP-011b-A | only EXP-011b-B | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 674 | 334 | 34 | 163 | 143 | 0.000 |
| all | 744 | 349 | 36 | 192 | 167 | 0.000 |

## EXP-011b-B vs EXP-011b-A, testpair (188 patients, 744 lesions)

| Metric | EXP-011b-A | EXP-011b-B | Difference (EXP-011b-B - EXP-011b-A) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.363 | 0.663 | +0.299 | +0.254 to +0.349 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.285 | 0.754 | +0.469 | +0.363 to +0.544 | 0.000 |
| FROC mean, all lesions | 0.343 | 0.650 | +0.307 | +0.262 to +0.355 | 0.000 |
| AP, all lesions | 0.367 | 0.713 | +0.346 | +0.302 to +0.401 | 0.000 |
| Patient AUROC | 0.811 | 0.910 | +0.100 | +0.027 to +0.175 | 0.008 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-A 0.9835, EXP-011b-B 0.9919):

| Lesions | n | found by both | only EXP-011b-A | only EXP-011b-B | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 674 | 334 | 34 | 163 | 143 | 0.000 |
| all | 744 | 349 | 36 | 192 | 167 | 0.000 |

## EXP-011b-B vs EXP-011b-A, testv1 (33 patients, 65 lesions)

| Metric | EXP-011b-A | EXP-011b-B | Difference (EXP-011b-B - EXP-011b-A) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.412 | 0.604 | +0.191 | +0.104 to +0.447 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.415 | 0.736 | +0.321 | +0.158 to +0.500 | 0.001 |
| FROC mean, all lesions | 0.363 | 0.530 | +0.167 | +0.095 to +0.352 | 0.000 |
| AP, all lesions | 0.267 | 0.497 | +0.230 | +0.121 to +0.472 | 0.000 |
| Patient AUROC | 0.726 | 0.915 | +0.188 | -0.052 to +0.350 | 0.120 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-A 0.9835, EXP-011b-B 0.9919):

| Lesions | n | found by both | only EXP-011b-A | only EXP-011b-B | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 53 | 27 | 2 | 9 | 15 | 0.065 |
| all | 65 | 28 | 2 | 11 | 24 | 0.022 |

## EXP-011b-B vs EXP-011b-A, testv2 (189 patients, 679 lesions)

| Metric | EXP-011b-A | EXP-011b-B | Difference (EXP-011b-B - EXP-011b-A) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.339 | 0.672 | +0.333 | +0.282 to +0.386 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.250 | 0.757 | +0.507 | +0.411 to +0.586 | 0.000 |
| FROC mean, all lesions | 0.322 | 0.666 | +0.344 | +0.295 to +0.395 | 0.000 |
| AP, all lesions | 0.328 | 0.723 | +0.394 | +0.343 to +0.453 | 0.000 |
| Patient AUROC | 0.714 | 0.845 | +0.131 | +0.058 to +0.218 | 0.000 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-A 0.9835, EXP-011b-B 0.9919):

| Lesions | n | found by both | only EXP-011b-A | only EXP-011b-B | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 621 | 307 | 32 | 154 | 128 | 0.000 |
| all | 679 | 321 | 34 | 181 | 143 | 0.000 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
