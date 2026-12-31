# Is the liver cancer back? All methods, same pairs, same rules (scorer 1.4 (2026-12-18), strict view)

Pass marks from validation. FROC mean = share of new tumours found, averaged over 1/8 to 8 false alarms per pair.

## Test (359 pairs)

**Is it back?** 19 pairs back, 34 not back

| Method | AUROC | Right yes | Right no |
|---|---|---|---|
| today's best method (older data) | 0.764 | 13 of 19 | 21 of 34 |
| nnU-Net (older data) | 0.764 | 16 of 19 | 19 of 34 |
| new model without map | 0.728 | 14 of 19 | 20 of 34 |
| new model | 0.780 | 16 of 19 | 9 of 34 |

**Where? Recurrence group**, 36 pairs, 177 new tumours

| Method | FROC mean | FROC mean < 20 mm | Found | Local | Elsewhere | False alarms per pair |
|---|---|---|---|---|---|---|
| today's best method (older data) | 0.495 | 0.524 | 94 of 177 | 14 of 39 | 15 of 34 | 1.11 |
| nnU-Net (older data) | 0.479 | 0.499 | 86 of 177 | 14 of 39 | 12 of 34 | 0.75 |
| new model without map | 0.569 | 0.581 | 94 of 177 | 17 of 39 | 14 of 34 | 0.53 |
| new model | 0.614 | 0.614 | 120 of 177 | 27 of 39 | 19 of 34 | 0.83 |

**All new tumours and the other groups**

| Method | Group | Pairs | FROC mean | FROC mean < 20 mm | Found | False alarms per pair | Pairs with a false alarm |
|---|---|---|---|---|---|---|---|
| today's best method (older data) | all | 359 | 0.677 | 0.702 | 670 of 964 | 0.80 | 131 |
| today's best method (older data) | both | 222 | 0.732 | 0.749 | 564 of 744 | 0.84 | 83 |
| today's best method (older data) | appears | 49 | 0.515 | 0.541 | 106 of 220 | 0.71 | 11 |
| today's best method (older data) | clean | 61 | – | – | 0 of 0 | 0.74 | 25 |
| today's best method (older data) | hcc | 65 | 0.594 | 0.696 | 55 of 94 | 0.51 | 21 |
| nnU-Net (older data) | all | 359 | 0.590 | 0.606 | 648 of 964 | 0.90 | 164 |
| nnU-Net (older data) | both | 222 | 0.654 | 0.666 | 542 of 744 | 0.80 | 97 |
| nnU-Net (older data) | appears | 49 | 0.456 | 0.473 | 106 of 220 | 0.82 | 16 |
| nnU-Net (older data) | clean | 61 | – | – | 0 of 0 | 1.25 | 34 |
| nnU-Net (older data) | hcc | 65 | 0.509 | 0.600 | 50 of 94 | 0.62 | 24 |
| new model without map | all | 359 | 0.695 | 0.704 | 650 of 964 | 0.71 | 124 |
| new model without map | both | 222 | 0.736 | 0.741 | 534 of 744 | 0.65 | 71 |
| new model without map | appears | 49 | 0.577 | 0.589 | 116 of 220 | 0.86 | 16 |
| new model without map | clean | 61 | – | – | 0 of 0 | 0.90 | 28 |
| new model without map | hcc | 65 | 0.675 | 0.741 | 53 of 94 | 0.26 | 14 |
| new model | all | 359 | 0.721 | 0.725 | 756 of 964 | 0.93 | 142 |
| new model | both | 222 | 0.767 | 0.770 | 582 of 744 | 0.65 | 70 |
| new model | appears | 49 | 0.672 | 0.675 | 174 of 220 | 1.06 | 18 |
| new model | clean | 61 | – | – | 0 of 0 | 2.02 | 43 |
| new model | hcc | 65 | 0.714 | 0.758 | 65 of 94 | 0.34 | 16 |

**Differences to today's best method (older data)** (95 % interval over patients)

| Method | Group | Measure | Difference | 95 % interval |
|---|---|---|---|---|
| nnU-Net (older data) | recurrence | froc_mean_all | -0.015 | -0.063 to +0.025 |
| nnU-Net (older data) | recurrence | froc_mean_lt20 | -0.025 | -0.070 to +0.018 |
| nnU-Net (older data) | answer | patient_auroc | +0.000 | +0.000 to +0.000 |
| nnU-Net (older data) | all | froc_mean_all | -0.088 | -0.110 to -0.063 |
| nnU-Net (older data) | all | froc_mean_lt20 | -0.095 | -0.119 to -0.069 |
| nnU-Net (older data) | all | patient_auroc | +0.000 | +0.000 to +0.000 |
| new model without map | recurrence | froc_mean_all | +0.074 | +0.021 to +0.208 |
| new model without map | recurrence | froc_mean_lt20 | +0.057 | -0.011 to +0.217 |
| new model without map | answer | patient_auroc | -0.036 | -0.126 to +0.052 |
| new model without map | all | froc_mean_all | +0.017 | -0.002 to +0.040 |
| new model without map | all | froc_mean_lt20 | +0.002 | -0.016 to +0.027 |
| new model without map | all | patient_auroc | +0.035 | +0.003 to +0.066 |
| new model | recurrence | froc_mean_all | +0.119 | +0.044 to +0.265 |
| new model | recurrence | froc_mean_lt20 | +0.089 | +0.004 to +0.277 |
| new model | answer | patient_auroc | +0.016 | -0.126 to +0.165 |
| new model | all | froc_mean_all | +0.044 | +0.011 to +0.083 |
| new model | all | froc_mean_lt20 | +0.023 | -0.009 to +0.066 |
| new model | all | patient_auroc | +0.066 | +0.033 to +0.103 |

