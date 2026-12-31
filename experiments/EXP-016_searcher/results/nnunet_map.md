# Is the liver cancer back? All methods, same pairs, same rules (scorer 1.4 (2026-12-18), strict view)

Pass marks from validation. FROC mean = share of new tumours found, averaged over 1/8 to 8 false alarms per pair.

## Validation (263 pairs)

**Is it back?** 11 pairs back, 13 not back

| Method | AUROC | Right yes | Right no |
|---|---|---|---|
| nnU-Net | 0.664 | 10 of 11 | 4 of 13 |
| nnU-Net + memory map | 0.514 | 11 of 11 | 2 of 13 |

**Where? Recurrence group**, 40 pairs, 210 new tumours

| Method | FROC mean | FROC mean < 20 mm | Found | Local | Elsewhere | False alarms per pair |
|---|---|---|---|---|---|---|
| nnU-Net | 0.483 | 0.494 | 126 of 210 | 6 of 16 | 19 of 21 | 1.07 |
| nnU-Net + memory map | 0.599 | 0.612 | 145 of 210 | 11 of 16 | 16 of 21 | 1.15 |

**All new tumours and the other groups**

| Method | Group | Pairs | FROC mean | FROC mean < 20 mm | Found | False alarms per pair | Pairs with a false alarm |
|---|---|---|---|---|---|---|---|
| nnU-Net | all | 263 | 0.460 | 0.473 | 441 of 727 | 1.37 | 159 |
| nnU-Net | both | 172 | 0.508 | 0.515 | 319 of 513 | 1.10 | 105 |
| nnU-Net | appears | 34 | 0.520 | 0.537 | 122 of 214 | 0.88 | 12 |
| nnU-Net | clean | 34 | – | – | 0 of 0 | 2.00 | 23 |
| nnU-Net | hcc | 63 | 0.341 | 0.358 | 42 of 113 | 1.16 | 44 |
| nnU-Net + memory map | all | 263 | 0.543 | 0.554 | 508 of 727 | 1.43 | 161 |
| nnU-Net + memory map | both | 172 | 0.652 | 0.657 | 366 of 513 | 0.97 | 100 |
| nnU-Net + memory map | appears | 34 | 0.659 | 0.657 | 142 of 214 | 0.44 | 10 |
| nnU-Net + memory map | clean | 34 | – | – | 0 of 0 | 3.32 | 32 |
| nnU-Net + memory map | hcc | 63 | 0.451 | 0.453 | 53 of 113 | 1.38 | 44 |

**Differences to nnU-Net** (95 % interval over patients)

| Method | Group | Measure | Difference | 95 % interval |
|---|---|---|---|---|
| nnU-Net + memory map | recurrence | froc_mean_all | +0.116 | +0.040 to +0.186 |
| nnU-Net + memory map | recurrence | froc_mean_lt20 | +0.118 | +0.038 to +0.180 |
| nnU-Net + memory map | answer | patient_auroc | -0.150 | -0.397 to +0.054 |
| nnU-Net + memory map | all | froc_mean_all | +0.084 | +0.042 to +0.127 |
| nnU-Net + memory map | all | froc_mean_lt20 | +0.082 | +0.040 to +0.125 |
| nnU-Net + memory map | all | patient_auroc | +0.016 | -0.074 to +0.089 |

## Test (488 pairs)

**Is it back?** 22 pairs back, 34 not back

| Method | AUROC | Right yes | Right no |
|---|---|---|---|
| nnU-Net | 0.674 | 18 of 22 | 13 of 34 |
| nnU-Net + memory map | 0.537 | 22 of 22 | 3 of 34 |

**Where? Recurrence group**, 49 pairs, 226 new tumours

| Method | FROC mean | FROC mean < 20 mm | Found | Local | Elsewhere | False alarms per pair |
|---|---|---|---|---|---|---|
| nnU-Net | 0.437 | 0.445 | 100 of 226 | 9 of 44 | 14 of 42 | 0.94 |
| nnU-Net + memory map | 0.643 | 0.656 | 142 of 226 | 24 of 44 | 17 of 42 | 1.04 |

**All new tumours and the other groups**

| Method | Group | Pairs | FROC mean | FROC mean < 20 mm | Found | False alarms per pair | Pairs with a false alarm |
|---|---|---|---|---|---|---|---|
| nnU-Net | all | 488 | 0.503 | 0.516 | 844 of 1345 | 1.18 | 281 |
| nnU-Net | both | 308 | 0.548 | 0.557 | 655 of 985 | 1.10 | 180 |
| nnU-Net | appears | 67 | 0.503 | 0.521 | 189 of 360 | 0.67 | 24 |
| nnU-Net | clean | 73 | – | – | 0 of 0 | 1.33 | 48 |
| nnU-Net | hcc | 65 | 0.457 | 0.511 | 47 of 94 | 0.95 | 32 |
| nnU-Net + memory map | all | 488 | 0.618 | 0.629 | 1035 of 1345 | 1.33 | 284 |
| nnU-Net + memory map | both | 308 | 0.686 | 0.693 | 758 of 985 | 1.00 | 161 |
| nnU-Net + memory map | appears | 67 | 0.687 | 0.701 | 277 of 360 | 1.00 | 29 |
| nnU-Net + memory map | clean | 73 | – | – | 0 of 0 | 2.59 | 67 |
| nnU-Net + memory map | hcc | 65 | 0.609 | 0.658 | 65 of 94 | 0.92 | 35 |

**Differences to nnU-Net** (95 % interval over patients)

| Method | Group | Measure | Difference | 95 % interval |
|---|---|---|---|---|
| nnU-Net + memory map | recurrence | froc_mean_all | +0.206 | +0.088 to +0.347 |
| nnU-Net + memory map | recurrence | froc_mean_lt20 | +0.211 | +0.078 to +0.354 |
| nnU-Net + memory map | answer | patient_auroc | -0.136 | -0.289 to +0.028 |
| nnU-Net + memory map | all | froc_mean_all | +0.115 | +0.079 to +0.147 |
| nnU-Net + memory map | all | froc_mean_lt20 | +0.113 | +0.075 to +0.143 |
| nnU-Net + memory map | all | patient_auroc | +0.051 | +0.008 to +0.099 |

