# Scorer results

Scorer 1.2 (2026-11-30) · cases 673 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 1902, FP_duplicate 4, TP 986, neutral 109, unverifiable 1877

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 1 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 10-19 | 307 | 0.463 | 0.635 | 0.726 | 0.752 | 0.756 | 0.769 | 0.772 | 0.696 |
| 20-29 | 212 | 0.745 | 0.854 | 0.887 | 0.892 | 0.896 | 0.896 | 0.896 | 0.867 |
| >=30 | 588 | 0.896 | 0.937 | 0.949 | 0.949 | 0.949 | 0.951 | 0.951 | 0.940 |
| <20 | 308 | 0.461 | 0.633 | 0.724 | 0.750 | 0.753 | 0.766 | 0.769 | 0.694 |
| all | 1108 | 0.746 | 0.837 | 0.875 | 0.883 | 0.884 | 0.889 | 0.890 | 0.858 |

AP (all lesions): 0.840

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 1 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 10-19 | 307 | 0.463 | 0.648 | 0.736 | 0.756 | 0.769 | 0.772 | 0.772 | 0.702 |
| 20-29 | 212 | 0.745 | 0.854 | 0.892 | 0.896 | 0.896 | 0.896 | 0.896 | 0.868 |
| >=30 | 588 | 0.896 | 0.939 | 0.949 | 0.949 | 0.951 | 0.951 | 0.951 | 0.941 |
| <20 | 308 | 0.461 | 0.646 | 0.734 | 0.753 | 0.766 | 0.769 | 0.769 | 0.700 |
| all | 1108 | 0.746 | 0.841 | 0.878 | 0.884 | 0.889 | 0.890 | 0.890 | 0.860 |

AP (all lesions): 0.843

Patient AUROC: 0.966 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.999119

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.951 (504 / 530) |
| Specificity (no-cancer patients not flagged) | 0.895 (128 / 143) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.997 (sensitivity + specificity - 1 = 0.856)
- best specificity while flagging >= 0.95 of cancer patients: 0.999 (sensitivity 0.951, specificity 0.895)

## Operating point: candidates with score >= 0.983395 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 927 / 1108 |
| False positives (per case) | 166 (0.247) |
| Recall / precision / F1 | 0.837 / 0.848 / 0.842 |
| Recall, lesions < 20 mm (n = 308) | 0.633 |
| Dice: mean over cases with targets / pooled voxels | 0.773 / 0.880 |
| Dice: mean over found lesions | 0.786 |

Best-F1 threshold on this set: 0.983 (F1 0.842). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.694 | 0.643–0.740 |
| sens_lt20_at_0.5fp | 0.724 | 0.668–0.772 |
| sens_lt20_at_1fp | 0.750 | 0.698–0.793 |
| sens_lt20_at_2fp | 0.753 | 0.705–0.802 |
| froc_mean_all | 0.858 | 0.829–0.883 |
| ap_all | 0.840 | 0.812–0.868 |
| patient_auroc | 0.966 | 0.944–0.982 |
| patient_sensitivity | 0.951 | 0.932–0.968 |
| patient_specificity | 0.895 | 0.841–0.940 |
| recall_at_thr | 0.837 | 0.804–0.868 |
| precision_at_thr | 0.848 | 0.817–0.874 |
| f1_at_thr | 0.842 | 0.821–0.863 |
| dice_case_mean | 0.773 | 0.757–0.788 |
