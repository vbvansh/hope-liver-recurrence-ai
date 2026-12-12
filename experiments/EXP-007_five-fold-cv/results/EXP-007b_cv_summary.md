# Scorer results

Scorer 1.2 (2026-11-30) · cases 673 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 2361, FP_duplicate 5, TP 981, neutral 116, unverifiable 2444

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 1 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 10-19 | 307 | 0.463 | 0.590 | 0.713 | 0.743 | 0.769 | 0.769 | 0.769 | 0.688 |
| 20-29 | 212 | 0.736 | 0.835 | 0.877 | 0.877 | 0.877 | 0.877 | 0.882 | 0.852 |
| >=30 | 588 | 0.895 | 0.927 | 0.949 | 0.949 | 0.949 | 0.949 | 0.949 | 0.938 |
| <20 | 308 | 0.461 | 0.588 | 0.711 | 0.740 | 0.766 | 0.766 | 0.766 | 0.686 |
| all | 1108 | 0.744 | 0.815 | 0.869 | 0.877 | 0.884 | 0.884 | 0.885 | 0.851 |

AP (all lesions): 0.828

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 1 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 10-19 | 307 | 0.469 | 0.606 | 0.743 | 0.769 | 0.769 | 0.769 | 0.769 | 0.699 |
| 20-29 | 212 | 0.741 | 0.844 | 0.877 | 0.877 | 0.877 | 0.882 | 0.882 | 0.854 |
| >=30 | 588 | 0.896 | 0.929 | 0.949 | 0.949 | 0.949 | 0.949 | 0.949 | 0.939 |
| <20 | 308 | 0.468 | 0.604 | 0.740 | 0.766 | 0.766 | 0.766 | 0.766 | 0.697 |
| all | 1108 | 0.747 | 0.822 | 0.877 | 0.884 | 0.884 | 0.885 | 0.885 | 0.855 |

AP (all lesions): 0.831

Patient AUROC: 0.956 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.99509

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.951 (504 / 530) |
| Specificity (no-cancer patients not flagged) | 0.902 (129 / 143) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.995 (sensitivity + specificity - 1 = 0.865)
- best specificity while flagging >= 0.95 of cancer patients: 0.995 (sensitivity 0.951, specificity 0.902)

## Operating point: candidates with score >= 0.968552 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 941 / 1108 |
| False positives (per case) | 210 (0.312) |
| Recall / precision / F1 | 0.849 / 0.818 / 0.833 |
| Recall, lesions < 20 mm (n = 308) | 0.666 |
| Dice: mean over cases with targets / pooled voxels | 0.771 / 0.881 |
| Dice: mean over found lesions | 0.786 |

Best-F1 threshold on this set: 0.969 (F1 0.833). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.686 | 0.620–0.744 |
| sens_lt20_at_0.5fp | 0.711 | 0.640–0.778 |
| sens_lt20_at_1fp | 0.740 | 0.676–0.801 |
| sens_lt20_at_2fp | 0.766 | 0.704–0.821 |
| froc_mean_all | 0.851 | 0.817–0.881 |
| ap_all | 0.828 | 0.791–0.858 |
| patient_auroc | 0.956 | 0.927–0.978 |
| patient_sensitivity | 0.951 | 0.933–0.969 |
| patient_specificity | 0.902 | 0.848–0.948 |
| recall_at_thr | 0.849 | 0.818–0.878 |
| precision_at_thr | 0.818 | 0.790–0.841 |
| f1_at_thr | 0.833 | 0.811–0.853 |
| dice_case_mean | 0.771 | 0.755–0.787 |
