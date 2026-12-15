# Scorer results

Scorer 1.3 (2026-12-14) · cases 170 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 505, FP_duplicate 2, TP 224, neutral 75, unverifiable 325

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.551 | 0.654 | 0.705 | 0.744 | 0.756 | 0.769 | 0.769 | 0.707 |
| 20-29 | 50 | 0.780 | 0.860 | 0.920 | 0.920 | 0.940 | 0.940 | 0.940 | 0.900 |
| >=30 | 129 | 0.899 | 0.907 | 0.907 | 0.907 | 0.907 | 0.907 | 0.907 | 0.906 |
| <20 | 78 | 0.551 | 0.654 | 0.705 | 0.744 | 0.756 | 0.769 | 0.769 | 0.707 |
| all | 257 | 0.770 | 0.821 | 0.848 | 0.860 | 0.868 | 0.872 | 0.872 | 0.844 |

AP (all lesions): 0.829

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.551 | 0.692 | 0.744 | 0.756 | 0.769 | 0.769 | 0.769 | 0.722 |
| 20-29 | 50 | 0.780 | 0.920 | 0.920 | 0.940 | 0.940 | 0.940 | 0.940 | 0.911 |
| >=30 | 129 | 0.899 | 0.907 | 0.907 | 0.907 | 0.907 | 0.907 | 0.907 | 0.906 |
| <20 | 78 | 0.551 | 0.692 | 0.744 | 0.756 | 0.769 | 0.769 | 0.769 | 0.722 |
| all | 257 | 0.770 | 0.844 | 0.860 | 0.868 | 0.872 | 0.872 | 0.872 | 0.851 |

AP (all lesions): 0.836

Patient AUROC: 0.980 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.999355

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.910 (122 / 134) |
| Specificity (no-cancer patients not flagged) | 0.917 (33 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.997 (sensitivity + specificity - 1 = 0.887)
- best specificity while flagging >= 0.95 of cancer patients: 0.998 (sensitivity 0.955, specificity 0.917)

## Operating point: candidates with score >= 0.98639 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 207 / 257 |
| False positives (per case) | 32 (0.188) |
| Recall / precision / F1 | 0.805 / 0.866 / 0.835 |
| Recall, lesions < 20 mm (n = 78) | 0.628 |
| Dice: mean over cases with targets / pooled voxels | 0.754 / 0.814 |
| Dice: mean over found lesions | 0.769 |

Best-F1 threshold on this set: 0.983 (F1 0.838). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.707 | 0.583–0.826 |
| sens_lt20_at_0.5fp | 0.705 | 0.557–0.836 |
| sens_lt20_at_1fp | 0.744 | 0.646–0.842 |
| sens_lt20_at_2fp | 0.756 | 0.662–0.849 |
| froc_mean_all | 0.844 | 0.772–0.907 |
| ap_all | 0.829 | 0.762–0.895 |
| patient_auroc | 0.980 | 0.955–0.998 |
| patient_sensitivity | 0.910 | 0.861–0.956 |
| patient_specificity | 0.917 | 0.818–1.000 |
| recall_at_thr | 0.805 | 0.729–0.888 |
| precision_at_thr | 0.866 | 0.813–0.913 |
| f1_at_thr | 0.835 | 0.784–0.884 |
| dice_case_mean | 0.754 | 0.723–0.785 |
