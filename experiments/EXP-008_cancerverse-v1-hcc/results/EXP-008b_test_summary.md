# Scorer results

Scorer 1.3 (2026-12-14) · cases 170 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 1327, FP_duplicate 1, TP 224, neutral 78, unverifiable 1136

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.423 | 0.577 | 0.705 | 0.756 | 0.769 | 0.821 | 0.821 | 0.696 |
| 20-29 | 50 | 0.660 | 0.720 | 0.800 | 0.820 | 0.820 | 0.840 | 0.840 | 0.786 |
| >=30 | 129 | 0.488 | 0.876 | 0.915 | 0.915 | 0.915 | 0.915 | 0.915 | 0.848 |
| <20 | 78 | 0.423 | 0.577 | 0.705 | 0.756 | 0.769 | 0.821 | 0.821 | 0.696 |
| all | 257 | 0.502 | 0.755 | 0.829 | 0.848 | 0.852 | 0.872 | 0.872 | 0.790 |

AP (all lesions): 0.739

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.423 | 0.603 | 0.744 | 0.756 | 0.782 | 0.821 | 0.821 | 0.707 |
| 20-29 | 50 | 0.660 | 0.740 | 0.820 | 0.820 | 0.820 | 0.840 | 0.840 | 0.791 |
| >=30 | 129 | 0.488 | 0.884 | 0.915 | 0.915 | 0.915 | 0.915 | 0.915 | 0.849 |
| <20 | 78 | 0.423 | 0.603 | 0.744 | 0.756 | 0.782 | 0.821 | 0.821 | 0.707 |
| all | 257 | 0.502 | 0.770 | 0.844 | 0.848 | 0.856 | 0.872 | 0.872 | 0.795 |

AP (all lesions): 0.742

Patient AUROC: 0.906 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.993561

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.940 (126 / 134) |
| Specificity (no-cancer patients not flagged) | 0.806 (29 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.993 (sensitivity + specificity - 1 = 0.753)
- best specificity while flagging >= 0.95 of cancer patients: 0.991 (sensitivity 0.955, specificity 0.778)

## Operating point: candidates with score >= 0.992551 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 204 / 257 |
| False positives (per case) | 52 (0.306) |
| Recall / precision / F1 | 0.794 / 0.797 / 0.795 |
| Recall, lesions < 20 mm (n = 78) | 0.628 |
| Dice: mean over cases with targets / pooled voxels | 0.735 / 0.809 |
| Dice: mean over found lesions | 0.767 |

Best-F1 threshold on this set: 0.995 (F1 0.803). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.696 | 0.587–0.791 |
| sens_lt20_at_0.5fp | 0.705 | 0.543–0.829 |
| sens_lt20_at_1fp | 0.756 | 0.656–0.839 |
| sens_lt20_at_2fp | 0.769 | 0.687–0.843 |
| froc_mean_all | 0.790 | 0.718–0.856 |
| ap_all | 0.739 | 0.669–0.806 |
| patient_auroc | 0.906 | 0.830–0.968 |
| patient_sensitivity | 0.940 | 0.896–0.977 |
| patient_specificity | 0.806 | 0.675–0.926 |
| recall_at_thr | 0.794 | 0.720–0.871 |
| precision_at_thr | 0.797 | 0.730–0.855 |
| f1_at_thr | 0.795 | 0.745–0.845 |
| dice_case_mean | 0.735 | 0.696–0.770 |
