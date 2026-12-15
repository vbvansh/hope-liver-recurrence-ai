# Scorer results

Scorer 1.3 (2026-12-14) · cases 673 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 2358, FP_duplicate 5, TP 834, neutral 285, unverifiable 2425

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 1 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 10-19 | 262 | 0.515 | 0.626 | 0.721 | 0.737 | 0.756 | 0.756 | 0.756 | 0.695 |
| 20-29 | 194 | 0.768 | 0.856 | 0.881 | 0.881 | 0.881 | 0.881 | 0.887 | 0.862 |
| >=30 | 489 | 0.892 | 0.926 | 0.949 | 0.949 | 0.949 | 0.949 | 0.949 | 0.937 |
| <20 | 263 | 0.513 | 0.624 | 0.719 | 0.734 | 0.753 | 0.753 | 0.753 | 0.693 |
| all | 946 | 0.761 | 0.828 | 0.871 | 0.875 | 0.881 | 0.881 | 0.882 | 0.854 |

AP (all lesions): 0.816

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 1 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 10-19 | 262 | 0.519 | 0.637 | 0.737 | 0.756 | 0.756 | 0.756 | 0.756 | 0.702 |
| 20-29 | 194 | 0.773 | 0.866 | 0.881 | 0.881 | 0.881 | 0.887 | 0.887 | 0.865 |
| >=30 | 489 | 0.898 | 0.926 | 0.949 | 0.949 | 0.949 | 0.949 | 0.949 | 0.938 |
| <20 | 263 | 0.517 | 0.635 | 0.734 | 0.753 | 0.753 | 0.753 | 0.753 | 0.700 |
| all | 946 | 0.766 | 0.833 | 0.875 | 0.881 | 0.881 | 0.882 | 0.882 | 0.857 |

AP (all lesions): 0.819

Patient AUROC: 0.956 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.99509

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.951 (504 / 530) |
| Specificity (no-cancer patients not flagged) | 0.902 (129 / 143) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.995 (sensitivity + specificity - 1 = 0.865)
- best specificity while flagging >= 0.95 of cancer patients: 0.995 (sensitivity 0.951, specificity 0.902)

## Operating point: candidates with score >= 0.995351 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 761 / 946 |
| False positives (per case) | 113 (0.168) |
| Recall / precision / F1 | 0.804 / 0.871 / 0.836 |
| Recall, lesions < 20 mm (n = 263) | 0.574 |
| Dice: mean over cases with targets / pooled voxels | 0.750 / 0.845 |
| Dice: mean over found lesions | 0.790 |

Best-F1 threshold on this set: 0.995 (F1 0.836). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.693 | 0.620–0.756 |
| sens_lt20_at_0.5fp | 0.719 | 0.640–0.789 |
| sens_lt20_at_1fp | 0.734 | 0.660–0.802 |
| sens_lt20_at_2fp | 0.753 | 0.679–0.816 |
| froc_mean_all | 0.854 | 0.817–0.887 |
| ap_all | 0.816 | 0.776–0.852 |
| patient_auroc | 0.956 | 0.927–0.978 |
| patient_sensitivity | 0.951 | 0.933–0.969 |
| patient_specificity | 0.902 | 0.848–0.948 |
| recall_at_thr | 0.804 | 0.763–0.841 |
| precision_at_thr | 0.871 | 0.839–0.895 |
| f1_at_thr | 0.836 | 0.809–0.860 |
| dice_case_mean | 0.750 | 0.731–0.769 |
