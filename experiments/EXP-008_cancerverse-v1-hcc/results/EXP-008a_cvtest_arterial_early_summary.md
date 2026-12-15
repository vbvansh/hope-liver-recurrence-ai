# Scorer results

Scorer 1.3 (2026-12-14) · cases 29 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 1164, TP 53

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 67 | 0.000 | 0.000 | 0.045 | 0.075 | 0.090 | 0.104 | 0.134 | 0.064 |
| 10-19 | 39 | 0.077 | 0.077 | 0.205 | 0.385 | 0.410 | 0.462 | 0.462 | 0.297 |
| 20-29 | 18 | 0.333 | 0.333 | 0.389 | 0.500 | 0.500 | 0.556 | 0.556 | 0.452 |
| >=30 | 23 | 0.348 | 0.478 | 0.609 | 0.652 | 0.652 | 0.652 | 0.652 | 0.578 |
| <20 | 106 | 0.028 | 0.028 | 0.104 | 0.189 | 0.208 | 0.236 | 0.255 | 0.150 |
| all | 147 | 0.116 | 0.136 | 0.218 | 0.299 | 0.313 | 0.340 | 0.354 | 0.254 |

AP (all lesions): 0.248

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 67 | 0.000 | 0.000 | 0.045 | 0.075 | 0.090 | 0.104 | 0.134 | 0.064 |
| 10-19 | 39 | 0.077 | 0.077 | 0.205 | 0.385 | 0.410 | 0.462 | 0.462 | 0.297 |
| 20-29 | 18 | 0.333 | 0.333 | 0.389 | 0.500 | 0.500 | 0.556 | 0.556 | 0.452 |
| >=30 | 23 | 0.348 | 0.478 | 0.609 | 0.652 | 0.652 | 0.652 | 0.652 | 0.578 |
| <20 | 106 | 0.028 | 0.028 | 0.104 | 0.189 | 0.208 | 0.236 | 0.255 | 0.150 |
| all | 147 | 0.116 | 0.136 | 0.218 | 0.299 | 0.313 | 0.340 | 0.354 | 0.254 |

AP (all lesions): 0.248

Patient AUROC: — (one class only) (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.995672

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.517 (15 / 29) |
| Specificity (no-cancer patients not flagged) | — (0 / 0) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: — (sensitivity + specificity - 1 = —)
- best specificity while flagging >= 0.95 of cancer patients: —

## Operating point: candidates with score >= 0.996715 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 22 / 147 |
| False positives (per case) | 8 (0.276) |
| Recall / precision / F1 | 0.150 / 0.733 / 0.249 |
| Recall, lesions < 20 mm (n = 106) | 0.047 |
| Dice: mean over cases with targets / pooled voxels | 0.282 / 0.275 |
| Dice: mean over found lesions | 0.706 |

Best-F1 threshold on this set: 0.865 (F1 0.405). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.150 | 0.037–0.243 |
| sens_lt20_at_0.5fp | 0.104 | 0.015–0.205 |
| sens_lt20_at_1fp | 0.189 | 0.026–0.307 |
| sens_lt20_at_2fp | 0.208 | 0.040–0.344 |
| froc_mean_all | 0.254 | 0.152–0.367 |
| ap_all | 0.248 | 0.141–0.368 |
| patient_auroc | — | — |
| patient_sensitivity | 0.517 | 0.345–0.690 |
| patient_specificity | — | — |
| recall_at_thr | 0.150 | 0.089–0.258 |
| precision_at_thr | 0.733 | 0.542–0.912 |
| f1_at_thr | 0.249 | 0.153–0.392 |
| dice_case_mean | 0.282 | 0.157–0.406 |
