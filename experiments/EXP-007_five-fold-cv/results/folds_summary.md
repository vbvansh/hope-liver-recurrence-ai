# EXP-007 cross-validation folds (counts only)

673 patients (official train + validation; test never included), 5 folds by patient, stratified like the official split (seed 0). Fold k = validation group k; fold 0 = official split, unchanged.

| Fold | Patients (validation) | Training patients | MCT-LTDiag | PLC-CECT | Tumour types | Lesions (classes 1-2) | Lesions < 20 mm |
|---|---|---|---|---|---|---|---|
| 1 | 135 | 538 | 83 | 52 | BCLM 18, CHCC 13, CN 13, CRLM 17, HCC 31, HH 16, ICC 27 | 226 | 62 |
| 2 | 135 | 538 | 82 | 53 | BCLM 18, CHCC 14, CN 13, CRLM 17, HCC 31, HH 15, ICC 27 | 212 | 54 |
| 3 | 135 | 538 | 82 | 53 | BCLM 18, CHCC 13, CN 14, CRLM 16, HCC 32, HH 15, ICC 27 | 215 | 55 |
| 4 | 134 | 539 | 82 | 52 | BCLM 18, CHCC 13, CN 13, CRLM 16, HCC 32, HH 15, ICC 27 | 243 | 81 |
| 5 | 134 | 539 | 82 | 52 | BCLM 18, CHCC 13, CN 13, CRLM 16, HCC 31, HH 16, ICC 27 | 212 | 56 |
| all | 673 | | | | | 1108 | 308 |
