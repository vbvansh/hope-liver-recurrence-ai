# Scorer results

Scorer 1.3 (2026-12-14) · cases 11 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 414, TP 7

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 1 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 10-19 | 6 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 20-29 | 6 | 0.167 | 0.333 | 0.500 | 0.500 | 0.500 | 0.500 | 0.667 | 0.452 |
| >=30 | 3 | 0.667 | 0.667 | 0.667 | 0.667 | 0.667 | 0.667 | 0.667 | 0.667 |
| <20 | 7 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| all | 16 | 0.188 | 0.250 | 0.312 | 0.312 | 0.312 | 0.312 | 0.375 | 0.295 |

AP (all lesions): 0.266

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 1 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 10-19 | 6 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 20-29 | 6 | 0.167 | 0.333 | 0.500 | 0.500 | 0.500 | 0.500 | 0.667 | 0.452 |
| >=30 | 3 | 0.667 | 0.667 | 0.667 | 0.667 | 0.667 | 0.667 | 0.667 | 0.667 |
| <20 | 7 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| all | 16 | 0.188 | 0.250 | 0.312 | 0.312 | 0.312 | 0.312 | 0.375 | 0.295 |

AP (all lesions): 0.266

Patient AUROC: — (one class only) (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.995672

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.364 (4 / 11) |
| Specificity (no-cancer patients not flagged) | — (0 / 0) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: — (sensitivity + specificity - 1 = —)
- best specificity while flagging >= 0.95 of cancer patients: —

## Operating point: candidates with score >= 0.996715 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 3 / 16 |
| False positives (per case) | 1 (0.091) |
| Recall / precision / F1 | 0.188 / 0.750 / 0.300 |
| Recall, lesions < 20 mm (n = 7) | 0.000 |
| Dice: mean over cases with targets / pooled voxels | 0.262 / 0.477 |
| Dice: mean over found lesions | 0.732 |

Best-F1 threshold on this set: 0.948 (F1 0.385). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.000 | 0.000–0.000 |
| sens_lt20_at_0.5fp | 0.000 | 0.000–0.000 |
| sens_lt20_at_1fp | 0.000 | 0.000–0.000 |
| sens_lt20_at_2fp | 0.000 | 0.000–0.000 |
| froc_mean_all | 0.295 | 0.100–0.543 |
| ap_all | 0.266 | 0.073–0.520 |
| patient_auroc | — | — |
| patient_sensitivity | 0.364 | 0.091–0.636 |
| patient_specificity | — | — |
| recall_at_thr | 0.188 | 0.000–0.500 |
| precision_at_thr | 0.750 | 0.241–1.000 |
| f1_at_thr | 0.300 | 0.000–0.616 |
| dice_case_mean | 0.262 | 0.053–0.519 |
