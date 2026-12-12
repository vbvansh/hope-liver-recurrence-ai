# Paired comparison (scorer 1.2 (2026-11-30) rules, main mode; bootstrap 2000 over patients)

## EXP-008b vs EXP-005, val (85 patients, 127 lesions)

| Metric | EXP-005 | EXP-008b | Difference (EXP-008b - EXP-005) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.752 | 0.652 | -0.100 | -0.212 to +0.029 | 0.132 |
| Sensitivity < 20 mm at 1 FP/case | 0.800 | 0.767 | -0.033 | -0.219 to +0.130 | 0.626 |
| FROC mean, all lesions | 0.867 | 0.783 | -0.084 | -0.145 to -0.016 | 0.014 |
| AP, all lesions | 0.831 | 0.757 | -0.074 | -0.149 to -0.005 | 0.035 |
| Patient AUROC | 0.967 | 0.923 | -0.043 | -0.124 to +0.011 | 0.232 |

Exact McNemar over lesions at each model's pass mark (EXP-005 0.9967, EXP-008b 0.9926):

| Lesions | n | found by both | only EXP-005 | only EXP-008b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 30 | 14 | 3 | 3 | 10 | 1.000 |
| all | 127 | 97 | 5 | 5 | 20 | 1.000 |

## EXP-008b vs EXP-005, test (170 patients, 296 lesions)

| Metric | EXP-005 | EXP-008b | Difference (EXP-008b - EXP-005) | 95 % CI | p |
|---|---|---|---|---|---|
| FROC mean, lesions < 20 mm | 0.788 | 0.685 | -0.103 | -0.167 to -0.044 | 0.000 |
| Sensitivity < 20 mm at 1 FP/case | 0.816 | 0.747 | -0.069 | -0.143 to -0.011 | 0.028 |
| FROC mean, all lesions | 0.861 | 0.799 | -0.062 | -0.107 to -0.019 | 0.000 |
| AP, all lesions | 0.834 | 0.777 | -0.057 | -0.104 to -0.014 | 0.003 |
| Patient AUROC | 0.933 | 0.906 | -0.026 | -0.085 to +0.020 | 0.321 |

Exact McNemar over lesions at each model's pass mark (EXP-005 0.9967, EXP-008b 0.9926):

| Lesions | n | found by both | only EXP-005 | only EXP-008b | missed by both | p |
|---|---|---|---|---|---|---|
| < 20 mm | 87 | 46 | 2 | 7 | 32 | 0.180 |
| all | 296 | 218 | 5 | 19 | 54 | 0.007 |

p: two-sided; bootstrap p = 2 × the smaller share of resampled differences on either side of 0. Several comparisons are made; read p-values near 0.05 with care.
