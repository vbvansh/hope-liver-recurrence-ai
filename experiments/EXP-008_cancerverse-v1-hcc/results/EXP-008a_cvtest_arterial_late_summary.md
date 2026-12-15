# Scorer results

Scorer 1.3 (2026-12-14) · cases 71 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 1402, TP 135, neutral 8

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 92 | 0.011 | 0.022 | 0.033 | 0.043 | 0.076 | 0.109 | 0.196 | 0.070 |
| 10-19 | 103 | 0.243 | 0.320 | 0.417 | 0.447 | 0.466 | 0.485 | 0.534 | 0.416 |
| 20-29 | 37 | 0.405 | 0.432 | 0.486 | 0.514 | 0.541 | 0.541 | 0.541 | 0.494 |
| >=30 | 48 | 0.667 | 0.729 | 0.792 | 0.792 | 0.792 | 0.792 | 0.792 | 0.765 |
| <20 | 195 | 0.133 | 0.179 | 0.236 | 0.256 | 0.282 | 0.308 | 0.374 | 0.253 |
| all | 280 | 0.261 | 0.307 | 0.364 | 0.382 | 0.404 | 0.421 | 0.468 | 0.372 |

AP (all lesions): 0.379

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 92 | 0.011 | 0.022 | 0.033 | 0.043 | 0.076 | 0.109 | 0.196 | 0.070 |
| 10-19 | 103 | 0.243 | 0.320 | 0.417 | 0.447 | 0.466 | 0.485 | 0.534 | 0.416 |
| 20-29 | 37 | 0.405 | 0.432 | 0.486 | 0.514 | 0.541 | 0.541 | 0.541 | 0.494 |
| >=30 | 48 | 0.667 | 0.729 | 0.792 | 0.792 | 0.792 | 0.792 | 0.792 | 0.765 |
| <20 | 195 | 0.133 | 0.179 | 0.236 | 0.256 | 0.282 | 0.308 | 0.374 | 0.253 |
| all | 280 | 0.261 | 0.307 | 0.364 | 0.382 | 0.404 | 0.421 | 0.468 | 0.372 |

AP (all lesions): 0.379

Patient AUROC: — (one class only) (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.995672

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.732 (52 / 71) |
| Specificity (no-cancer patients not flagged) | — (0 / 0) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: — (sensitivity + specificity - 1 = —)
- best specificity while flagging >= 0.95 of cancer patients: —

## Operating point: candidates with score >= 0.996715 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 66 / 280 |
| False positives (per case) | 6 (0.085) |
| Recall / precision / F1 | 0.236 / 0.917 / 0.375 |
| Recall, lesions < 20 mm (n = 195) | 0.128 |
| Dice: mean over cases with targets / pooled voxels | 0.498 / 0.768 |
| Dice: mean over found lesions | 0.776 |

Best-F1 threshold on this set: 0.895 (F1 0.489). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.253 | 0.186–0.333 |
| sens_lt20_at_0.5fp | 0.236 | 0.159–0.311 |
| sens_lt20_at_1fp | 0.256 | 0.186–0.338 |
| sens_lt20_at_2fp | 0.282 | 0.209–0.366 |
| froc_mean_all | 0.372 | 0.297–0.453 |
| ap_all | 0.379 | 0.299–0.465 |
| patient_auroc | — | — |
| patient_sensitivity | 0.732 | 0.634–0.831 |
| patient_specificity | — | — |
| recall_at_thr | 0.236 | 0.179–0.299 |
| precision_at_thr | 0.917 | 0.853–0.973 |
| f1_at_thr | 0.375 | 0.299–0.453 |
| dice_case_mean | 0.498 | 0.416–0.585 |
