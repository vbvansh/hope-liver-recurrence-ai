# EXP-014 part A: early tumours (look-back), 797 pairs (0 failed)

## 1. Were the new tumours (< 20 mm) already visible one scan earlier?

| Patients | New tumours (patients) | Already dark at that place | 95 % interval | Luck (healthy places) | Median days between the scans |
|---|---|---|---|---|---|
| validation | 493 (57) | **121 (25 %)** | 19 to 31 % | 5 % | 97 |
| ... < 10 mm | 297 (52) | **77 (26 %)** | 19 to 34 % | 5 % | 101 |
| ... 10-19 mm | 196 (43) | **44 (22 %)** | 15 to 31 % | 5 % | 96 |
| ... liver cancer (HCC) | 99 (12) | **36 (36 %)** | 22 to 53 % | 5 % | 101 |
| ... other cancers | 394 (45) | **85 (22 %)** | 17 to 29 % | 5 % | 95 |
| ... scans at most 100 days apart | 251 (35) | **56 (22 %)** | 16 to 31 % | 5 % | 61 |
| ... more than 100 days | 242 (37) | **65 (27 %)** | 19 to 37 % | 5 % | 276 |
| test | 848 (97) | **263 (31 %)** | 24 to 41 % | 5 % | 100 |
| ... < 10 mm | 495 (83) | **172 (35 %)** | 26 to 46 % | 5 % | 116 |
| ... 10-19 mm | 353 (74) | **91 (26 %)** | 18 to 34 % | 5 % | 98 |
| ... liver cancer (HCC) | 69 (12) | **22 (32 %)** | 21 to 66 % | 5 % | 61 |
| ... other cancers | 779 (85) | **241 (31 %)** | 23 to 41 % | 5 % | 100 |
| ... scans at most 100 days apart | 442 (53) | **140 (32 %)** | 22 to 46 % | 5 % | 71 |
| ... more than 100 days | 406 (62) | **123 (30 %)** | 20 to 43 % | 5 % | 239 |

## 2. Did model B mark them one scan early?

| Patients | New tumours whose earlier scan model B had scored | Marked early at its pass mark | 95 % interval | Marked early at 0.5 | 95 % interval | Luck at 0.5 | Median days gained |
|---|---|---|---|---|---|---|---|
| validation | 319 (30) | 4 (1 %) | 0 to 3 % | 12 (4 %) | 2 to 7 % | 1 % | 98 |
| ... < 20 mm | 286 (29) | 4 (1 %) | 0 to 3 % | 11 (4 %) | 1 to 7 % |  | 99 |
| ... already dark there | 77 (24) | 2 (3 %) | 0 to 7 % | 7 (9 %) | 4 to 15 % |  | 124 |
| test | 599 (74) | 27 (5 %) | 2 to 7 % | 38 (6 %) | 4 to 9 % | 2 % | 146 |
| ... < 20 mm | 517 (64) | 18 (3 %) | 2 to 6 % | 27 (5 %) | 3 to 8 % |  | 116 |
| ... already dark there | 145 (36) | 8 (6 %) | 3 to 9 % | 15 (10 %) | 6 to 15 % |  | 116 |

## 3. Do model B's alarms on places without an outline become a tumour?

| Patients | Marks | Number (patients) | A new tumour is outlined there at the next scan | 95 % interval | Luck (random places) |
|---|---|---|---|---|---|
| validation | at or above the pass mark | 102 (23) | 4 (4 %) | 0 to 11 % | 0.8 % |
| validation | 0.5 up to the pass mark | 151 (28) | 8 (5 %) | 2 to 10 % | 0.9 % |
| validation | 0.05 to 0.5 | 109 (30) | 2 (2 %) | 0 to 5 % | 0.7 % |
| test | at or above the pass mark | 201 (66) | 29 (14 %) | 8 to 23 % | 3.2 % |
| test | 0.5 up to the pass mark | 322 (77) | 12 (4 %) | 2 to 6 % | 1.4 % |
| test | 0.05 to 0.5 | 263 (78) | 14 (5 %) | 3 to 9 % | 1.5 % |

Rule 1 for part B (written before this measurement): test patients, share already dark, lower end of the interval above 10 %: **met** (24 %).

"Dark" is not proof of a tumour: rule 2 is the blinded picture check (`reading.py`).
