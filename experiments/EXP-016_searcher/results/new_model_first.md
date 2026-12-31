# Is the liver cancer back? All methods, same pairs, same rules (scorer 1.4 (2026-12-18), strict view)

Pass marks from validation. FROC mean = share of new tumours found, averaged over 1/8 to 8 false alarms per pair.

## Validation (263 pairs)

**Is it back?** 11 pairs back, 13 not back

| Method | AUROC | Right yes | Right no |
|---|---|---|---|
| New model (map + practice) | 0.580 | 9 of 11 | 3 of 13 |
| New model without the memory map | 0.622 | 5 of 11 | 9 of 13 |

**Where? Recurrence group**, 40 pairs, 210 new tumours

| Method | FROC mean | FROC mean < 20 mm | Found | Local | Elsewhere | False alarms per pair |
|---|---|---|---|---|---|---|
| New model (map + practice) | 0.735 | 0.743 | 146 of 210 | 9 of 16 | 17 of 21 | 0.47 |
| New model without the memory map | 0.647 | 0.662 | 121 of 210 | 5 of 16 | 16 of 21 | 0.53 |

**All new tumours and the other groups**

| Method | Group | Pairs | FROC mean | FROC mean < 20 mm | Found | False alarms per pair | Pairs with a false alarm |
|---|---|---|---|---|---|---|---|
| New model (map + practice) | all | 263 | 0.620 | 0.614 | 513 of 727 | 0.97 | 99 |
| New model (map + practice) | both | 172 | 0.749 | 0.746 | 366 of 513 | 0.49 | 49 |
| New model (map + practice) | appears | 34 | 0.658 | 0.647 | 147 of 214 | 0.97 | 10 |
| New model (map + practice) | clean | 34 | – | – | 0 of 0 | 2.29 | 28 |
| New model (map + practice) | hcc | 63 | 0.511 | 0.505 | 49 of 113 | 0.44 | 21 |
| New model without the memory map | all | 263 | 0.589 | 0.593 | 437 of 727 | 0.81 | 98 |
| New model without the memory map | both | 172 | 0.678 | 0.681 | 319 of 513 | 0.51 | 60 |
| New model without the memory map | appears | 34 | 0.601 | 0.608 | 118 of 214 | 0.65 | 6 |
| New model without the memory map | clean | 34 | – | – | 0 of 0 | 1.12 | 15 |
| New model without the memory map | hcc | 63 | 0.426 | 0.431 | 37 of 113 | 0.41 | 23 |

**Differences to New model (map + practice)** (95 % interval over patients)

| Method | Group | Measure | Difference | 95 % interval |
|---|---|---|---|---|
| New model without the memory map | recurrence | froc_mean_all | -0.088 | -0.168 to -0.021 |
| New model without the memory map | recurrence | froc_mean_lt20 | -0.081 | -0.162 to -0.014 |
| New model without the memory map | answer | patient_auroc | +0.042 | -0.113 to +0.222 |
| New model without the memory map | all | froc_mean_all | -0.031 | -0.059 to -0.011 |
| New model without the memory map | all | froc_mean_lt20 | -0.021 | -0.050 to -0.001 |
| New model without the memory map | all | patient_auroc | -0.018 | -0.063 to +0.024 |

## Test (488 pairs)

**Is it back?** 22 pairs back, 34 not back

| Method | AUROC | Right yes | Right no |
|---|---|---|---|
| New model (map + practice) | 0.787 | 19 of 22 | 9 of 34 |
| New model without the memory map | 0.757 | 17 of 22 | 20 of 34 |

**Where? Recurrence group**, 49 pairs, 226 new tumours

| Method | FROC mean | FROC mean < 20 mm | Found | Local | Elsewhere | False alarms per pair |
|---|---|---|---|---|---|---|
| New model (map + practice) | 0.627 | 0.634 | 162 of 226 | 31 of 44 | 26 of 42 | 0.84 |
| New model without the memory map | 0.570 | 0.582 | 127 of 226 | 21 of 44 | 18 of 42 | 0.59 |

**All new tumours and the other groups**

| Method | Group | Pairs | FROC mean | FROC mean < 20 mm | Found | False alarms per pair | Pairs with a false alarm |
|---|---|---|---|---|---|---|---|
| New model (map + practice) | all | 488 | 0.742 | 0.744 | 1083 of 1345 | 0.94 | 195 |
| New model (map + practice) | both | 308 | 0.775 | 0.777 | 781 of 985 | 0.64 | 99 |
| New model (map + practice) | appears | 67 | 0.742 | 0.747 | 302 of 360 | 0.96 | 24 |
| New model (map + practice) | clean | 73 | – | – | 0 of 0 | 1.85 | 54 |
| New model (map + practice) | hcc | 65 | 0.714 | 0.758 | 65 of 94 | 0.34 | 16 |
| New model without the memory map | all | 488 | 0.702 | 0.709 | 927 of 1345 | 0.76 | 175 |
| New model without the memory map | both | 308 | 0.737 | 0.741 | 710 of 985 | 0.65 | 99 |
| New model without the memory map | appears | 67 | 0.661 | 0.671 | 217 of 360 | 0.73 | 22 |
| New model without the memory map | clean | 73 | – | – | 0 of 0 | 0.85 | 34 |
| New model without the memory map | hcc | 65 | 0.675 | 0.741 | 53 of 94 | 0.26 | 14 |

**Differences to New model (map + practice)** (95 % interval over patients)

| Method | Group | Measure | Difference | 95 % interval |
|---|---|---|---|---|
| New model without the memory map | recurrence | froc_mean_all | -0.058 | -0.105 to +0.001 |
| New model without the memory map | recurrence | froc_mean_lt20 | -0.052 | -0.103 to +0.013 |
| New model without the memory map | answer | patient_auroc | -0.031 | -0.126 to +0.075 |
| New model without the memory map | all | froc_mean_all | -0.040 | -0.062 to -0.011 |
| New model without the memory map | all | froc_mean_lt20 | -0.036 | -0.057 to -0.007 |
| New model without the memory map | all | patient_auroc | -0.037 | -0.063 to -0.012 |

