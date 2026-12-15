# Scorer results

Scorer 1.2 (2026-11-30) · cases 85 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 283, FP_duplicate 1, TP 113, neutral 13, unverifiable 289

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 30 | 0.600 | 0.733 | 0.767 | 0.767 | 0.800 | 0.800 | 0.800 | 0.752 |
| 20-29 | 20 | 0.800 | 0.900 | 0.900 | 0.900 | 0.900 | 0.900 | 0.900 | 0.886 |
| >=30 | 77 | 0.883 | 0.909 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.915 |
| <20 | 30 | 0.600 | 0.733 | 0.767 | 0.767 | 0.800 | 0.800 | 0.800 | 0.752 |
| all | 127 | 0.803 | 0.866 | 0.882 | 0.882 | 0.890 | 0.890 | 0.890 | 0.872 |

AP (all lesions): 0.864

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 30 | 0.633 | 0.767 | 0.767 | 0.800 | 0.800 | 0.800 | 0.800 | 0.767 |
| 20-29 | 20 | 0.800 | 0.900 | 0.900 | 0.900 | 0.900 | 0.900 | 0.900 | 0.886 |
| >=30 | 77 | 0.896 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.918 |
| <20 | 30 | 0.633 | 0.767 | 0.767 | 0.800 | 0.800 | 0.800 | 0.800 | 0.767 |
| all | 127 | 0.819 | 0.882 | 0.882 | 0.890 | 0.890 | 0.890 | 0.890 | 0.877 |

AP (all lesions): 0.866

Patient AUROC: 0.994 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.998569

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.955 (63 / 66) |
| Specificity (no-cancer patients not flagged) | 0.947 (18 / 19) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.999 (sensitivity + specificity - 1 = 0.924)
- best specificity while flagging >= 0.95 of cancer patients: 0.999 (sensitivity 0.955, specificity 0.947)

## Operating point: candidates with score >= 0.987502 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 107 / 127 |
| False positives (per case) | 14 (0.165) |
| Recall / precision / F1 | 0.843 / 0.884 / 0.863 |
| Recall, lesions < 20 mm (n = 30) | 0.700 |
| Dice: mean over cases with targets / pooled voxels | 0.785 / 0.889 |
| Dice: mean over found lesions | 0.781 |

Best-F1 threshold on this set: 0.988 (F1 0.863). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.752 | 0.594–0.924 |
| sens_lt20_at_0.5fp | 0.767 | 0.606–0.950 |
| sens_lt20_at_1fp | 0.767 | 0.606–0.950 |
| sens_lt20_at_2fp | 0.800 | 0.630–0.958 |
| froc_mean_all | 0.872 | 0.809–0.937 |
| ap_all | 0.864 | 0.800–0.930 |
| patient_auroc | 0.994 | 0.981–1.000 |
| patient_sensitivity | 0.955 | 0.902–1.000 |
| patient_specificity | 0.947 | 0.824–1.000 |
| recall_at_thr | 0.843 | 0.779–0.906 |
| precision_at_thr | 0.884 | 0.837–0.932 |
| f1_at_thr | 0.863 | 0.819–0.906 |
| dice_case_mean | 0.785 | 0.752–0.815 |
