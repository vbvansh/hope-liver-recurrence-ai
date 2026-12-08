# EXP-004 error study (validation, 127 lesions in 85 patients; pass marks from validation: EXP-001 0.9875, EXP-002 0.9672, EXP-003 0.9926)

## By lesion size

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| 20-29 mm | 20 | 4 (20 %) | 3 (15 %) | 4 (20 %) | 2 |
| < 20 mm | 30 | 9 (30 %) | 9 (30 %) | 13 (43 %) | 7 |
| >= 30 mm | 77 | 7 (9 %) | 7 (9 %) | 8 (10 %) | 5 |

## By dataset

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| MCT-LTDiag | 98 | 16 (16 %) | 16 (16 %) | 21 (21 %) | 11 |
| PLC-CECT | 29 | 4 (14 %) | 3 (10 %) | 4 (14 %) | 3 |

## By diagnosis

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| BCLM | 41 | 7 (17 %) | 8 (20 %) | 11 (27 %) | 5 |
| CHCC | 9 | 1 (11 %) | 1 (11 %) | 1 (11 %) | 1 |
| CRLM | 17 | 1 (6 %) | 2 (12 %) | 2 (12 %) | 1 |
| HCC | 21 | 3 (14 %) | 2 (10 %) | 4 (19 %) | 2 |
| HH | 18 | 5 (28 %) | 3 (17 %) | 5 (28 %) | 3 |
| ICC | 21 | 3 (14 %) | 3 (14 %) | 2 (10 %) | 2 |

## By class

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| haemangioma | 18 | 5 (28 %) | 3 (17 %) | 5 (28 %) | 3 |
| malignant | 109 | 15 (14 %) | 16 (15 %) | 20 (18 %) | 11 |

## By position (edge of the liver)

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| < 50 % inside the automatic liver | 9 | 4 (44 %) | 4 (44 %) | 3 (33 %) | 3 |
| >= 50 % inside | 118 | 16 (14 %) | 15 (13 %) | 22 (19 %) | 11 |

## By phase alignment of the case

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| aligned | 120 | 19 (16 %) | 19 (16 %) | 23 (19 %) | 14 |
| flagged (liver Dice < 0.9) | 7 | 1 (14 %) | 0 (0 %) | 2 (29 %) | 0 |

## By visibility on PVP (|lesion - liver| HU)

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| high (>= 50 HU) | 5 | 0 (0 %) | 0 (0 %) | 0 (0 %) | 0 |
| low (< 20 HU) | 75 | 14 (19 %) | 12 (16 %) | 19 (25 %) | 9 |
| medium (20-50 HU) | 46 | 5 (11 %) | 6 (13 %) | 5 (11 %) | 4 |
| unknown | 1 | 1 (100 %) | 1 (100 %) | 1 (100 %) | 1 |

## Small lesions (< 20 mm) in detail

### Small lesions by dataset

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| MCT-LTDiag | 29 | 8 (28 %) | 8 (28 %) | 12 (41 %) | 6 |
| PLC-CECT | 1 | 1 (100 %) | 1 (100 %) | 1 (100 %) | 1 |

### Small lesions by class

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| haemangioma | 4 | 3 (75 %) | 2 (50 %) | 3 (75 %) | 2 |
| malignant | 26 | 6 (23 %) | 7 (27 %) | 10 (38 %) | 5 |

### Small lesions by visibility_pvp

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| low (< 20 HU) | 22 | 7 (32 %) | 7 (32 %) | 11 (50 %) | 5 |
| medium (20-50 HU) | 8 | 2 (25 %) | 2 (25 %) | 2 (25 %) | 2 |

### Small lesions by registration

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| aligned | 29 | 9 (31 %) | 9 (31 %) | 13 (45 %) | 7 |
| flagged (liver Dice < 0.9) | 1 | 0 (0 %) | 0 (0 %) | 0 (0 %) | 0 |

### Small lesions by edge

| Group | Lesions | Missed by EXP-001 | Missed by EXP-002 | Missed by EXP-003 | Missed by all |
|---|---|---|---|---|---|
| < 50 % inside the automatic liver | 1 | 1 (100 %) | 1 (100 %) | 1 (100 %) | 1 |
| >= 50 % inside | 29 | 8 (28 %) | 8 (28 %) | 12 (41 %) | 6 |


## False alarms at the pass mark

| Kind | EXP-001 | EXP-002 | EXP-003 |
|---|---|---|---|
| inside the liver, other | 10 | 3 | 5 |
| next to a real lesion (<= 5 mm) | 3 | 6 | 0 |
| outside the automatic liver (< 50 %) | 1 | 2 | 2 |
| total | 14 | 11 | 7 |
