# EXP-013, view B_clean: partner EXP-011b-B-all, 198 cases (development data only)

| Method | Found / targets | Missed (< 20 mm) | False alarms per case | FROC < 20 mm | Sensitivity < 20 mm at 0.5 / 1 / 2 false alarms per case | FROC all | AP |
|---|---|---|---|---|---|---|---|
| nnU-Net alone | 342 / 571 | 229 (192) | 1.12 | 0.5226 | 0.4346 / 0.5936 / 0.6841 | 0.5091 | 0.5313 |
| **nnU-Net + own-liver judge** | 376 / 571 | 195 (160) | 1.21 | 0.5746 | 0.5433 / 0.6358 / 0.7163 | 0.5494 | 0.5613 |
| nnU-Net + judge without own liver | 372 / 571 | 199 (164) | 1.04 | 0.5694 | 0.5372 / 0.66 / 0.7183 | 0.5479 | 0.557 |
| nnU-Net's marks re-scored only (no new spots) | 373 / 571 | 198 (162) | 1.16 | 0.5628 | 0.5433 / 0.6479 / 0.7062 | 0.5384 | 0.5403 |
| own-liver judge alone | 301 / 571 | 270 (214) | 0.93 | 0.5214 | 0.4427 / 0.5714 / 0.6559 | 0.4841 | 0.4925 |
| judge alone, without own liver | 306 / 571 | 265 (210) | 1.17 | 0.5039 | 0.4306 / 0.5453 / 0.6318 | 0.4669 | 0.4686 |

At each method's own pass mark (best F1). FROC = mean sensitivity at 1/8 to 8 false alarms per case.

## Small targets (< 20 mm) by what nnU-Net did with them, at the same number of false alarms (1.12 per case)

| Method | found by nnU-Net | scored too low | never marked | all small |
|---|---|---|---|---|
| nnU-Net alone | 305 / 305 | 0 / 72 | 0 / 120 | 305 / 497 |
| **nnU-Net + own-liver judge** | 300 / 305 | 30 / 72 | 1 / 120 | 331 / 497 |
| nnU-Net + judge without own liver | 303 / 305 | 32 / 72 | 0 / 120 | 335 / 497 |
| nnU-Net's marks re-scored only (no new spots) | 300 / 305 | 32 / 72 | 0 / 120 | 332 / 497 |
| own-liver judge alone | 253 / 305 | 28 / 72 | 11 / 120 | 292 / 497 |
| judge alone, without own liver | 241 / 305 | 28 / 72 | 8 / 120 | 277 / 497 |

## Planned comparisons (bootstrap over patients)

| Question | FROC < 20 mm, difference | 95 % interval | p | FROC all, difference | 95 % interval |
|---|---|---|---|---|---|
| 1. does the new method add to nnU-Net? | +0.052 | +0.013 to +0.075 | 0.000 | +0.040 | +0.005 to +0.065 |
| 2. is it the own-liver comparison? | +0.005 | -0.019 to +0.023 | 0.948 | +0.002 | -0.022 to +0.019 |
| 3. is it the new spots? | +0.012 | +0.001 to +0.024 | 0.027 | +0.011 | +0.002 to +0.021 |
| re-scoring alone | +0.040 | +0.006 to +0.061 | 0.015 | +0.029 | -0.003 to +0.051 |
| judge alone: with vs without own liver | +0.018 | -0.002 to +0.045 | 0.073 | +0.017 | -0.002 to +0.042 |
