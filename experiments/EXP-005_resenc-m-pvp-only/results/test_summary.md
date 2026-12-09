# Scorer results

Scorer 1.2 (2026-11-30) · cases 170 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 588, FP_duplicate 3, TP 263, neutral 34, unverifiable 548

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.598 | 0.747 | 0.816 | 0.816 | 0.839 | 0.851 | 0.851 | 0.788 |
| 20-29 | 55 | 0.782 | 0.836 | 0.836 | 0.836 | 0.873 | 0.873 | 0.873 | 0.844 |
| >=30 | 154 | 0.883 | 0.903 | 0.916 | 0.916 | 0.916 | 0.916 | 0.916 | 0.909 |
| <20 | 87 | 0.598 | 0.747 | 0.816 | 0.816 | 0.839 | 0.851 | 0.851 | 0.788 |
| all | 296 | 0.780 | 0.845 | 0.872 | 0.872 | 0.885 | 0.889 | 0.889 | 0.861 |

AP (all lesions): 0.834

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.598 | 0.793 | 0.816 | 0.839 | 0.851 | 0.851 | 0.851 | 0.800 |
| 20-29 | 55 | 0.782 | 0.836 | 0.836 | 0.873 | 0.873 | 0.873 | 0.873 | 0.849 |
| >=30 | 154 | 0.883 | 0.916 | 0.916 | 0.916 | 0.916 | 0.916 | 0.916 | 0.911 |
| <20 | 87 | 0.598 | 0.793 | 0.816 | 0.839 | 0.851 | 0.851 | 0.851 | 0.800 |
| all | 296 | 0.780 | 0.865 | 0.872 | 0.885 | 0.889 | 0.889 | 0.889 | 0.867 |

AP (all lesions): 0.837

Patient AUROC: 0.933 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.995672

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.925 (124 / 134) |
| Specificity (no-cancer patients not flagged) | 0.944 (34 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.996 (sensitivity + specificity - 1 = 0.870)
- best specificity while flagging >= 0.95 of cancer patients: 0.991 (sensitivity 0.955, specificity 0.833)

## Operating point: candidates with score >= 0.996715 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 223 / 296 |
| False positives (per case) | 16 (0.094) |
| Recall / precision / F1 | 0.753 / 0.933 / 0.834 |
| Recall, lesions < 20 mm (n = 87) | 0.552 |
| Dice: mean over cases with targets / pooled voxels | 0.746 / 0.850 |
| Dice: mean over found lesions | 0.795 |

Best-F1 threshold on this set: 0.979 (F1 0.858). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.788 | 0.698–0.870 |
| sens_lt20_at_0.5fp | 0.816 | 0.732–0.900 |
| sens_lt20_at_1fp | 0.816 | 0.732–0.900 |
| sens_lt20_at_2fp | 0.839 | 0.760–0.919 |
| froc_mean_all | 0.861 | 0.808–0.912 |
| ap_all | 0.834 | 0.781–0.885 |
| patient_auroc | 0.933 | 0.861–0.988 |
| patient_sensitivity | 0.925 | 0.876–0.969 |
| patient_specificity | 0.944 | 0.857–1.000 |
| recall_at_thr | 0.753 | 0.689–0.821 |
| precision_at_thr | 0.933 | 0.898–0.966 |
| f1_at_thr | 0.834 | 0.790–0.877 |
| dice_case_mean | 0.746 | 0.707–0.787 |
