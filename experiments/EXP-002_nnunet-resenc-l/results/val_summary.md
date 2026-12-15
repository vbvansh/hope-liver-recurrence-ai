# Scorer results

Scorer 1.3 (2026-12-14) · cases 85 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 152, FP_duplicate 1, TP 94, neutral 25, unverifiable 170

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 26 | 0.692 | 0.731 | 0.731 | 0.731 | 0.731 | 0.731 | 0.731 | 0.725 |
| 20-29 | 20 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 |
| >=30 | 63 | 0.905 | 0.905 | 0.905 | 0.905 | 0.921 | 0.921 | 0.921 | 0.912 |
| <20 | 26 | 0.692 | 0.731 | 0.731 | 0.731 | 0.731 | 0.731 | 0.731 | 0.725 |
| all | 109 | 0.844 | 0.853 | 0.853 | 0.853 | 0.862 | 0.862 | 0.862 | 0.856 |

AP (all lesions): 0.844

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 26 | 0.692 | 0.731 | 0.731 | 0.731 | 0.731 | 0.731 | 0.731 | 0.725 |
| 20-29 | 20 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 |
| >=30 | 63 | 0.905 | 0.905 | 0.905 | 0.921 | 0.921 | 0.921 | 0.921 | 0.914 |
| <20 | 26 | 0.692 | 0.731 | 0.731 | 0.731 | 0.731 | 0.731 | 0.731 | 0.725 |
| all | 109 | 0.844 | 0.853 | 0.853 | 0.862 | 0.862 | 0.862 | 0.862 | 0.857 |

AP (all lesions): 0.846

Patient AUROC: 0.995 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.998045

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.955 (63 / 66) |
| Specificity (no-cancer patients not flagged) | 0.947 (18 / 19) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 1.000 (sensitivity + specificity - 1 = 0.939)
- best specificity while flagging >= 0.95 of cancer patients: 0.998 (sensitivity 0.955, specificity 0.947)

## Operating point: candidates with score >= 0.990257 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 92 / 109 |
| False positives (per case) | 9 (0.106) |
| Recall / precision / F1 | 0.844 / 0.911 / 0.876 |
| Recall, lesions < 20 mm (n = 26) | 0.692 |
| Dice: mean over cases with targets / pooled voxels | 0.778 / 0.850 |
| Dice: mean over found lesions | 0.769 |

Best-F1 threshold on this set: 0.990 (F1 0.876). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.725 | 0.538–0.920 |
| sens_lt20_at_0.5fp | 0.731 | 0.542–0.923 |
| sens_lt20_at_1fp | 0.731 | 0.542–0.923 |
| sens_lt20_at_2fp | 0.731 | 0.542–0.923 |
| froc_mean_all | 0.856 | 0.778–0.937 |
| ap_all | 0.844 | 0.765–0.931 |
| patient_auroc | 0.995 | 0.982–1.000 |
| patient_sensitivity | 0.955 | 0.899–1.000 |
| patient_specificity | 0.947 | 0.833–1.000 |
| recall_at_thr | 0.844 | 0.771–0.925 |
| precision_at_thr | 0.911 | 0.846–0.975 |
| f1_at_thr | 0.876 | 0.813–0.940 |
| dice_case_mean | 0.778 | 0.742–0.813 |
