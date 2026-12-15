# Scorer results

Scorer 1.3 (2026-12-14) · cases 71 (0 without candidate file) · targets: classes 1 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions + class 2 · bootstrap 1000

Candidates: FP 1587, TP 225, neutral 32

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 92 | 0.174 | 0.228 | 0.261 | 0.348 | 0.467 | 0.533 | 0.587 | 0.371 |
| 10-19 | 103 | 0.447 | 0.505 | 0.583 | 0.718 | 0.796 | 0.825 | 0.854 | 0.675 |
| 20-29 | 37 | 0.568 | 0.649 | 0.730 | 0.838 | 0.865 | 0.865 | 0.865 | 0.768 |
| >=30 | 48 | 0.521 | 0.729 | 0.875 | 0.896 | 0.896 | 0.896 | 0.896 | 0.815 |
| <20 | 195 | 0.318 | 0.374 | 0.431 | 0.544 | 0.641 | 0.687 | 0.728 | 0.532 |
| all | 280 | 0.386 | 0.471 | 0.546 | 0.643 | 0.714 | 0.746 | 0.775 | 0.612 |

AP (all lesions): 0.672

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 92 | 0.174 | 0.228 | 0.261 | 0.348 | 0.467 | 0.533 | 0.587 | 0.371 |
| 10-19 | 103 | 0.447 | 0.505 | 0.583 | 0.718 | 0.796 | 0.825 | 0.854 | 0.675 |
| 20-29 | 37 | 0.568 | 0.649 | 0.730 | 0.838 | 0.865 | 0.865 | 0.865 | 0.768 |
| >=30 | 48 | 0.521 | 0.729 | 0.875 | 0.896 | 0.896 | 0.896 | 0.896 | 0.815 |
| <20 | 195 | 0.318 | 0.374 | 0.431 | 0.544 | 0.641 | 0.687 | 0.728 | 0.532 |
| all | 280 | 0.386 | 0.471 | 0.546 | 0.643 | 0.714 | 0.746 | 0.775 | 0.612 |

AP (all lesions): 0.672

Patient AUROC: — (one class only) (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.993561

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.958 (68 / 71) |
| Specificity (no-cancer patients not flagged) | — (0 / 0) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: — (sensitivity + specificity - 1 = —)
- best specificity while flagging >= 0.95 of cancer patients: —

## Operating point: candidates with score >= 0.992551 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 162 / 280 |
| False positives (per case) | 48 (0.676) |
| Recall / precision / F1 | 0.579 / 0.771 / 0.661 |
| Recall, lesions < 20 mm (n = 195) | 0.472 |
| Dice: mean over cases with targets / pooled voxels | 0.653 / 0.767 |
| Dice: mean over found lesions | 0.804 |

Best-F1 threshold on this set: 0.969 (F1 0.686). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.532 | 0.472–0.597 |
| sens_lt20_at_0.5fp | 0.431 | 0.356–0.516 |
| sens_lt20_at_1fp | 0.544 | 0.458–0.629 |
| sens_lt20_at_2fp | 0.641 | 0.562–0.718 |
| froc_mean_all | 0.612 | 0.550–0.674 |
| ap_all | 0.672 | 0.614–0.726 |
| patient_auroc | — | — |
| patient_sensitivity | 0.958 | 0.901–1.000 |
| patient_specificity | — | — |
| recall_at_thr | 0.579 | 0.513–0.649 |
| precision_at_thr | 0.771 | 0.715–0.828 |
| f1_at_thr | 0.661 | 0.607–0.708 |
| dice_case_mean | 0.653 | 0.575–0.729 |
