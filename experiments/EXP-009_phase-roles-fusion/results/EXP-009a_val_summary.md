# Scorer results

Scorer 1.2 (2026-11-30) · cases 85 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 286, TP 112, neutral 9, unverifiable 406

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 30 | 0.600 | 0.767 | 0.767 | 0.800 | 0.800 | 0.800 | 0.800 | 0.762 |
| 20-29 | 20 | 0.800 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.843 |
| >=30 | 77 | 0.883 | 0.909 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.915 |
| <20 | 30 | 0.600 | 0.767 | 0.767 | 0.800 | 0.800 | 0.800 | 0.800 | 0.762 |
| all | 127 | 0.803 | 0.866 | 0.874 | 0.882 | 0.882 | 0.882 | 0.882 | 0.867 |

AP (all lesions): 0.860

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 30 | 0.633 | 0.767 | 0.800 | 0.800 | 0.800 | 0.800 | 0.800 | 0.771 |
| 20-29 | 20 | 0.800 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.850 | 0.843 |
| >=30 | 77 | 0.896 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.918 |
| <20 | 30 | 0.633 | 0.767 | 0.800 | 0.800 | 0.800 | 0.800 | 0.800 | 0.771 |
| all | 127 | 0.819 | 0.874 | 0.882 | 0.882 | 0.882 | 0.882 | 0.882 | 0.872 |

AP (all lesions): 0.862

Patient AUROC: 0.994 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.998569

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.955 (63 / 66) |
| Specificity (no-cancer patients not flagged) | 0.947 (18 / 19) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.999 (sensitivity + specificity - 1 = 0.924)
- best specificity while flagging >= 0.95 of cancer patients: 0.999 (sensitivity 0.955, specificity 0.947)

## Operating point: candidates with score >= 0.960215 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 110 / 127 |
| False positives (per case) | 14 (0.165) |
| Recall / precision / F1 | 0.866 / 0.887 / 0.876 |
| Recall, lesions < 20 mm (n = 30) | 0.767 |
| Dice: mean over cases with targets / pooled voxels | 0.794 / 0.903 |
| Dice: mean over found lesions | 0.791 |

Best-F1 threshold on this set: 0.960 (F1 0.876). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.762 | 0.621–0.912 |
| sens_lt20_at_0.5fp | 0.767 | 0.608–0.926 |
| sens_lt20_at_1fp | 0.800 | 0.649–0.931 |
| sens_lt20_at_2fp | 0.800 | 0.649–0.931 |
| froc_mean_all | 0.867 | 0.813–0.927 |
| ap_all | 0.860 | 0.800–0.921 |
| patient_auroc | 0.994 | 0.981–1.000 |
| patient_sensitivity | 0.955 | 0.902–1.000 |
| patient_specificity | 0.947 | 0.824–1.000 |
| recall_at_thr | 0.866 | 0.809–0.924 |
| precision_at_thr | 0.887 | 0.838–0.936 |
| f1_at_thr | 0.876 | 0.840–0.917 |
| dice_case_mean | 0.794 | 0.755–0.829 |
