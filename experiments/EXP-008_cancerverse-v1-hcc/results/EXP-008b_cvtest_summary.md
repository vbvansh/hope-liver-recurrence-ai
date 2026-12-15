# Scorer results

Scorer 1.3 (2026-12-14) · cases 68 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 1034, TP 180, neutral 31

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 113 | 0.106 | 0.248 | 0.292 | 0.425 | 0.540 | 0.566 | 0.575 | 0.393 |
| 10-19 | 62 | 0.258 | 0.371 | 0.500 | 0.645 | 0.661 | 0.661 | 0.677 | 0.539 |
| 20-29 | 32 | 0.438 | 0.531 | 0.688 | 0.812 | 0.812 | 0.812 | 0.812 | 0.701 |
| >=30 | 49 | 0.347 | 0.673 | 0.959 | 0.959 | 0.959 | 0.959 | 0.959 | 0.831 |
| <20 | 175 | 0.160 | 0.291 | 0.366 | 0.503 | 0.583 | 0.600 | 0.611 | 0.445 |
| all | 256 | 0.230 | 0.395 | 0.520 | 0.629 | 0.684 | 0.695 | 0.703 | 0.551 |

AP (all lesions): 0.582

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 113 | 0.106 | 0.248 | 0.292 | 0.425 | 0.540 | 0.566 | 0.575 | 0.393 |
| 10-19 | 62 | 0.258 | 0.371 | 0.500 | 0.645 | 0.661 | 0.661 | 0.677 | 0.539 |
| 20-29 | 32 | 0.438 | 0.531 | 0.688 | 0.812 | 0.812 | 0.812 | 0.812 | 0.701 |
| >=30 | 49 | 0.347 | 0.673 | 0.959 | 0.959 | 0.959 | 0.959 | 0.959 | 0.831 |
| <20 | 175 | 0.160 | 0.291 | 0.366 | 0.503 | 0.583 | 0.600 | 0.611 | 0.445 |
| all | 256 | 0.230 | 0.395 | 0.520 | 0.629 | 0.684 | 0.695 | 0.703 | 0.551 |

AP (all lesions): 0.582

Patient AUROC: — (one class only) (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.993561

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.941 (64 / 68) |
| Specificity (no-cancer patients not flagged) | — (0 / 0) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: — (sensitivity + specificity - 1 = —)
- best specificity while flagging >= 0.95 of cancer patients: —

## Operating point: candidates with score >= 0.992551 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 137 / 256 |
| False positives (per case) | 39 (0.574) |
| Recall / precision / F1 | 0.535 / 0.778 / 0.634 |
| Recall, lesions < 20 mm (n = 175) | 0.383 |
| Dice: mean over cases with targets / pooled voxels | 0.747 / 0.850 |
| Dice: mean over found lesions | 0.827 |

Best-F1 threshold on this set: 0.957 (F1 0.667). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.445 | 0.339–0.582 |
| sens_lt20_at_0.5fp | 0.366 | 0.256–0.549 |
| sens_lt20_at_1fp | 0.503 | 0.329–0.667 |
| sens_lt20_at_2fp | 0.583 | 0.451–0.704 |
| froc_mean_all | 0.551 | 0.445–0.674 |
| ap_all | 0.582 | 0.480–0.698 |
| patient_auroc | — | — |
| patient_sensitivity | 0.941 | 0.882–0.985 |
| patient_specificity | — | — |
| recall_at_thr | 0.535 | 0.432–0.667 |
| precision_at_thr | 0.778 | 0.670–0.872 |
| f1_at_thr | 0.634 | 0.548–0.725 |
| dice_case_mean | 0.747 | 0.672–0.816 |
