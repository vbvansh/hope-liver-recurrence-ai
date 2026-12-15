# EXP-004 error study (validation, 127 lesions in 85 patients; pass marks from validation: EXP-001 0.9934, EXP-002 0.9903, EXP-003 0.996)

## By lesion size

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| 20-29 mm | 20 | 4 (20 %) | 3 (15 %) | 5 (25 %) | 2 |
| < 20 mm | 30 | 11 (37 %) | 12 (40 %) | 14 (47 %) | 10 |
| >= 30 mm | 77 | 20 (26 %) | 20 (26 %) | 20 (26 %) | 18 |

## By dataset

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| MCT-LTDiag | 98 | 30 (31 %) | 32 (33 %) | 35 (36 %) | 27 |
| PLC-CECT | 29 | 5 (17 %) | 3 (10 %) | 4 (14 %) | 3 |

## By diagnosis

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| BCLM | 41 | 8 (20 %) | 9 (22 %) | 12 (29 %) | 6 |
| CHCC | 9 | 1 (11 %) | 1 (11 %) | 1 (11 %) | 1 |
| CRLM | 17 | 1 (6 %) | 2 (12 %) | 2 (12 %) | 1 |
| HCC | 21 | 4 (19 %) | 2 (10 %) | 4 (19 %) | 2 |
| HH | 18 | 18 (100 %) | 18 (100 %) | 18 (100 %) | 18 |
| ICC | 21 | 3 (14 %) | 3 (14 %) | 2 (10 %) | 2 |

## By class

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| haemangioma | 18 | 18 (100 %) | 18 (100 %) | 18 (100 %) | 18 |
| malignant | 109 | 17 (16 %) | 17 (16 %) | 21 (19 %) | 12 |

## By position (edge of the liver)

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| < 50 % inside the automatic liver | 9 | 5 (56 %) | 5 (56 %) | 4 (44 %) | 4 |
| >= 50 % inside | 118 | 30 (25 %) | 30 (25 %) | 35 (30 %) | 26 |

## By phase alignment of the case

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| aligned | 120 | 34 (28 %) | 34 (28 %) | 37 (31 %) | 30 |
| flagged (liver Dice < 0.9) | 7 | 1 (14 %) | 1 (14 %) | 2 (29 %) | 0 |

## By visibility on PVP (|lesion - liver| HU)

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| high (>= 50 HU) | 5 | 2 (40 %) | 2 (40 %) | 2 (40 %) | 2 |
| low (< 20 HU) | 75 | 20 (27 %) | 18 (24 %) | 24 (32 %) | 16 |
| medium (20-50 HU) | 46 | 12 (26 %) | 14 (30 %) | 12 (26 %) | 11 |
| unknown | 1 | 1 (100 %) | 1 (100 %) | 1 (100 %) | 1 |

## Small lesions (< 20 mm) in detail

### Small lesions by dataset

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| MCT-LTDiag | 29 | 10 (34 %) | 11 (38 %) | 13 (45 %) | 9 |
| PLC-CECT | 1 | 1 (100 %) | 1 (100 %) | 1 (100 %) | 1 |

### Small lesions by class

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| haemangioma | 4 | 4 (100 %) | 4 (100 %) | 4 (100 %) | 4 |
| malignant | 26 | 7 (27 %) | 8 (31 %) | 10 (38 %) | 6 |

### Small lesions by visibility_pvp

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| low (< 20 HU) | 22 | 8 (36 %) | 8 (36 %) | 11 (50 %) | 7 |
| medium (20-50 HU) | 8 | 3 (38 %) | 4 (50 %) | 3 (38 %) | 3 |

### Small lesions by registration

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| aligned | 29 | 11 (38 %) | 11 (38 %) | 14 (48 %) | 10 |
| flagged (liver Dice < 0.9) | 1 | 0 (0 %) | 1 (100 %) | 0 (0 %) | 0 |

### Small lesions by edge

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| < 50 % inside the automatic liver | 1 | 1 (100 %) | 1 (100 %) | 1 (100 %) | 1 |
| >= 50 % inside | 29 | 10 (34 %) | 11 (38 %) | 13 (45 %) | 9 |


## False alarms at the pass mark

| Kind | EXP-001 | EXP-002 | EXP-003 |
|---|---|---|---|
| inside the liver, other | 8 | 2 | 4 |
| next to a real lesion (<= 5 mm) | 2 | 5 | 0 |
| outside the automatic liver (< 50 %) | 1 | 2 | 1 |
| total | 11 | 9 | 5 |
