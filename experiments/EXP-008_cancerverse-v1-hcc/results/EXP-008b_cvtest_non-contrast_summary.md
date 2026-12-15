# Scorer results

Scorer 1.3 (2026-12-14) · cases 11 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 456, TP 13, neutral 2

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 1 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 10-19 | 6 | 0.667 | 0.667 | 0.833 | 0.833 | 0.833 | 0.833 | 0.833 | 0.786 |
| 20-29 | 6 | 0.667 | 0.833 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.929 |
| >=30 | 3 | 0.667 | 0.667 | 0.667 | 0.667 | 0.667 | 0.667 | 0.667 | 0.667 |
| <20 | 7 | 0.571 | 0.571 | 0.714 | 0.714 | 0.714 | 0.714 | 0.714 | 0.673 |
| all | 16 | 0.625 | 0.688 | 0.812 | 0.812 | 0.812 | 0.812 | 0.812 | 0.768 |

AP (all lesions): 0.779

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 1 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 10-19 | 6 | 0.667 | 0.667 | 0.833 | 0.833 | 0.833 | 0.833 | 0.833 | 0.786 |
| 20-29 | 6 | 0.667 | 0.833 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.929 |
| >=30 | 3 | 0.667 | 0.667 | 0.667 | 0.667 | 0.667 | 0.667 | 0.667 | 0.667 |
| <20 | 7 | 0.571 | 0.571 | 0.714 | 0.714 | 0.714 | 0.714 | 0.714 | 0.673 |
| all | 16 | 0.625 | 0.688 | 0.812 | 0.812 | 0.812 | 0.812 | 0.812 | 0.768 |

AP (all lesions): 0.779

Patient AUROC: — (one class only) (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.993561

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.636 (7 / 11) |
| Specificity (no-cancer patients not flagged) | — (0 / 0) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: — (sensitivity + specificity - 1 = —)
- best specificity while flagging >= 0.95 of cancer patients: —

## Operating point: candidates with score >= 0.992551 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 10 / 16 |
| False positives (per case) | 1 (0.091) |
| Recall / precision / F1 | 0.625 / 0.909 / 0.741 |
| Recall, lesions < 20 mm (n = 7) | 0.571 |
| Dice: mean over cases with targets / pooled voxels | 0.530 / 0.475 |
| Dice: mean over found lesions | 0.794 |

Best-F1 threshold on this set: 0.983 (F1 0.812). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.673 | 0.200–1.000 |
| sens_lt20_at_0.5fp | 0.714 | 0.200–1.000 |
| sens_lt20_at_1fp | 0.714 | 0.200–1.000 |
| sens_lt20_at_2fp | 0.714 | 0.200–1.000 |
| froc_mean_all | 0.768 | 0.512–0.948 |
| ap_all | 0.779 | 0.500–0.955 |
| patient_auroc | — | — |
| patient_sensitivity | 0.636 | 0.364–0.909 |
| patient_specificity | — | — |
| recall_at_thr | 0.625 | 0.400–0.818 |
| precision_at_thr | 0.909 | 0.666–1.000 |
| f1_at_thr | 0.741 | 0.500–0.889 |
| dice_case_mean | 0.530 | 0.310–0.733 |
