# Scorer results

Scorer 1.3 (2026-12-14) · cases 673 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 1900, FP_duplicate 4, TP 844, neutral 268, unverifiable 1862

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 1 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 10-19 | 262 | 0.511 | 0.691 | 0.740 | 0.763 | 0.767 | 0.779 | 0.782 | 0.719 |
| 20-29 | 194 | 0.778 | 0.871 | 0.897 | 0.902 | 0.902 | 0.902 | 0.902 | 0.879 |
| >=30 | 489 | 0.896 | 0.939 | 0.949 | 0.949 | 0.949 | 0.949 | 0.949 | 0.940 |
| <20 | 263 | 0.510 | 0.688 | 0.738 | 0.760 | 0.764 | 0.776 | 0.779 | 0.716 |
| all | 946 | 0.764 | 0.855 | 0.879 | 0.887 | 0.888 | 0.891 | 0.892 | 0.865 |

AP (all lesions): 0.841

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 1 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 10-19 | 262 | 0.511 | 0.698 | 0.752 | 0.767 | 0.779 | 0.782 | 0.782 | 0.725 |
| 20-29 | 194 | 0.778 | 0.876 | 0.902 | 0.902 | 0.902 | 0.902 | 0.902 | 0.881 |
| >=30 | 489 | 0.896 | 0.941 | 0.949 | 0.949 | 0.949 | 0.949 | 0.949 | 0.940 |
| <20 | 263 | 0.510 | 0.696 | 0.749 | 0.764 | 0.776 | 0.779 | 0.779 | 0.722 |
| all | 946 | 0.764 | 0.859 | 0.884 | 0.888 | 0.891 | 0.892 | 0.892 | 0.867 |

AP (all lesions): 0.844

Patient AUROC: 0.966 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.999119

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.951 (504 / 530) |
| Specificity (no-cancer patients not flagged) | 0.895 (128 / 143) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.997 (sensitivity + specificity - 1 = 0.856)
- best specificity while flagging >= 0.95 of cancer patients: 0.999 (sensitivity 0.951, specificity 0.895)

## Operating point: candidates with score >= 0.993339 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 785 / 946 |
| False positives (per case) | 131 (0.195) |
| Recall / precision / F1 | 0.830 / 0.857 / 0.843 |
| Recall, lesions < 20 mm (n = 263) | 0.635 |
| Dice: mean over cases with targets / pooled voxels | 0.757 / 0.843 |
| Dice: mean over found lesions | 0.780 |

Best-F1 threshold on this set: 0.993 (F1 0.843). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.716 | 0.661–0.768 |
| sens_lt20_at_0.5fp | 0.738 | 0.672–0.789 |
| sens_lt20_at_1fp | 0.760 | 0.705–0.808 |
| sens_lt20_at_2fp | 0.764 | 0.711–0.812 |
| froc_mean_all | 0.865 | 0.835–0.893 |
| ap_all | 0.841 | 0.810–0.870 |
| patient_auroc | 0.966 | 0.944–0.982 |
| patient_sensitivity | 0.951 | 0.932–0.968 |
| patient_specificity | 0.895 | 0.841–0.940 |
| recall_at_thr | 0.830 | 0.793–0.865 |
| precision_at_thr | 0.857 | 0.826–0.883 |
| f1_at_thr | 0.843 | 0.820–0.866 |
| dice_case_mean | 0.757 | 0.740–0.773 |
