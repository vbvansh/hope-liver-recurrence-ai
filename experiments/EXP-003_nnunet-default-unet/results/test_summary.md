# Scorer results

Scorer 1.2 (2026-11-30) · cases 170 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 616, FP_duplicate 2, TP 249, neutral 34, unverifiable 659

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.460 | 0.632 | 0.655 | 0.667 | 0.678 | 0.724 | 0.736 | 0.650 |
| 20-29 | 55 | 0.745 | 0.800 | 0.800 | 0.800 | 0.800 | 0.800 | 0.800 | 0.792 |
| >=30 | 154 | 0.890 | 0.916 | 0.916 | 0.916 | 0.916 | 0.916 | 0.916 | 0.912 |
| <20 | 87 | 0.460 | 0.632 | 0.655 | 0.667 | 0.678 | 0.724 | 0.736 | 0.650 |
| all | 296 | 0.736 | 0.811 | 0.818 | 0.821 | 0.824 | 0.838 | 0.841 | 0.813 |

AP (all lesions): 0.798

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.460 | 0.644 | 0.667 | 0.678 | 0.724 | 0.736 | 0.736 | 0.663 |
| 20-29 | 55 | 0.745 | 0.800 | 0.800 | 0.800 | 0.800 | 0.800 | 0.800 | 0.792 |
| >=30 | 154 | 0.890 | 0.916 | 0.916 | 0.916 | 0.916 | 0.916 | 0.916 | 0.912 |
| <20 | 87 | 0.460 | 0.644 | 0.667 | 0.678 | 0.724 | 0.736 | 0.736 | 0.663 |
| all | 296 | 0.736 | 0.814 | 0.821 | 0.824 | 0.838 | 0.841 | 0.841 | 0.817 |

AP (all lesions): 0.802

Patient AUROC: 0.962 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.997516

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.985 (132 / 134) |
| Specificity (no-cancer patients not flagged) | 0.806 (29 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.999 (sensitivity + specificity - 1 = 0.846)
- best specificity while flagging >= 0.95 of cancer patients: 0.999 (sensitivity 0.955, specificity 0.861)

## Operating point: candidates with score >= 0.992573 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 224 / 296 |
| False positives (per case) | 30 (0.176) |
| Recall / precision / F1 | 0.757 / 0.882 / 0.815 |
| Recall, lesions < 20 mm (n = 87) | 0.506 |
| Dice: mean over cases with targets / pooled voxels | 0.765 / 0.848 |
| Dice: mean over found lesions | 0.779 |

Best-F1 threshold on this set: 0.926 (F1 0.830). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.650 | 0.525–0.772 |
| sens_lt20_at_0.5fp | 0.655 | 0.524–0.786 |
| sens_lt20_at_1fp | 0.667 | 0.541–0.797 |
| sens_lt20_at_2fp | 0.678 | 0.558–0.811 |
| froc_mean_all | 0.813 | 0.740–0.881 |
| ap_all | 0.798 | 0.728–0.870 |
| patient_auroc | 0.962 | 0.919–0.994 |
| patient_sensitivity | 0.985 | 0.957–1.000 |
| patient_specificity | 0.806 | 0.667–0.929 |
| recall_at_thr | 0.757 | 0.681–0.838 |
| precision_at_thr | 0.882 | 0.842–0.921 |
| f1_at_thr | 0.815 | 0.766–0.864 |
| dice_case_mean | 0.765 | 0.732–0.794 |
