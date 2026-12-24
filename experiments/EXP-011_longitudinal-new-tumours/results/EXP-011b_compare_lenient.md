# Paired comparison (scorer 1.4 (2026-12-18) rules, main mode; bootstrap 2000 over patients)

## EXP-011b-B vs EXP-011b-A, val (138 patients, 399 lesions)

| Metric | EXP-011b-A | EXP-011b-B | Difference (EXP-011b-B - EXP-011b-A) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.519 | 0.660 | +0.141 | +0.082 to +0.198 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.586 | 0.722 | +0.136 | +0.066 to +0.205 | 0.001 |
| FROC mean, all lesions | 0.491 | 0.646 | +0.156 | +0.100 to +0.211 | 0.000 |
| AP, all lesions | 0.491 | 0.671 | +0.180 | +0.117 to +0.246 | 0.000 |
| Patient AUROC | 0.720 | 0.797 | +0.077 | -0.028 to +0.196 | 0.146 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-A 0.9835, EXP-011b-B 0.9919):

| Lesions | n | found by both | only EXP-011b-A | only EXP-011b-B | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 360 | 191 | 18 | 58 | 93 | 0.000 |
| all | 399 | 200 | 18 | 70 | 111 | 0.000 |

## EXP-011b-B vs EXP-011b-A, test (222 patients, 744 lesions)

| Metric | EXP-011b-A | EXP-011b-B | Difference (EXP-011b-B - EXP-011b-A) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.515 | 0.726 | +0.211 | +0.163 to +0.254 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.558 | 0.795 | +0.237 | +0.143 to +0.307 | 0.000 |
| FROC mean, all lesions | 0.488 | 0.713 | +0.225 | +0.176 to +0.268 | 0.000 |
| AP, all lesions | 0.518 | 0.749 | +0.232 | +0.185 to +0.285 | 0.000 |
| Patient AUROC | 0.731 | 0.859 | +0.128 | +0.062 to +0.196 | 0.002 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-A 0.9835, EXP-011b-B 0.9919):

| Lesions | n | found by both | only EXP-011b-A | only EXP-011b-B | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 674 | 334 | 34 | 163 | 143 | 0.000 |
| all | 744 | 349 | 36 | 192 | 167 | 0.000 |

## EXP-011b-B vs EXP-011b-A, testpair (188 patients, 744 lesions)

| Metric | EXP-011b-A | EXP-011b-B | Difference (EXP-011b-B - EXP-011b-A) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.513 | 0.729 | +0.216 | +0.163 to +0.258 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.546 | 0.783 | +0.237 | +0.147 to +0.302 | 0.000 |
| FROC mean, all lesions | 0.486 | 0.716 | +0.230 | +0.177 to +0.272 | 0.000 |
| AP, all lesions | 0.542 | 0.760 | +0.218 | +0.174 to +0.269 | 0.000 |
| Patient AUROC | 0.811 | 0.910 | +0.100 | +0.027 to +0.175 | 0.008 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-A 0.9835, EXP-011b-B 0.9919):

| Lesions | n | found by both | only EXP-011b-A | only EXP-011b-B | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 674 | 334 | 34 | 163 | 143 | 0.000 |
| all | 744 | 349 | 36 | 192 | 167 | 0.000 |

## EXP-011b-B vs EXP-011b-A, testv1 (33 patients, 65 lesions)

| Metric | EXP-011b-A | EXP-011b-B | Difference (EXP-011b-B - EXP-011b-A) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.507 | 0.655 | +0.148 | +0.042 to +0.366 | 0.004 |
| Sensitivity < 20 mm at 1 FP/case | 0.547 | 0.736 | +0.189 | +0.067 to +0.455 | 0.007 |
| FROC mean, all lesions | 0.446 | 0.574 | +0.127 | +0.036 to +0.291 | 0.006 |
| AP, all lesions | 0.374 | 0.541 | +0.167 | +0.042 to +0.408 | 0.003 |
| Patient AUROC | 0.726 | 0.915 | +0.188 | -0.052 to +0.350 | 0.120 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-A 0.9835, EXP-011b-B 0.9919):

| Lesions | n | found by both | only EXP-011b-A | only EXP-011b-B | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 53 | 27 | 2 | 9 | 15 | 0.065 |
| all | 65 | 28 | 2 | 11 | 24 | 0.022 |

## EXP-011b-B vs EXP-011b-A, testv2 (189 patients, 679 lesions)

| Metric | EXP-011b-A | EXP-011b-B | Difference (EXP-011b-B - EXP-011b-A) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.515 | 0.734 | +0.219 | +0.167 to +0.267 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.560 | 0.799 | +0.238 | +0.140 to +0.310 | 0.000 |
| FROC mean, all lesions | 0.491 | 0.728 | +0.238 | +0.189 to +0.281 | 0.000 |
| AP, all lesions | 0.533 | 0.775 | +0.242 | +0.196 to +0.291 | 0.000 |
| Patient AUROC | 0.714 | 0.845 | +0.131 | +0.058 to +0.218 | 0.000 |

Exact McNemar over lesions at each model's pass mark (EXP-011b-A 0.9835, EXP-011b-B 0.9919):

| Lesions | n | found by both | only EXP-011b-A | only EXP-011b-B | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 621 | 307 | 32 | 154 | 128 | 0.000 |
| all | 679 | 321 | 34 | 181 | 143 | 0.000 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
