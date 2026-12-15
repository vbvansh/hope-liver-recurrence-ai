# Scorer results

Scorer 1.3 (2026-12-14) · cases 85 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 264, TP 98, neutral 30, unverifiable 246

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 26 | 0.615 | 0.808 | 0.808 | 0.808 | 0.808 | 0.808 | 0.808 | 0.780 |
| 20-29 | 20 | 0.750 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.836 |
| >=30 | 63 | 0.905 | 0.952 | 0.952 | 0.952 | 0.952 | 0.952 | 0.952 | 0.946 |
| <20 | 26 | 0.615 | 0.808 | 0.808 | 0.808 | 0.808 | 0.808 | 0.808 | 0.780 |
| all | 109 | 0.807 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.886 |

AP (all lesions): 0.870

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 26 | 0.615 | 0.808 | 0.808 | 0.808 | 0.808 | 0.808 | 0.808 | 0.780 |
| 20-29 | 20 | 0.750 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.836 |
| >=30 | 63 | 0.905 | 0.952 | 0.952 | 0.952 | 0.952 | 0.952 | 0.952 | 0.946 |
| <20 | 26 | 0.615 | 0.808 | 0.808 | 0.808 | 0.808 | 0.808 | 0.808 | 0.780 |
| all | 109 | 0.807 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.899 | 0.886 |

AP (all lesions): 0.872

Patient AUROC: 0.998 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.999355

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.955 (63 / 66) |
| Specificity (no-cancer patients not flagged) | 1.000 (19 / 19) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.999 (sensitivity + specificity - 1 = 0.970)
- best specificity while flagging >= 0.95 of cancer patients: 0.999 (sensitivity 0.955, specificity 1.000)

## Operating point: candidates with score >= 0.98639 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 96 / 109 |
| False positives (per case) | 16 (0.188) |
| Recall / precision / F1 | 0.881 / 0.857 / 0.869 |
| Recall, lesions < 20 mm (n = 26) | 0.769 |
| Dice: mean over cases with targets / pooled voxels | 0.767 / 0.830 |
| Dice: mean over found lesions | 0.769 |

Best-F1 threshold on this set: 0.986 (F1 0.869). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.780 | 0.623–0.950 |
| sens_lt20_at_0.5fp | 0.808 | 0.654–0.960 |
| sens_lt20_at_1fp | 0.808 | 0.654–0.960 |
| sens_lt20_at_2fp | 0.808 | 0.654–0.960 |
| froc_mean_all | 0.886 | 0.815–0.946 |
| ap_all | 0.870 | 0.807–0.935 |
| patient_auroc | 0.998 | 0.993–1.000 |
| patient_sensitivity | 0.955 | 0.903–1.000 |
| patient_specificity | 1.000 | 1.000–1.000 |
| recall_at_thr | 0.881 | 0.809–0.948 |
| precision_at_thr | 0.857 | 0.792–0.920 |
| f1_at_thr | 0.869 | 0.816–0.921 |
| dice_case_mean | 0.767 | 0.733–0.801 |
