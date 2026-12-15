# Scorer results

Scorer 1.2 (2026-11-30) · cases 85 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 286, TP 112, neutral 9, unverifiable 406

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 30 | 0.567 | 0.700 | 0.800 | 0.800 | 0.800 | 0.800 | 0.800 | 0.752 |
| 20-29 | 20 | 0.800 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.843 |
| >=30 | 77 | 0.896 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.918 |
| <20 | 30 | 0.567 | 0.700 | 0.800 | 0.800 | 0.800 | 0.800 | 0.800 | 0.752 |
| all | 127 | 0.803 | 0.858 | 0.882 | 0.882 | 0.882 | 0.882 | 0.882 | 0.867 |

AP (all lesions): 0.831

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 30 | 0.567 | 0.733 | 0.800 | 0.800 | 0.800 | 0.800 | 0.800 | 0.757 |
| 20-29 | 20 | 0.800 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.843 |
| >=30 | 77 | 0.896 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.918 |
| <20 | 30 | 0.567 | 0.733 | 0.800 | 0.800 | 0.800 | 0.800 | 0.800 | 0.757 |
| all | 127 | 0.803 | 0.866 | 0.882 | 0.882 | 0.882 | 0.882 | 0.882 | 0.868 |

AP (all lesions): 0.832

Patient AUROC: 0.967 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.995672

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.955 (63 / 66) |
| Specificity (no-cancer patients not flagged) | 0.947 (18 / 19) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.996 (sensitivity + specificity - 1 = 0.902)
- best specificity while flagging >= 0.95 of cancer patients: 0.996 (sensitivity 0.955, specificity 0.947)

## Operating point: candidates with score >= 0.996715 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 102 / 127 |
| False positives (per case) | 9 (0.106) |
| Recall / precision / F1 | 0.803 / 0.919 / 0.857 |
| Recall, lesions < 20 mm (n = 30) | 0.567 |
| Dice: mean over cases with targets / pooled voxels | 0.785 / 0.897 |
| Dice: mean over found lesions | 0.805 |

Best-F1 threshold on this set: 0.997 (F1 0.857). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.752 | 0.593–0.895 |
| sens_lt20_at_0.5fp | 0.800 | 0.621–0.931 |
| sens_lt20_at_1fp | 0.800 | 0.649–0.931 |
| sens_lt20_at_2fp | 0.800 | 0.649–0.931 |
| froc_mean_all | 0.867 | 0.807–0.926 |
| ap_all | 0.831 | 0.768–0.898 |
| patient_auroc | 0.967 | 0.909–1.000 |
| patient_sensitivity | 0.955 | 0.901–1.000 |
| patient_specificity | 0.947 | 0.824–1.000 |
| recall_at_thr | 0.803 | 0.738–0.876 |
| precision_at_thr | 0.919 | 0.862–0.972 |
| f1_at_thr | 0.857 | 0.809–0.907 |
| dice_case_mean | 0.785 | 0.742–0.825 |
