# Scorer results

Scorer 1.3 (2026-12-14) · cases 29 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 1139, FP_duplicate 1, TP 54, neutral 3

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 67 | 0.075 | 0.090 | 0.104 | 0.179 | 0.194 | 0.194 | 0.209 | 0.149 |
| 10-19 | 39 | 0.205 | 0.231 | 0.231 | 0.308 | 0.308 | 0.308 | 0.308 | 0.271 |
| 20-29 | 18 | 0.444 | 0.500 | 0.611 | 0.611 | 0.611 | 0.611 | 0.611 | 0.571 |
| >=30 | 23 | 0.391 | 0.565 | 0.652 | 0.739 | 0.739 | 0.739 | 0.739 | 0.652 |
| <20 | 106 | 0.123 | 0.142 | 0.151 | 0.226 | 0.236 | 0.236 | 0.245 | 0.194 |
| all | 147 | 0.204 | 0.252 | 0.286 | 0.354 | 0.361 | 0.361 | 0.367 | 0.312 |

AP (all lesions): 0.308

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 67 | 0.075 | 0.090 | 0.104 | 0.179 | 0.194 | 0.194 | 0.209 | 0.149 |
| 10-19 | 39 | 0.205 | 0.231 | 0.231 | 0.308 | 0.308 | 0.308 | 0.308 | 0.271 |
| 20-29 | 18 | 0.444 | 0.500 | 0.611 | 0.611 | 0.611 | 0.611 | 0.611 | 0.571 |
| >=30 | 23 | 0.391 | 0.565 | 0.652 | 0.739 | 0.739 | 0.739 | 0.739 | 0.652 |
| <20 | 106 | 0.123 | 0.142 | 0.151 | 0.226 | 0.236 | 0.236 | 0.245 | 0.194 |
| all | 147 | 0.204 | 0.252 | 0.286 | 0.354 | 0.361 | 0.361 | 0.367 | 0.312 |

AP (all lesions): 0.308

Patient AUROC: — (one class only) (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.993561

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.828 (24 / 29) |
| Specificity (no-cancer patients not flagged) | — (0 / 0) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: — (sensitivity + specificity - 1 = —)
- best specificity while flagging >= 0.95 of cancer patients: —

## Operating point: candidates with score >= 0.992551 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 45 / 147 |
| False positives (per case) | 17 (0.586) |
| Recall / precision / F1 | 0.306 / 0.726 / 0.431 |
| Recall, lesions < 20 mm (n = 106) | 0.170 |
| Dice: mean over cases with targets / pooled voxels | 0.533 / 0.500 |
| Dice: mean over found lesions | 0.781 |

Best-F1 threshold on this set: 0.960 (F1 0.460). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.194 | 0.103–0.387 |
| sens_lt20_at_0.5fp | 0.151 | 0.075–0.351 |
| sens_lt20_at_1fp | 0.226 | 0.119–0.438 |
| sens_lt20_at_2fp | 0.236 | 0.135–0.453 |
| froc_mean_all | 0.312 | 0.195–0.535 |
| ap_all | 0.308 | 0.187–0.534 |
| patient_auroc | — | — |
| patient_sensitivity | 0.828 | 0.655–0.966 |
| patient_specificity | — | — |
| recall_at_thr | 0.306 | 0.187–0.533 |
| precision_at_thr | 0.726 | 0.619–0.843 |
| f1_at_thr | 0.431 | 0.302–0.615 |
| dice_case_mean | 0.533 | 0.419–0.639 |
