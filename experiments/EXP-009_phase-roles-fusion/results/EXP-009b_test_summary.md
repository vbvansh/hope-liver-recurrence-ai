# Scorer results

Scorer 1.3 (2026-12-14) · cases 170 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 567, FP_duplicate 1, TP 225, neutral 82, unverifiable 356

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.564 | 0.679 | 0.705 | 0.769 | 0.782 | 0.795 | 0.795 | 0.727 |
| 20-29 | 50 | 0.800 | 0.920 | 0.920 | 0.940 | 0.940 | 0.940 | 0.940 | 0.914 |
| >=30 | 129 | 0.876 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.896 |
| <20 | 78 | 0.564 | 0.679 | 0.705 | 0.769 | 0.782 | 0.795 | 0.795 | 0.727 |
| all | 257 | 0.767 | 0.837 | 0.844 | 0.868 | 0.872 | 0.875 | 0.875 | 0.848 |

AP (all lesions): 0.838

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.603 | 0.692 | 0.769 | 0.782 | 0.795 | 0.795 | 0.795 | 0.747 |
| 20-29 | 50 | 0.820 | 0.920 | 0.940 | 0.940 | 0.940 | 0.940 | 0.940 | 0.920 |
| >=30 | 129 | 0.884 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.897 |
| <20 | 78 | 0.603 | 0.692 | 0.769 | 0.782 | 0.795 | 0.795 | 0.795 | 0.747 |
| all | 257 | 0.786 | 0.840 | 0.868 | 0.872 | 0.875 | 0.875 | 0.875 | 0.856 |

AP (all lesions): 0.845

Patient AUROC: 0.980 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.999355

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.910 (122 / 134) |
| Specificity (no-cancer patients not flagged) | 0.917 (33 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.997 (sensitivity + specificity - 1 = 0.887)
- best specificity while flagging >= 0.95 of cancer patients: 0.998 (sensitivity 0.955, specificity 0.917)

## Operating point: candidates with score >= 0.989982 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 201 / 257 |
| False positives (per case) | 24 (0.141) |
| Recall / precision / F1 | 0.782 / 0.893 / 0.834 |
| Recall, lesions < 20 mm (n = 78) | 0.590 |
| Dice: mean over cases with targets / pooled voxels | 0.759 / 0.812 |
| Dice: mean over found lesions | 0.773 |

Best-F1 threshold on this set: 0.942 (F1 0.845). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.727 | 0.595–0.844 |
| sens_lt20_at_0.5fp | 0.705 | 0.574–0.844 |
| sens_lt20_at_1fp | 0.769 | 0.630–0.892 |
| sens_lt20_at_2fp | 0.782 | 0.667–0.892 |
| froc_mean_all | 0.848 | 0.780–0.919 |
| ap_all | 0.838 | 0.769–0.907 |
| patient_auroc | 0.980 | 0.955–0.998 |
| patient_sensitivity | 0.910 | 0.861–0.956 |
| patient_specificity | 0.917 | 0.818–1.000 |
| recall_at_thr | 0.782 | 0.696–0.872 |
| precision_at_thr | 0.893 | 0.845–0.939 |
| f1_at_thr | 0.834 | 0.781–0.882 |
| dice_case_mean | 0.759 | 0.728–0.790 |
