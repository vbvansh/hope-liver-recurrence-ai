# Scorer results

Scorer 1.2 (2026-11-30) · cases 170 (0 without candidate file) · targets: classes 1,2 · hit: IoU >= 0.1, one-to-one · neutral: ignore regions · bootstrap 1000

Candidates: FP 243, FP_duplicate 3, TP 265, neutral 38, unverifiable 247

## Main (Plan v2 'unverifiable' rule off)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.701 | 0.770 | 0.805 | 0.839 | 0.862 | 0.862 | 0.862 | 0.814 |
| 20-29 | 55 | 0.836 | 0.855 | 0.855 | 0.855 | 0.873 | 0.873 | 0.873 | 0.860 |
| >=30 | 154 | 0.916 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.921 |
| <20 | 87 | 0.701 | 0.770 | 0.805 | 0.839 | 0.862 | 0.862 | 0.862 | 0.814 |
| all | 296 | 0.838 | 0.865 | 0.875 | 0.885 | 0.895 | 0.895 | 0.895 | 0.878 |

AP (all lesions): 0.867

## With the 'unverifiable' rule (unmatched < 10 mm on MCT-LTDiag / LiTS not counted)

| Lesions | n | 0.125 FP | 0.25 FP | 0.5 FP | 1 FP | 2 FP | 4 FP | 8 FP | FROC mean |
|---|---|---|---|---|---|---|---|---|---|
| <10 | 0 | — | — | — | — | — | — | — | — |
| 10-19 | 87 | 0.713 | 0.805 | 0.839 | 0.862 | 0.862 | 0.862 | 0.862 | 0.829 |
| 20-29 | 55 | 0.836 | 0.855 | 0.855 | 0.873 | 0.873 | 0.873 | 0.873 | 0.862 |
| >=30 | 154 | 0.916 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.922 | 0.921 |
| <20 | 87 | 0.713 | 0.805 | 0.839 | 0.862 | 0.862 | 0.862 | 0.862 | 0.829 |
| all | 296 | 0.841 | 0.875 | 0.885 | 0.895 | 0.895 | 0.895 | 0.895 | 0.883 |

AP (all lesions): 0.870

Patient AUROC: 0.953 (patient score: patient_scores.csv (the model's malignancy score per case))

## Patient decision: flagged as cancer when the patient score >= 0.99509

| Measure | Value |
|---|---|
| Sensitivity (cancer patients flagged) | 0.940 (126 / 134) |
| Specificity (no-cancer patients not flagged) | 0.944 (34 / 36) |

Patient thresholds suggested by this set (choose one rule on validation only, then use --patient-threshold for test and external sets):

- highest sensitivity + specificity: 0.995 (sensitivity + specificity - 1 = 0.892)
- best specificity while flagging >= 0.95 of cancer patients: 0.989 (sensitivity 0.955, specificity 0.917)

## Operating point: candidates with score >= 0.968552 (main mode)

| Measure | Value |
|---|---|
| Lesions found / all | 252 / 296 |
| False positives (per case) | 25 (0.147) |
| Recall / precision / F1 | 0.851 / 0.910 / 0.880 |
| Recall, lesions < 20 mm (n = 87) | 0.736 |
| Dice: mean over cases with targets / pooled voxels | 0.771 / 0.859 |
| Dice: mean over found lesions | 0.782 |

Best-F1 threshold on this set: 0.969 (F1 0.880). Choose a threshold on validation only, then score test and external sets with --threshold set to it.

## 95 % bootstrap intervals (cases resampled, main mode)

| Metric | Value | 95 % CI |
|---|---|---|
| froc_mean_lt20 | 0.814 | 0.731–0.891 |
| sens_lt20_at_0.5fp | 0.805 | 0.726–0.887 |
| sens_lt20_at_1fp | 0.839 | 0.771–0.917 |
| sens_lt20_at_2fp | 0.862 | 0.781–0.932 |
| froc_mean_all | 0.878 | 0.833–0.919 |
| ap_all | 0.867 | 0.823–0.909 |
| patient_auroc | 0.953 | 0.891–0.995 |
| patient_sensitivity | 0.940 | 0.897–0.978 |
| patient_specificity | 0.944 | 0.857–1.000 |
| recall_at_thr | 0.851 | 0.805–0.898 |
| precision_at_thr | 0.910 | 0.871–0.945 |
| f1_at_thr | 0.880 | 0.845–0.910 |
| dice_case_mean | 0.771 | 0.736–0.803 |
