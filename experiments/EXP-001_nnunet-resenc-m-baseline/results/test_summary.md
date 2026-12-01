# Scorer results

Scorer 1.2 (2026-11-30) · cases 170 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 568, FP_duplicate 1, TP 261, neutral 41, unverifiable 360

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.609 | 0.747 | 0.770 | 0.782 | 0.805 | 0.816 | 0.816 | 0.764 |
| 20-29 | 55 | 0.818 | 0.891 | 0.927 | 0.927 | 0.927 | 0.927 | 0.927 | 0.906 |
| >=30 | 154 | 0.870 | 0.896 | 0.896 | 0.896 | 0.903 | 0.903 | 0.903 | 0.895 |
| <20 | 87 | 0.609 | 0.747 | 0.770 | 0.782 | 0.805 | 0.816 | 0.816 | 0.764 |
| all | 296 | 0.784 | 0.851 | 0.865 | 0.868 | 0.878 | 0.882 | 0.882 | 0.859 |

AP (all lesions): 0.852

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.690 | 0.770 | 0.782 | 0.805 | 0.816 | 0.816 | 0.816 | 0.785 |
| 20-29 | 55 | 0.855 | 0.927 | 0.927 | 0.927 | 0.927 | 0.927 | 0.927 | 0.917 |
| >=30 | 154 | 0.890 | 0.896 | 0.896 | 0.903 | 0.903 | 0.903 | 0.903 | 0.899 |
| <20 | 87 | 0.690 | 0.770 | 0.782 | 0.805 | 0.816 | 0.816 | 0.816 | 0.785 |
| all | 296 | 0.824 | 0.865 | 0.868 | 0.878 | 0.882 | 0.882 | 0.882 | 0.869 |

AP (all lesions): 0.856

Patient AUROC: 0.968 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.998569

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.933 (125 / 134) |
| Specificity (no-cancer patients not flagged) | 0.917 (33 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.998 (sensitivity + specificity - 1 = 0.879)
- best specificity while flagging >= 0.95 of cancer patients: 0.998 (sensitivity 0.955, specificity 0.917)

## Operating point: candidates with score >= 0.987502 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 241 / 296 |
| False positives (per case) | 23 (0.135) |
| Recall / precision / F1 | 0.814 / 0.913 / 0.861 |
| Recall, lesions < 20 mm (n = 87) | 0.667 |
| Dice: mean over cases with targets / pooled voxels | 0.773 / 0.843 |
| Dice: mean over found lesions | 0.780 |

Best-F1 threshold on this set: 0.957 (F1 0.865). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.764 | 0.648–0.876 |
| sens_lt20_at_0.5fp | 0.770 | 0.638–0.892 |
| sens_lt20_at_1fp | 0.782 | 0.655–0.899 |
| sens_lt20_at_2fp | 0.805 | 0.695–0.907 |
| froc_mean_all | 0.859 | 0.796–0.920 |
| ap_all | 0.852 | 0.791–0.912 |
| patient_auroc | 0.968 | 0.925–0.997 |
| patient_sensitivity | 0.933 | 0.889–0.970 |
| patient_specificity | 0.917 | 0.818–1.000 |
| recall_at_thr | 0.814 | 0.738–0.887 |
| precision_at_thr | 0.913 | 0.869–0.949 |
| f1_at_thr | 0.861 | 0.816–0.901 |
| dice_case_mean | 0.773 | 0.745–0.802 |
