# Scorer results

Scorer 1.3 (2026-12-14) · cases 170 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 163, FP_duplicate 2, TP 227, neutral 76, unverifiable 149

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.615 | 0.744 | 0.782 | 0.795 | 0.795 | 0.795 | 0.795 | 0.760 |
| 20-29 | 50 | 0.820 | 0.920 | 0.920 | 0.920 | 0.920 | 0.920 | 0.920 | 0.906 |
| >=30 | 129 | 0.915 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.921 |
| <20 | 78 | 0.615 | 0.744 | 0.782 | 0.795 | 0.795 | 0.795 | 0.795 | 0.760 |
| all | 257 | 0.805 | 0.868 | 0.879 | 0.883 | 0.883 | 0.883 | 0.883 | 0.869 |

AP (all lesions): 0.853

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 78 | 0.679 | 0.782 | 0.782 | 0.795 | 0.795 | 0.795 | 0.795 | 0.775 |
| 20-29 | 50 | 0.900 | 0.920 | 0.920 | 0.920 | 0.920 | 0.920 | 0.920 | 0.917 |
| >=30 | 129 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 |
| <20 | 78 | 0.679 | 0.782 | 0.782 | 0.795 | 0.795 | 0.795 | 0.795 | 0.775 |
| all | 257 | 0.844 | 0.879 | 0.879 | 0.883 | 0.883 | 0.883 | 0.883 | 0.877 |

AP (all lesions): 0.856

Patient AUROC: 0.973 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.999119

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.933 (125 / 134) |
| Specificity (no-cancer patients not flagged) | 0.944 (34 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.998 (sensitivity + specificity - 1 = 0.915)
- best specificity while flagging >= 0.95 of cancer patients: 0.998 (sensitivity 0.955, specificity 0.944)

## Operating point: candidates with score >= 0.993339 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 204 / 257 |
| False positives (per case) | 14 (0.082) |
| Recall / precision / F1 | 0.794 / 0.936 / 0.859 |
| Recall, lesions < 20 mm (n = 78) | 0.603 |
| Dice: mean over cases with targets / pooled voxels | 0.762 / 0.831 |
| Dice: mean over found lesions | 0.778 |

Best-F1 threshold on this set: 0.955 (F1 0.871). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.760 | 0.665–0.850 |
| sens_lt20_at_0.5fp | 0.782 | 0.696–0.859 |
| sens_lt20_at_1fp | 0.795 | 0.716–0.862 |
| sens_lt20_at_2fp | 0.795 | 0.724–0.867 |
| froc_mean_all | 0.869 | 0.822–0.922 |
| ap_all | 0.853 | 0.801–0.906 |
| patient_auroc | 0.973 | 0.930–1.000 |
| patient_sensitivity | 0.933 | 0.889–0.970 |
| patient_specificity | 0.944 | 0.857–1.000 |
| recall_at_thr | 0.794 | 0.718–0.872 |
| precision_at_thr | 0.936 | 0.899–0.973 |
| f1_at_thr | 0.859 | 0.805–0.909 |
| dice_case_mean | 0.762 | 0.730–0.793 |
