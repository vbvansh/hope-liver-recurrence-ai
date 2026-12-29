# EXP-013 test check, paper B: model B alone vs model B + finder and judge

All numbers from evaluation/scorer.py at each model's own pass marks, chosen on validation only. Intervals: 95 %, bootstrap over patients (2000 resamples). Difference = + judge - model B.

## Strict view (headline): targets = new tumours; a detection on an already-there tumour is a false alarm

| Test set | Pairs | Targets (< 20 mm) | Model | Found | Missed (< 20 mm) | False alarms per pair | Pairs with a false alarm | FROC < 20 mm / all | AP | Pair AUROC | Pair sens. / spec. |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TEST, main set | 222 | 744 (674) | model B | 541 (73 %) | 203 (177) | 0.80 | 97 (44 %) | 0.666 / 0.654 | 0.699 |  |  |
|  | 222 | 744 (674) | + judge | 564 (76 %) | 180 (150) | 0.84 | 83 (37 %) | 0.749 / 0.732 | 0.778 |  |  |
| extra test: tumour appears (clean before) | 73 | 355 (282) | model B | 196 (55 %) | 159 (113) | 0.79 | 30 (41 %) | 0.584 / 0.532 | 0.560 |  |  |
|  | 73 | 355 (282) | + judge | 196 (55 %) | 159 (110) | 0.68 | 22 (30 %) | 0.638 / 0.575 | 0.642 |  |  |
| extra test: tumour gone (clean now) | 48 | 0 (0) | model B | — | — | 1.23 | 31 (65 %) | — / — | — |  |  |
|  | 48 | 0 (0) | + judge | — | — | 0.83 | 23 (48 %) | — / — | — |  |  |
| extra test: clean -> clean | 113 | 0 (0) | model B | — | — | 1.02 | 59 (52 %) | — / — | — |  |  |
|  | 113 | 0 (0) | + judge | — | — | 0.59 | 42 (37 %) | — / — | — |  |  |
| extra test: all three types, pair level | 234 | 355 (282) | model B | 196 (55 %) | 159 (113) | 0.99 | 120 (51 %) | 0.546 / 0.496 | 0.406 | 0.748 | 0.863 / 0.398 |
|  | 234 | 355 (282) | + judge | 196 (55 %) | 159 (110) | 0.67 | 87 (37 %) | 0.634 / 0.571 | 0.511 | 0.748 | 0.863 / 0.398 |

Difference + judge - model B (95 % interval):

| Test set | Share found | Share found, < 20 mm | False alarms per pair | Share of pairs with a false alarm |
|---|---|---|---|---|
| TEST, main set | +0.031 (+0.011 to +0.050) | +0.040 (+0.019 to +0.060) | +0.041 (-0.103 to +0.214) | -0.063 (-0.117 to -0.005) |
| extra test: tumour appears (clean before) | +0.000 (-0.023 to +0.020) | +0.011 (-0.011 to +0.033) | -0.110 (-0.315 to +0.128) | -0.110 (-0.219 to -0.013) |
| extra test: tumour gone (clean now) | — | — | -0.396 (-0.680 to -0.140) | -0.167 (-0.289 to -0.059) |
| extra test: clean -> clean | — | — | -0.425 (-0.617 to -0.261) | -0.150 (-0.245 to -0.068) |
| extra test: all three types, pair level | +0.000 (-0.022 to +0.020) | +0.011 (-0.013 to +0.033) | -0.321 (-0.446 to -0.199) | -0.141 (-0.206 to -0.075) |

